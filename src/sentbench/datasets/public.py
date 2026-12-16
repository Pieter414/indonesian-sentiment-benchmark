"""Stage 4 source contracts. Acquisition runs only on the research server."""

import csv
import hashlib
import io
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from ..artifacts import digest
from ..schemas import Example, Task, labels_for

ROOT = Path("private/stage4")
SPLITS = ("train", "validation", "test")
LANGUAGES = {
    "ind": "indonesian",
    "ace": "acehnese",
    "ban": "balinese",
    "bjn": "banjarese",
    "bug": "buginese",
    "eng": "english",
    "jav": "javanese",
    "mad": "madurese",
    "min": "minangkabau",
    "nij": "ngaju",
    "sun": "sundanese",
    "bbc": "toba_batak",
}


@dataclass(frozen=True)
class Source:
    revision: str
    license: str
    origin: str
    task: Task
    fields: tuple[str, ...]
    indices: tuple[str, ...]
    domain: str
    platform: str
    use: str


SOURCES = {
    "smsa": Source(
        "IndoNLP/indonlu@ce728f6926a36174b9923dfe49d6a6839b6e9bb7",
        "IndoNLU repo MIT; original corpus terms require separate confirmation",
        "official",
        "sentiment_3class",
        ("text", "label"),
        ("positive", "neutral", "negative"),
        "mixed",
        "indonlu",
        "Reference evaluation; controlled supervision subject to corpus permission",
    ),
    "nusax": Source(
        "IndoNLP/nusax@75b0be5d982348332509f296e10d9bf9cb66d60f",
        "CC BY-SA 4.0",
        "official",
        "sentiment_3class",
        ("id", "text", "label"),
        ("negative", "neutral", "positive"),
        "mixed",
        "nusax",
        "Parallel evaluation",
    ),
    "prdect_id": Source(
        "doi:10.17632/574v66hf2v.1",
        "CC BY 4.0",
        "full_corpus_evaluation",
        "sentiment_binary",
        ("Customer Review", "Sentiment"),
        (),
        "product",
        "tokopedia",
        "Binary evaluation only; no official partition claimed",
    ),
    "indolem": Source(
        "indolem/indolem@777fdc680cfa85243f08e60045e3d34ca49756ed",
        "CC BY-SA 4.0 per SEACrowd; verify upstream terms",
        "fold_0_export",
        "sentiment_binary",
        ("sentence", "sentiment"),
        ("negative", "positive"),
        "mixed",
        "indolem",
        "Binary evaluation only; one fold, not a five-fold result",
    ),
}


def metadata(sources: set[str]) -> dict:
    return {key: asdict(SOURCES[key]) for key in sorted(sources)}


@dataclass(frozen=True)
class InputFile:
    source: str
    split: str
    language: str = "ind"
    url: str | None = None

    @property
    def name(self) -> str:
        extension = "tsv" if self.source == "smsa" else "csv"
        return f"{self.source}-{self.language}-{self.split}.{extension}"


def files_for(source: str) -> Iterator[InputFile]:
    if source == "prdect_id":
        yield InputFile(
            source,
            "test",
            url=(
                "https://data.mendeley.com/public-files/datasets/574v66hf2v/files/"
                "f258d159-c678-42f1-9634-edf091a0b1f3/file_downloaded"
            ),
        )
        return
    base = "https://raw.githubusercontent.com/" + SOURCES[source].revision.replace("@", "/")
    for split in SPLITS:
        stem = "valid" if split == "validation" else split
        if source == "smsa":
            yield InputFile(
                source, split, url=f"{base}/dataset/smsa_doc-sentiment-prosa/{stem}_preprocess.tsv"
            )
        elif source == "nusax":
            for language, directory in LANGUAGES.items():
                yield InputFile(
                    source, split, language, f"{base}/datasets/sentiment/{directory}/{stem}.csv"
                )
        else:
            yield InputFile(source, split)


def read_input(spec: InputFile, fetch: bool) -> bytes:
    path = ROOT / "inputs" / spec.name
    if path.is_symlink():
        raise ValueError(f"Expected a regular input: {spec.name}")
    if path.is_file():
        raw = path.read_bytes()
    elif fetch and spec.url:
        try:
            with urlopen(spec.url, timeout=60) as response:
                if response.headers.get_content_type() == "text/html":
                    raise ValueError("received HTML instead of a source file")
                raw = response.read()
                if not raw:
                    raise ValueError("empty response")
        except (OSError, ValueError) as error:
            message = f"{spec.name}: download failed ({error})"
            if spec.source == "prdect_id":
                message += (
                    "\nDownload 'PRDECT-ID Dataset.csv' in a browser from "
                    "https://data.mendeley.com/datasets/574v66hf2v/1 "
                    f"and save the original bytes as {path} on the server. "
                    "Retry the same command; the v1 checksum is verified automatically."
                )
            raise ValueError(message) from None
    else:
        raise ValueError(f"Missing authorized input: {path}")
    if spec.source == "prdect_id" and hashlib.sha256(raw).hexdigest() != (
        "1dfdde6bb169ad57aab4211ecf45a75a4111b774ab43932f6d39c349bfd92bde"
    ):
        raise ValueError("PRDECT-ID file does not match the Mendeley v1 checksum")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with NamedTemporaryFile(dir=path.parent) as output:
            output.write(raw)
            output.flush()
            path.hardlink_to(output.name)
    return raw


class Record(Example):
    source: str


@dataclass
class Corpus:
    rows: list[Record] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)
    invalid: Counter[tuple[str, str, str]] = field(default_factory=Counter)
    languages: set[str] = field(default_factory=set)

    def add(self, spec: InputFile, raw: bytes) -> None:
        if spec.name in self.files:
            raise ValueError(f"Duplicate input: {spec.name}")
        self.files[spec.name] = hashlib.sha256(raw).hexdigest()
        if spec.source == "nusax":
            self.languages.add(spec.language)
        try:
            self._parse(spec, raw.decode("utf-8-sig"))
        except (UnicodeError, csv.Error):
            raise ValueError(f"{spec.name}: invalid UTF-8 or CSV structure") from None

    def _parse(self, spec: InputFile, content: str) -> None:
        source = SOURCES[spec.source]
        if spec.source == "smsa":
            fields = source.fields
            rows = (line.rstrip("\r\n").split("\t") for line in io.StringIO(content, newline=""))
        else:
            header = content.partition("\n")[0]
            delimiter = ";" if header.count(";") > header.count(",") else ","
            rows = csv.reader(io.StringIO(content, newline=""), delimiter=delimiter, strict=True)
            fields = tuple(name.strip() for name in next(rows, []))
            if len(set(fields)) != len(fields) or not set(source.fields) <= set(fields):
                raise ValueError(f"{spec.name}: expected columns {source.fields}")
        ids = set()
        for index, values in enumerate(rows, 1):
            if len(values) != len(fields):
                self.invalid[spec.source, spec.split, "width"] += 1
                continue
            item = dict(zip(fields, values, strict=True))
            text = item[source.fields[-2]]
            label = item[source.fields[-1]].strip().casefold()
            if label in ("0", "1", "2") and int(label) < len(source.indices):
                label = source.indices[int(label)]
            if label not in labels_for(source.task):
                self.invalid[spec.source, spec.split, "label"] += 1
                continue
            if not text.strip() or "\0" in text:
                self.invalid[spec.source, spec.split, "text"] += 1
                continue
            native = item.get("id", str(index)).strip()
            if not native or native in ids:
                raise ValueError(f"{spec.name}: missing or duplicate ID at record {index}")
            ids.add(native)
            key = digest((spec.source, spec.split, native, spec.language, text))
            identity = (spec.source, spec.split, native)
            if spec.source != "nusax" and (parent := item.get("source_id", "").strip()):
                identity = (spec.source, "source", parent)
            thread = item.get("thread_id", "").strip()
            pair = item.get("pair_id", "").strip()
            self.rows.append(
                Record(
                    source=spec.source,
                    example_id=key,
                    source_group=digest(identity),
                    split=spec.split,
                    language=spec.language,
                    domain=source.domain,
                    platform=source.platform,
                    text=text,
                    label=label,
                    thread_id=digest((spec.source, thread)) if thread else None,
                    pair_id=digest((spec.source, pair)) if pair else None,
                )
            )
        if not ids:
            raise ValueError(f"{spec.name}: no valid rows; check schema and mapping")


def demo_corpus() -> Corpus:
    """Handwritten miniature with both cross-split and cross-language links."""
    corpus = Corpus()
    for split, raw in {
        "train": "Barang bagus\tpositive\npesanan terlambat\tnegative\nMasih tersedia?\tneutral\nRasanya enak\tpositive\nLayanannya buruk\tnegative\nHari ini buka\tneutral\n",
        "validation": "BERITA HARI INI\tneutral\nTas rusak\tnegative\nSangat membantu\tpositive\n",
        "test": "Barang bagus\tpositive\nBaterainya tidak tahan lama sama sekali\tnegative\n",
    }.items():
        corpus.add(InputFile("smsa", split), raw.encode())
    for lang, text in {"ind": "Pesanan  terlambat", "jav": "Pesenan telat"}.items():
        corpus.add(InputFile("nusax", "test", lang), f"id,text,label\n7,{text},negative\n".encode())
    corpus.add(
        InputFile("prdect_id", "test"),
        b"Customer Review,Sentiment,Emotion\nBaterainya tidak tahan lama sama sekali!,Negative,Sadness\n,Bad,Love\n",
    )
    corpus.add(InputFile("indolem", "test"), b"sentence,sentiment\nKeren sekali,1\n")
    return corpus

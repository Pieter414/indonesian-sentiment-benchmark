"""Stage 4 source contracts. Acquisition runs only on the research server."""

import csv
import hashlib
import io
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, ClassVar, Literal, Self
from urllib.request import urlopen

from pydantic import Field, ValidationError, model_validator

from ..artifacts import digest
from ..schemas import Contract, Example, Task, labels_for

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
        "NusaCrowd reports CC BY-SA 4.0 for SmSA; verify supervision rights separately",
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
        "Original task terms apply; SEACrowd reports CC BY-SA 4.0",
        "fold_0_export",
        "sentiment_binary",
        ("sentence", "sentiment"),
        ("negative", "positive"),
        "mixed",
        "indolem",
        "Twitter and hotel reviews; binary evaluation on fold 0 only",
    ),
}

INDOLEM_FILES = {"train": "train0.csv", "validation": "dev0.csv", "test": "test0.csv"}
SHA256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Authorization(Contract):
    name: ClassVar[str]
    revision: str
    evidence_sha256: SHA256

    @classmethod
    def read(cls) -> Self:
        source = cls.name.lower()
        path = ROOT / f"{source}.json"
        evidence = ROOT / f"{source}-evidence"
        if ROOT.parent.is_symlink() or ROOT.is_symlink():
            raise ValueError("Expected a private authorization directory without symlinks")
        if any(p.is_symlink() or not p.is_file() for p in (path, evidence)):
            raise ValueError(
                f"{cls.name} authorization missing: require {path} and {evidence.name}. "
                "Run sentbench setup-public on the server. See scripts/README.md."
            )
        try:
            approval = cls.model_validate_json(path.read_bytes(), strict=True)
        except ValidationError:
            raise ValueError(f"Invalid {cls.name} authorization record") from None
        if approval.revision != SOURCES[source].revision:
            raise ValueError(f"{cls.name} revision mismatch")
        content = evidence.read_bytes()
        if not content.strip() or hashlib.sha256(content).hexdigest() != approval.evidence_sha256:
            raise ValueError(f"{cls.name} authorization evidence mismatch")
        return approval


class SupervisionApproval(Authorization):
    name = "SmSA"
    controlled_supervision: Literal["approved"]


class FoldApproval(Authorization):
    name = "IndoLEM"
    fold: int = Field(strict=True, ge=0, le=0)
    twitter_research_use: Literal["approved"]
    hotel_reviews_research_use: Literal["approved"]
    labels: dict[str, str]
    sha256: dict[str, SHA256]

    @model_validator(mode="after")
    def check_fold(self) -> Self:
        source = SOURCES["indolem"]
        if self.labels != {str(i): label for i, label in enumerate(source.indices)}:
            raise ValueError("IndoLEM label mapping mismatch")
        if set(self.sha256) != set(INDOLEM_FILES.values()) or len(set(self.sha256.values())) != 3:
            raise ValueError(
                "Expected distinct checksums for the three official IndoLEM fold 0 files"
            )
        return self

    def verify_digest(self, split: str, actual: str) -> None:
        original = INDOLEM_FILES[split]
        if actual != self.sha256[original]:
            raise ValueError(f"IndoLEM checksum mismatch: {split} must match {original}")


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
    inputs = ROOT / "inputs"
    if any(p.is_symlink() for p in (ROOT.parent, ROOT, inputs)):
        raise ValueError("Expected a private input directory without symlinks")
    path = inputs / spec.name
    if spec.source == "indolem":
        original = inputs / "indolem"
        if original.is_symlink():
            raise ValueError("Expected a regular IndoLEM fold directory")
        if original.exists():
            if path.exists() or path.is_symlink():
                raise ValueError("Ambiguous IndoLEM cache: use only one fold 0 layout")
            path = original / INDOLEM_FILES[spec.split]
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
    indolem: FoldApproval | None = None
    smsa: SupervisionApproval | None = None

    def add(self, spec: InputFile, raw: bytes) -> None:
        if spec.name in self.files:
            raise ValueError(f"Duplicate input: {spec.name}")
        self.files[spec.name] = hashlib.sha256(raw).hexdigest()
        if spec.source == "indolem" and self.indolem:
            self.indolem.verify_digest(spec.split, self.files[spec.name])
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
            if spec.source == "indolem" and self.indolem and label not in self.indolem.labels:
                raise ValueError(f"{spec.name}: expected official binary indices 0 or 1")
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

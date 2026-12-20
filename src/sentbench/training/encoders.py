"""Offline, full-encoder fine-tuning. Only the optimizer sees training labels."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import torch
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file, save_file
from torch import nn
from transformers import AutoConfig, AutoModel, AutoTokenizer, get_linear_schedule_with_warmup

from ..artifacts import digest, write_json
from ..schemas import LABELS, ModelInput
from .pilots import score, sha256, windows

POOLER = {"pooler.dense.bias", "pooler.dense.weight"}
BERT_MLM = {
    "cls.predictions.bias",
    "cls.predictions.transform.LayerNorm.bias",
    "cls.predictions.transform.LayerNorm.weight",
    "cls.predictions.transform.dense.bias",
    "cls.predictions.transform.dense.weight",
}
MODERN_MLM = {"decoder.bias", "head.dense.weight", "head.norm.weight"}
UNUSED = {
    "B02": POOLER,
    "B03": POOLER | BERT_MLM | {"cls.predictions.decoder.bias", "cls.predictions.decoder.weight"},
    "B04": BERT_MLM,
    "B05": POOLER
    | {
        "lm_head.bias",
        "lm_head.dense.bias",
        "lm_head.dense.weight",
        "lm_head.layer_norm.bias",
        "lm_head.layer_norm.weight",
    },
    "B06": MODERN_MLM,
    "B07": MODERN_MLM | {"decoder.weight"},
    "B08": MODERN_MLM,
}


def encoder_options(code):
    return {"add_pooling_layer": False} if code in ("B02", "B03", "B04", "B05") else {}


class Classifier(nn.Module):
    def __init__(self, encoder, dropout, seed):
        super().__init__()
        self.encoder = encoder
        self.dropout = nn.Dropout(dropout)
        torch.manual_seed(seed)
        self.head = nn.Linear(encoder.config.hidden_size, len(LABELS))

    def forward(self, input_ids, attention_mask):
        hidden = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        return self.head(self.dropout(hidden[:, 0]))


def load(code, cfg):
    pin = cfg["models"][code]
    with TemporaryDirectory() as temp:
        for name, expected in cfg["files"][code].items():
            path = Path(
                hf_hub_download(
                    pin["model_id"], name, revision=pin["revision"], local_files_only=True
                )
            )
            if sha256(path) != expected:
                raise ValueError(f"{code}: {name} checksum changed")
            (Path(temp) / name).symlink_to(path.resolve())
        offline = {"local_files_only": True, "trust_remote_code": False}
        tokenizer = AutoTokenizer.from_pretrained(temp, **offline)
        config = AutoConfig.from_pretrained(temp, **offline)
        if config.model_type == "modernbert":
            config.reference_compile = False
        encoder, info = AutoModel.from_pretrained(
            temp,
            config=config,
            weights_only=True,
            use_safetensors="model.safetensors" in cfg["files"][code],
            output_loading_info=True,
            attn_implementation="sdpa",
            **offline,
            **encoder_options(code),
        )
    if (
        set(info["unexpected_keys"]) != UNUSED[code]
        or any(info[key] for key in ("missing_keys", "mismatched_keys", "error_msgs"))
        or not tokenizer.is_fast
        or tokenizer.padding_side != "right"
        or tokenizer.pad_token_id is None
        or tokenizer.pad_token_id != config.pad_token_id
        or tokenizer.cls_token_id is None
        or max(tokenizer.get_vocab().values()) >= encoder.get_input_embeddings().num_embeddings
        or config.max_position_embeddings < cfg["length"]
    ):
        raise ValueError(f"{code}: incompatible encoder or tokenizer")
    return tokenizer, Classifier(encoder, cfg["dropout"], cfg["seed"])


def tokenize(tokenizer, inputs: list[ModelInput], length):
    texts = [x.text for x in inputs]
    full = tokenizer(texts, verbose=False, return_attention_mask=False)["input_ids"]
    ids = tokenizer(texts, truncation=True, max_length=length, return_attention_mask=False)[
        "input_ids"
    ]
    if len(ids) != len(inputs) or any(
        len(row) != min(length, len(original)) or row[0] != tokenizer.cls_token_id
        for row, original in zip(ids, full, strict=True)
    ):
        raise ValueError("Unexpected tokenization or special token layout")
    return ids, list(map(len, full))


def encode(tokenizer, inputs: list[ModelInput], length):
    ids, counts = tokenize(tokenizer, inputs, length)
    return ids, {
        "rows": len(ids),
        "tokens": sum(map(len, ids)),
        "truncated": sum(n > length for n in counts),
        "fingerprint": digest(ids),
    }


def batch(ids, pad, device):
    length = max(map(len, ids))
    tokens = [row + [pad] * (length - len(row)) for row in ids]
    masks = [[1] * len(row) + [0] * (length - len(row)) for row in ids]
    return torch.tensor(tokens, device=device), torch.tensor(masks, device=device)


@torch.inference_mode()
def probabilities(model, ids, pad, micro, device):
    model.eval()
    parts = []
    for start in range(0, len(ids), micro):
        logits = model(*batch(ids[start : start + micro], pad, device))
        parts.append(logits.float().softmax(dim=-1).cpu())
    result = torch.cat(parts)
    if not result.isfinite().all():
        raise ValueError("Non-finite validation probabilities")
    return result


def fit(model, ids, labels, pad, cfg, device, *, smoke=False, on_epoch=None, stop_after=None):
    """Train a prefix of the full schedule, normalizing by the actual window size."""
    size, micro = cfg["effective_batch"], cfg["micro_batch"]
    horizon = cfg["smoke_steps"] if smoke else cfg["epochs"]
    epochs = horizon if stop_after is None else stop_after
    if not 1 <= epochs <= horizon or (smoke and stop_after is not None):
        raise ValueError("Invalid training stop epoch")
    updates = math.ceil(len(ids) / size)
    steps = updates * epochs
    schedule_steps = updates * horizon
    warmup_steps = math.ceil(cfg["warmup"] * schedule_steps)
    groups = [
        {
            "params": [p for p in model.parameters() if (p.ndim > 1) == decay],
            "weight_decay": cfg["weight_decay"] if decay else 0.0,
        }
        for decay in (True, False)
    ]
    optimizer = torch.optim.AdamW(groups, lr=cfg["learning_rate"], betas=(0.9, 0.999), eps=1e-8)
    scheduler = get_linear_schedule_with_warmup(optimizer, warmup_steps, schedule_steps)
    losses, norms = [], []
    processed = 0
    for epoch in range(epochs):
        model.train()
        for window in windows(len(ids), size, cfg["seed"] + epoch):
            optimizer.zero_grad(set_to_none=True)
            total = 0.0
            for start in range(0, len(window), micro):
                indices = window[start : start + micro]
                tokens = batch([ids[i] for i in indices], pad, device)
                target = torch.tensor([labels[i] for i in indices], device=device)
                with torch.autocast(
                    device.type, dtype=torch.bfloat16, enabled=device.type == "cuda"
                ):
                    logits = model(*tokens)
                    loss = nn.functional.cross_entropy(logits, target, reduction="sum") / len(
                        window
                    )
                loss.backward()
                total += loss.detach().item()
            norm = nn.utils.clip_grad_norm_(
                model.parameters(), cfg["clip"], error_if_nonfinite=True
            )
            if not math.isfinite(total) or norm.item() == 0:
                raise ValueError("Non-finite loss or zero gradient")
            if not losses:
                for part in (model.encoder, model.head):
                    if not any(
                        p.grad is not None and p.grad.abs().max() > 0 for p in part.parameters()
                    ):
                        raise ValueError("Disconnected encoder or classification head")
            losses.append(total)
            norms.append(norm.item())
            processed += len(window)
            optimizer.step()
            scheduler.step()
        if on_epoch is not None:
            on_epoch(epoch + 1)
    if len(losses) != steps or processed != len(ids) * epochs:
        raise ValueError("Incomplete training pass")
    width = min(32, max(1, steps // 4))
    return {
        "schedule_steps": schedule_steps,
        "warmup_steps": warmup_steps,
        "steps": steps,
        "examples": processed,
        "peak_gradient_norm": max(norms),
        "initial_loss": sum(losses[:width]) / width,
        "final_loss": sum(losses[-width:]) / width,
    }


def verify_reload(code, model, cfg, checkpoint, ids, pad, device, pred):
    save_file(model.state_dict(), checkpoint)
    fresh = AutoModel.from_config(
        model.encoder.config,
        attn_implementation="sdpa",
        **encoder_options(code),
    )
    restored = Classifier(fresh, cfg["dropout"], cfg["seed"])
    restored.load_state_dict(load_file(checkpoint), strict=True)
    check = probabilities(restored.to(device), ids, pad, cfg["micro_batch"], device)
    torch.testing.assert_close(pred, check, rtol=0, atol=1e-6)
    if not torch.equal(pred.argmax(1), check.argmax(1)):
        raise ValueError("Reload changed decisions")
    return (pred - check).abs().max().item()


def smoke(code, tokenizer, model, cfg, device):
    inputs = [
        ModelInput(example_id=str(i), text=text)
        for i, text in enumerate(
            (
                "Buruk sekali, saya sangat kecewa.",
                "Paket dikirim hari Senin.",
                "Bagus sekali, saya suka!",
                "Sangat buruk dan mengecewakan.",
                "Pengiriman pada hari Senin.",
                "Saya sangat senang, bagus!",
            )
        )
    ]
    ids, _ = encode(tokenizer, inputs, cfg["length"])
    labels = [0, 1, 2, 0, 1, 2]
    pad = tokenizer.pad_token_id
    stats = fit(model, ids, labels, pad, cfg, device, smoke=True)
    pred = probabilities(model, ids, pad, cfg["micro_batch"], device)
    if pred.argmax(1).tolist() != labels or stats["final_loss"] >= stats["initial_loss"]:
        raise ValueError("Failed to overfit the synthetic batch")
    with TemporaryDirectory() as temp:
        stats["max_reload_delta"] = verify_reload(
            code, model, cfg, Path(temp) / "smoke.safetensors", ids, pad, device, pred
        )
    return stats


def train_fixed(folder, tokenizer, model, cfg, train, dev, audit, spec, device, *, stop_after=None):
    pad, micro = tokenizer.pad_token_id, cfg["micro_batch"]
    ids, observed = encode(tokenizer, train[0], cfg["length"])
    if observed != audit:
        raise ValueError("Training tokenization changed")
    labels = [LABELS.index(g.label) for g in train[1]]
    if device.type == "cuda":
        torch.cuda.synchronize()
    start = perf_counter()
    stats = fit(model, ids, labels, pad, cfg, device, stop_after=stop_after)
    if device.type == "cuda":
        torch.cuda.synchronize()
    train_seconds = perf_counter() - start
    dev_ids, dev_stats = encode(tokenizer, dev[0], cfg["length"])
    pred = probabilities(model, dev_ids, pad, micro, device)
    checkpoint = folder / "model.safetensors"
    delta = verify_reload(folder.name, model, cfg, checkpoint, dev_ids, pad, device, pred)
    rows = {x.example_id: row for x, row in zip(dev[0], pred.tolist(), strict=True)}
    report = {
        "spec": spec,
        "model": folder.name,
        "seed": cfg["seed"],
        "learning_rate": cfg["learning_rate"],
        "epoch": stop_after if stop_after is not None else cfg["epochs"],
        "train": observed,
        "validation": dev_stats,
        "training_seconds": train_seconds,
        "train_gpu_hours": train_seconds / 3600,
        "peak_allocated_bytes": torch.cuda.max_memory_allocated() if device.type == "cuda" else 0,
        "peak_reserved_bytes": torch.cuda.max_memory_reserved() if device.type == "cuda" else 0,
        "metrics": score(dev[1], rows),
        "predictions": digest(rows),
        "reload": "passed",
        "max_reload_delta": delta,
        "checkpoint": sha256(checkpoint),
        **stats,
    }
    write_json(folder / "probabilities.json", rows)
    write_json(folder / "report.json", report)
    return report

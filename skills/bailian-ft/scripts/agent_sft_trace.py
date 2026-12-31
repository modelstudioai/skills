"""Streaming export helper for a trusted trainer. Never import a user-specified script."""

import hashlib
import json
from pathlib import Path


def encoded_rows(path, encode, config, target):
    """Call the local trainer's single-example encoder before packing or shuffling.

    The encoder must return unshifted labels and explicitly expose loss_scale
    (None for a binary mask). With clipping, record the original length separately.
    """
    raw_config = Path(config).read_bytes()
    settings = json.loads(raw_config)
    config_sha = hashlib.sha256(raw_config).hexdigest()
    with Path(path).open("rb") as source:
        for n, raw in enumerate(source, 1):
            item = encode(json.loads(raw))
            length = len(item["input_ids"])
            if "untruncated_length" in item:
                original = item["untruncated_length"]
            elif settings.get("truncation_strategy") == "raise":
                original = length
            else:
                raise ValueError(f"line {n}: pre-truncation length required")
            yield dict(
                input_ids=item["input_ids"],
                labels=item["labels"],
                loss_scale=item["loss_scale"],
                channel=item.get("channel"),
                row_sha256=hashlib.sha256(raw.rstrip(b"\r\n")).hexdigest(),
                line=n,
                target=target,
                config_sha256=config_sha,
                untruncated_length=original,
            )

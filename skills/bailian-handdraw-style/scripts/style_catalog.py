#!/usr/bin/env python3
"""Inspect the fixed 001-261 hand-drawn style index."""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STYLES_PATH = ROOT / "references" / "styles.json"


def load_styles() -> list[dict[str, str]]:
    return json.loads(STYLES_PATH.read_text(encoding="utf-8"))


def normalize_style(value: str) -> str:
    if not value.isdigit() or not 1 <= int(value) <= 261:
        raise SystemExit("style must be a number from 001 to 261")
    return f"{int(value):03d}"


def group_code(item: dict[str, str]) -> str:
    return item["group"].split(maxsplit=1)[0].upper()


def query_score(item: dict[str, str], query: str) -> int:
    haystack = " ".join(
        [item["group"], item["generation_name"], item["traits"]]
    ).lower()
    tokens = [token for token in re.split(r"[\s,，、/;；]+", query.lower()) if token]
    score = 0
    for token in tokens:
        if token in haystack:
            score += 4
        for char in token:
            if "\u4e00" <= char <= "\u9fff" and char in haystack:
                score += 1
    return score


MEDIA_PATTERNS = [
    ("print", ("woodcut", "linocut", "risograph", "screen print", "版画", "木刻", "丝网")),
    ("collage", ("collage", "cut-paper", "paper cut", "拼贴", "剪纸")),
    ("watercolor", ("watercolor", "line-and-wash", "ink wash", "水彩", "淡彩", "水墨")),
    ("paint", ("gouache", "oil paint", "acrylic", "tempera", "水粉", "油画", "丙烯", "厚涂")),
    ("pastel-pencil", ("pastel", "crayon", "chalk", "colored pencil", "graphite", "粉彩", "蜡笔", "彩铅", "铅笔")),
    ("ink-line", ("pen-and-ink", "fine-line", "line art", "continuous-line", "钢笔", "线描", "墨线", "黑线")),
    ("flat-graphic", ("flat", "vector", "geometric", "graphic poster", "扁平", "矢量", "几何", "色块", "平面")),
    ("comic", ("comic", "manga", "cartoon", "漫画", "卡通")),
    ("pixel", ("pixel", "8-bit", "像素")),
    ("folk-naive", ("folk", "naive", "tribal", "民间", "民俗", "稚拙")),
]


def media_bucket(item: dict[str, str]) -> str:
    haystack = f'{item["generation_name"]} {item["traits"]}'.lower()
    for name, patterns in MEDIA_PATTERNS:
        if any(pattern in haystack for pattern in patterns):
            return name
    return f"group-{group_code(item)}"


def has_explicit_medium(item: dict[str, str]) -> bool:
    return not media_bucket(item).startswith("group-")


def diverse_random(styles: list[dict[str, str]], count: int, seed: str | None) -> list[dict[str, str]]:
    if count < 1:
        raise SystemExit("count must be positive")
    if len(styles) < count:
        raise SystemExit(f"only {len(styles)} matching styles; cannot select {count}")

    rng = random.Random(seed) if seed is not None else random.SystemRandom()
    shuffled = list(styles)
    rng.shuffle(shuffled)
    explicit_media = [item for item in shuffled if has_explicit_medium(item)]
    fallback_media = [item for item in shuffled if not has_explicit_medium(item)]
    candidates = explicit_media
    selected: list[dict[str, str]] = []
    used_groups: set[str] = set()
    used_media: set[str] = set()

    def take(require_group: bool, require_media: bool) -> None:
        for item in candidates:
            if item in selected:
                continue
            group = group_code(item)
            medium = media_bucket(item)
            if require_group and group in used_groups:
                continue
            if require_media and medium in used_media:
                continue
            selected.append(item)
            used_groups.add(group)
            used_media.add(medium)
            if len(selected) == count:
                return

    # Visual medium is the strongest diversity signal. Fill from explicit,
    # distinct media first; style-library groups are only a secondary signal.
    take(require_group=False, require_media=True)
    candidates = explicit_media + fallback_media
    if len(selected) < count:
        take(require_group=True, require_media=True)
    if len(selected) < count:
        take(require_group=True, require_media=False)
    if len(selected) < count:
        take(require_group=False, require_media=False)
    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--style", help="exact style number, 001-261")
    parser.add_argument("--groups", help="comma-separated group codes, such as B,E,G")
    parser.add_argument("--candidates", help="comma-separated style numbers prefiltered for the user's need")
    parser.add_argument("--query", help="keywords used for a lightweight candidate search")
    parser.add_argument("--limit", type=int, default=40)
    parser.add_argument("--random-diverse", action="store_true", help="randomly select visually diverse styles from relevant candidates")
    parser.add_argument("--count", type=int, default=4, help="number of styles selected with --random-diverse")
    parser.add_argument("--seed", help="optional reproducible seed for tests; omit in real tasks")
    args = parser.parse_args()

    styles = load_styles()
    if args.style:
        number = normalize_style(args.style)
        styles = [item for item in styles if item["number"] == number]

    if args.groups:
        groups = {value.strip().upper() for value in args.groups.split(",") if value.strip()}
        unknown = groups.difference(set("ABCDEFG"))
        if unknown:
            raise SystemExit(f"unknown groups: {','.join(sorted(unknown))}")
        styles = [item for item in styles if group_code(item) in groups]

    if args.candidates:
        candidate_numbers = {
            normalize_style(value.strip())
            for value in args.candidates.split(",")
            if value.strip()
        }
        styles = [item for item in styles if item["number"] in candidate_numbers]

    if args.query:
        ranked = [(query_score(item, args.query), item) for item in styles]
        matched = [(score, item) for score, item in ranked if score > 0]
        matched.sort(key=lambda pair: (-pair[0], pair[1]["number"]))
        if matched:
            best = matched[0][0]
            floor = max(1, best // 2)
            styles = [item for score, item in matched if score >= floor][:84]

    if args.random_diverse:
        styles = diverse_random(styles, args.count, args.seed)

    output = styles if args.random_diverse else styles[: max(args.limit, 1)]
    for item in output:
        record = dict(item)
        if args.random_diverse:
            record["diversity_medium"] = media_bucket(item)
        print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()

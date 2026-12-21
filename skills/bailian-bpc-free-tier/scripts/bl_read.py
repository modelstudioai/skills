"""Read-only Bailian CLI transport. No shell, no fallbacks, no raw data saved."""

from datetime import date
from decimal import Decimal, InvalidOperation, getcontext
from pathlib import Path
import subprocess
import json
import os
import sys

getcontext().prec = 46


def number(raw):
    try:
        value = Decimal(str(raw))
    except InvalidOperation:
        raise ValueError("缺少可用数值，不能按 0 计算") from None
    if not value.is_finite():
        raise ValueError("无效数值")
    return value


def call(arguments):
    proc = subprocess.run(
        ["bl", *arguments],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=180,
        encoding="utf-8",
    )
    if proc.returncode:
        raise ValueError((proc.stderr or proc.stdout or "bl 执行失败").strip())
    return proc.stdout


def preflight(commands):
    version = call(["--version"]).strip()
    for command in commands:
        call(command.split() + ["--help"])
    return version


def read(args, profile):
    if tuple(args[:2]) not in {
        ("usage", "models"),
        ("usage", "trend"),
        ("billing", "trend"),
        ("billing", "details"),
        ("benefit", "free-tier"),
    }:
        raise ValueError("仅支持指定的只读查询")
    if "free-quota-only" in args or "--yes" in args:
        raise ValueError("本工具不更改开关")
    flags = ["--config", profile] if profile else []
    result = json.loads(call([*args, "--output", "json", *flags]), parse_float=Decimal)
    if not isinstance(result, dict) or "error" in result:
        raise ValueError("查询未返回有效结果，请在本机核查 CLI 输出")
    return result


def check_period(data, start, end):
    period = data.get("period") or {}
    if data.get("adjusted") or (period.get("start"), period.get("end")) != (start, end):
        raise ValueError(f"返回期间与 {start} 至 {end} 不一致，请缩小范围并重查")


def window(start, end):
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    if not 0 <= (last - first).days <= 30:
        raise ValueError("请选择 1–31 个自然日")
    if last >= date.today():
        raise ValueError("请选择截至昨天或更早的完整自然日")
    return (last - first).days + 1


def pages(command, start, end, filters, profile):
    items, seen, total, page = [], set(), None, 1
    while True:
        data = read(
            [
                *command,
                "--start",
                start,
                "--end",
                end,
                *filters,
                "--page",
                str(page),
                "--page-size",
                "20",
            ],
            profile,
        )
        check_period(data, start, end)
        meta, rows = data["pagination"], data["items"]
        if total is None:
            total = meta["total"]
        if (
            type(total) is not int
            or total < 0
            or meta["page"] != page
            or meta["total"] != total
            or not isinstance(rows, list)
            or type(meta["hasMore"]) is not bool
        ):
            raise ValueError(f"第 {page} 页分页信息不一致，请重新查询")
        for row in rows:
            identity = row.get("hashKey") if command[0] == "billing" else row.get("model")
            if identity and identity in seen:
                raise ValueError(f"第 {page} 页含重复记录，已停止")
            if identity:
                seen.add(identity)
        items.extend(rows)
        if not meta["hasMore"]:
            if len(items) != total:
                raise ValueError(f"只收到 {len(items)}/{total} 条记录")
            return items
        if not rows or len(items) >= total:
            raise ValueError("分页游标异常，请重新查询")
        page += 1


def output(path, content):
    path = Path(path)
    with path.open("xb") as stream:
        stream.write(content if isinstance(content, bytes) else content.encode("utf-8"))
    print(path.resolve())


def run(main):
    os.umask(0o077)
    try:
        main()
    except (
        ValueError,
        KeyError,
        OSError,
        AttributeError,
        TypeError,
        subprocess.TimeoutExpired,
        InvalidOperation,
    ) as problem:
        sys.exit(f"未完成 · {problem}")

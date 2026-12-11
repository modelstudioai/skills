#!/usr/bin/env python3
"""
finance_api.py — Unified financial data service entry point.

Wraps 百炼 MCP (Model Context Protocol) services to provide structured
financial data for all analysis skills.  The primary MCP service is
``market-cmapi00073529`` (金融综合问数), which exposes tools such as
FinQuery, SmartStockSelection, MacroIndustryData, etc.

Usage:
    python finance_api.py <subcommand> [args]

Subcommands:
    resolve       Resolve stock name/code to standard identifier
    calendar      Trading calendar / latest trading day
    quotes        Latest quotes, valuation, turnover
    technical     Technical indicators (MA/RSI/MACD/BOLL/KDJ)
    fundamentals  Financial fundamentals for a single report period
    estimates     Consensus estimates / analyst ratings

Exit codes:
    0  success (status ok or partial)
    1  no_data or capability_unavailable
    2  error (bad args, network failure, etc.)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MCP_SERVER = "market-cmapi00073529"
TOOL_FIN_QUERY = "FinQuery"

FUNDAMENTAL_FIELD_SETS = {
    "profitability": "毛利率、净利率、ROE、ROA、ROIC",
    "growth": "营收同比增速、净利润同比增速、营收环比增速",
    "balance": "资产负债率、流动比率、速动比率、净负债",
    "cashflow": "经营现金流、自由现金流、资本开支",
    "revenue": "营业收入、营业成本、归母净利润、扣非净利润",
    "equity": "总股本、流通股、股东权益、每股净资产",
}

VALID_INDICATORS = {"MA5", "MA10", "MA20", "MA60", "RSI14", "MACD", "BOLL", "KDJ"}
VALID_PERIODS = {"daily", "weekly"}
VALID_ESTIMATE_GROUPS = {"consensus", "rating"}

# ---------------------------------------------------------------------------
# Helpers: subprocess & parsing
# ---------------------------------------------------------------------------


def _run_bl_mcp(target: str, query: str, timeout: int = 60) -> Dict[str, Any]:
    """Call ``bl mcp call`` and return the parsed MCP content block.

    Returns a dict with keys:
        raw   — full stdout string
        text  — extracted text field (usually a JSON string)
    Raises ``RuntimeError`` on non-zero exit or parse failure.
    """
    cmd = [
        "bl", "mcp", "call",
        "--target", target,
        "--query", query,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "bl CLI not found. Install it or ensure it is on PATH."
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"bl mcp call timed out after {timeout}s"
        )

    if proc.returncode != 0:
        stderr_snippet = proc.stderr[:500] if proc.stderr else "(empty)"
        raise RuntimeError(
            f"bl mcp call exited {proc.returncode}: {stderr_snippet}"
        )

    return _parse_bl_output(proc.stdout)


def _run_bl_mcp_json(target: str, json_payload: str, timeout: int = 60) -> Dict[str, Any]:
    """Call ``bl mcp call --json`` and return the parsed content block."""
    cmd = [
        "bl", "mcp", "call",
        "--target", target,
        "--json", json_payload,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "bl CLI not found. Install it or ensure it is on PATH."
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"bl mcp call timed out after {timeout}s"
        )

    if proc.returncode != 0:
        stderr_snippet = proc.stderr[:500] if proc.stderr else "(empty)"
        raise RuntimeError(
            f"bl mcp call exited {proc.returncode}: {stderr_snippet}"
        )

    return _parse_bl_output(proc.stdout)


def _parse_bl_output(raw: str) -> Dict[str, Any]:
    """Parse the YAML-ish output of ``bl mcp call``.

    Expected shape::

        content:
          - type: text
            text: '<json string>'
        isError: false

    Returns ``{"raw": raw, "text": <extracted text>}``.
    """
    result: Dict[str, Any] = {"raw": raw, "text": ""}

    # Strategy 0: the entire output (ignoring non-JSON prefix/suffix) is JSON.
    stripped = raw.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        result["text"] = stripped
        return result

    # Strategy 1: find "text: " line and extract everything between the
    # first quote and the last quote before a non-indented line.
    # The bl CLI wraps the text value in single quotes for YAML safety.
    lines = raw.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^\s*text:\s*'(.*)$", line)
        if not m:
            m = re.match(r'^\s*text:\s*"(.*)$', line)
        if m:
            # Collect the text content — it may span multiple indented lines.
            parts = [m.group(1)]
            for j in range(i + 1, len(lines)):
                nxt = lines[j]
                # A non-indented line (or isError/content line) ends the text.
                if nxt and not nxt[0].isspace():
                    break
                parts.append(nxt)
            joined = "\n".join(parts)
            # Strip the trailing quote (single or double).
            if joined.endswith("'") or joined.endswith('"'):
                joined = joined[:-1]
            result["text"] = joined.strip()
            if result["text"]:
                return result

    # Strategy 2: regex fallback — grab text between first ' after "text:"
    # and the last ' before a line starting with a non-space character.
    text_match = re.search(
        r"text:\s*'(.+)'(?=\n\w)",
        raw,
        re.DOTALL,
    )
    if text_match:
        result["text"] = text_match.group(1).strip()
        return result

    # Strategy 3: multi-line text field delimited by quotes or indentation.
    collecting = False
    parts: List[str] = []
    for line in lines:
        if re.match(r"^\s*text:\s*", line):
            collecting = True
            after = re.sub(r"^\s*text:\s*", "", line).strip()
            if after:
                if (after.startswith("'") and after.endswith("'")) or (
                    after.startswith('"') and after.endswith('"')
                ):
                    after = after[1:-1]
                parts.append(after)
            continue
        if collecting:
            if line == "" or line[0] in (" ", "\t"):
                parts.append(line)
            else:
                break
    if parts:
        result["text"] = "\n".join(parts).strip()

    return result


def _extract_table_markdown(text: str) -> Optional[str]:
    """Pull ``table_markdown`` out of a JSON text blob, or return the raw
    markdown table found in *text*."""
    # Try JSON first.  Use strict=False because bl CLI output may contain
    # literal newlines inside JSON string values (e.g. trading times split
    # across lines), which is invalid per the JSON spec but common in practice.
    try:
        obj = json.loads(text, strict=False)
        if isinstance(obj, dict):
            if "table_markdown" in obj:
                return obj["table_markdown"]
            if "data" in obj and isinstance(obj["data"], dict):
                return obj["data"].get("table_markdown")
            # Some tools nest results under "results".
            if "results" in obj and isinstance(obj["results"], list):
                for item in obj["results"]:
                    if isinstance(item, dict) and "table_markdown" in item:
                        return item["table_markdown"]
    except (json.JSONDecodeError, TypeError):
        pass

    # Fallback: look for a markdown table (lines starting with |).
    lines = text.splitlines()
    table_lines = [l for l in lines if l.strip().startswith("|")]
    if table_lines:
        return "\n".join(table_lines)
    return None


def _parse_markdown_table(md: str) -> List[Dict[str, str]]:
    """Convert a markdown table to a list of row dicts.

    Handles rows split across multiple lines (e.g. when a cell value
    contains a literal newline from MCP output).
    """
    raw_lines = md.strip().splitlines()
    if not raw_lines:
        return []

    # Phase 1: merge continuation lines.  A continuation line is one that
    # does NOT start with '|' but follows a line that does (or follows
    # another continuation line within the same row).
    merged: List[str] = []
    for line in raw_lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("|"):
            merged.append(stripped)
        elif merged:
            # Append to the previous row (the cell value was split).
            merged[-1] = merged[-1] + stripped

    if len(merged) < 2:
        return []

    def _split_row(line: str) -> List[str]:
        parts = line.strip("|").split("|")
        return [p.strip() for p in parts]

    headers = _split_row(merged[0])

    # Skip separator line (e.g. |---|---|).
    data_start = 1
    if len(merged) > 1 and re.match(r"^[\s|:\-]+$", merged[1]):
        data_start = 2

    rows: List[Dict[str, str]] = []
    for line in merged[data_start:]:
        if not line.startswith("|"):
            continue
        values = _split_row(line)
        row = {}
        for i, h in enumerate(headers):
            row[h] = values[i] if i < len(values) else ""
        rows.append(row)
    return rows


def _try_float(val: str) -> Any:
    """Attempt numeric conversion; return original string on failure."""
    if val is None or val == "":
        return None
    val = val.strip().replace(",", "")
    try:
        if "." in val:
            return float(val)
        return int(val)
    except ValueError:
        return val


# ---------------------------------------------------------------------------
# Output envelope
# ---------------------------------------------------------------------------


def _envelope(
    status: str,
    command: str,
    args: Dict[str, Any],
    data: Any = None,
    as_of: Optional[str] = None,
    source: str = TOOL_FIN_QUERY,
    raw_table: Optional[str] = None,
    message: Optional[str] = None,
) -> Dict[str, Any]:
    env: Dict[str, Any] = {
        "status": status,
        "ok": status in ("ok", "partial"),
        "command": command,
        "args": args,
        "source": source,
    }
    if data is not None:
        env["data"] = data
    if as_of:
        env["as_of"] = as_of
    if raw_table:
        env["raw_table"] = raw_table
    if message:
        env["message"] = message
    return env


def _output(env: Dict[str, Any], raw_json: bool = False, quiet: bool = False) -> None:
    """Print the result envelope to stdout."""
    print(json.dumps(env, ensure_ascii=False, indent=2))


def _exit_code(status: str) -> int:
    if status in ("ok", "partial"):
        return 0
    if status in ("no_data", "capability_unavailable"):
        return 1
    return 2


# ---------------------------------------------------------------------------
# Subcommand implementations
# ---------------------------------------------------------------------------


def cmd_resolve(args: argparse.Namespace) -> Dict[str, Any]:
    """Resolve a stock name or code to a standard identifier."""
    name = args.name
    query = f"查询{name}的股票代码、交易所、证券类别"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "resolve", {"name": name}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "resolve", {"name": name},
            message="MCP returned no table data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    if not rows:
        return _envelope(
            "no_data", "resolve", {"name": name},
            message="Parsed table is empty",
            raw_table=table_md,
        )

    row = rows[0]
    # Normalise keys — MCP column names may vary.
    code = row.get("股票代码") or row.get("代码") or row.get("code", "")
    exchange = row.get("交易所") or row.get("exchange", "")
    resolved_name = row.get("证券简称") or row.get("证券名称") or row.get("名称") or row.get("name", name)
    sec_type = row.get("证券类别") or row.get("类型") or row.get("type", "")
    currency = row.get("交易货币") or row.get("currency", "CNY")

    data = {
        "code": code,
        "exchange": exchange,
        "name": resolved_name,
        "security_type": sec_type,
        "currency": currency,
    }
    status = "ok" if code else "partial"
    return _envelope(status, "resolve", {"name": name}, data=data, raw_table=table_md)


def cmd_calendar(args: argparse.Namespace) -> Dict[str, Any]:
    """Get trading calendar around a given date."""
    target_date = args.date or date.today().isoformat()
    query = f"查询{target_date}前后的交易日"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "calendar", {"date": target_date}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "calendar", {"date": target_date},
            message="MCP returned no calendar data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    trading_days = []
    for r in rows:
        d = r.get("交易日") or r.get("日期") or r.get("date", "")
        if d:
            trading_days.append(d)

    trading_days.sort()
    is_td = target_date in trading_days
    past = [d for d in trading_days if d <= target_date]
    future = [d for d in trading_days if d > target_date]

    data = {
        "is_trading_day": is_td,
        "latest_trading_day": past[-1] if past else None,
        "next_trading_day": future[0] if future else None,
        "trading_days_returned": trading_days,
    }
    return _envelope("ok", "calendar", {"date": target_date}, data=data, as_of=target_date, raw_table=table_md)


def cmd_quotes(args: argparse.Namespace) -> Dict[str, Any]:
    """Get latest quotes, valuation, and turnover data."""
    code = args.code
    fields = args.fields or "收盘价、涨跌幅、成交量、成交额、换手率、PE、PB、总市值、流通市值"
    query = f"查询{code}最新{fields}"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "quotes", {"code": code}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "quotes", {"code": code},
            message="MCP returned no quote data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    if not rows:
        return _envelope(
            "no_data", "quotes", {"code": code},
            message="Parsed quote table is empty",
            raw_table=table_md,
        )

    row = rows[0]
    data: Dict[str, Any] = {}
    for key, val in row.items():
        data[key] = _try_float(val)

    # Try to extract an as_of date from the row.
    as_of = (
        row.get("日期") or row.get("date")
        or row.get("交易日") or date.today().isoformat()
    )

    status = "ok" if len(data) > 2 else "partial"
    return _envelope(status, "quotes", {"code": code, "fields": fields}, data=data, as_of=str(as_of), raw_table=table_md)


def cmd_technical(args: argparse.Namespace) -> Dict[str, Any]:
    """Get technical indicator data."""
    code = args.code
    indicators_raw = args.indicators or "MA5,MA10,MA20,MA60,RSI14,MACD,BOLL"
    period = args.period or "daily"
    count = args.count or 30

    # Validate.
    indicators = [i.strip().upper() for i in indicators_raw.split(",") if i.strip()]
    invalid = set(indicators) - VALID_INDICATORS
    if invalid:
        return _envelope(
            "error", "technical",
            {"code": code, "indicators": indicators_raw},
            message=f"Unknown indicators: {', '.join(sorted(invalid))}. Valid: {', '.join(sorted(VALID_INDICATORS))}",
        )
    if period not in VALID_PERIODS:
        return _envelope(
            "error", "technical",
            {"code": code, "period": period},
            message=f"Invalid period '{period}'. Valid: {', '.join(sorted(VALID_PERIODS))}",
        )

    ind_str = "/".join(indicators)
    period_cn = "日" if period == "daily" else "周"
    query = f"查询{code}近{count}个{period_cn}线的{ind_str}/KDJ技术指标数据"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "technical", {"code": code}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "technical", {"code": code, "indicators": indicators},
            message="MCP returned no technical data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    # Convert numeric columns.
    for row in rows:
        for k, v in list(row.items()):
            if k not in ("日期", "date", "交易日"):
                row[k] = _try_float(v)

    data = {"period": period, "count": count, "indicators": indicators, "rows": rows}
    status = "ok" if rows else "no_data"
    as_of = rows[-1].get("日期") or rows[-1].get("date") if rows else None
    return _envelope(status, "technical", {"code": code, "indicators": indicators, "period": period, "count": count}, data=data, as_of=str(as_of) if as_of else None, raw_table=table_md)


def cmd_fundamentals(args: argparse.Namespace) -> Dict[str, Any]:
    """Get financial fundamentals for a single report period."""
    code = args.code
    field_set = args.field_set
    period = args.period

    # Validate field-set — must be exactly one.
    if field_set not in FUNDAMENTAL_FIELD_SETS:
        return _envelope(
            "error", "fundamentals",
            {"code": code, "field_set": field_set},
            message=f"Invalid field-set '{field_set}'. Valid: {', '.join(sorted(FUNDAMENTAL_FIELD_SETS))}",
        )

    fields_cn = FUNDAMENTAL_FIELD_SETS[field_set]
    query = f"查询{code} {period}报告期的{fields_cn}"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "fundamentals", {"code": code, "field_set": field_set, "period": period}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "fundamentals",
            {"code": code, "field_set": field_set, "period": period},
            message="MCP returned no fundamental data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    if not rows:
        return _envelope(
            "no_data", "fundamentals",
            {"code": code, "field_set": field_set, "period": period},
            message="Parsed fundamental table is empty",
            raw_table=table_md,
        )

    row = rows[0]
    data: Dict[str, Any] = {"period": period, "field_set": field_set, "fields": {}}
    for key, val in row.items():
        # Skip identifier columns.
        if key in ("股票代码", "代码", "证券简称", "名称", "报告期"):
            continue
        data["fields"][key] = _try_float(val)

    data["currency"] = row.get("货币") or row.get("currency", "CNY")
    data["unit"] = row.get("单位") or row.get("unit", "元")

    status = "ok" if data["fields"] else "partial"
    return _envelope(
        status, "fundamentals",
        {"code": code, "field_set": field_set, "period": period},
        data=data, as_of=period, raw_table=table_md,
    )


def cmd_estimates(args: argparse.Namespace) -> Dict[str, Any]:
    """Get consensus estimates or analyst ratings."""
    code = args.code
    group = args.field_group or "consensus"
    year = args.year

    if group not in VALID_ESTIMATE_GROUPS:
        return _envelope(
            "error", "estimates",
            {"code": code, "field_group": group},
            message=f"Invalid field-group '{group}'. Valid: {', '.join(sorted(VALID_ESTIMATE_GROUPS))}",
        )

    if group == "consensus":
        year_suffix = f" {year}年" if year else ""
        query = f"查询{code}{year_suffix}的一致预期EPS、净利润、营收预测"
    else:
        query = f"查询{code}的分析师投资评级和目标价"

    try:
        parsed = _run_bl_mcp(f"{MCP_SERVER}.{TOOL_FIN_QUERY}", query)
    except RuntimeError as exc:
        return _envelope("error", "estimates", {"code": code, "field_group": group}, message=str(exc))

    text = parsed.get("text", "")
    table_md = _extract_table_markdown(text)
    if not table_md:
        return _envelope(
            "no_data", "estimates",
            {"code": code, "field_group": group},
            message="MCP returned no estimate data",
            raw_table=text[:2000] if text else None,
        )

    rows = _parse_markdown_table(table_md)
    # Convert numeric values.
    for row in rows:
        for k, v in list(row.items()):
            if k not in ("日期", "date", "报告期", "机构", "分析师"):
                row[k] = _try_float(v)

    data = {"field_group": group, "rows": rows}
    if year:
        data["year"] = year

    status = "ok" if rows else "no_data"
    as_of = rows[-1].get("日期") or rows[-1].get("date") if rows else None
    return _envelope(
        status, "estimates",
        {"code": code, "field_group": group, "year": year},
        data=data, as_of=str(as_of) if as_of else None, raw_table=table_md,
    )


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="finance_api.py",
        description="Unified financial data service — wraps 百炼 MCP services for structured financial data.",
    )
    parser.add_argument(
        "--raw-json", action="store_true", default=False,
        help="Include raw MCP output for debugging",
    )
    parser.add_argument(
        "--quiet", action="store_true", default=False,
        help="Suppress non-data output (only JSON envelope to stdout)",
    )

    sub = parser.add_subparsers(dest="command", help="Available subcommands")

    # -- resolve -----------------------------------------------------------
    p_resolve = sub.add_parser("resolve", help="Resolve stock name/code to standard identifier")
    p_resolve.add_argument("--name", required=True, help="Stock name or code, e.g. '贵州茅台' or '600519'")

    # -- calendar ----------------------------------------------------------
    p_cal = sub.add_parser("calendar", help="Trading calendar / latest trading day")
    p_cal.add_argument("--date", default=None, help="Target date YYYY-MM-DD (default: today)")

    # -- quotes ------------------------------------------------------------
    p_quotes = sub.add_parser("quotes", help="Latest quotes, valuation, turnover")
    p_quotes.add_argument("--code", required=True, help="Stock code, e.g. 600519.SH")
    p_quotes.add_argument("--fields", default=None, help="Comma-separated field names (Chinese)")

    # -- technical ---------------------------------------------------------
    p_tech = sub.add_parser("technical", help="Technical indicators (MA/RSI/MACD/BOLL/KDJ)")
    p_tech.add_argument("--code", required=True, help="Stock code, e.g. 600519.SH")
    p_tech.add_argument(
        "--indicators", default="MA5,MA10,MA20,MA60,RSI14,MACD,BOLL",
        help="Comma-separated indicators, e.g. 'MA5,MA10,RSI14,MACD,BOLL'",
    )
    p_tech.add_argument("--period", default="daily", choices=["daily", "weekly"], help="Bar period")
    p_tech.add_argument("--count", type=int, default=30, help="Number of recent bars")

    # -- fundamentals ------------------------------------------------------
    p_fund = sub.add_parser("fundamentals", help="Financial fundamentals for a single report period")
    p_fund.add_argument("--code", required=True, help="Stock code, e.g. 600519.SH")
    p_fund.add_argument(
        "--field-set", required=True,
        choices=sorted(FUNDAMENTAL_FIELD_SETS.keys()),
        help="Exactly ONE field set: profitability|growth|balance|cashflow|revenue|equity",
    )
    p_fund.add_argument("--period", required=True, help="Report period, e.g. 2024-12-31")

    # -- estimates ---------------------------------------------------------
    p_est = sub.add_parser("estimates", help="Consensus estimates / analyst ratings")
    p_est.add_argument("--code", required=True, help="Stock code, e.g. 600519.SH")
    p_est.add_argument(
        "--field-group", default="consensus", choices=["consensus", "rating"],
        help="consensus = EPS/revenue/profit forecasts; rating = analyst ratings & target price",
    )
    p_est.add_argument("--year", default=None, help="Forecast year, e.g. 2025")

    return parser


# ---------------------------------------------------------------------------
# Main dispatch
# ---------------------------------------------------------------------------

_DISPATCH = {
    "resolve": cmd_resolve,
    "calendar": cmd_calendar,
    "quotes": cmd_quotes,
    "technical": cmd_technical,
    "fundamentals": cmd_fundamentals,
    "estimates": cmd_estimates,
}


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help(sys.stderr)
        return 2

    handler = _DISPATCH.get(args.command)
    if handler is None:
        print(f"Unknown subcommand: {args.command}", file=sys.stderr)
        parser.print_help(sys.stderr)
        return 2

    try:
        envelope = handler(args)
    except Exception as exc:
        envelope = _envelope(
            "error", args.command, vars(args),
            message=f"Unhandled exception: {exc}",
        )

    _output(envelope, raw_json=args.raw_json, quiet=args.quiet)
    return _exit_code(envelope["status"])


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""百炼模型下线预警。

流程（每一步都是实时抓取，不内置任何下线清单）：

1. 抓百炼文档页 `model-depreciation`，在其中找出最新的「将下线」小节，
   解析出该小节指向的阿里云公告链接（`https://www.aliyun.com/notice/<id>`）。
2. 用公告详情接口取该公告正文，解析「模型名称 / 推荐替换模型」表格与下线时间。
3. 用 `bl monitor models` 拉账号最近实际调用的模型，与上表比对，命中即预警。

凭证只有一个来源：运行环境已把 access_token 写入 BAILIAN_CONFIG_DIR 下的 config.json。
本脚本不登录、不换 token、不读 AK/SK，只把 BAILIAN_CONFIG_DIR 指过去，让所有 bl 子命令复用同一份登录态。

标准库 only，Python 3.8+。

用法：
  python3 scripts/check_model_deprecation.py --days 7
"""
from __future__ import annotations

import argparse
import glob
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

TIMEOUT = 180

DOC_URL = 'https://docs.bailian.console.aliyun.com/zh/model-studio/model-depreciation'
NOTICE_DETAIL_API = 'https://t.aliyun.com/abs/bulletin/bulletinDetail'
NOTICE_PAGE_PREFIX = 'https://www.aliyun.com/notice/'

USER_AGENT = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
)

# bl 登录态只有一个来源：运行环境把 access_token 写在 BAILIAN_CONFIG_DIR 下的 config.json。
# 本脚本不登录、不换 token、不读 AK/SK，只把 BAILIAN_CONFIG_DIR 指过去让 bl 子命令复用同一份登录态。
# 应用内由 Service 注入 dataDir/bailian-config；脱离应用运行时默认读 ~/.bailian。
DEFAULT_CONFIG_FILE = Path(os.environ.get('BAILIAN_CONFIG_DIR') or (Path.home() / '.bailian')) / 'config.json'

_config_file: Path = DEFAULT_CONFIG_FILE
_console_region: str | None = None


def set_config_file(path: str | None) -> None:
    global _config_file
    _config_file = Path(path).expanduser() if path else DEFAULT_CONFIG_FILE


def set_console_region(region: str | None) -> None:
    global _console_region
    _console_region = region or None


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


# ---------- HTTP 抓取 ----------


def _http_get_urllib(url: str, headers: dict, timeout: int) -> str:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')


def _http_get_curl(url: str, headers: dict, timeout: int) -> str:
    curl = shutil.which('curl')
    if not curl:
        raise RuntimeError('curl 不可用')
    cmd = [curl, '-sSL', '--compressed', '--max-time', str(timeout)]
    for key, value in headers.items():
        cmd += ['-H', f'{key}: {value}']
    cmd.append(url)
    done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout + 10)
    if done.returncode != 0:
        raise RuntimeError((done.stderr or b'').decode('utf-8', 'replace').strip()[:300] or f'curl 退出码 {done.returncode}')
    return (done.stdout or b'').decode('utf-8', 'replace')


def http_get(url: str, extra_headers: dict | None = None, timeout: int = 60) -> str:
    """先走 urllib；本机有 TLS 中间代理导致证书校验失败时，退回系统 curl。"""
    headers = {
        'User-Agent': USER_AGENT,
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    }
    if extra_headers:
        headers.update(extra_headers)

    try:
        return _http_get_urllib(url, headers, timeout)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f'请求 {url} 返回 HTTP {exc.code}') from None
    except urllib.error.URLError as exc:
        reason = exc.reason
    except OSError as exc:
        reason = exc

    # SSL 证书链问题（企业代理/自签证书）用 curl 兜底，curl 走系统信任库
    try:
        return _http_get_curl(url, headers, timeout)
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f'请求 {url} 失败：{reason}（curl 兜底也失败：{exc}）') from None


# ---------- 第一步：在文档页里找最新「将下线」公告链接 ----------


_HEADING_RE = re.compile(r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日\s*(将下线|已下线)')
# 文档页里链接同时存在 HTML 属性与 RSC 转义两种写法，正斜杠可能被转义
_NOTICE_LINK_RE = re.compile(r'www\.aliyun\.com(?:\\/|/)notice(?:\\/|/)(\d+)')


def _date_key(year: str, month: str, day: str) -> str:
    return f'{int(year):04d}-{int(month):02d}-{int(day):02d}'


def discover_deprecation_entries(doc_url: str = DOC_URL) -> list[dict]:
    """从文档页解析出所有「x年x月x日将下线/已下线」小节及其公告链接。

    Returns: [{'date': '2027-01-19', 'status': '将下线'|'已下线', 'noticeId': '118728', 'noticeUrl': '...'}]
    """
    page = http_get(doc_url, {'Accept': 'text/html,application/xhtml+xml'}, timeout=90)
    headings = list(_HEADING_RE.finditer(page))
    if not headings:
        raise RuntimeError('文档页里没有找到任何「x年x月x日将下线/已下线」小节，页面结构可能已变更。')

    entries: dict[tuple, dict] = {}
    for idx, match in enumerate(headings):
        # 公告链接紧跟在小节标题之后，截到下一个标题为止，避免串到下一节的链接
        chunk_end = headings[idx + 1].start() if idx + 1 < len(headings) else len(page)
        chunk = page[match.end():min(chunk_end, match.end() + 4000)]
        ids = _NOTICE_LINK_RE.findall(chunk)
        if not ids:
            continue
        date = _date_key(match.group(1), match.group(2), match.group(3))
        key = (date, match.group(4), ids[0])
        entries.setdefault(key, {
            'date': date,
            'status': match.group(4),
            'noticeId': ids[0],
            'noticeUrl': f'{NOTICE_PAGE_PREFIX}{ids[0]}',
        })
    if not entries:
        raise RuntimeError('文档页里找到了下线小节，但没有解析出对应的公告链接。')
    return sorted(entries.values(), key=lambda e: (e['date'], e['noticeId']), reverse=True)


def pick_latest_entry(entries: list[dict]) -> dict:
    """优先取最新一条「将下线」；没有待下线公告时退回最新一条「已下线」。"""
    upcoming = [e for e in entries if e['status'] == '将下线']
    if upcoming:
        return upcoming[0]
    return entries[0]


# ---------- 第二步：抓公告正文并解析下线清单 ----------


def fetch_notice_detail(notice_id: str) -> dict:
    """取阿里云公告详情 JSON。接口只认 www.aliyun.com 的 Origin/Referer。"""
    url = f'{NOTICE_DETAIL_API}?id={notice_id}&language=zh&website=cn'
    text = http_get(url, {
        'Accept': 'application/json, text/plain, */*',
        'Origin': 'https://www.aliyun.com',
        'Referer': f'{NOTICE_PAGE_PREFIX}{notice_id}',
    })
    try:
        payload = json.loads(text)
    except ValueError:
        raise RuntimeError(f'公告详情接口返回的不是 JSON（公告 {notice_id}）：{text[:200]}') from None
    if not payload.get('success'):
        raise RuntimeError(f"公告详情接口返回失败（公告 {notice_id}）：{payload.get('message') or text[:200]}")
    info = (payload.get('data') or {}).get('info') or {}
    if not isinstance(info, dict) or not info:
        raise RuntimeError(f'公告详情接口没有返回正文（公告 {notice_id}）。')
    return info


_TAG_RE = re.compile(r'<[^>]+>')


def _strip_tags(fragment: str) -> str:
    text = _TAG_RE.sub(' ', fragment or '')
    text = html_lib.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


_MODEL_NAME_RE = re.compile(r'^[A-Za-z][A-Za-z0-9._\-]*$')


def parse_model_table(content_html: str, content_text: str = '') -> tuple[list[dict], list[str]]:
    """从公告正文里解析「模型名称 / 推荐替换模型」表格。

    Returns: (rows, warnings)，rows 形如 [{'model': 'qwen3.5-plus', 'replacement': 'qwen3.8-flash'}]
    """
    warnings: list[str] = []
    rows_out: list[dict] = []

    tr_list = re.findall(r'<tr[^>]*>(.*?)</tr>', content_html or '', re.S | re.I)
    grid = []
    for tr in tr_list:
        cells = [_strip_tags(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S | re.I)]
        if cells:
            grid.append(cells)

    header_idx = None
    for i, cells in enumerate(grid):
        if any('模型名称' in c or '模型' == c for c in cells):
            header_idx = i
            break

    model_col = repl_col = None
    if header_idx is not None:
        header = grid[header_idx]
        for i, cell in enumerate(header):
            if model_col is None and '模型名称' in cell:
                model_col = i
            if repl_col is None and ('替换' in cell or '推荐模型' in cell):
                repl_col = i
        if model_col is None:
            model_col = 0

        for cells in grid[header_idx + 1:]:
            if model_col >= len(cells):
                continue
            model = cells[model_col].strip()
            if not _MODEL_NAME_RE.match(model):
                continue
            replacement = cells[repl_col].strip() if repl_col is not None and repl_col < len(cells) else ''
            rows_out.append({'model': model, 'replacement': replacement})

    if rows_out:
        return rows_out, warnings

    # 表格结构不认识时，退回纯文本里「关键词 + 型号」成对出现的写法
    for match in re.finditer(r'([A-Za-z][A-Za-z0-9._\-]{2,})\s*(?:替换为|替换成|建议使用|推荐替换模型[:：]?\s*)([A-Za-z][A-Za-z0-9._\-]{2,})',
                             content_text or ''):
        rows_out.append({'model': match.group(1), 'replacement': match.group(2)})

    if not rows_out:
        warnings.append('公告正文里没有解析出下线模型表格，需人工阅读公告确认清单。')
    return rows_out, warnings


def parse_offline_time(content_text: str) -> dict:
    """解析「影响时间 / 停止新购」两个关键时间点。"""
    out = {'offlineAt': '', 'eomAt': ''}
    impact = re.search(
        r'影响时间\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*(\d{1,2})\s*[:：]\s*(\d{2})(?:\s*[:：]\s*(\d{2}))?)?',
        content_text or '')
    if impact:
        hour = impact.group(4) or '00'
        minute = impact.group(5) or '00'
        second = impact.group(6) or '00'
        out['offlineAt'] = (f'{int(impact.group(1)):04d}-{int(impact.group(2)):02d}-{int(impact.group(3)):02d} '
                            f'{int(hour):02d}:{int(minute):02d}:{int(second):02d}')
    eom = re.search(r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日[^）)]{0,24}停止新购', content_text or '')
    if eom:
        out['eomAt'] = f'{int(eom.group(1)):04d}-{int(eom.group(2)):02d}-{int(eom.group(3)):02d}'
    return out


def build_deprecation(notice_id: str, info: dict, notice_url: str, entry: dict) -> dict:
    details = info.get('detailList') or []
    chosen = None
    for item in details:
        if str(item.get('language') or '').lower().startswith('zh'):
            chosen = item
            break
    if chosen is None and details:
        chosen = details[0]
    chosen = chosen or {}

    content_html = chosen.get('contentHtml') or ''
    content_text = chosen.get('content') or _strip_tags(content_html)

    rows, warnings = parse_model_table(content_html, content_text)
    times = parse_offline_time(content_text)
    if not times['offlineAt'] and entry.get('date'):
        times['offlineAt'] = f"{entry['date']} 00:00:00"
        warnings.append('公告正文里没有解析到影响时间，暂用文档页小节标题的日期。')

    for row in rows:
        row['offlineAt'] = times['offlineAt']

    title = info.get('title') or chosen.get('title') or ''

    return {
        'noticeId': notice_id,
        'noticeUrl': notice_url or chosen.get('url') or f'{NOTICE_PAGE_PREFIX}{notice_id}',
        'noticeTitle': title,
        'status': entry.get('status') or '',
        'offlineAt': times['offlineAt'],
        'eomAt': times['eomAt'],
        'models': rows,
        'warnings': warnings,
    }


def load_notice_from_json(path: str) -> dict:
    """离线模式：直接读一份公告详情接口返回的 JSON（调试/回归用）。"""
    try:
        with open(path, encoding='utf-8') as fh:
            payload = json.load(fh)
    except FileNotFoundError:
        raise RuntimeError(f'公告 JSON 不存在：{path}') from None
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'公告 JSON 无法读取或解析（{path}）：{exc}') from None
    info = payload
    if isinstance(payload, dict) and 'data' in payload:
        info = (payload.get('data') or {}).get('info') or {}
    if not isinstance(info, dict) or not info:
        raise RuntimeError(f'公告 JSON 里没有 data.info 结构：{path}')
    entry = {'status': '将下线', 'date': '', 'noticeId': str(info.get('id') or '')}
    return build_deprecation(str(info.get('id') or ''), info, '', entry)


# ---------- bl CLI：拉账号实际调用的模型 ----------


def bl_command() -> list | None:
    """返回可执行的 bl 命令前缀。

    应用内 vendor 的 bailian.mjs 是 node 脚本、没有执行位，直接按可执行文件跑会失败，
    所以 .mjs 一律用 BAILIAN_NODE（或 PATH 里的 node）启动。
    """
    raw = os.environ.get('BAILIAN_BIN')
    if raw:
        if raw.endswith('.mjs'):
            node = os.environ.get('BAILIAN_NODE') or shutil.which('node')
            if node and os.path.isfile(raw):
                return [node, raw]
        elif os.access(raw, os.X_OK):
            return [raw]

    home = Path.home()
    for path in (shutil.which('bl'), '/opt/homebrew/bin/bl', '/usr/local/bin/bl',
                 str(home / '.npm-global' / 'bin' / 'bl'),
                 *sorted(glob.glob(str(home / '.nvm' / 'versions' / 'node' / '*' / 'bin' / 'bl')), reverse=True)):
        if path and os.access(path, os.X_OK):
            return [path]
    return None


def _run_bl(args: list, timeout: int) -> tuple[int, str]:
    """所有 bl 子命令只复用 config.json 里已有的登录态，不登录、不换 token。"""
    prefix = bl_command()
    if not prefix:
        raise FileNotFoundError('bl')
    env = {**os.environ, 'HOME': os.environ.get('HOME') or str(Path.home())}
    env['BAILIAN_CONFIG_DIR'] = str(_config_file.parent)
    cmd = prefix + _console_args(args)
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return -1, 'bl 命令执行超时'
    text = (done.stdout or b'').decode('utf-8', 'replace') + (done.stderr or b'').decode('utf-8', 'replace')
    return done.returncode, text


def _console_args(args: list) -> list:
    """console 网关区域只对 monitor/log 系命令生效，auth 等命令不接受该 flag。"""
    if _console_region and args and args[0] in ('monitor', 'log'):
        return [*args, '--console-region', _console_region]
    return args


def _parse_bl_json(text: str):
    if not text:
        return None
    obj_start = text.find('{')
    arr_start = text.find('[')
    start = min(obj_start, arr_start) if obj_start >= 0 and arr_start >= 0 else max(obj_start, arr_start)
    if start < 0:
        return None
    last_char = '}' if text[start] == '{' else ']'
    try:
        return json.loads(text[start:])
    except ValueError:
        pass
    for i in range(text.rfind(last_char), start, -1):
        try:
            return json.loads(text[start:i + 1])
        except ValueError:
            continue
    return None


# ---------- 凭证：只读 config.json 里的 access_token ----------


CONFIG_HINT = (
    '本脚本不登录、不读取 AK/SK，只复用已有的 bl 登录态：\n'
    '  · 在 QwenWork 应用里运行：登录态由应用维护在 dataDir/bailian-config/config.json，点「设置」保存 AK/SK 或刷新首页即可续期；\n'
    '  · 脱离应用运行：先执行 `bl auth login --open-api` 把 access_token 写入 ~/.bailian/config.json，\n'
    f'    或用 --config-file / BAILIAN_CONFIG_DIR 指向别的目录（当前读取 {_config_file}）。'
)


def load_bl_config() -> dict:
    """读 bl 配置文件，校验 access_token 存在，并返回非敏感字段。

    文件是顶层扁平结构：access_token / access_key_id / access_key_secret /
    base_url / workspace_id / console_site / console_region / console_switch_agent。
    """
    try:
        with open(_config_file, encoding='utf-8') as fh:
            data = json.load(fh)
    except FileNotFoundError:
        raise RuntimeError(f'bl 配置文件不存在：{_config_file}。\n{CONFIG_HINT}') from None
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'bl 配置文件无法读取或不是合法 JSON（{_config_file}）：{exc}') from None
    if not isinstance(data, dict):
        raise RuntimeError(f'bl 配置文件顶层不是对象：{_config_file}')
    token = data.get('access_token')
    if not isinstance(token, str) or not token.strip():
        raise RuntimeError(f'bl 配置文件中没有 access_token 字段（{_config_file}），登录态缺失或未刷新。\n{CONFIG_HINT}')
    return {
        'console_region': data.get('console_region'),
        'console_site': data.get('console_site'),
        'workspace_id': data.get('workspace_id'),
    }


def _bl_failure_headline(message: str) -> str:
    """失败归因：风控拒绝、会话过期、配置缺失的处置方式完全不同，不能都写成「登录态」问题。"""
    text = str(message or '')
    if re.search(r'Please contact Alibaba Security Team|Deny:\s*\S', text, re.I):
        return '百炼网关安全风控拒绝了本次访问'
    if re.search(r'Console session is not logged in or has expired|No console access token found', text, re.I):
        return 'bl 控制台会话已过期'
    if re.search(r'配置文件不存在|没有 access_token 字段|登录态缺失', text):
        return '未能复用 bl 登录态，拉取账号调用模型失败'
    return '拉取账号调用模型失败'


def list_all_models(workspace_id: str | None, days: int, max_results: int = 50) -> list[dict]:
    """按调用量降序拉取所有调用模型，用 --skip 翻页（nextToken 常为 null）。"""
    all_models: list[dict] = []
    page = max(1, min(max_results, 50))
    skip = 0
    while True:
        args = [
            'monitor', 'models',
            '--days', str(max(1, days)),
            '--sort-by', 'callCount',
            '--order', 'DESC',
            '--max-results', str(page),
            '--skip', str(skip),
            '--output', 'json',
        ]
        if workspace_id:
            args += ['--workspace-id', workspace_id]
        code, text = _run_bl(args, 60)
        if code != 0:
            raise RuntimeError(f'bl monitor models 失败：{text[:500]}')
        data = _parse_bl_json(text) or {}
        rows = data.get('list') or data.get('items') or data.get('models') or data.get('data') or data.get('rows') or []
        if not isinstance(rows, list):
            raise RuntimeError(f'bl monitor models 返回格式异常：{type(rows).__name__}')
        if not rows:
            break

        for row in rows:
            if not isinstance(row, dict):
                continue
            name = row.get('model') or row.get('modelName') or row.get('modelAndWorkspaceId') or row.get('modelId')
            if not name:
                continue
            # modelAndWorkspaceId 可能带空间后缀，取第一段作为模型名
            name = str(name).split('|')[0].split('/')[0]
            all_models.append({
                'model': name,
                'callCount': int(row.get('callCount') or row.get('calls') or 0),
                'callSuccessCount': int(row.get('callSuccessCount') or row.get('successCount') or 0),
                'callFailedCount': int(row.get('callFailedCount') or row.get('failedCount') or 0),
                'avgCallDuration': row.get('avgCallDuration'),
                'avgFirstTokenDuration': row.get('avgFirstTokenDuration'),
                'workspaceId': row.get('workspaceId'),
            })

        if len(rows) < page:
            break
        skip += page

    return all_models


# ---------- 比对 ----------


def normalize_model(name: str) -> str:
    return re.sub(r'-\d{4}-\d{2}-\d{2}$', '', (name or '').strip().lower())


def build_deprecated_index(notice: dict) -> dict:
    """模型名 -> {'replacement': ..., 'offlineAt': ...}，同时登记去掉快照日期后的基础名。"""
    index: dict[str, dict] = {}
    for row in notice.get('models') or []:
        name = (row.get('model') or '').strip()
        if not name:
            continue
        info = {'replacement': row.get('replacement') or '', 'offlineAt': row.get('offlineAt') or notice.get('offlineAt') or ''}
        index.setdefault(name.lower(), info)
        base = normalize_model(name)
        if base and base != name.lower():
            index.setdefault(base, info)
    return index


def notice_view(notice: dict) -> dict:
    """把公告解析结果统一成输出结构，成功与失败分支共用。"""
    return {
        'noticeId': notice.get('noticeId') or '',
        'url': notice.get('noticeUrl') or '',
        'title': notice.get('noticeTitle') or '',
        'status': notice.get('status') or '',
        'offlineAt': notice.get('offlineAt') or '',
        'eomAt': notice.get('eomAt') or '',
        'modelCount': len(notice.get('models') or []),
        'models': notice.get('models') or [],
    }


def _days_until(offline_at: str) -> int | None:
    """距下线还有多少天；日期解析不了返回 None。"""
    matched = re.match(r'(\d{4})-(\d{2})-(\d{2})', offline_at or '')
    if not matched:
        return None
    try:
        target = datetime(int(matched.group(1)), int(matched.group(2)), int(matched.group(3)))
    except ValueError:
        return None
    return (target - datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)).days


def _priority_for(days_left: int | None) -> str:
    if days_left is None:
        return 'yellow'
    if days_left <= 30:
        return 'red'
    if days_left <= 90:
        return 'orange'
    return 'yellow'


def build_recommendations(notice: dict, hits: list, days: int = 7) -> list:
    """把命中的下线模型转成首页卡片同格式的建议（priority/title/problem/action/tags/saving/process/caution）。

    规则完全由真实解析结果推导，不引入公告里没有的数字。
    """
    recs = []
    title_of_notice = notice.get('noticeTitle') or notice.get('noticeId') or '官方下线公告'
    eom = notice.get('eomAt') or ''
    for hit in hits:
        model = hit.get('model') or ''
        offline_at = hit.get('offlineAt') or notice.get('offlineAt') or ''
        replacement = hit.get('replacement') or ''
        days_left = _days_until(offline_at)
        calls = int(hit.get('callCount') or 0)

        target = replacement or '公告指定的新版本模型'
        if replacement:
            action = (f'把调用 {model} 的代码、环境变量与 API Key 绑定改为 {replacement}；'
                      f'近 {days} 天该模型共有 {calls} 次调用，'
                      f'先灰度小比例流量比对质量与成本，再全量切换。')
        else:
            action = (f'公告未给出 {model} 的推荐替换模型，需人工在百炼模型广场挑选同规格替代模型，'
                      f'完成接口替换与压测后再下线原模型。')

        process = [
            f'在代码仓库与配置中心检索 {model}，确认调用方与所属业务空间',
            f'按公告把模型名改为 {target}，同步核对温度、max_tokens、工具调用等参数兼容性',
            '灰度小比例流量，对比输出质量、P99 延迟与失败率',
            '全量切换并回归验证，保留可回滚的旧配置',
        ]
        if eom:
            process.insert(1, f'在 {eom} 停止新购前完成资源包与配额盘点，避免迁移期无法采购')

        caution = '下线后模型将停止推理服务，仍在调用的应用会直接失败。'
        if eom:
            caution += f' {eom} 起关闭新购入口，已购预付费资源包可提工单按未使用部分退款。'

        recs.append({
            'priority': _priority_for(days_left),
            'title': f'{model} 将于 {offline_at or "公告日期"} 下线，需迁移到 {target}',
            'action': action,
            'evidenceIds': [],
            'tags': ['MaaS', '模型下线'],
            # 下线预警不涉及费用节省，留空避免在「费用优化」区展示成省钱建议
            'saving': '',
            'process': process,
            'problem': (f'官方公告《{title_of_notice}》已把 {model} 列入下线清单，'
                        f'近 {days} 天该模型仍有 {calls} 次调用。'),
            'caution': caution,
        })
    return recs


def build_result(models: list[dict], notice: dict, days: int) -> dict:
    index = build_deprecated_index(notice)
    hits = []
    warnings = list(notice.get('warnings') or [])

    if not index:
        warnings.append('下线清单为空，无法比对；请人工阅读公告确认。')

    offline_candidates = []
    for item in models:
        name = item.get('model', '')
        key = (name or '').strip().lower()
        info = index.get(key)
        if info is None:
            base = normalize_model(name)
            info = index.get(base) if base != key else None
        if info is None:
            continue
        offline_at = info.get('offlineAt') or ''
        if offline_at:
            offline_candidates.append(offline_at)
        hits.append({
            'model': name,
            'callCount': item.get('callCount', 0),
            'callSuccessCount': item.get('callSuccessCount', 0),
            'callFailedCount': item.get('callFailedCount', 0),
            'offlineAt': offline_at,
            'replacement': info.get('replacement') or '',
        })

    hits.sort(key=lambda x: -x['callCount'])
    offline_at_global = min(offline_candidates) if offline_candidates else (notice.get('offlineAt') or '')

    if hits:
        names = '、'.join(h['model'] for h in hits[:5])
        if len(hits) > 5:
            names += f' 等 {len(hits)} 个模型'
        headline = f'最近 {days} 天命中 {len(hits)} 个已宣布下线的模型：{names}'
        summary = (
            f"经与最新官方下线公告《{notice.get('noticeTitle') or notice.get('noticeId')}》比对，"
            f"最近 {days} 天内共发现 {len(hits)} 个正在调用的模型已列入下线清单，"
            f"统一下线时间为 {offline_at_global or '未知'}。建议尽快替换为推荐模型并完成业务验证。"
        )
    else:
        headline = f'最近 {days} 天调用的模型均未命中最新下线公告'
        summary = (
            f"经与最新官方下线公告《{notice.get('noticeTitle') or notice.get('noticeId')}》"
            f"（{len(notice.get('models') or [])} 个下线模型，下线时间 {notice.get('offlineAt') or '未知'}）比对，"
            f"最近 {days} 天内调用的模型均不在清单中。"
        )

    return {
        'ok': True,
        'state': 'ready',
        'headline': headline,
        'summary': summary,
        'notice': notice_view(notice),
        'offlineAt': offline_at_global,
        'hits': hits,
        'recommendations': build_recommendations(notice, hits, days),
        'warnings': warnings,
        'generatedAt': _now(),
    }


# ---------- 主流程 ----------


def main():
    parser = argparse.ArgumentParser(description='百炼模型下线预警（公告实时抓取，不内置清单）')
    parser.add_argument('--days', type=int, default=7, help='拉取最近 N 天的调用统计（默认 7）')
    parser.add_argument('--workspace-id', help='限定单个业务空间')
    parser.add_argument('--config-file', help='bl 登录态 config.json 路径（默认 $BAILIAN_CONFIG_DIR 或 ~/.bailian 下的 config.json）')
    parser.add_argument('--doc-url', default=DOC_URL, help='百炼模型下线文档页 URL')
    parser.add_argument('--notice-url', help='跳过文档页发现，直接指定公告 URL')
    parser.add_argument('--notice-json', help='离线模式：直接读一份公告详情接口返回的 JSON')
    args = parser.parse_args()

    set_config_file(args.config_file)

    def _out(payload: dict, code: int = 0):
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        sys.exit(code)

    def _error_out(headline: str, summary: str, state: str = 'error', notice: dict | None = None, warnings: list | None = None):
        _out({
            'ok': False,
            'state': state,
            'headline': headline,
            'summary': summary,
            'notice': notice_view(notice) if notice else {},
            'offlineAt': (notice or {}).get('offlineAt') or '',
            'hits': [],
            'recommendations': [],
            'warnings': warnings or [],
            'generatedAt': _now(),
        }, 1)

    # 1. 找到最新下线公告并解析清单
    try:
        if args.notice_json:
            notice = load_notice_from_json(args.notice_json)
        else:
            if args.notice_url:
                matched = re.search(r'/notice/(\d+)', args.notice_url)
                if not matched:
                    _error_out('公告地址无法解析', f'--notice-url 里没有 /notice/<id>：{args.notice_url}')
                entry = {'status': '将下线', 'date': '', 'noticeId': matched.group(1)}
                notice_url = args.notice_url
            else:
                entries = discover_deprecation_entries(args.doc_url)
                entry = pick_latest_entry(entries)
                notice_url = entry['noticeUrl']
            notice = build_deprecation(entry['noticeId'], fetch_notice_detail(entry['noticeId']), notice_url, entry)
    except RuntimeError as exc:
        _error_out('无法获取最新下线公告', str(exc))

    if notice.get('status') == '已下线':
        notice.setdefault('warnings', []).append('文档页当前没有「将下线」小节，已退回最新一条「已下线」公告。')

    # 2. 复用已有 bl 登录态，拉账号实际调用模型
    models: list[dict] = []
    try:
        bl_config = load_bl_config()
        set_console_region(bl_config.get('console_region'))
        models = list_all_models(args.workspace_id, args.days)
    except FileNotFoundError:
        _error_out('未找到 bl CLI', '请先安装 bailian-cli（bl）并加入 PATH，或设置 BAILIAN_BIN。',
                   'error', notice=notice, warnings=notice.get('warnings'))
    except RuntimeError as exc:
        _error_out(_bl_failure_headline(str(exc)), str(exc), 'unconfigured',
                   notice=notice, warnings=notice.get('warnings'))

    if not models:
        notice.setdefault('warnings', []).append(f'最近 {args.days} 天没有任何模型调用记录，无需预警。')

    _out(build_result(models, notice, args.days))


if __name__ == '__main__':
    main()

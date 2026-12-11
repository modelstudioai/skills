"""百炼稳定性首页研判：直接调用 bl CLI 取数，输出 StabilityInsightData 格式。

自包含脚本，不依赖宿主应用代码：
  python3 stability_insight.py [--config-file ~/.bailian/config.json] [--workspace-id <id>] [--days 1] [--fast]

凭证只读 bl 配置文件中的 access_token，不登录、不碰 AK/SK。
全程只读：不修改云资源、不申请提额、不开关日志与告警；写操作只以命令形式写进建议里。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_DAYS = 1
CONFIG_FILE = Path.home() / '.bailian' / 'config.json'
CONSOLE_TZ = timezone(timedelta(hours=8))
MAX_DRILL_MODELS = 4
AUDIT_ROWS = 50
AUDIT_MAX_HOURS = 168

# 文档链接均取自官方帮助中心（已核验可访问），失败时不影响研判结论。
DOC_LINKS = {
    'rateLimit': 'https://help.aliyun.com/zh/model-studio/rate-limit',
    'errorCode': 'https://help.aliyun.com/zh/model-studio/error-code',
    'freeQuota': 'https://help.aliyun.com/zh/model-studio/new-free-quota',
    'cache': 'https://help.aliyun.com/zh/model-studio/context-cache',
    'monitoring': 'https://help.aliyun.com/zh/model-studio/model-telemetry',
    'usageMonitor': 'https://help.aliyun.com/zh/model-studio/model-monitoring',
    'ptu': 'https://help.aliyun.com/zh/model-studio/model-deployment-introduction',
    'models': 'https://help.aliyun.com/zh/model-studio/models',
    'deprecation': 'https://help.aliyun.com/zh/model-studio/model-depreciation',
    'cmsIntegration': 'https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor',
}


def doc(title: str, key: str) -> dict:
    return {'title': title, 'url': DOC_LINKS[key]}


# ---------- bl CLI 定位与调用 ----------

def bailian_bin() -> str:
    """定位 bl 可执行文件；优先 BAILIAN_BIN，再 PATH，再常见路径。"""
    home = Path.home()
    cands = [os.environ.get('BAILIAN_BIN'), shutil.which('bl'),
             '/opt/homebrew/bin/bl', '/usr/local/bin/bl',
             str(home / '.npm-global' / 'bin' / 'bl'),
             *sorted(glob_bl_mjs(), reverse=True)]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    raise RuntimeError('未找到 bl CLI：请把 bl 加入 PATH 或用 BAILIAN_BIN 指定')


def glob_bl_mjs() -> list[str]:
    """打包后 bl 可能是 bailian.mjs，需要 node 启动；这里只收集路径，由调用方判断。"""
    home = Path.home()
    out = []
    for base in [home / '.nvm' / 'versions' / 'node']:
        try:
            out.extend(sorted(base.glob('*/bin/bl')))
        except OSError:
            pass
    # 随包 vendor-bl
    vend = Path(__file__).resolve().parent.parent.parent.parent / 'vendor-bl'
    try:
        out.extend(sorted((vend / 'resources' / 'bl' / 'node_modules' /
                   'bailian-cli' / 'dist').glob('bailian.mjs')))
        out.extend(
            sorted((vend / 'node_modules' / 'bailian-cli' / 'dist').glob('bailian.mjs')))
    except OSError:
        pass
    return [str(p) for p in out]


def load_bl_config(path: Path) -> dict:
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except FileNotFoundError:
        raise RuntimeError(f'bl 配置文件不存在：{path}') from None
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'bl 配置文件无法读取或不是合法 JSON（{path}）：{exc}') from None
    if not isinstance(data, dict):
        raise RuntimeError(f'bl 配置文件顶层不是对象：{path}')
    token = data.get('access_token')
    if not isinstance(token, str) or not token.strip():
        raise RuntimeError(f'bl 配置文件中没有 access_token：{path}')
    return {
        'access_token': token,
        'console_region': data.get('console_region'),
        'console_site': data.get('console_site'),
        'workspace_id': data.get('workspace_id'),
    }


def _run_bl(args: list[str], env: dict[str, str], timeout: int) -> tuple[int, str, str]:
    exe = bailian_bin()
    # 若打包后是 .mjs，用 node 启动
    if exe.endswith('.mjs'):
        node = os.environ.get('BAILIAN_NODE') or shutil.which('node') or 'node'
        cmd = [node, exe, *args]
    else:
        cmd = [exe, *args]
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{' '.join(args[:2])} 执行超时（{timeout}s）") from None
    out = (done.stdout or b'').decode('utf-8', 'replace')
    err = (done.stderr or b'').decode('utf-8', 'replace')
    return done.returncode, out, err


def parse_first_json(text: str):
    """bl 的 JSON 既可能是对象也可能是数组；逐字符尝试解码，避免被前缀日志干扰。"""
    if not text:
        return None
    body = text.strip()
    try:
        return json.loads(body)
    except ValueError:
        pass
    decoder = json.JSONDecoder()
    for index, ch in enumerate(body):
        if ch not in '{[':
            continue
        try:
            value, _end = decoder.raw_decode(body[index:])
            return value
        except ValueError:
            continue
    return None


def bl_json(args: list[str], env: dict[str, str], timeout: int = 60, what: str = ''):
    code, out, err = _run_bl(args, env, timeout)
    if code != 0:
        tail = (err or out).strip()[-300:]
        # 错误文本会进 analysis.deepDiveMissing 并可能被回报给客户：去掉 bl 前缀
        name = (what or args[0]).removeprefix('bl ')
        raise RuntimeError(f"{name} 失败（exit {code}）：{tail}")
    parsed = parse_first_json(out)
    if parsed is None:
        raise RuntimeError(f"{what or args[0]} 未返回合法 JSON：{out.strip()[:200]}")
    return parsed


# ---------- 取数客户端 ----------

class BlClient:
    def __init__(self, config: dict, config_path: Path, workspace_id: str | None = None):
        self.config = config
        self.workspace_id = workspace_id or config.get('workspace_id') or None
        self.env = dict(os.environ)
        self.env['BAILIAN_CONFIG_DIR'] = str(config_path.parent)

    def _base_args(self) -> list[str]:
        args = ['--output', 'json']
        if self.workspace_id:
            args += ['--workspace-id', self.workspace_id]
        if self.config.get('console_region'):
            args += ['--console-region', self.config['console_region']]
        if self.config.get('console_site'):
            args += ['--console-site', self.config['console_site']]
        return args

    def _account_args(self) -> list[str]:
        """账号级命令（限额、免费额度、空间清单）不按空间切换身份。"""
        args = ['--output', 'json']
        if self.config.get('console_region'):
            args += ['--console-region', self.config['console_region']]
        if self.config.get('console_site'):
            args += ['--console-site', self.config['console_site']]
        return args

    # 基础取数
    def monitor_overview(self, days: int = 1) -> dict:
        return bl_json(['monitor', 'overview', *self._base_args(), '--days', str(days)],
                       self.env, 120, 'bl monitor overview')

    def monitor_errors(self, days: int = 1, model: str | None = None) -> dict:
        args = ['monitor', 'errors', *self._base_args(), '--days', str(days)]
        if model:
            args += ['--model', model]
        return bl_json(args, self.env, 120, 'bl monitor errors')

    def monitor_metrics(self, metric: str, days: int = 1, step: int = 3600,
                        model: str | None = None, agg: str = 'sum') -> dict:
        args = ['monitor', 'metrics', '--metric', metric, *self._base_args(),
                '--days', str(days), '--step', str(step), '--agg', agg]
        if model:
            args += ['--model', model]
        return bl_json(args, self.env, 180, 'bl monitor metrics')

    def monitor_models(self, days: int = 1, max_results: int = 50) -> dict:
        return bl_json(['monitor', 'models', *self._base_args(), '--sort-by', 'callCount',
                        '--order', 'DESC', '--max-results', str(max_results), '--days', str(days)],
                       self.env, 120, 'bl monitor models')

    # 深挖取数
    def quota_check(self, period: int = 2):
        return bl_json(['quota', 'check', '--period', str(period), *self._account_args()],
                       self.env, 90, 'bl quota check')

    def quota_history(self):
        return bl_json(['quota', 'history', *self._account_args()], self.env, 90, 'bl quota history')

    def alert_rules(self):
        return bl_json(['alert', 'list', *self._base_args()], self.env, 90, 'bl alert list')

    def alert_events(self, max_results: int = 20):
        return bl_json(['alert', 'history', *self._base_args(), '--max-results', str(max_results)],
                       self.env, 90, 'bl alert history')

    def alert_templates(self):
        return bl_json(['alert', 'template', 'list', *self._base_args()], self.env, 90, 'bl alert template list')

    def log_status(self):
        return bl_json(['log', 'status', *self._base_args()], self.env, 90, 'bl log status')

    def delivery_status(self):
        return bl_json(['monitor', 'delivery', 'status', *self._base_args()], self.env, 90,
                       'bl monitor delivery status')

    def free_tier(self):
        return bl_json(['usage', 'free', *self._account_args()], self.env, 90, 'bl usage free')

    def token_plan(self):
        return bl_json(['usage', 'token-plan', *self._account_args()], self.env, 90, 'bl usage token-plan')

    def workspaces(self):
        return bl_json(['workspace', 'list', *self._account_args()], self.env, 90, 'bl workspace list')

    def audit_list(self, model: str, hours: int, status_code: str, max_results: int = AUDIT_ROWS):
        return bl_json(['log', 'audit', 'list', *self._base_args(), '--model', model,
                        '--hours', str(hours), '--status-code', status_code,
                        '--max-results', str(max_results)], self.env, 120, 'bl log audit list')

    def inference_list(self, model: str, hours: int, status_code: str, max_results: int = 3):
        """推理日志：命中时能直接拿到失败的请求体/返回体（未开启或模型不支持时只有错误码）。"""
        return bl_json(['log', 'inference', 'list', *self._base_args(), '--model', model,
                        '--hours', str(hours), '--status-code', status_code,
                        '--max-results', str(max_results)], self.env, 120, 'bl log inference list')

    def inference_get(self, request_id: str, model: str | None = None, hours: int = 24):
        """按 requestId 回捞单次调用的请求体/返回体；只有该次调用 supportedInferenceLog=true 时才有正文。"""
        args = ['log', 'inference', 'get', '--request-id', request_id,
                '--hours', str(max(1, int(hours))), *self._base_args()]
        if model:
            args += ['--model', model]
        return bl_json(args, self.env, 120, 'bl log inference get')

    def model_search(self, keyword: str, limit: int = 10):
        return bl_json(['model', 'search', '--keyword', keyword, '--limit', str(limit),
                        '--include-deprecated', '--output', 'json'], self.env, 60, 'bl model search')

    def metrics_window(self, metrics: str, agg: str, model: str | None,
                       start_ms, end_ms, step) -> dict:
        """指定窗口的时序指标。同一批 metric 只能共享一个 --agg，
        比率类用 sum、延迟/命中率类用 avg/p50/p99，因此调用方要分组调用。"""
        args = ['monitor', 'metrics', '--metric', metrics, '--agg', agg,
                '--start-time', str(int(start_ms)
                                    ), '--end-time', str(int(end_ms)),
                '--step', str(int(step)), *self._base_args()]
        if model:
            args += ['--model', model]
        return bl_json(args, self.env, 180, 'bl monitor metrics')

    def errors_window(self, start_ms, end_ms, model: str | None = None) -> dict:
        """指定窗口的错误码分布：行只有 httpStatusCode / errorCode / callCount，模型维度只能靠 --model 限定。"""
        args = ['monitor', 'errors', *self._base_args(),
                '--start-time', str(int(start_ms)), '--end-time', str(int(end_ms))]
        if model:
            args += ['--model', model]
        return bl_json(args, self.env, 120, 'bl monitor errors')


# ---------- 小工具 ----------

def pct(a: float | int | None, b: float | int | None) -> float | None:
    return a / b * 100 if a is not None and b else None


def fmt_num(v: float | int | None) -> str:
    return '—' if v is None else f'{int(v):,}'


def fmt_pct(v: float | None, d: int = 1) -> str:
    return '—' if v is None else f'{v:.{d}f}%'


def norm_code(value) -> str:
    """平台会把无错误码返回成 None / "" / "null" / "None"，统一成「无错误码」。"""
    if value is None or str(value).strip().lower() in ('', 'null', 'none'):
        return '无错误码'
    return str(value).strip()


def sum_series(data: dict, metric: str) -> dict:
    series = data.get('series') or []
    out = defaultdict(float)
    for s in series:
        # bl 原始 JSON 用 metricName/aggMethod，看板归一化后用 metric/agg，两种都兼容
        if (s.get('metric') or s.get('metricName')) != metric:
            continue
        if (s.get('agg') or s.get('aggMethod')) != 'sum':
            continue
        for p in s.get('points', []):
            v = p.get('value') if p.get('value') is not None else p.get('v')
            if v is None:
                continue
            t = p.get('timestamp') or p.get('t')
            out[t] += float(v)
    return dict(out)


def rows_of(payload) -> list:
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict):
        data = payload.get('data') if isinstance(
            payload.get('data'), dict) else payload
        if isinstance(data.get('list'), list):
            return [r for r in data['list'] if isinstance(r, dict)]
        if isinstance(payload.get('list'), list):
            return [r for r in payload['list'] if isinstance(r, dict)]
    return []


def ms_local(ms) -> str:
    try:
        return datetime.fromtimestamp(float(ms) / 1000, CONSOLE_TZ).strftime('%m-%d %H:%M')
    except (TypeError, ValueError, OSError, OverflowError):
        return '—'


def clip(text, limit: int = 160) -> str:
    text = re.sub(r'\s+', ' ', str(text or '')).strip()
    return text if len(text) <= limit else text[:limit - 1] + '…'


def safe(notes: list[str], label: str, fn):
    """深挖是加分项：任一命令失败只降级为缺失项，不中断研判。"""
    try:
        return fn()
    except RuntimeError as exc:
        notes.append(f'{label}：{clip(exc, 120)}')
        return None


# ---------- 深挖：把「下一步该查什么」先查完 ----------

def collect_deep(client: BlClient, days: int, top_models: list[dict],
                 bad_models: list[dict], notes: list[str]) -> dict:
    deep = {'notes': notes, 'available': [], 'unavailable': notes}

    def grab(key, label, fn):
        value = safe(notes, label, fn)
        if value is None:
            return None
        deep[key] = value
        deep['available'].append(label)
        return value

    # 告警覆盖度与日志投递开关属于配置建议，不是本次实际发生的故障，不再取数，
    # 避免拖长巡检耗时也避免把建议项堆进报告。
    workspaces = grab('workspaces', '业务空间清单', client.workspaces)
    quota = grab('quota', '实时限流余量', lambda: client.quota_check(period=5))
    grab('quotaHistory', '限流配额变更历史', client.quota_history)
    free = grab('freeTier', '免费额度余额', client.free_tier)
    tp = grab('tokenPlan', 'Token Plan 用量', client.token_plan)

    # 账号级信息压缩成可直接引用的结论
    deep['workspaceNames'] = {
        str(w.get('workspaceId')): w.get('name')
        for w in rows_of(workspaces) if w.get('workspaceId')
    } if workspaces is not None else {}
    deep['quotaByModel'] = {
        str(q.get('model')): q for q in rows_of(quota) if q.get('model')
    } if quota is not None else {}
    deep['freeTierRisk'] = [
        f for f in rows_of(free)
        if (f.get('remainingPercent') is not None and float(f['remainingPercent']) <= 20)
        or (f.get('usagePercent') is not None and float(f['usagePercent']) >= 80)
    ][:6] if free is not None else []
    deep['tokenPlanPercent'] = None
    if isinstance(tp, dict) and tp.get('per1MonthPercentage') is not None:
        deep['tokenPlanPercent'] = float(tp['per1MonthPercentage']) * 100

    # 选模型下钻：调用量大 + 失败率高 + 失败次数多
    picked: list[str] = []
    for row in list(top_models)[:3] + list(bad_models)[:3]:
        name = str(row.get('model') or '')
        if name and name not in picked:
            picked.append(name)
    by_failed = sorted([m for m in top_models if int(m.get('callFailedCount') or 0) > 0],
                       key=lambda m: -int(m.get('callFailedCount') or 0))
    for row in by_failed[:2]:
        name = str(row.get('model') or '')
        if name and name not in picked:
            picked.append(name)
    picked = picked[:MAX_DRILL_MODELS]

    hours = min(max(int(days) * 24, 1), AUDIT_MAX_HOURS)
    drills: dict[str, dict] = {}
    for model in picked:
        drills[model] = drill_model(client, model, days, hours, notes)
    deep['models'] = drills
    return deep


def drill_model(client: BlClient, model: str, days: int, hours: int, notes: list[str]) -> dict:
    """单模型下钻：错误码构成 → 429 峰值时段 → 审计日志真实报错 → 目录/文档。"""
    out: dict = {'model': model, 'errors': [], 'audit': {}, 'catalog': None}
    errs = safe(notes, f'{model} 错误码',
                lambda: client.monitor_errors(days, model))
    rows = rows_of(errs)
    out['errors'] = rows
    n429 = sum(int(r.get('callCount') or 0)
               for r in rows if r.get('httpStatusCode') == 429)
    n5xx = sum(int(r.get('callCount') or 0)
               for r in rows if (r.get('httpStatusCode') or 0) >= 500)
    n4xx = sum(int(r.get('callCount') or 0) for r in rows
               if 400 <= int(r.get('httpStatusCode') or 0) < 500)

    # 429：定位到小时峰值，并把峰值换算成 RPM，便于与限额对比
    if n429:
        series = safe(notes, f'{model} 429 时序', lambda: client.monitor_metrics(
            'model_call_429_count,model_call_count', days, 3600, model))
        if isinstance(series, dict):
            r429 = sum_series(series, 'model_call_429_count')
            calls = sum_series(series, 'model_call_count')
            if r429:
                peak_ts = max(r429, key=lambda k: r429[k])
                out['rate429'] = {
                    'peakAt': ms_local(peak_ts),
                    'peakCount': int(r429[peak_ts]),
                    'peakCalls': int(calls.get(peak_ts) or 0),
                    'peakRatio': pct(r429[peak_ts], calls.get(peak_ts)),
                    'peakRpm': round((calls.get(peak_ts) or 0) / 60, 1),
                    'totalCalls': int(sum(calls.values())),
                }

    # 模型目录先查：输入模态决定报错里的 URL 到底是文件地址还是调用地址
    catalog = safe(notes, f'{model} 模型目录', lambda: client.model_search(model))
    if isinstance(catalog, dict):
        items = [i for i in (catalog.get('items') or [])
                 if isinstance(i, dict)]
        exact = next((i for i in items if i.get('model') == model), None)
        if exact:
            out['catalog'] = {
                'found': True,
                'docUrl': exact.get('docUrl'),
                'capabilities': exact.get('capabilities') or [],
                'modalities': exact.get('modalities'),
            }
        else:
            out['catalog'] = {'found': False, 'nearby': [
                i.get('model') for i in items[:3]]}
    modalities = (out.get('catalog') or {}).get('modalities')
    capabilities = (out.get('catalog') or {}).get('capabilities') or []

    # 审计日志：拿到真实报错文本、API Key、来源 IP、requestId
    audit: dict = {}
    if n4xx:
        payload = safe(notes, f'{model} 客户端错误审计日志',
                       lambda: client.audit_list(model, hours, 'CLIENT_ERROR'))
        rows = rows_of(payload)
        merged = _summarize_audit(rows)
        if merged:
            audit['client'] = merged
        # 429 和 400 同属 CLIENT_ERROR：单独切一份 429 的调用方，避免把 4xx 的来源算到限流头上
        if n429:
            throttled = _summarize_audit(rows, http_status=429)
            if throttled:
                audit['throttle'] = throttled
    if n5xx:
        payload = safe(notes, f'{model} 服务端错误审计日志',
                       lambda: client.audit_list(model, hours, 'SERVER_ERROR'))
        merged = _summarize_audit(rows_of(payload))
        if merged:
            audit['server'] = merged
    out['audit'] = audit
    # 协议（WS / HTTP+ASYNC）决定 400 无错误码时该往哪里查
    out['protocols'] = sorted({m.get('protocol') for scope in audit.values()
                               for m in (scope.get('messages') or []) if m.get('protocol')})
    protocol = out['protocols'][0] if len(out['protocols']) == 1 else ''

    # 失败请求采样：优先拿推理日志里的请求体/返回体，拿不到就只保留错误码与错误文本
    samples: list[dict] = []
    for status, hit in (('CLIENT_ERROR', n4xx), ('SERVER_ERROR', n5xx)):
        if not hit:
            continue
        payload = safe(notes, f'{model} {status} 请求采样',
                       lambda s=status: client.inference_list(model, hours, s, 3))
        got = _sample_rows(rows_of(payload), status, model=model, modalities=modalities,
                           capabilities=capabilities, protocol=protocol)
        samples.extend(_hydrate_samples(client, got, model, hours, modalities,
                                        capabilities, protocol, notes))
    # 429 的调用方只在审计日志里：贴到采样上，才能回答「哪个 Key/IP 在放量」
    if n429:
        caller = caller_text(audit.get('throttle') or {})
        if caller:
            for sample in samples:
                if int(sample.get('httpStatus') or 0) == 429:
                    sample['caller'] = caller
    out['samples'] = samples
    return out


def _hydrate_samples(client: BlClient, samples: list[dict], model: str, hours: int,
                     modalities, capabilities, protocol: str, notes: list[str]) -> list[dict]:
    """supportedInferenceLog=true 的采样再回捞一次正文；只有拿到请求体才能指到具体字段。"""
    out: list[dict] = []
    for sample in samples:
        rid = sample.get('requestId')
        if not sample.get('supportedInferenceLog') or not rid:
            out.append(sample)
            continue
        detail = safe(notes, f'{model} 请求详情 {str(rid)[:8]}',
                      lambda r=rid: client.inference_get(r, model, hours))
        out.append(_merge_detail(sample, detail, model,
                   modalities, capabilities, protocol))
    return out


def _merge_detail(sample: dict, detail, model: str, modalities, capabilities, protocol: str) -> dict:
    if not isinstance(detail, dict):
        return sample
    origin = detail.get('originLog') if isinstance(
        detail.get('originLog'), dict) else {}
    request_raw = _raw_text(detail.get('request') or origin.get('request'))
    response_raw = _excerpt(detail.get('response')
                            or origin.get('response'), 400)
    if not request_raw and not response_raw:
        return sample
    merged = dict(sample)
    merged['request'] = _excerpt(request_raw, 400)
    merged['response'] = response_raw
    merged['contentAvailable'] = True
    merged.update(_diagnose_param(_request_body(request_raw), merged.get('errorMessage') or '',
                                  merged.get('errorCode') or '', model=model,
                                  modalities=modalities, capabilities=capabilities,
                                  protocol=protocol, http_status=merged.get('httpStatus')))
    return merged


def _audit_status(row: dict) -> int | None:
    """审计行里的 HTTP 状态可能是数字，也可能是 originLog.status_code 字符串。"""
    origin = row.get('originLog') or {}
    try:
        return int(row.get('httpStatusCode') or origin.get('status_code'))
    except (TypeError, ValueError):
        return None


def _summarize_audit(rows: list, http_status: int | None = None) -> dict:
    """审计日志只抽样：必须带上样本量与时间窗，不能当全量结论。"""
    if http_status is not None:
        rows = [r for r in rows if _audit_status(r) == http_status]
    if not rows:
        return {}
    messages: dict = {}
    keys = Counter()
    ips = Counter()
    codes = Counter()
    first = last = None
    for row in rows:
        origin = row.get('originLog') or {}
        code = norm_code(origin.get('error_code') or row.get('errorCode'))
        message = clip(origin.get('error_message') or code, 200)
        bucket = messages.setdefault(message, {
            'message': message,
            'code': code,
            'count': 0,
            'apiKey': origin.get('apikey_id') or row.get('apikeyId'),
            'ip': origin.get('client_ip'),
            'requestId': row.get('modelRequestId') or origin.get('request_id'),
            'protocol': _protocol(origin.get('extras')),
            'lastAt': origin.get('start_time'),
        })
        bucket['count'] += 1
        keys[str(origin.get('apikey_id') or row.get('apikeyId') or '未标注')] += 1
        if origin.get('client_ip'):
            ips[str(origin['client_ip'])] += 1
        codes[code] += 1
        ts = row.get('startTime')
        if isinstance(ts, (int, float)):
            first = ts if first is None else min(first, ts)
            last = ts if last is None else max(last, ts)
    return {
        'sampleSize': len(rows),
        'messages': sorted(messages.values(), key=lambda m: -m['count'])[:5],
        'apiKeys': [{'id': k, 'count': v} for k, v in keys.most_common(3)],
        'clientIps': [{'ip': k, 'count': v} for k, v in ips.most_common(3)],
        'codes': [{'code': k, 'count': v} for k, v in codes.most_common(5)],
        'firstAt': ms_local(first) if first else None,
        'lastAt': ms_local(last) if last else None,
    }


def _protocol(extras) -> str | None:
    try:
        data = json.loads(extras) if isinstance(
            extras, str) else (extras or {})
        parts = [data.get('protocol'), data.get('sub_protocol')]
        return '/'.join([p for p in parts if p]) or None
    except ValueError:
        return None


# ---------- 失败请求采样：把请求体/返回体翻译成业务能看懂的“错在哪、怎么改” ----------

# (错误文本匹配, 参数名匹配, 问题说明, 改法, 从报错推断的参数名——拿不到请求体时用)
PARAM_RULES = [
    (r'throttl|too many requests|rate limit exceeded|allocated quota exceeded|insufficient_quota',
     r'(^|_)model$',
     '请求频率或 Token 用量超出当前模型配额',
     '按峰值 RPM/TPM 评估并按需提额；客户端做指数退避与削峰，长期高水位再评估 PTU',
     'QPM / TPM（限流配额）'),
    (r'duration', r'duration',
     '请求里指定了自定义时长，但该模型不支持自定义时长',
     '去掉 duration（或 parameters.duration），按文档支持的时长档位取值，留空走默认',
     'duration'),
    (r'input length|context length|maximum context|too long|exceed.*context',
     r'messages|input|prompt|text',
     '输入内容超过模型上下文长度',
     '截断/分段/摘要后再调用，或改用上下文更长的模型',
     'messages / input'),
    (r'max_tokens|max tokens',
     r'max_tokens|max_output_tokens',
     '输出长度超过该模型允许的上限',
     '把 max_tokens 调到模型上限以内，或改用支持更长输出的模型',
     'max_tokens'),
    (r'have no audio|no audio|audio.*(invalid|error|empty)',
     r'audio|audio_url|audio_data',
     '音频参数缺失或音频不可用',
     '确认文件上传成功、地址可访问，采样率/声道/格式符合模型要求，必要时先转码',
     'audio / audio_url'),
    (r'image.*(invalid|error|fail)|invalid.*image',
     r'image|image_url|images',
     '图片参数不合法',
     '检查图片格式/大小/URL 可访问性，必要时先压缩或转码',
     'image / image_url'),
    (r'model.*(not found|does not exist)|InvalidModel|ModelNotFound',
     r'^model$',
     '模型名或调用地域不对',
     '核对模型名称与调用地域；已下线模型按公告迁移到推荐模型',
     'model'),
    (r'api.?key|unauthorized|authentication',
     r'api_key|apikey|authorization',
     'API Key 无效或不属于当前业务空间',
     '换用正确业务空间的 API Key，确认 Key 未被删除或禁用',
     'api_key / Authorization'),
]

SENSITIVE_KEYS = re.compile(
    r'(api[_-]?key|authorization|token|secret|password)', re.I)
IMAGE_B64 = re.compile(r'data:image/[a-z]+;base64,[A-Za-z0-9+/=]{40,}', re.I)
LONG_B64 = re.compile(r'[A-Za-z0-9+/]{200,}={0,2}')

# 这些报错能直接定性：不是“参数不合法”，别再泛泛地让业务方逐个核对参数
NOT_ACTIVATED_RX = re.compile(
    r'not activated|please confirm that you have activated|产品.*未开通|模型.*未开通', re.I)
ASR_NO_WORDS_RX = re.compile(r'ASR_RESPONSE_HAVE_NO_WORDS', re.I)
NO_AUDIO_RX = re.compile(r'have no audio|no audio', re.I)
UNSUPPORTED_FORMAT_RX = re.compile(
    r'UNSUPPORTED_FORMAT|unsupported.?format', re.I)
ENDPOINT_URL_RX = re.compile(r'url error|check url|error[-_]url', re.I)
URL_RX = re.compile(
    r'url does not appear|wrong content-type of multimodal url|invalid url|invalid.*url', re.I)
URL_PARAM_RX = r'(^|_)(image|video|audio|file)?_?url$|^url$'


def _raw_text(value) -> str:
    if value is None:
        return ''
    text = value if isinstance(value, str) else json.dumps(
        value, ensure_ascii=False)
    text = text.strip()
    return '' if text in ('', 'None', 'null') else text


def _excerpt(value, limit: int = 400) -> str:
    """采样只做摘要：压缩空白、隐去长编码与敏感字段，避免把整段业务数据带进报告。"""
    text = _raw_text(value)
    if not text:
        return ''
    text = IMAGE_B64.sub('data:image/...;base64,<已省略>', text)
    text = LONG_B64.sub('<长编码内容已省略>', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text if len(text) <= limit else text[:limit - 1] + '…'


def _short_value(value) -> str:
    text = _raw_text(value) if not isinstance(
        value, (dict, list)) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 80 else text[:79] + '…'


def _request_body(value) -> dict:
    """推理日志的 request 是字符串；真实调用体一般在 body 下，兼容直接平铺。"""
    if isinstance(value, dict):
        obj = value
    else:
        obj = parse_first_json(_raw_text(value))
    if not isinstance(obj, dict):
        return {}
    body = obj.get('body')
    if isinstance(body, dict):
        return body
    return obj


def _find_params(body, pattern: str) -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    rx = re.compile(pattern, re.I)

    def walk(node, path: str):
        if isinstance(node, dict):
            for key, value in node.items():
                name = str(key)
                here = f'{path}.{name}' if path else name
                if rx.search(name):
                    hits.append((here, _short_value(value)))
                walk(value, here)
        elif isinstance(node, list):
            for index, value in enumerate(node[:2]):
                walk(value, f'{path}[{index}]')

    walk(body, '')
    return hits[:2]


def _endpoint_diagnosis(model: str, modalities, capabilities) -> dict:
    """平台原文 `url error, please check url！` 指调用端点与模型类型不匹配，不是文件地址错。"""
    inputs = {str(m).lower() for m in ((modalities or {}).get('input') or [])}
    multi = bool(inputs & {'image', 'video', 'audio'})
    if multi:
        kind = '、'.join(sorted(inputs & {'image', 'video', 'audio'})) or '多模态'
        return {
            'parameter': 'base_url / 调用端点（模型类型与接口不匹配）',
            'value': '',
            'issue': f'平台明确提示 url error：这是模型类型与调用端点不匹配，不是文件地址错；{model} 支持 {kind} 输入，属多模态模型',
            'fix': '多模态模型不能用纯文本接口：DashScope SDK 改 MultiModalConversation.call()，HTTP 改 multimodal-generation 端点（OpenAI 兼容模式确认 base_url 带 /compatible-mode/v1 且 messages 用 content 数组）；同时升级 DashScope SDK',
        }
    return {
        'parameter': 'base_url / 调用端点（模型类型与接口不匹配）',
        'value': '',
        'issue': '平台明确提示 url error：纯文本模型被用多模态接口调用，是调用端点错，不是文件地址错',
        'fix': '纯文本模型改回 Generation.call() / text-generation 端点，或 OpenAI 兼容的 /compatible-mode/v1/chat/completions',
    }


def _url_diagnosis(body: dict, model: str, modalities, capabilities) -> dict:
    """文件 URL 类报错：按模型输入模态锁定具体地址参数，不再给二选一的泛化提示。"""
    hits = _find_params(body, URL_PARAM_RX) if body else []
    if hits:
        path, value = hits[0]
        return {'parameter': path, 'value': value,
                'issue': '传入的地址不可用（公网不可访问、签名过期或未做 URL 编码）',
                'fix': f'直接请求 {path} 的当前值确认可访问；文件类地址改成公网可读、未过期的链接并做 URL 编码'}

    inputs = {str(m).lower() for m in ((modalities or {}).get('input') or [])}
    caps = {str(c).lower() for c in (capabilities or [])}
    realtime = any(
        'realtime' in c for c in caps) or 'realtime' in model.lower()
    if realtime:
        return {'parameter': 'base_url（WebSocket 调用地址）', 'value': '',
                'issue': '报错指向调用地址；该模型是 WebSocket 实时接口，失配的应是建连地址（域名/路径/model 参数）',
                'fix': '按文档核对 WebSocket 地址：域名与地域一致、路径为实时接口路径、query 带上正确的 model；用官方示例代码对照建连 URL'}

    possible: list[tuple[str, str]] = []
    if inputs & {'audio', 'file'}:
        possible.append(('audio_url / file_urls', '音频/文件地址'))
    if 'video' in inputs:
        possible.append(('video_url', '视频地址'))
    if 'image' in inputs:
        possible.append(('image_url', '图片地址'))
    if len(possible) == 1:
        param, label = possible[0]
        return {'parameter': f'{param}（{label}）', 'value': '',
                'issue': f'报错指向 URL；该模型输入是{label}，出错的应是这个文件地址而不是调用地址',
                'fix': '确认公网可读、签名未过期、已做 URL 编码，格式与大小符合文档'}
    if possible:
        params = ' / '.join(p for p, _ in possible)
        return {'parameter': f'{params}', 'value': '',
                'issue': f'报错指向文件 URL；该模型同时支持 {"、".join(l for _, l in possible)}，这次没有请求正文，无法判断本次带的是哪个',
                'fix': '逐个确认公网可读、签名未过期、已做 URL 编码；开启推理日志后重跑可自动定位是哪一个'}
    if inputs and inputs <= {'text'}:
        return {'parameter': 'base_url（调用地址）', 'value': '',
                'issue': '报错指向调用地址；该模型只接收文本，没有文件 URL 参数',
                'fix': '核对兼容模式是否带 /compatible-mode/v1、域名与地域是否正确'}
    return {'parameter': '请求体里的文件 URL 字段', 'value': '',
            'issue': '报错指向文件 URL，但模型输入模态未知，需请求体才能定位到具体字段',
            'fix': '按模型文档核对 image_url / video_url / audio_url / file_urls 中实际使用的地址；开启推理日志后重跑可自动定位'}


def _throttle_diagnosis(text: str) -> dict:
    """429 的定性：平台在配额/频率层就拦掉了，请求没进模型服务，不能按「参数不对」给建议。"""
    quota = re.search(
        r'exhausted|insufficient_quota|allocated.?quota|quota.?exceed|额度|配额已用尽', text, re.I)
    overload = re.search(
        r'serviceoverloaded|overloaded|rate.?limit|limit_requests|aborted|超频|过载', text, re.I)
    if quota and not overload:
        return {'parameter': '', 'value': '',
                'issue': 'HTTP 429：额度/TPM 已用尽（额度类限流），请求未进入模型服务',
                'fix': '先用 quota check 核对 QPM/TPM 余量与近 5 分钟用量；按峰值上浮 30% 申请提额或切 PTU，同时保留指数退避'}
    if overload and not quota:
        return {'parameter': '', 'value': '',
                'issue': 'HTTP 429：瞬时过载/超频（服务端过载类限流），请求未进入模型服务',
                'fix': '客户端改为指数退避+随机抖动（1s→2s→4s，最多 3 次）并给单实例并发设上限，再评估是否提额'}
    return {'parameter': '', 'value': '',
            'issue': 'HTTP 429：被限流拦截，平台未返回错误码，无法区分额度用尽与瞬时过载',
            'fix': '先退避重试并压低并发峰值；再用 quota check 的 QPM/TPM 余量判断是额度触顶还是超频'}


def _diagnose_param(body: dict, message: str, code: str, model: str = '',
                    modalities=None, capabilities=None, protocol: str = '',
                    http_status=None) -> dict:
    """错误文本 → 先定性（未开通/音频/格式/URL…），再定位参数与当前值；没有请求体时不要写成平台一律不留正文。"""
    text = f'{message} {code}'
    if NOT_ACTIVATED_RX.search(text):
        return {'parameter': '', 'value': '',
                'issue': '不是参数错误：平台明确提示该模型未开通',
                'fix': '到百炼控制台模型广场开通该模型（三方模型需单独开通）后重试，请求参数不用改'}
    if ASR_NO_WORDS_RX.search(text):
        return {'parameter': 'audio / file_urls', 'value': '',
                'issue': '音频里没有可识别的语音（静音、噪音、采样率/声道不匹配或格式不支持）',
                'fix': '先用播放器确认音频有人声；转成文档支持的格式与采样率（如 16kHz 单声道），静音片段先切掉再提交'}
    if NO_AUDIO_RX.search(text):
        return {'parameter': 'audio / audio_url / file_urls', 'value': '',
                'issue': '请求里没有可用的音频：字段名不对、文件没上传成功，或异步任务没取到结果',
                'fix': '按文档核对音频字段名与传参位置；确认文件地址可访问、异步任务完成后再取结果'}
    if UNSUPPORTED_FORMAT_RX.search(text):
        return {'parameter': 'audio / file_urls（音频格式）', 'value': '',
                'issue': '音频/文件格式不在该模型支持范围内',
                'fix': '按文档转成支持的格式与编码（常见为 pcm/wav/mp3、16kHz 单声道），转码后再提交'}
    if ENDPOINT_URL_RX.search(text):
        return _endpoint_diagnosis(model, modalities, capabilities)
    if URL_RX.search(text):
        return _url_diagnosis(body, model, modalities, capabilities)
    # 429 语义明确：不要落到下面「按错误码文档核对参数」的兜底上
    if int(http_status or 0) == 429:
        return _throttle_diagnosis(text)
    for pattern, param_rx, issue, fix, hint in PARAM_RULES:
        if not re.search(pattern, text, re.I):
            continue
        hits = _find_params(body, param_rx)
        if hits:
            path, value = hits[0]
            return {'parameter': path, 'value': value, 'issue': issue, 'fix': fix}
        # 拿不到请求体时按报错文本推断参数名，仍比只给错误码更可操作
        return {'parameter': hint, 'value': '', 'issue': issue, 'fix': fix}
    if body:
        keys = [k for k in body.keys() if not SENSITIVE_KEYS.search(str(k))][:6]
        return {'parameter': '', 'value': '', 'issue': '平台没有明确指出是哪个参数不合法',
                'fix': f'对照模型文档核对请求参数，本次请求带的顶层参数：{"、".join(keys) or "—"}'}
    if protocol.upper().startswith('WS'):
        return {'parameter': '', 'value': '',
                'issue': '平台只返回 400、没有错误码和报错文本（WebSocket 会话），平台侧无法再定位到具体字段',
                'fix': '用官方示例建立 WebSocket 连接，抓建连响应头与首个 error 事件，重点核对 URL 里的 model 参数、Authorization 头，以及 session.update 的事件字段'}
    return {'parameter': '', 'value': '', 'issue': '未能定位到具体出错参数，只能结合错误码与错误文本判断',
            'fix': '按错误码文档核对请求参数，必要时对照客户端侧日志排查'}


def _sample_rows(rows: list, status: str, model: str = '', modalities=None,
                 capabilities=None, protocol: str = '') -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        code = norm_code(row.get('errorCode'))
        message = _excerpt(row.get('errorMessage') or '', 240)
        key = f'{code}|{message}'
        if key in seen:
            continue
        seen.add(key)
        request_raw = _raw_text(row.get('request'))
        # 没有正文时不要拿错误文本冒充“返回体”，否则界面会把平台报错标成模型返回
        response_raw = _excerpt(row.get('response'), 400)
        diag = _diagnose_param(_request_body(request_raw), message, code, model=model,
                               modalities=modalities, capabilities=capabilities,
                               protocol=protocol, http_status=row.get('httpStatusCode'))
        out.append({
            'requestId': row.get('modelRequestId'),
            'httpStatus': row.get('httpStatusCode'),
            'errorCode': code,
            'errorMessage': message,
            'supportedInferenceLog': bool(row.get('supportedInferenceLog')),
            'contentAvailable': bool(request_raw or response_raw),
            'request': _excerpt(request_raw, 400),
            'response': response_raw,
            **diag,
        })
        if len(out) >= 3:
            break
    return out


def samples_for(deep: dict, code: str | None = None, match=None,
                models: set[str] | None = None) -> list[dict]:
    """按错误码/自定义条件取失败采样；按 requestId 去重后最多 3 条。"""
    out: list[dict] = []
    seen: set[str] = set()
    for model, drill in (deep.get('models') or {}).items():
        if models is not None and model not in models:
            continue
        for sample in drill.get('samples') or []:
            if code is not None and str(sample.get('errorCode')) != code:
                continue
            if match is not None and not match(sample):
                continue
            rid = str(sample.get('requestId') or '')
            if rid and rid in seen:
                continue
            seen.add(rid)
            out.append({'model': model, **sample})
            if len(out) >= 3:
                return out
    return out


def _sample_signal(sample: dict) -> int:
    """采样信息量：有正文 > 有明确错误码 > 有报错文本 > 只剩状态码（空壳）。"""
    if sample.get('contentAvailable'):
        return 3
    code = str(sample.get('errorCode') or '').strip()
    if code and code != '无错误码':
        return 2
    if str(sample.get('errorMessage') or '').strip():
        return 1
    return 0


def _diagnostic_samples(samples: list[dict], limit: int = 2) -> list[dict]:
    """诊断卡片用采样：有信息量的优先展示，无错误码/无正文的同类样本合并成一句说明。"""
    items = list(samples)
    if len(items) <= 1:
        return items
    best = max(_sample_signal(s) for s in items)
    if best == 0:
        first, rest = items[0], items[1:]
        models: list[str] = []
        for s in rest:
            name = str(s.get('model') or '')
            if name and name not in models:
                models.append(name)
        sep = '、'
        note = (f'同批另有 {len(rest)} 条同类采样'
                + (f'（{sep.join(models)}）' if models else '')
                + '同样没有错误码与请求正文，已合并')
        merged = dict(first)
        merged['issue'] = f'{first.get("issue") or ""}；{note}' if first.get(
            'issue') else note
        return [merged]
    kept = [s for s in items if _sample_signal(s) > 0]
    dropped = len(items) - len(kept)
    if dropped > 0:
        head = dict(kept[0])
        head['issue'] = f'{kept[0].get("issue") or ""}（同批另有 {dropped} 条无错误码/无正文的同类采样未展开）'
        kept[0] = head
    return kept[:limit]


def is_throttle_sample(sample: dict) -> bool:
    """429/限流类采样：用于 429 建议，别把 400/5xx 的样本混进来。"""
    if int(sample.get('httpStatus') or 0) == 429:
        return True
    return 'throttl' in str(sample.get('errorCode') or '').lower()


def is_server_error_sample(sample: dict) -> bool:
    return int(sample.get('httpStatus') or 0) >= 500


def sample_step(sample: dict) -> str:
    """一条采样 → 一句能读懂的排查线索（先定性，再给参数与平台原文）。"""
    at = f"（{sample['httpStatus']} {sample.get('errorCode') or '无错误码'}）" if sample.get(
        'httpStatus') else ''
    who = f"{sample['model']} " if sample.get('model') else ''
    head = f"{who}requestId {sample.get('requestId') or '—'}{at}"
    if sample.get('issue'):
        head += f"；{sample['issue']}"
    if sample.get('parameter') and sample.get('value'):
        head += f"，问题参数 {sample['parameter']} = {sample['value']}"
    elif sample.get('parameter'):
        head += f"，问题在 {sample['parameter']}"
    if sample.get('errorMessage'):
        head += f"\n     平台报错：{sample['errorMessage']}"
    if sample.get('request'):
        head += f"\n     请求：{sample['request']}"
    if sample.get('response'):
        head += f"\n     返回：{sample['response']}"
    if not sample.get('contentAvailable'):
        head += '\n     （这次没有请求/返回正文，只能确认错误码与错误文本）'
    return head


# ---------- 研判 ----------

CODE_FIXES = {
    'Arrearage': ('alert', '账户欠费，调用被拒', '立即充值并配置余额预警', 'errorCode'),
    'isv.OUT_OF_SERVICE': ('alert', '服务已停用', '检查账户欠费或服务开通状态', 'errorCode'),
    'AccessDenied': ('warning', '无权访问模型', '确认业务空间已授权该模型、API Key 归属空间正确；“未开通”的三方模型先完成开通', 'errorCode'),
    'InvalidParameter': ('warning', '请求参数不合法', '按失败采样里的报错文本改参数；“未开通”的三方模型先去开通', 'errorCode'),
    'DataInspectionFailed': ('warning', '内容安全拦截', '触发内容审核，业务侧做前置过滤', 'errorCode'),
    'FaceDetectionSuspect': ('warning', '人脸/图片内容审核未通过', '检查图片中的人脸/敏感内容，业务侧做前置过滤或换合规素材', 'errorCode'),
    'ASR_RESPONSE_HAVE_NO_WORDS': ('warning', '音频未识别出有效文字', '检查音频是否含有效语音、采样率/格式是否匹配模型要求，必要时先做静音切分', 'errorCode'),
    'CLIENT_ERROR': ('warning', '客户端请求错误', '升级/核对 SDK 版本与请求格式，检查网络与超时配置', 'errorCode'),
    'Throttling': ('warning', '限流/节流错误', '开启指数退避重试，必要时申请提升 QPM/TPM 配额', 'rateLimit'),
    'Throttling.Aborted': ('warning', '请求被限流中断', '开启指数退避重试，降低并发峰值；持续出现则申请提升 QPM 配额', 'rateLimit'),
    'limit_requests': ('warning', '请求频率超限', '开启指数退避重试+削峰填谷，必要时申请提升 QPM 配额', 'rateLimit'),
    'Throttling.ResourceExhausted': ('warning', '资源额度耗尽', '申请提升 QPM/TPM 配额或切换 PTU 计费', 'rateLimit'),
    'Throttling.ServiceOverloaded': ('warning', '服务端瞬时过载', '开启重试退避+削峰填谷，必要时提升 QPM 配额', 'rateLimit'),
    'NotFound': ('warning', '模型/接口不存在', '核对模型名是否拼写正确、是否已下线或尚未开通', 'deprecation'),
    'ModelNotFound': ('warning', '模型不存在', '核对模型名、region 与开通状态；已下线模型需迁移', 'deprecation'),
    'InvalidModel': ('warning', '模型不可用', '核对模型名、region 与开通状态；已下线模型需迁移', 'deprecation'),
    'ContextLengthExceeded': ('warning', '上下文长度超限', '缩短输入、启用上下文压缩或换长上下文模型', 'cache'),
    'MaxTokensExceeded': ('warning', '输出 Token 超限', '调小 max_tokens 或换上下文窗口更大的模型', 'models'),
    'Timeout': ('warning', '请求超时', '检查网络、增加超时阈值、做幂等重试', 'errorCode'),
    'ReadTimeout': ('warning', '读取响应超时', '检查网络、增加超时阈值、做幂等重试', 'errorCode'),
    'InternalError': ('warning', '平台内部错误', '做幂等重试；持续出现则切备选模型并联系阿里云', 'errorCode'),
    'ServiceUnavailable': ('warning', '服务暂不可用', '做幂等重试；持续出现则切备选模型', 'errorCode'),
    'AuthenticationFailed': ('warning', '认证失败', '核对 API Key、access_token 与空间归属', 'errorCode'),
    'InvalidApiKey': ('warning', 'API Key 无效', '核对 API Key 是否被删除、禁用或归属空间错误', 'errorCode'),
    'UserCheckFailed': ('warning', '用户校验失败', '核对账号状态、AK/SK 与空间权限', 'errorCode'),
    'InsufficientQuota': ('warning', '配额不足', '申请提升 QPM/TPM 配额或切换计费方式', 'rateLimit'),
    'BadRequest': ('warning', '请求格式错误', '核对请求体、参数类型与必填字段', 'errorCode'),
}


# 审计日志里的真实报错文本 → 可直接落地的修法（比错误码更精确）
MESSAGE_HINTS = [
    (r'not activated|please confirm that you have activated',
     '该模型未开通：到百炼控制台模型广场开通后重试，请求参数不用改'),
    (r'url error|check url|error[-_]url',
     '调用端点不匹配：`url error` 指模型类型与接口不一致（多模态模型要用 MultiModalConversation.call() / multimodal-generation 端点），不是文件地址错，同时升级 DashScope SDK'),
    (r'url does not appear|wrong content-type of multimodal url|invalid url',
     '文件 URL 不合法：确认地址以 http(s):// 或 data: 开头、公网可访问、Content-Type 与文件格式一致'),
    (r'have no audio|no audio', '请求里没有可识别的音频：检查文件是否上传成功、异步任务是否取到结果、字段是否传到了正确参数'),
    (r'ASR_RESPONSE_HAVE_NO_WORDS', '音频里没识别出文字：确认音频含有效人声、采样率/声道/格式符合模型要求，必要时先做静音切分或转码'),
    (r'UNSUPPORTED_FORMAT', '音频/文件格式不支持：按文档转成支持的格式与采样率后再提交'),
    (r'input length|context length|maximum context', '输入长度超限：截断/分段，或换更长上下文模型'),
    (r'max_tokens|max tokens', '输出长度超限：调小 max_tokens'),
    (r'DataInspectionFailed', '输出内容被审核拦截：业务侧做输出过滤/改写提示词，不要只改输入'),
    (r'model not found|does not exist', '模型名或地域不对：到百炼模型列表核对准确模型名与调用地域'),
    (r'permission|denied|unauthorized', '权限问题：核对 API Key 是否属于当前业务空间，模型是否已授权'),
    (r'rate limit|throttl', '触发限流：见 429 建议，先退避再评估提额'),
    (r'invalid api.?key|api key', 'API Key 无效：核对该 Key 是否被删除/禁用，或与 base_url 不匹配'),
]


def message_hint(message: str) -> str:
    text = str(message or '')
    for pattern, hint in MESSAGE_HINTS:
        if re.search(pattern, text, re.I):
            return hint
    return ''


def model_drill(deep: dict, model: str) -> dict:
    return ((deep.get('models') or {}).get(model)) or {}


CAUSE_META = {
    'model_name': ('模型名/地域不对', '业务研发（调用方）'),
    'not_activated': ('未开通', '业务研发（调用方）'),
    'permission': ('权限/API Key 不对', '业务研发（调用方）'),
    'arrearage': ('欠费/服务停用', '账号管理员/财务'),
    'audio': ('音频内容或格式不合格', '业务研发（调用方）'),
    'format': ('文件格式不支持', '业务研发（调用方）'),
    'param': ('请求参数不符', '业务研发（调用方）'),
    'throttle': ('限流/配额不足', '业务研发（调用方）+ 平台运维'),
    'server': ('平台侧异常', '阿里云技术支持'),
    'no_detail': ('平台无错误明细', '业务研发（调用方）'),
}


def _model_messages(drill: dict) -> list[str]:
    out: list[str] = []
    for scope in (drill.get('audit') or {}).values():
        for msg in (scope.get('messages') or []):
            text = str(msg.get('message') or '').strip()
            if text and text != '无错误码':
                out.append(text)
    return out


def _messages_for_code(drill: dict, code: str) -> list[str]:
    """只取该错误码对应的报错原文，避免把别的错误码的语义算到这条建议头上。"""
    out: list[str] = []
    for scope in (drill.get('audit') or {}).values():
        for msg in (scope.get('messages') or []):
            if norm_code(msg.get('code')) != code:
                continue
            text = str(msg.get('message') or '').strip()
            if text and text != '无错误码':
                out.append(text)
    return out


def _first_match(rx: re.Pattern, texts: list[str]) -> str:
    for text in texts:
        if rx.search(text):
            return text
    return ''


def _code_basis(codes: Counter, *names: str) -> str:
    picked = [(c, codes[c]) for c in names if codes.get(c)
              ] if names else codes.most_common(3)
    return '、'.join(f'{c} ×{n}' for c, n in picked)


def classify_cause(drill: dict, focus_code: str | None = None) -> dict:
    """按错误码构成与平台报错原文给失败模型定性：未开通 / 参数不符 / 音频 / 无明细…

    focus_code 用于「某个错误码」的专项建议：只看这个错误码的构成与报错原文，
    否则会把模型整体的高频原因（如限流）错挂到内容安全这类具体错误码上。
    """
    focus = norm_code(focus_code) if focus_code is not None else ''
    catalog = drill.get('catalog') or {}
    codes = Counter()
    for row in drill.get('errors') or []:
        code = norm_code(row.get('errorCode'))
        if focus and code != focus:
            continue
        codes[code] += int(row.get('callCount') or 0)
    messages = _messages_for_code(
        drill, focus) if focus else _model_messages(drill)
    blob = ' '.join(messages)
    protocols = [p for p in (drill.get('protocols') or []) if p]
    proto = protocols[0] if len(protocols) == 1 else ''
    samples = [s for s in drill.get('samples') or []
               if not focus or norm_code(s.get('errorCode')) == focus]

    param_sample = next((s for s in samples if s.get(
        'parameter') or s.get('issue')), None)
    param_basis = ''
    if param_sample:
        bits = [str(param_sample['issue'])
                ] if param_sample.get('issue') else []
        if param_sample.get('parameter'):
            bits.append(f'问题参数 {param_sample["parameter"]}'
                        + (f'={param_sample["value"]}' if param_sample.get('value') else ''))
        param_basis = '；'.join(bits)

    # 主因按占比最大的错误码判断：个别格式错误不能盖过占多数的“无明细 400”
    top_code = (codes.most_common(1) or [('无错误码', 0)])[0][0]

    def result(kind: str, basis: str, action: str) -> dict:
        label, owner = CAUSE_META[kind]
        gap = codes.get('无错误码') or 0
        if gap and kind != 'no_detail':
            basis += ('；' if basis else '') + f'另有 {gap} 次 400 无错误码'
        return {'kind': kind, 'label': label, 'owner': owner,
                'basis': clip(basis, 140), 'action': action}

    if catalog.get('found') is False:
        near = '、'.join(catalog.get('nearby') or [])
        return result('model_name',
                      '模型目录查不到该模型名' + (f'（最接近：{near}）' if near else ''),
                      '核对模型名与调用地域；已下线的迁移到目录中的在售版本')

    if codes.get('Arrearage') or codes.get('isv.OUT_OF_SERVICE'):
        return result('arrearage', _code_basis(codes, 'Arrearage', 'isv.OUT_OF_SERVICE'),
                      '充值并配置余额预警，恢复后重试')

    msg = _first_match(NOT_ACTIVATED_RX, messages)
    if msg:
        return result('not_activated',
                      f'平台原文 {clip(msg, 64)}（{_code_basis(codes, "InvalidParameter") or "未标注错误码"}）',
                      '到控制台模型广场开通该模型后重试，请求参数不用改')

    if (codes.get('AccessDenied') or codes.get('AuthenticationFailed')
            or codes.get('InvalidApiKey') or codes.get('UserCheckFailed')):
        return result('permission',
                      _code_basis(codes, 'AccessDenied', 'AuthenticationFailed',
                                  'InvalidApiKey', 'UserCheckFailed'),
                      '换用归属该业务空间且已授权的 API Key，并确认模型已授权')

    if top_code == 'ASR_RESPONSE_HAVE_NO_WORDS' or (
            NO_AUDIO_RX.search(blob) and top_code in ('CLIENT_ERROR', 'ASR_RESPONSE_HAVE_NO_WORDS')):
        basis = _code_basis(
            codes, 'ASR_RESPONSE_HAVE_NO_WORDS', 'CLIENT_ERROR')
        return result('audio', basis or '音频无可识别语音或未带音频',
                      '确认音频有人声，转成文档要求的格式与采样率后重试')

    if top_code == 'UNSUPPORTED_FORMAT':
        return result('format', _code_basis(codes, 'UNSUPPORTED_FORMAT'),
                      '按文档转成支持的音频/文件格式后重试')

    # 429/5xx 也要按 focus 过滤，否则某个内容安全错误码会被模型整体的限流高峰带偏
    err_rows = [r for r in drill.get('errors') or []
                if not focus or norm_code(r.get('errorCode')) == focus]

    if any(int(r.get('httpStatusCode') or 0) == 429 for r in err_rows):
        return result('throttle', _code_basis(codes), '加指数退避并评估提额')

    if any(int(r.get('httpStatusCode') or 0) >= 500 for r in err_rows):
        return result('server', _code_basis(codes),
                      '加幂等重试，持续则切备用模型并带 requestId 提工单')

    if top_code in ('InvalidModel', 'ModelNotFound', 'NotFound'):
        return result('model_name', _code_basis(codes, 'InvalidModel', 'ModelNotFound', 'NotFound'),
                      '核对模型名与调用地域；已下线的迁移到在售版本')

    if top_code in ('InvalidParameter', 'BadRequest'):
        basis = _code_basis(codes, 'InvalidParameter', 'BadRequest')
        detail = param_basis or (
            f'平台原文：{clip(messages[0], 80)}' if messages else '平台未给出具体字段')
        return result('param', (basis + '；' if basis else '') + detail,
                      '按平台指出的字段改完后重放同一批请求验证')

    if focus and focus not in ('无错误码', 'CLIENT_ERROR'):
        # 内容安全、任务失败等有明确语义的错误码：交给 CODE_FIXES 处理，不要套用“无明细”定性
        return {'kind': 'code', 'label': '', 'owner': '', 'basis': '', 'action': ''}

    if proto.upper().startswith('WS'):
        action = '用官方示例重连，抓建连响应头与首个 error；重点核对 URL 里的 model 参数与鉴权头'
    elif 'ASYNC' in proto.upper():
        action = '查异步任务创建参数与结果（taskUuid），确认音频/文件地址可访问、格式符合文档'
    else:
        action = '按出错时段对齐客户端日志：查空请求体、连接被重置、SDK 超时与重试逻辑'
    basis = _code_basis(codes, '无错误码') or '平台只返回 400，无错误码'
    if param_basis:
        basis += f'；{param_basis}'
    return result('no_detail', basis, action)


def audit_message_for(drill: dict, code: str) -> dict | None:
    """在该模型的审计抽样里找同一错误码的真实报错文本。"""
    for scope in ('client', 'server'):
        audit = (drill.get('audit') or {}).get(scope) or {}
        for msg in audit.get('messages') or []:
            if msg.get('code') == code:
                return msg
    return None


def model_hint(drill: dict, focus_code: str | None = None) -> tuple[str, list[dict]]:
    """模型是否在售 + 该模型当前失败的真实定性（未开通 / 参数 / 音频 / 无明细…）。"""
    catalog = drill.get('catalog') or {}
    links: list[dict] = []
    if catalog.get('docUrl'):
        links.append({'title': f"{drill.get('model')} 调用文档",
                     'url': catalog['docUrl']})
    cause = classify_cause(drill, focus_code=focus_code)
    if catalog.get('found') is False:
        return f"该模型名在百炼模型目录中不存在，{cause['basis']}", links + [doc('模型下线机制说明', 'deprecation')]
    if not cause.get('label'):
        return '', links
    return f"{cause['label']}：{cause['basis']}", links


def caller_text(audit: dict) -> str:
    """把审计抽样的来源 Key / 客户端 IP 说成“该找谁”，用于业务侧定位异常调用方。"""
    parts = []
    keys = audit.get('apiKeys') or []
    ips = audit.get('clientIps') or []
    if keys:
        parts.append(
            'API Key ' + '、'.join(f'{k.get("id")}（{k.get("count")} 次）' for k in keys[:2]))
    if ips:
        parts.append(
            '客户端 IP ' + '、'.join(f'{i.get("ip")}（{i.get("count")} 次）' for i in ips[:2]))
    return '；'.join(parts)


def audit_window(audit: dict) -> str:
    if audit.get('firstAt') and audit.get('lastAt'):
        return f'{audit["firstAt"]} ~ {audit["lastAt"]}'
    return ''


def doc_step(links: list[dict]) -> str:
    """文档必须落在执行建议里，而不是单独一节。"""
    items = [
        f'{l.get("title")} {l.get("url")}' for l in links[:2] if l.get('url')]
    return '参考文档：' + '；'.join(items) if items else ''


STEP_MAX_CHARS = 220


def compact_step(text: str) -> str:
    """一条建议压成单行；超长时在分句边界截断，避免整段铺陈堆在页面上。"""
    text = ' '.join(str(text).split())
    if len(text) <= STEP_MAX_CHARS:
        return text
    head = text[:STEP_MAX_CHARS]
    cut = max(head.rfind('；'), head.rfind('。'), head.rfind('，'))
    return (head[:cut] if cut >= 40 else head[:STEP_MAX_CHARS - 1]).rstrip('，；。') + '…'


def business_steps(window: str, caller: str, findings: list[str], fixes: list[str],
                   verify: str, links: list[dict]) -> list[str]:
    """客户视角执行步骤：范围、调用方、具体问题、改法、验证、参考文档，一句一步。"""
    steps: list[str] = []
    if window:
        steps.append(f'排查范围：{window}')
    if caller:
        steps.append(f'调用方：{caller}，找对应业务负责人确认是否仍在使用')
    steps.extend(findings)
    steps.extend(fixes)
    if verify:
        steps.append(verify)
    result = [compact_step(step) for step in steps if step]
    # 文档链接不能截断，否则客户点不开；长度由 links[:2] 控制。
    line = doc_step(links)
    if line:
        result.append(line)
    return result


# ---------- 风险巡检项取数：当期窗口 vs 基线窗口 ----------

# 逐模型取数的模型上限：超过后按调用量取前 N 个，其余只参与全局结论。
RISK_MAX_MODELS = 20
# 当前窗口请求数低于该值只评估流量风险，规避小样本噪音（文档口径）。
RISK_SMALL_TRAFFIC = 100
# 延迟分位与缓存的粗筛门槛：平均耗时没到这根线就不拉分位数，省掉每模型 6 次调用。
RISK_LATENCY_PROBE_MS = 800
RISK_TTFT_PROBE_MS = 1500
# 缓存命中率同比下降只在输入 Token 规模足够大时评估（文档口径：10 亿/天）。
RISK_CACHE_INPUT_TOKENS = 1e9
RISK_SUM_METRICS = ','.join([
    'model_call_count', 'model_call_failed_count', 'model_call_4xx_count',
    'model_call_5xx_count', 'model_call_429_count',
    'model_call_data_inspection_failed_count', 'model_usage',
])
RISK_AVG_METRICS = ','.join([
    'model_call_duration', 'model_first_token_duration',
    'model_generation_duration_per_token', 'model_cache_hit_percent',
])
RISK_P99_METRICS = 'model_call_duration,model_first_token_duration'
# 逐模型取数的并发上限：bl console 网关对突发调用会限流，4 路是实测风险较低的水位。
RISK_CONCURRENCY = 4

# 指标小时桶缓存：历史窗口只拉一次，基线窗口在下一轮巡检时基本整段命中。
METRIC_CACHE_VERSION = 1
METRIC_CACHE_FILE = 'stability-metrics-cache.json'
# 保留 7 天：当轮当期/基线之外还能兜住隔天重跑。
METRIC_CACHE_KEEP_MS = 7 * 86400000
_METRIC_CACHE: dict = {'version': METRIC_CACHE_VERSION, 'series': {}}
_METRIC_CACHE_PATH: Path | None = None
_METRIC_CACHE_DIRTY = False


def open_metric_cache(directory: Path | None) -> None:
    global _METRIC_CACHE, _METRIC_CACHE_PATH, _METRIC_CACHE_DIRTY
    _METRIC_CACHE_PATH = (Path(directory) / METRIC_CACHE_FILE) if directory else None
    _METRIC_CACHE = {'version': METRIC_CACHE_VERSION, 'series': {}}
    _METRIC_CACHE_DIRTY = False
    if _METRIC_CACHE_PATH is None:
        return
    try:
        raw = json.loads(_METRIC_CACHE_PATH.read_text('utf-8'))
    except (OSError, ValueError):
        # 首次运行或缓存文件损坏：从空缓存开始，不影响研判
        return
    if (isinstance(raw, dict) and raw.get('version') == METRIC_CACHE_VERSION
            and isinstance(raw.get('series'), dict)):
        _METRIC_CACHE = raw


def _prune_metric_cache() -> None:
    """只留最近 7 天的小时桶，避免缓存文件随巡检次数无限增长。"""
    keep_from = int(time.time() * 1000) - METRIC_CACHE_KEEP_MS
    series = _METRIC_CACHE['series']
    for key in list(series):
        entry = series[key] if isinstance(series.get(key), dict) else {}
        points = entry.get('points') if isinstance(entry.get('points'), dict) else {}
        kept = {ts: value for ts, value in points.items() if int(float(ts)) >= keep_from}
        if kept:
            series[key] = {'labels': entry.get('labels') or {}, 'points': kept}
        else:
            series.pop(key, None)


def flush_metric_cache() -> None:
    global _METRIC_CACHE_DIRTY
    if not _METRIC_CACHE_DIRTY or _METRIC_CACHE_PATH is None:
        return
    _prune_metric_cache()
    try:
        _METRIC_CACHE_PATH.write_text(json.dumps(_METRIC_CACHE), 'utf-8')
        _METRIC_CACHE_DIRTY = False
    except OSError:
        # 缓存写失败只影响下次取数速度，不能影响本次研判
        pass


def _cache_id(value) -> str:
    if value is None or value == '':
        return '-'
    return str(value)


def _metric_cache_prefix(scope, metric: str, agg: str, model) -> str:
    return '|'.join([_cache_id(scope), metric, agg, _cache_id(model)]) + '|'


def _metric_cache_key(scope, metric: str, agg: str, model, labels) -> str:
    """缓存键：同一指标可能按 labels（如 usage_type）拆多条 series，必须带上 labels。"""
    label_key = '&'.join(f'{key}={labels[key]}' for key in sorted(labels or {}))
    return f'{_metric_cache_prefix(scope, metric, agg, model)}{label_key or "-"}'


def _metric_cache_keys(scope, metric: str, agg: str, model) -> list[str]:
    prefix = _metric_cache_prefix(scope, metric, agg, model)
    return [key for key in _METRIC_CACHE['series'] if key.startswith(prefix)]


def _bucket_times(start_ms: int, end_ms: int, step_ms: int) -> list[int]:
    """窗口内的小时桶起点；调用方保证 start/end 已按 step 对齐。"""
    out = []
    current = start_ms
    while current < end_ms:
        out.append(current)
        current += step_ms
    return out


def _store_metric_series(scope, agg: str, model, payload, settled_before: int,
                         step_ms: int) -> None:
    """把回源结果写进缓存：只固化已结算的桶，未结束的小时桶留给下次回源。"""
    global _METRIC_CACHE_DIRTY
    series_list = payload.get('series') if isinstance(payload, dict) else None
    for series in series_list or []:
        if not isinstance(series, dict):
            continue
        metric = str(series.get('metric') or series.get('metricName') or '')
        if not metric:
            continue
        labels = series.get('labels') if isinstance(series.get('labels'), dict) else {}
        key = _metric_cache_key(scope, metric, agg, model, labels)
        entry = _METRIC_CACHE['series'].get(key)
        if not isinstance(entry, dict):
            entry = {'labels': labels, 'points': {}}
        points = entry.get('points') if isinstance(entry.get('points'), dict) else {}
        for point in series.get('points') or []:
            if not isinstance(point, dict):
                continue
            value = point.get('value', point.get('v'))
            if value is None:
                continue
            try:
                ts = int(float(point.get('timestamp', point.get('t'))))
            except (TypeError, ValueError):
                continue
            if ts + step_ms > settled_before:
                continue
            points[str(ts)] = float(value)
        _METRIC_CACHE['series'][key] = {'labels': labels, 'points': points}
        _METRIC_CACHE_DIRTY = True


def _compose_cached_window(scope, metric_list: list[str], agg: str, model,
                           start_ms: int, end_ms: int, step_ms: int) -> dict:
    """用缓存合成一个窗口的 payload，结构与 bl monitor metrics 的输出一致。"""
    buckets = _bucket_times(start_ms, end_ms, step_ms)
    series = []
    for metric in metric_list:
        for key in _metric_cache_keys(scope, metric, agg, model):
            entry = _METRIC_CACHE['series'].get(key) or {}
            points_map = entry.get('points') if isinstance(entry.get('points'), dict) else {}
            points = [{'timestamp': t, 'value': points_map[str(t)]}
                      for t in buckets if str(t) in points_map]
            if points:
                series.append({'metricName': metric, 'aggMethod': agg,
                               'labels': entry.get('labels') or {}, 'points': points})
    return {'series': series}


def metrics_windows_cached(client: BlClient, metrics: str, agg: str, model,
                           ranges: list[dict], step: int) -> list[dict]:
    """一次取多个窗口的时序指标：本地已结算的小时桶直接复用，只向后端补拉缺口。

    基线窗口（紧邻当前窗口的等长窗口）在下一轮巡检时基本整段命中，
    调用量从「每窗口一次」降到「每轮一次」。
    """
    metric_list = [item.strip() for item in metrics.split(',') if item.strip()]
    scope = client.workspace_id
    step_ms = step * 1000
    # 当前小时桶还没结算，不能固化复用，否则半截数据会被当成终值
    settled_before = (int(time.time() * 1000) // step_ms) * step_ms
    missing_from = None
    for metric in metric_list:
        keys = _metric_cache_keys(scope, metric, agg, model)
        for window in ranges:
            for t in _bucket_times(window['start'], window['end'], step_ms):
                cached = bool(keys) and any(
                    str(t) in (_METRIC_CACHE['series'][key].get('points') or {}) for key in keys)
                if not cached or t + step_ms > settled_before:
                    missing_from = t if missing_from is None else min(missing_from, t)
    end_ms = max(window['end'] for window in ranges)
    if missing_from is not None:
        payload = client.metrics_window(metrics, agg, model, missing_from, end_ms, step)
        _store_metric_series(scope, agg, model, payload, settled_before, step_ms)
    return [_compose_cached_window(scope, metric_list, agg, model,
                                   window['start'], window['end'], step_ms)
            for window in ranges]



def _series_points(data, metric: str, agg: str, labels: dict | None = None) -> list[dict]:
    """取某指标某聚合方式下的点；labels 过滤用于 model_usage 的 total/input/output 拆分。"""
    out = []
    series = (data or {}).get('series') or [] if isinstance(data, dict) else []
    for s in series:
        if not isinstance(s, dict):
            continue
        if str(s.get('metric') or s.get('metricName')) != metric:
            continue
        if str(s.get('agg') or s.get('aggMethod')) != agg:
            continue
        if labels:
            actual = s.get('labels') or {}
            if not all(str(actual.get(k)) == v for k, v in labels.items()):
                continue
        for p in s.get('points') or []:
            if not isinstance(p, dict):
                continue
            v = p.get('value') if p.get('value') is not None else p.get('v')
            if v is None:
                continue
            out.append({'t': p.get('timestamp', p.get('t')), 'v': float(v)})
    return out


def _sum_points(points: list[dict]) -> float:
    return sum(p['v'] for p in points)


def _max_points(points: list[dict]):
    if not points:
        return None
    return max(p['v'] for p in points)


def _mean_non_zero(points: list[dict]):
    """延迟类 0 值代表该时段没有数据，直接平均会被大量 0 拉低，因此只对非 0 点取均值。"""
    used = [p for p in points if p['v'] > 0]
    if not used:
        return None
    return sum(p['v'] for p in used) / len(used)


def _mean_points(points: list[dict]):
    if not points:
        return None
    return sum(p['v'] for p in points) / len(points)


def _usage_total(data):
    """model_usage 会按 usage_type 拆成 total/input/output 三条 series，优先用 total 避免重复累加。"""
    total = _series_points(data, 'model_usage', 'sum', {
                           'usage_type': 'total_tokens'})
    if total:
        return _sum_points(total)
    sec = _series_points(data, 'model_usage', 'sum', {
                         'usage_type': 'input_tokens'})
    out = _series_points(data, 'model_usage', 'sum', {
                         'usage_type': 'output_tokens'})
    if sec or out:
        return _sum_points(sec) + _sum_points(out)
    return None


def _usage_input(data):
    """输入 Token 单独取一份：缓存命中率的口径是「输入 Token 规模」而不是总 Token。"""
    points = _series_points(data, 'model_usage', 'sum', {
                            'usage_type': 'input_tokens'})
    return _sum_points(points) if points else None


def _error_rows_of(payload) -> list[dict]:
    return [{
        'http': row.get('httpStatusCode'),
        'code': norm_code(row.get('errorCode')),
        'count': int(float(row.get('callCount') or 0)),
    } for row in rows_of(payload)]


def _snapshot_of(sum_data, avg_data, p50_data, p99_data, error_rows, step) -> dict:
    """一个窗口内某模型的全部指标快照；缺失的指标留 None，判定时按「无数据不判」处理。"""
    calls = _sum_points(_series_points(
        sum_data, 'model_call_count', 'sum')) if sum_data else None
    failed = _sum_points(_series_points(
        sum_data, 'model_call_failed_count', 'sum')) if sum_data else None
    e4xx = _sum_points(_series_points(
        sum_data, 'model_call_4xx_count', 'sum')) if sum_data else None
    e5xx = _sum_points(_series_points(
        sum_data, 'model_call_5xx_count', 'sum')) if sum_data else None
    e429 = _sum_points(_series_points(
        sum_data, 'model_call_429_count', 'sum')) if sum_data else None
    blocked = (_sum_points(_series_points(sum_data, 'model_call_data_inspection_failed_count', 'sum'))
               if sum_data else None)
    tokens = _usage_total(sum_data) if sum_data else None
    input_tokens = _usage_input(sum_data) if sum_data else None
    call_points = _series_points(
        sum_data, 'model_call_count', 'sum') if sum_data else []
    usage_points = (_series_points(sum_data, 'model_usage', 'sum', {'usage_type': 'total_tokens'})
                    if sum_data else [])
    return {
        'calls': calls,
        'failed': failed,
        'e4xx': e4xx,
        'e5xx': e5xx,
        'e429': e429,
        'blocked': blocked,
        'tokens': tokens,
        'inputTokens': input_tokens,
        # 峰值折算到每分钟：step 3600 时除以 60，得到 RPM/TPM 峰值
        'peakCalls': _max_points(call_points),
        'peakTokens': _max_points(usage_points),
        'step': step or None,
        'avgCall': _mean_non_zero(_series_points(avg_data, 'model_call_duration', 'avg')) if avg_data else None,
        'ttftAvg': _mean_non_zero(_series_points(avg_data, 'model_first_token_duration', 'avg')) if avg_data else None,
        'tpot': _mean_non_zero(_series_points(avg_data, 'model_generation_duration_per_token', 'avg')) if avg_data else None,
        'cacheHit': _mean_points(_series_points(avg_data, 'model_cache_hit_percent', 'avg')) if avg_data else None,
        'p50': _mean_non_zero(_series_points(p50_data, 'model_call_duration', 'p50')) if p50_data else None,
        'p99': _mean_non_zero(_series_points(p99_data, 'model_call_duration', 'p99')) if p99_data else None,
        'ttftP99': _mean_non_zero(_series_points(p99_data, 'model_first_token_duration', 'p99')) if p99_data else None,
        'errors': error_rows or [],
    }


def collect_risk_metrics(client: BlClient, model_rows: list[dict], days: int, notes: list[str]) -> dict:
    """逐模型拉当期与基线窗口的指标。

    基线 = 紧邻当前窗口的等长窗口（近 1 天对比前一天），文档里所有「同比/环比」都按它算。
    窗口对齐到整点小时桶，历史桶落本地缓存：基线在下一次巡检时直接复用，不再多次拉取。
    延迟分位、错误码分布按需懒加载：只有平均耗时过粗筛线、或当期确有失败的模型才额外取数。
    """
    span = max(1, int(days)) * 86400000
    # 峰值必须按小时桶取：日桶会把日内峰值平均掉，RPM/TPM 余量就永远看不出告警
    step = 3600
    step_ms = step * 1000
    # 窗口对齐到整点：只有整点桶才能跨轮次复用，代价是边界最多前移不到 1 小时
    aligned_now = (int(time.time() * 1000) // step_ms) * step_ms
    cur = {'start': aligned_now - span, 'end': aligned_now}
    base = {'start': aligned_now - 2 * span, 'end': aligned_now - span}
    ranked = [row for row in model_rows
              if row.get('model') and int(float(row.get('callCount') or 0)) > 0]
    ranked.sort(key=lambda row: -int(float(row.get('callCount') or 0)))
    picked = ranked[:RISK_MAX_MODELS]
    skipped = [str(row.get('model')) for row in ranked[RISK_MAX_MODELS:]]
    failures = 0
    lock = threading.Lock()

    def grab(fn):
        nonlocal failures
        try:
            return fn()
        except Exception:
            with lock:
                failures += 1
            return None

    def windows_of(metrics: str, agg: str, model: str) -> list[dict]:
        # 当期与基线一次性取：缓存命中时 backend 只补缺口，两窗口不会各发一次请求
        return metrics_windows_cached(client, metrics, agg, model, [cur, base], step)

    def collect_one(row: dict) -> dict:
        model = str(row.get('model'))
        sums = grab(lambda: windows_of(RISK_SUM_METRICS, 'sum', model))
        entry = {
            'model': model,
            'cur': _snapshot_of(sums[0] if sums else None, None, None, None, None, step),
            'base': _snapshot_of(sums[1] if sums else None, None, None, None, None, step),
            'latencyProbed': False,
            'errorProbed': False,
        }
        avg_call = float(row.get('avgCallDuration') or 0)
        avg_ttft = float(row.get('avgFirstTokenDuration') or 0)
        calls = entry['cur']['calls']
        big_traffic = calls is not None and calls >= RISK_SMALL_TRAFFIC
        if big_traffic and (avg_call >= RISK_LATENCY_PROBE_MS or avg_ttft >= RISK_TTFT_PROBE_MS):
            entry['latencyProbed'] = True
            avg_pair = grab(lambda: windows_of(RISK_AVG_METRICS, 'avg', model))
            p50_pair = grab(lambda: windows_of('model_call_duration', 'p50', model))
            p99_pair = grab(lambda: windows_of(RISK_P99_METRICS, 'p99', model))
            entry['cur'] = _snapshot_of(
                sums[0] if sums else None,
                avg_pair[0] if avg_pair else None,
                p50_pair[0] if p50_pair else None,
                p99_pair[0] if p99_pair else None, None, step)
            entry['base'] = _snapshot_of(
                sums[1] if sums else None,
                avg_pair[1] if avg_pair else None,
                p50_pair[1] if p50_pair else None,
                p99_pair[1] if p99_pair else None, None, step)
        failed = entry['cur']['failed']
        if failed is not None and failed > 0:
            entry['errorProbed'] = True
            # 错误码是窗口级聚合，没有小时桶可复用，但当期与基线可以并发拉
            pairs = grab(lambda: [client.errors_window(cur['start'], cur['end'], model),
                                  client.errors_window(base['start'], base['end'], model)])
            entry['cur']['errors'] = _error_rows_of(pairs[0] if pairs else None)
            entry['base']['errors'] = _error_rows_of(pairs[1] if pairs else None)
        return entry

    with ThreadPoolExecutor(max_workers=RISK_CONCURRENCY) as pool:
        entries = list(pool.map(collect_one, picked))
    models = {entry['model']: entry for entry in entries if entry}
    if failures > 0:
        notes.append(f'风险指标取数：{failures} 次调用失败，相关判定已跳过')
    if skipped:
        notes.append(
            f'风险指标取数：仅覆盖调用量前 {RISK_MAX_MODELS} 个模型，未取数 {len(skipped)} 个')
    return {
        'window': {'days': max(1, int(days)), 'step': step, 'cur': cur, 'base': base},
        'models': models,
        'skipped': skipped,
    }


# ---------- 风险巡检项判定（对齐《风险巡检项定义》） ----------

def rate_of(part, total):
    """比率（百分数）：分子/分母任一缺失或分母为 0 时返回 None，判定按「无数据不判」处理。"""
    if part is None or total is None or not total:
        return None
    return float(part) / float(total) * 100


def ratio_of(cur, base):
    """环比倍数：基线缺失或为 0 时返回 None（不把 0→N 当成激增，避免新建模型被误报）。"""
    if cur is None or base is None or not base:
        return None
    return float(cur) / float(base)


def per_minute(peak, step):
    """峰值折算到每分钟：step 是秒，3600 时除以 60 得 RPM/TPM。"""
    if peak is None or not step:
        return None
    return peak / step * 60


def buffer_of(peak, limit):
    """剩余额度百分比：TPM/RPM 峰值容量额度不足 N% 就是它小于 N。

    `bl quota check` 对未设固定限额的模型（AutoTPM）返回 rpmLimit/tpmLimit = 0，
    此时余量无意义，返回 None 让规则不判定（文档口径：AutoTPM 豁免）。
    """
    if peak is None or limit is None or limit <= 0:
        return None
    return max(0.0, 100 - peak / limit * 100)


def rose_by(cur, base, threshold) -> bool:
    """上升是否超过 threshold%：基线缺失时视为不成立。"""
    if cur is None or base is None or base <= 0:
        return False
    return cur >= base * (1 + threshold / 100)


def errcode_changes(m: dict) -> list[dict]:
    """错误码异动：基线不存在的新错误码，或存量错误码数量激增。"""
    base_map = {f'{row["http"]}|{row["code"]}': row['count']
                for row in m['baseErrors']}
    changes = []
    for row in m['errors']:
        base = base_map.get(f'{row["http"]}|{row["code"]}') or 0
        is_5xx = row['http'] is not None and int(row['http']) >= 500
        # 触发底数：普通错误码取 100 次与总请求量 0.1% 的较大值，5xx 类固定 50 次
        floor = 50 if is_5xx else max(100, (m['calls'] or 0) * 0.001)
        if row['count'] < floor:
            continue
        if base == 0:
            changes.append({**row, 'base': base, 'kind': 'new'})
        elif row['count'] >= base * 3:
            changes.append({**row, 'base': base, 'kind': 'surge'})
    return changes


def is_quota_exhausted(code) -> bool:
    """429 里属于「配额/额度用尽」的错误码：与限流（瞬时过载）分开。"""
    return bool(re.search(r'Exhausted|quota|Allocated|Insufficient', str(code), re.I))


def quota_errors(m: dict) -> list[dict]:
    """配额类 429：错误码语义是额度用尽，而不是瞬时超限。"""
    return [e for e in m['errors'] if (e['http'] == 429 or e['http'] == '429') and is_quota_exhausted(e['code'])]


def cache_input_scale(m: dict):
    """缓存命中率的规模门槛用输入 Token；平台没拆出 input 时才回退到总 Token。"""
    return m['inputTokens'] if m.get('inputTokens') is not None else m['tokens']


def model_context(model: str, entry: dict, quota_by_model: dict, days: int) -> dict:
    """单模型判定上下文：把窗口快照 + 限额折算成规则直接可用的派生指标。"""
    cur = entry['cur']
    base = entry['base']
    calls = cur['calls']
    failed = cur['failed']
    quota = (quota_by_model or {}).get(model) or {}
    step = cur['step'] or None
    rpm_limit = quota.get('rpmLimit')
    tpm_limit = quota.get('tpmLimit')
    rpm_limit = None if rpm_limit is None else float(rpm_limit)
    tpm_limit = None if tpm_limit is None else float(tpm_limit)
    rpm_peak = per_minute(cur['peakCalls'], step)
    tpm_peak = per_minute(cur['peakTokens'], step)
    ctx = {
        'model': model,
        'days': days,
        'calls': calls,
        'failed': failed,
        'tokens': cur['tokens'],
        'inputTokens': cur['inputTokens'],
        'e4xx': cur['e4xx'],
        'e5xx': cur['e5xx'],
        'e429': cur['e429'],
        'blocked': cur['blocked'],
        'errors': cur['errors'],
        'baseErrors': base['errors'],
        'baseCalls': base['calls'],
        'baseTokens': base['tokens'],
        'baseInputTokens': base['inputTokens'],
        'baseE4xx': base['e4xx'],
        'baseR4xx': rate_of(base['e4xx'], base['calls']),
        'r4xx': rate_of(cur['e4xx'], calls),
        'r5xx': rate_of(cur['e5xx'], calls),
        'r429': rate_of(cur['e429'], calls),
        'rBlock': rate_of(cur['blocked'], calls),
        'p50': cur['p50'],
        'p99': cur['p99'],
        'ttftAvg': cur['ttftAvg'],
        'ttftP99': cur['ttftP99'],
        'tpot': cur['tpot'],
        'cacheHit': cur['cacheHit'],
        'baseP50': base['p50'],
        'baseP99': base['p99'],
        'baseTtftAvg': base['ttftAvg'],
        'baseTtftP99': base['ttftP99'],
        'baseTpot': base['tpot'],
        'baseCacheHit': base['cacheHit'],
        'rpmLimit': rpm_limit,
        'tpmLimit': tpm_limit,
        'rpmPeak': rpm_peak,
        'tpmPeak': tpm_peak,
        'rpmBuffer': buffer_of(rpm_peak, rpm_limit),
        'tpmBuffer': buffer_of(tpm_peak, tpm_limit),
        'small': calls is not None and calls < RISK_SMALL_TRAFFIC,
    }
    ctx['sr'] = None if calls is None or failed is None else (
        calls - failed) / calls * 100
    return ctx


# 文档定义的巡检项。等级：预警 → warning、严重 → alert（上层再映射成风险警告/重要警告）。
# P90 两条规则未纳入：bl monitor metrics 的分位聚合只有 p50/p95/p99，没有 p90 数据源。
# 标题里先写「实测现值」再写阈值，便于看板从标题提取指标值；模型名放在括号内，
# 归一化合并时模型名会被保留，避免不同模型的同名规则被合成一条。
RISK_RULES = [
    # ---- 异常风险 ----
    {
        'id': 'sr95', 'family': '成功率', 'category': '异常风险', 'level': 'warning',
        'short': '成功率低于95%',
        'hit': lambda m: m['sr'] is not None and m['sr'] < 95,
        'title': lambda m: f'单模型成功率 {fmt_pct(m["sr"], 2)} 低于95%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天调用 {fmt_num(m["calls"])} 次、失败 {fmt_num(m["failed"])} 次，'
                              f'成功率 {fmt_pct(m["sr"], 2)}，低于 95% 预警线。'),
        'findings': lambda m: [f'成功率 {fmt_pct(m["sr"], 2)}（{fmt_num(m["calls"])} 次调用中失败 {fmt_num(m["failed"])} 次）'],
        'fixes': lambda m: ['按失败错误码分桶处置：参数类改请求、权限类补授权、额度类提额，不要把全部失败当成同一类'],
        'verify': '验证：修复后成功率回到 95% 以上，并确认没有新的错误码冒出来。',
        'links': ['errorCode', 'usageMonitor'],
        'action': '按错误码逐类修复后复核成功率是否回到 95% 以上。',
    },
    {
        'id': 'sr85', 'family': '成功率', 'category': '异常风险', 'level': 'alert',
        'short': '成功率低于85%',
        'hit': lambda m: m['sr'] is not None and m['sr'] < 85,
        'title': lambda m: f'单模型成功率 {fmt_pct(m["sr"], 2)} 低于85%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天调用 {fmt_num(m["calls"])} 次、失败 {fmt_num(m["failed"])} 次，'
                              f'成功率 {fmt_pct(m["sr"], 2)}，已跌破 85% 严重线。'),
        'findings': lambda m: [f'成功率 {fmt_pct(m["sr"], 2)}（失败 {fmt_num(m["failed"])} 次）',
                               f'4xx {fmt_num(m["e4xx"])} 次、5xx {fmt_num(m["e5xx"])} 次、429 {fmt_num(m["e429"])} 次'],
        'fixes': lambda m: ['先按错误码定性再动手：未开通去开通、参数错改字段、额度不足提额，平台侧异常带 requestId 提工单'],
        'verify': '验证：修复后成功率回升到 95% 以上，再看 24 小时曲线是否稳定。',
        'links': ['errorCode', 'usageMonitor'],
        'action': '按错误码定性逐类修复，必要时切备用模型兜住业务。',
    },
    {
        'id': 'e5xx02', 'family': '5xx', 'category': '异常风险', 'level': 'warning',
        'short': '5xx 错误率高于0.2%',
        'hit': lambda m: m['r5xx'] is not None and m['r5xx'] > 0.2,
        'title': lambda m: f'单模型5xx错误率 {fmt_pct(m["r5xx"], 2)} 高于0.2%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天平台侧 5xx 共 {fmt_num(m["e5xx"])} 次，'
                              f'占调用量 {fmt_pct(m["r5xx"], 2)}，高于 0.2% 预警线。'),
        'findings': lambda m: [f'5xx {fmt_num(m["e5xx"])} 次，占 {fmt_num(m["calls"])} 次调用的 {fmt_pct(m["r5xx"], 2)}'],
        'fixes': lambda m: ['对 5xx 增加重试与降级；持续发生时提交工单并提供 request_id 与发生时间'],
        'verify': '验证：处置后 5xx 占比回落到 0.2% 以下。',
        'links': ['errorCode', 'monitoring'],
        'action': '对 5xx 增加重试与降级，持续发生则带 request_id 提工单。',
    },
    {
        'id': 'e5xx1', 'family': '5xx', 'category': '异常风险', 'level': 'alert',
        'short': '5xx 错误率高于1%',
        'hit': lambda m: m['r5xx'] is not None and m['r5xx'] > 1,
        'title': lambda m: f'单模型5xx错误率 {fmt_pct(m["r5xx"], 2)} 高于1%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天平台侧 5xx 共 {fmt_num(m["e5xx"])} 次，'
                              f'占调用量 {fmt_pct(m["r5xx"], 2)}，高于 1% 严重线。'),
        'findings': lambda m: [f'5xx {fmt_num(m["e5xx"])} 次，占 {fmt_pct(m["r5xx"], 2)}'],
        'fixes': lambda m: ['立即对 5xx 增加重试与降级，并带 request_id 与发生时间提交工单优先跟进'],
        'verify': '验证：5xx 占比回到 1% 以下，且业务侧兜底生效。',
        'links': ['errorCode', 'monitoring'],
        'action': '带 request_id 与发生时间提工单，同时开启重试与降级兜底。',
    },
    {
        'id': 'e4xx15', 'family': '4xx', 'category': '异常风险', 'level': 'warning',
        'short': '4xx 错误率高于2%且环比恶化1.5倍',
        'hit': lambda m: (m['r4xx'] is not None and m['r4xx'] > 2
                          and (ratio_of(m['e4xx'], m['baseE4xx']) or 0) >= 1.5
                          and (ratio_of(m['r4xx'], m['baseR4xx']) or 0) >= 1.5),
        'title': lambda m: f'单模型4xx错误率 {fmt_pct(m["r4xx"], 2)} 高于2%且环比恶化超1.5倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天客户侧 4xx 共 {fmt_num(m["e4xx"])} 次，占调用量 {fmt_pct(m["r4xx"], 2)}；'
                              f'错误率与错误次数均较基线（{fmt_pct(m["baseR4xx"], 2)}）恶化 1.5 倍以上。'),
        'findings': lambda m: [f'4xx {fmt_num(m["e4xx"])} 次，占 {fmt_pct(m["r4xx"], 2)}',
                               f'上一周期 4xx 占比 {fmt_pct(m["baseR4xx"], 2)}、{fmt_num(m["baseE4xx"])} 次'],
        'fixes': lambda m: ['对照错误码文档核对请求参数、模型开通状态与权限，重点看本轮新出现的错误码'],
        'verify': '验证：调整后 4xx 占比回到 2% 以下，且环比不再放大。',
        'links': ['errorCode', 'usageMonitor'],
        'action': '按错误码逐条核对请求参数与开通状态，优先处理新增错误码。',
    },
    {
        'id': 'errcode3', 'family': '错误码异动', 'category': '异常风险', 'level': 'warning',
        'short': '新增错误码或存量错误码激增3倍',
        'hit': lambda m: len(errcode_changes(m)) > 0,
        'title': lambda m: f'单模型错误码异动 {fmt_num((errcode_changes(m) or [{}])[0].get("count") or 0)} 次（{m["model"]} 新增或激增3倍）',
        'problem': lambda m: (f'近 {m["days"]} 天出现基线不存在的新错误码，或存量错误码数量较基线激增 3 倍以上：'
                              + '、'.join(f'{c["code"]}×{c["count"]}（基线 {c["base"]}）' for c in errcode_changes(m)[:3]) + '。'),
        'findings': lambda m: [f'{c["code"]} 是本轮新出现的错误码，共 {fmt_num(c["count"])} 次' if c['kind'] == 'new'
                               else f'{c["code"]} 由基线 {fmt_num(c["base"])} 次激增到 {fmt_num(c["count"])} 次'
                               for c in errcode_changes(m)[:3]],
        'fixes': lambda m: ['按错误码文档定位异动来源：本轮发版、配置变更或上游调用变化'],
        'verify': '验证：异动错误码回到基线水平或彻底消失。',
        'links': ['errorCode'],
        'action': '按具体错误码定位异动来源并回滚或修正变更。',
    },
    {
        'id': 'errcode10', 'family': '错误码异动', 'category': '异常风险', 'level': 'alert',
        'short': '异动错误码占比超1%或5xx激增10倍',
        'hit': lambda m: any(
            (c['count'] / m['calls'] > 0.01 if m['calls'] else False)
            or (c['http'] is not None and int(c['http']) >= 500 and c['base'] > 0 and c['count'] >= c['base'] * 10)
            for c in errcode_changes(m)),
        'title': lambda m: f'单模型错误码异动 {fmt_num((errcode_changes(m) or [{}])[0].get("count") or 0)} 次（{m["model"]} 占比超1%或5xx激增10倍）',
        'problem': lambda m: (f'近 {m["days"]} 天异动错误码已占总请求 1% 以上，或 5xx 类错误码较基线激增 10 倍以上：'
                              + '、'.join(f'{c["code"]}×{c["count"]}' for c in errcode_changes(m)[:3]) + '。'),
        'findings': lambda m: [f'{c["code"]} {fmt_num(c["count"])} 次（基线 {fmt_num(c["base"])} 次）'
                               for c in errcode_changes(m)[:3]],
        'fixes': lambda m: ['按具体错误码处置；5xx 类错误码带 request_id 提交工单'],
        'verify': '验证：异动错误码占比回落到 1% 以内。',
        'links': ['errorCode', 'monitoring'],
        'action': '按具体错误码处置，5xx 类带 request_id 提工单。',
    },

    # ---- 容量风险 ----
    {
        'id': 'tpm20', 'family': 'TPM', 'category': '容量风险', 'level': 'warning',
        'short': 'TPM峰值容量额度不足20%',
        'hit': lambda m: m['tpmBuffer'] is not None and m['tpmBuffer'] < 20,
        'title': lambda m: f'单模型TPM峰值余量 {fmt_pct(m["tpmBuffer"], 1)} 低于20%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 TPM 峰值约 {fmt_num(m["tpmPeak"])}，限额 {fmt_num(m["tpmLimit"])}，'
                              f'剩余可用额度 {fmt_pct(m["tpmBuffer"], 1)}。'),
        'findings': lambda m: [f'TPM 峰值 {fmt_num(m["tpmPeak"])} / 限额 {fmt_num(m["tpmLimit"])}，余量 {fmt_pct(m["tpmBuffer"], 1)}'],
        'fixes': lambda m: ['优化调用策略（合并请求、错峰、开启上下文缓存）或提升 TPM 限流额度'],
        'verify': '验证：峰值时段的剩余额度回到 20% 以上。',
        'links': ['rateLimit', 'ptu'],
        'action': '优化调用策略或申请提升 TPM 限流额度。',
    },
    {
        'id': 'tpm10', 'family': 'TPM', 'category': '容量风险', 'level': 'alert',
        'short': 'TPM峰值容量额度不足10%',
        'hit': lambda m: m['tpmBuffer'] is not None and m['tpmBuffer'] < 10,
        'title': lambda m: f'单模型TPM峰值余量 {fmt_pct(m["tpmBuffer"], 1)} 低于10%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 TPM 峰值约 {fmt_num(m["tpmPeak"])}，限额 {fmt_num(m["tpmLimit"])}，'
                              f'剩余可用额度仅 {fmt_pct(m["tpmBuffer"], 1)}，随时可能触发限流。'),
        'findings': lambda m: [f'TPM 峰值 {fmt_num(m["tpmPeak"])} / 限额 {fmt_num(m["tpmLimit"])}，余量 {fmt_pct(m["tpmBuffer"], 1)}'],
        'fixes': lambda m: ['立即提升 TPM 额度或改用 PTU 预留吞吐，同时在调用侧排队削峰'],
        'verify': '验证：峰值时段不再出现 429，剩余额度保持在 10% 以上。',
        'links': ['rateLimit', 'ptu'],
        'action': '立即提额或切 PTU，并在调用侧削峰。',
    },
    {
        'id': 'rpm20', 'family': 'RPM', 'category': '容量风险', 'level': 'warning',
        'short': 'RPM峰值容量额度不足20%',
        'hit': lambda m: m['rpmBuffer'] is not None and m['rpmBuffer'] < 20,
        'title': lambda m: f'单模型RPM峰值余量 {fmt_pct(m["rpmBuffer"], 1)} 低于20%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 RPM 峰值约 {fmt_num(m["rpmPeak"])}，限额 {fmt_num(m["rpmLimit"])}，'
                              f'剩余可用额度 {fmt_pct(m["rpmBuffer"], 1)}。'),
        'findings': lambda m: [f'RPM 峰值 {fmt_num(m["rpmPeak"])} / 限额 {fmt_num(m["rpmLimit"])}，余量 {fmt_pct(m["rpmBuffer"], 1)}'],
        'fixes': lambda m: ['优化调用策略（错峰、限并发）或提升 RPM 限流额度'],
        'verify': '验证：峰值时段的剩余额度回到 20% 以上。',
        'links': ['rateLimit', 'ptu'],
        'action': '优化调用策略或申请提升 RPM 限流额度。',
    },
    {
        'id': 'rpm10', 'family': 'RPM', 'category': '容量风险', 'level': 'alert',
        'short': 'RPM峰值容量额度不足10%',
        'hit': lambda m: m['rpmBuffer'] is not None and m['rpmBuffer'] < 10,
        'title': lambda m: f'单模型RPM峰值余量 {fmt_pct(m["rpmBuffer"], 1)} 低于10%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 RPM 峰值约 {fmt_num(m["rpmPeak"])}，限额 {fmt_num(m["rpmLimit"])}，'
                              f'剩余可用额度仅 {fmt_pct(m["rpmBuffer"], 1)}，随时可能触发限流。'),
        'findings': lambda m: [f'RPM 峰值 {fmt_num(m["rpmPeak"])} / 限额 {fmt_num(m["rpmLimit"])}，余量 {fmt_pct(m["rpmBuffer"], 1)}'],
        'fixes': lambda m: ['立即提升 RPM 额度，并在调用侧限并发、加指数退避重试'],
        'verify': '验证：峰值时段不再出现 429，剩余额度保持在 10% 以上。',
        'links': ['rateLimit', 'ptu'],
        'action': '立即提额并限并发、加退避重试。',
    },
    {
        'id': 'throttle2', 'family': '限流率', 'category': '容量风险', 'level': 'warning',
        'short': '限流率高于2%',
        'hit': lambda m: m['r429'] is not None and m['r429'] > 2,
        'title': lambda m: f'单模型限流率 {fmt_pct(m["r429"], 2)} 高于2%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天实际被限流 {fmt_num(m["e429"])} 次，'
                              f'占调用量 {fmt_pct(m["r429"], 2)}，高于 2% 预警线。'),
        'findings': lambda m: [f'429 {fmt_num(m["e429"])} 次，占 {fmt_num(m["calls"])} 次调用的 {fmt_pct(m["r429"], 2)}'],
        'fixes': lambda m: ['调用侧实现指数退避重试与削峰，必要时提升限流额度'],
        'verify': '验证：限流率回落到 2% 以下。',
        'links': ['rateLimit', 'ptu'],
        'action': '加退避重试与削峰，必要时提额。',
    },
    {
        'id': 'throttle5', 'family': '限流率', 'category': '容量风险', 'level': 'alert',
        'short': '限流率高于5%',
        'hit': lambda m: m['r429'] is not None and m['r429'] > 5,
        'title': lambda m: f'单模型限流率 {fmt_pct(m["r429"], 2)} 高于5%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天实际被限流 {fmt_num(m["e429"])} 次，占调用量 {fmt_pct(m["r429"], 2)}，'
                              f'已高于 5% 严重线，业务持续受损。'),
        'findings': lambda m: [f'429 {fmt_num(m["e429"])} 次，占 {fmt_pct(m["r429"], 2)}'],
        'fixes': lambda m: ['立即提升限流额度或降低调用峰值，同时在调用侧排队与退避'],
        'verify': '验证：限流率回落到 2% 以下，业务成功率达到目标。',
        'links': ['rateLimit', 'ptu'],
        'action': '立即提额或压低峰值，避免业务持续受损。',
    },
    {
        'id': 'quota100', 'family': '配额耗尽', 'category': '容量风险', 'level': 'warning',
        'short': '配额耗尽次数超100次',
        'hit': lambda m: (sum(e['count'] for e in quota_errors(m)) > 100
                          and (m['r429'] is None or m['r429'] <= 2)),
        'title': lambda m: f'单模型配额耗尽 {fmt_num(sum(e["count"] for e in quota_errors(m)))} 次（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天因配额耗尽被拒绝的请求超过 100 次，且限流率未超过 2%，'
                              '属于额度用尽而非瞬时过载。'),
        'findings': lambda m: ['配额类 429：' + '、'.join(f'{e["code"]}×{e["count"]}' for e in quota_errors(m)[:3])],
        'fixes': lambda m: ['确认账户配额余量与开通状态，并申请额度调整'],
        'verify': '验证：配额恢复后不再出现配额类 429。',
        'links': ['rateLimit', 'freeQuota'],
        'action': '确认配额余量并申请额度调整。',
    },

    # ---- 缓存命中 ----
    {
        'id': 'cache10', 'family': '缓存命中率', 'category': '缓存命中', 'level': 'warning',
        'short': '缓存命中率同比下降超10个百分点',
        'hit': lambda m: (m['cacheHit'] is not None and m['baseCacheHit'] is not None
                          and m['baseCacheHit'] - m['cacheHit'] > 10
                          # 口径是「输入 Token ≥10 亿/天」，总 Token 不可用时才回退到总量
                          and cache_input_scale(m) is not None and m['days'] > 0
                          and cache_input_scale(m) / m['days'] >= RISK_CACHE_INPUT_TOKENS),
        'title': lambda m: f'单模型缓存命中率 {fmt_pct(m["cacheHit"], 1)} 同比下降超10个百分点（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天缓存命中率 {fmt_pct(m["cacheHit"], 1)}，'
                              f'上一周期 {fmt_pct(m["baseCacheHit"], 1)}，下降超过 10 个百分点。'),
        'findings': lambda m: [f'缓存命中率 {fmt_pct(m["cacheHit"], 1)}，基线 {fmt_pct(m["baseCacheHit"], 1)}'],
        'fixes': lambda m: ['检查 Prompt 前缀是否稳定复用，把固定系统提示与工具定义放在最前面'],
        'verify': '验证：命中率回到基线水平，单位调用成本同步下降。',
        'links': ['cache', 'usageMonitor'],
        'action': '稳定 Prompt 前缀复用，避免缓存失效推高成本。',
    },

    # ---- 延迟性能 ----
    {
        'id': 'p50s50', 'family': 'P50', 'category': '延迟性能', 'level': 'warning',
        'short': 'P50耗时>1秒且同比上升超50%',
        'hit': lambda m: m['p50'] is not None and m['p50'] > 1000 and rose_by(m['p50'], m['baseP50'], 50),
        'title': lambda m: f'单模型端到端P50耗时 {m["p50"] / 1000:.2f}s 超1秒且较基线涨到1.5倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 P50 耗时 {m["p50"] / 1000:.2f}s，'
                              f'基线 {(m["baseP50"] or 0) / 1000:.2f}s，上升超过 50%。'),
        'findings': lambda m: [f'P50 {m["p50"] / 1000:.2f}s，基线 {(m["baseP50"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['确认输入输出长度与并发是否变化；非业务变更导致的持续劣化带 request_id 提工单'],
        'verify': '验证：P50 回到 1 秒附近并稳定。',
        'links': ['usageMonitor', 'errorCode'],
        'action': '核对输入长度与并发变化，非业务原因则提工单。',
    },
    {
        'id': 'p50s100', 'family': 'P50', 'category': '延迟性能', 'level': 'alert',
        'short': 'P50耗时>1秒且同比上升超100%',
        'hit': lambda m: m['p50'] is not None and m['p50'] > 1000 and rose_by(m['p50'], m['baseP50'], 100),
        'title': lambda m: f'单模型端到端P50耗时 {m["p50"] / 1000:.2f}s 超1秒且较基线涨到2倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 P50 耗时 {m["p50"] / 1000:.2f}s，'
                              f'基线 {(m["baseP50"] or 0) / 1000:.2f}s，翻倍以上。'),
        'findings': lambda m: [f'P50 {m["p50"] / 1000:.2f}s，基线 {(m["baseP50"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['立即核对输入长度与并发变化，同时评估切备用模型或降级输出'],
        'verify': '验证：P50 回到基线水平附近。',
        'links': ['usageMonitor', 'errorCode'],
        'action': '核对输入与并发变化，评估切备用模型。',
    },
    {
        'id': 'p99s30', 'family': 'P99', 'category': '延迟性能', 'level': 'warning',
        'short': 'P99耗时>10秒且同比上升超30%',
        'hit': lambda m: m['p99'] is not None and m['p99'] > 10000 and rose_by(m['p99'], m['baseP99'], 30),
        'title': lambda m: f'单模型端到端P99耗时 {m["p99"] / 1000:.2f}s 超10秒且较基线涨到1.3倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 P99 耗时 {m["p99"] / 1000:.2f}s，'
                              f'基线 {(m["baseP99"] or 0) / 1000:.2f}s，上升超过 30%。'),
        'findings': lambda m: [f'P99 {m["p99"] / 1000:.2f}s，基线 {(m["baseP99"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['关注长尾请求的输入长度与并发峰值；非业务变更导致的持续劣化带 request_id 提工单'],
        'verify': '验证：P99 回落到 10 秒以内。',
        'links': ['usageMonitor', 'errorCode'],
        'action': '排查长尾请求的输入长度与并发峰值。',
    },
    {
        'id': 'p99s100', 'family': 'P99', 'category': '延迟性能', 'level': 'alert',
        'short': 'P99耗时>10秒且同比上升超100%',
        'hit': lambda m: m['p99'] is not None and m['p99'] > 10000 and rose_by(m['p99'], m['baseP99'], 100),
        'title': lambda m: f'单模型端到端P99耗时 {m["p99"] / 1000:.2f}s 超10秒且较基线涨到2倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天 P99 耗时 {m["p99"] / 1000:.2f}s，'
                              f'基线 {(m["baseP99"] or 0) / 1000:.2f}s，翻倍以上。'),
        'findings': lambda m: [f'P99 {m["p99"] / 1000:.2f}s，基线 {(m["baseP99"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['立即排查长尾请求，必要时降低单请求输出长度或切更快的模型'],
        'verify': '验证：P99 回到基线水平。',
        'links': ['usageMonitor', 'errorCode'],
        'action': '排查长尾并考虑降输出长度或切模型。',
    },
    {
        'id': 'ttft30', 'family': 'TTFT均值', 'category': '延迟性能', 'level': 'warning',
        'short': 'TTFT均值>2秒且同比上升超30%',
        'hit': lambda m: m['ttftAvg'] is not None and m['ttftAvg'] > 2000 and rose_by(m['ttftAvg'], m['baseTtftAvg'], 30),
        'title': lambda m: f'单模型TTFT均值 {m["ttftAvg"] / 1000:.2f}s 超2秒且较基线涨到1.3倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天首 Token 耗时均值 {m["ttftAvg"] / 1000:.2f}s，'
                              f'基线 {(m["baseTtftAvg"] or 0) / 1000:.2f}s，上升超过 30%。'),
        'findings': lambda m: [f'TTFT 均值 {m["ttftAvg"] / 1000:.2f}s，基线 {(m["baseTtftAvg"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['确认输入长度与调用并发是否上升；非业务变更导致的持续劣化带 request_id 提工单'],
        'verify': '验证：首 Token 耗时回落到 2 秒以内。',
        'links': ['usageMonitor'],
        'action': '核对输入长度与并发，非业务原因则提工单。',
    },
    {
        'id': 'ttftp99_30', 'family': 'TTFT-P99', 'category': '延迟性能', 'level': 'warning',
        'short': 'TTFT-P99>5秒且同比上升超30%',
        'hit': lambda m: m['ttftP99'] is not None and m['ttftP99'] > 5000 and rose_by(m['ttftP99'], m['baseTtftP99'], 30),
        'title': lambda m: f'单模型TTFT-P99 {m["ttftP99"] / 1000:.2f}s 超5秒且较基线涨到1.3倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天首 Token 耗时 P99 {m["ttftP99"] / 1000:.2f}s，'
                              f'基线 {(m["baseTtftP99"] or 0) / 1000:.2f}s，上升超过 30%。'),
        'findings': lambda m: [f'TTFT-P99 {m["ttftP99"] / 1000:.2f}s，基线 {(m["baseTtftP99"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['确认输入长度与调用并发是否上升；必要时把长输入拆批或走缓存命中'],
        'verify': '验证：TTFT-P99 回落到 5 秒以内。',
        'links': ['usageMonitor', 'cache'],
        'action': '核对输入长度与并发，长输入拆批或走缓存。',
    },
    {
        'id': 'ttftp99_100', 'family': 'TTFT-P99', 'category': '延迟性能', 'level': 'alert',
        'short': 'TTFT-P99>5秒且同比上升超100%',
        'hit': lambda m: m['ttftP99'] is not None and m['ttftP99'] > 5000 and rose_by(m['ttftP99'], m['baseTtftP99'], 100),
        'title': lambda m: f'单模型TTFT-P99 {m["ttftP99"] / 1000:.2f}s 超5秒且较基线涨到2倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天首 Token 耗时 P99 {m["ttftP99"] / 1000:.2f}s，'
                              f'基线 {(m["baseTtftP99"] or 0) / 1000:.2f}s，翻倍以上。'),
        'findings': lambda m: [f'TTFT-P99 {m["ttftP99"] / 1000:.2f}s，基线 {(m["baseTtftP99"] or 0) / 1000:.2f}s'],
        'fixes': lambda m: ['立即排查长尾首 Token 延迟，必要时切备用模型或降低并发'],
        'verify': '验证：TTFT-P99 回到基线水平。',
        'links': ['usageMonitor'],
        'action': '排查长尾首 Token 延迟，必要时切备用模型。',
    },
    {
        'id': 'tpot30', 'family': 'TPOT', 'category': '延迟性能', 'level': 'warning',
        'short': 'TPOT>20毫秒且同比上升超30%',
        'hit': lambda m: m['tpot'] is not None and m['tpot'] > 20 and rose_by(m['tpot'], m['baseTpot'], 30),
        'title': lambda m: f'单模型TPOT {m["tpot"]:.1f}ms 超20毫秒且较基线涨到1.3倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天单 Token 输出耗时 {m["tpot"]:.1f}ms，'
                              f'基线 {(m["baseTpot"] or 0):.1f}ms，上升超过 30%。'),
        'findings': lambda m: [f'TPOT {m["tpot"]:.1f}ms，基线 {(m["baseTpot"] or 0):.1f}ms'],
        'fixes': lambda m: ['确认输出长度与调用并发是否上升；非业务变更导致的持续劣化带 request_id 提工单'],
        'verify': '验证：TPOT 回到 20 毫秒以内。',
        'links': ['usageMonitor'],
        'action': '核对输出长度与并发，非业务原因则提工单。',
    },
    {
        'id': 'tpot100', 'family': 'TPOT', 'category': '延迟性能', 'level': 'alert',
        'short': 'TPOT>20毫秒且同比上升超100%',
        'hit': lambda m: m['tpot'] is not None and m['tpot'] > 20 and rose_by(m['tpot'], m['baseTpot'], 100),
        'title': lambda m: f'单模型TPOT {m["tpot"]:.1f}ms 超20毫秒且较基线涨到2倍（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天单 Token 输出耗时 {m["tpot"]:.1f}ms，'
                              f'基线 {(m["baseTpot"] or 0):.1f}ms，翻倍以上。'),
        'findings': lambda m: [f'TPOT {m["tpot"]:.1f}ms，基线 {(m["baseTpot"] or 0):.1f}ms'],
        'fixes': lambda m: ['立即排查输出侧性能劣化，必要时降低输出长度或切模型'],
        'verify': '验证：TPOT 回到基线水平。',
        'links': ['usageMonitor'],
        'action': '排查输出侧劣化，必要时降输出长度或切模型。',
    },

    # ---- 安全合规 ----
    {
        'id': 'block05', 'family': '内容安全', 'category': '安全合规', 'level': 'warning',
        'short': '内容安全拦截率高于0.5%',
        'hit': lambda m: m['rBlock'] is not None and m['rBlock'] > 0.5,
        'title': lambda m: f'单模型内容安全拦截率 {fmt_pct(m["rBlock"], 2)} 高于0.5%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天内容安全拦截 {fmt_num(m["blocked"])} 次，'
                              f'占调用量 {fmt_pct(m["rBlock"], 2)}，高于 0.5% 预警线。'),
        'findings': lambda m: [f'内容安全拦截 {fmt_num(m["blocked"])} 次，占 {fmt_pct(m["rBlock"], 2)}'],
        'fixes': lambda m: ['检查请求内容是否触发内容安全策略，并在业务侧增加输入前置校验'],
        'verify': '验证：拦截率回落到 0.5% 以下。',
        'links': ['errorCode'],
        'action': '检查触发内容并增加输入前置校验。',
    },
    {
        'id': 'block2', 'family': '内容安全', 'category': '安全合规', 'level': 'alert',
        'short': '内容安全拦截率高于2%',
        'hit': lambda m: m['rBlock'] is not None and m['rBlock'] > 2,
        'title': lambda m: f'单模型内容安全拦截率 {fmt_pct(m["rBlock"], 2)} 高于2%（{m["model"]}）',
        'problem': lambda m: (f'近 {m["days"]} 天内容安全拦截 {fmt_num(m["blocked"])} 次，'
                              f'占调用量 {fmt_pct(m["rBlock"], 2)}，高于 2% 严重线。'),
        'findings': lambda m: [f'内容安全拦截 {fmt_num(m["blocked"])} 次，占 {fmt_pct(m["rBlock"], 2)}'],
        'fixes': lambda m: ['立即排查是否存在滥用或异常流量，并加强调用侧前置内容校验'],
        'verify': '验证：拦截率回落到 0.5% 以下。',
        'links': ['errorCode'],
        'action': '排查滥用或异常流量，加强前置内容校验。',
    },

    # ---- 流量风险 ----
    {
        'id': 'traffic18', 'family': '请求量', 'category': '流量风险', 'level': 'warning',
        'short': '请求量突增1.8倍或跌至0.5倍',
        'hit': lambda m: (m['baseCalls'] is not None and m['baseCalls'] >= 1000
                          and ((ratio_of(m['calls'], m['baseCalls']) or 0) >= 1.8
                               or (ratio_of(m['calls'], m['baseCalls']) is not None
                                   and ratio_of(m['calls'], m['baseCalls']) <= 0.5))),
        'title': lambda m: (f'单模型请求量 {fmt_num(m["calls"])} 次，为基线'
                            f'{(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f}倍（{m["model"]}）'),
        'problem': lambda m: (f'近 {m["days"]} 天请求量 {fmt_num(m["calls"])} 次，基线 {fmt_num(m["baseCalls"])} 次，'
                              f'为基线的 {(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f} 倍。'),
        'findings': lambda m: [f'请求量 {fmt_num(m["calls"])} 次，基线 {fmt_num(m["baseCalls"])} 次'
                               f'（{(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f} 倍）'],
        'fixes': lambda m: ['确认是否为业务预期变更（活动、发版、切流）；非预期请排查上游调用方'],
        'verify': '验证：请求量回到预期区间，且限流余量充足。',
        'links': ['usageMonitor', 'rateLimit'],
        'action': '确认流量变化是否业务预期，非预期则排查上游调用方。',
    },
    {
        'id': 'traffic3', 'family': '请求量', 'category': '流量风险', 'level': 'alert',
        'short': '请求量突增3倍或跌至0.2倍',
        'hit': lambda m: (m['baseCalls'] is not None and m['baseCalls'] >= 1000
                          and ((ratio_of(m['calls'], m['baseCalls']) or 0) >= 3
                               or (ratio_of(m['calls'], m['baseCalls']) is not None
                                   and ratio_of(m['calls'], m['baseCalls']) <= 0.2))),
        'title': lambda m: (f'单模型请求量 {fmt_num(m["calls"])} 次，为基线'
                            f'{(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f}倍（{m["model"]}）'),
        'problem': lambda m: (f'近 {m["days"]} 天请求量 {fmt_num(m["calls"])} 次，基线 {fmt_num(m["baseCalls"])} 次，'
                              f'为基线的 {(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f} 倍，已超出正常波动范围。'),
        'findings': lambda m: [f'请求量 {fmt_num(m["calls"])} 次，基线 {fmt_num(m["baseCalls"])} 次'
                               f'（{(ratio_of(m["calls"], m["baseCalls"]) or 0):.2f} 倍）'],
        'fixes': lambda m: ['立即确认业务是否预期变更；非预期请排查上游调用方并关注限流余量'],
        'verify': '验证：请求量回落到预期区间，限流与成功率未受影响。',
        'links': ['usageMonitor', 'rateLimit'],
        'action': '立即确认流量变化来源，非预期则排查上游并关注限流余量。',
    },
    {
        'id': 'token2', 'family': 'Token量', 'category': '流量风险', 'level': 'warning',
        'short': 'Token量突增2倍或跌至0.5倍',
        'hit': lambda m: (m['baseTokens'] is not None and m['baseTokens'] >= 1e9
                          and ((ratio_of(m['tokens'], m['baseTokens']) or 0) >= 2
                               or (ratio_of(m['tokens'], m['baseTokens']) is not None
                                   and ratio_of(m['tokens'], m['baseTokens']) <= 0.5))),
        'title': lambda m: (f'单模型Token消耗 {fmt_num(m["tokens"])} tokens '
                            f'为基线{(ratio_of(m["tokens"], m["baseTokens"]) or 0):.2f}倍（{m["model"]}）'),
        'problem': lambda m: (f'近 {m["days"]} 天 Token 消耗 {fmt_num(m["tokens"])}，基线 {fmt_num(m["baseTokens"])}，'
                              f'为基线的 {(ratio_of(m["tokens"], m["baseTokens"]) or 0):.2f} 倍。'),
        'findings': lambda m: [f'Token 消耗 {fmt_num(m["tokens"])}，基线 {fmt_num(m["baseTokens"])}'
                               f'（{(ratio_of(m["tokens"], m["baseTokens"]) or 0):.2f} 倍）'],
        'fixes': lambda m: ['确认 Prompt 长度或输出长度是否发生预期外变化，并关注 TPM 限流余量与成本'],
        'verify': '验证：Token 消耗回到预期区间，限流余量充足。',
        'links': ['usageMonitor', 'rateLimit'],
        'action': '核对 Prompt 与输出长度变化，关注 TPM 余量与成本。',
    },
]

RULE_ORDER = {'alert': 0, 'warning': 1, 'info': 2}

# 规则用到的文档键 → 标题，避免在规则表里重复写标题。
RULE_DOC_TITLES = {
    'rateLimit': '限流与错误码处理',
    'errorCode': '错误码总览',
    'usageMonitor': '用量统计与性能监控',
    'monitoring': '监控告警配置',
    'ptu': 'PTU 吞吐预留部署',
    'cache': '上下文缓存',
    'freeQuota': '免费额度说明',
}


def evaluate_risk_rules(risk, deep: dict, quota_by_model: dict, days: int, add) -> None:
    """逐模型套规则：同模型同分类只保留最高等级一条，其余命中项降级成证据。

    避免一个模型同时命中预警/严重时铺出两行；alert 才生成待办，warning 只进建议。
    """
    if not isinstance(risk, dict) or not isinstance(risk.get('models'), dict):
        return
    buckets: dict = {}
    for model, entry in risk['models'].items():
        m = model_context(model, entry, quota_by_model, days)
        for rule in RISK_RULES:
            # 小流量模型只评估流量风险，其余规则在小样本下没有统计意义
            if m['small'] and rule['category'] != '流量风险':
                continue
            if not rule['hit'](m):
                continue
            key = f'{model}\u0000{rule["category"]}'
            buckets.setdefault(key, []).append({'rule': rule, 'm': m})
    for hits in buckets.values():
        hits.sort(key=lambda hit: RULE_ORDER.get(hit['rule']['level'], 2))
        rule = hits[0]['rule']
        m = hits[0]['m']
        # 同一指标（family）只留最高一档：P99 严重 + P99 预警同时命中时，证据里不再重复列同一指标
        seen_family = {rule['family']}
        extra = []
        for hit in hits[1:]:
            if hit['rule']['family'] in seen_family:
                continue
            seen_family.add(hit['rule']['family'])
            extra.append(hit['rule']['short'])
        findings = [line for line in rule['findings'](m) if line]
        evidence = list(findings)
        if extra:
            evidence.append('同类同时命中：' + '、'.join(extra))
        links = [doc(RULE_DOC_TITLES.get(key, '错误码总览'), key)
                 for key in rule['links']]
        audit = model_drill(deep, m['model']).get('audit') or {}
        todo = None
        if rule['level'] == 'alert':
            todo = {
                'priority': 'P1',
                'owner': '业务研发（调用方）',
                'title': f'{m["model"]}：{rule["short"]}',
                'action': rule['action'],
                'evidence': '；'.join(evidence[:3]),
                'links': links[:2],
            }
        add(rule['level'], rule['title'](m), rule['problem'](m),
            tags=['MaaS', rule['category']],
            process=[
                f'按《风险巡检项定义》逐模型核对 {rule["category"]} 指标', f'命中 {rule["short"]}'],
            action=rule['action'],
            caution='同一模型同分类只保留最严重的一条，其余命中项见证据。',
            links=links,
            evidence=evidence,
            todo=todo,
            steps=business_steps(
                f'近 {m["days"]} 天，{m["model"]} 调用 {fmt_num(m["calls"])} 次',
                caller_text(audit.get('client') or {}),
                findings,
                rule['fixes'](m),
                rule['verify'],
                links,
        ),
            diagnostics=_diagnostic_samples(samples_for(deep, models={m['model']})))


def analyze(overview: dict, errors: dict, metrics: dict, models: dict,
            days: int, deep: dict | None = None) -> dict:
    """基于 bl 数据生成首页 StabilityInsightData 格式结论，并把深挖证据写进建议。"""
    deep = deep or {}
    notes = deep.get('notes') or []
    ov = overview.get('data') or overview
    total = int(ov.get('callCount') or 0)
    success = int(ov.get('callSuccessCount') or 0)
    failed = int(ov.get('callFailedCount') or 0)
    sr = float(ov.get('successRate')) if ov.get('successRate') is not None else (
        success / total * 100 if total else None)

    errs = rows_of(errors)
    by_code = Counter()
    for e in errs:
        code = e.get('errorCode')
        # 平台有时会把错误码返回成字符串 "null" 或 "None"，统一归成"无错误码"，避免面板出现 null×N
        if code is None or str(code).strip() in ('', 'null', 'None'):
            code = '无错误码'
        by_code[(e.get('httpStatusCode'), str(code))
                ] += int(e.get('callCount') or 0)
    n429 = sum(v for (h, _), v in by_code.items() if h == 429)
    # 4xx/5xx 优先用 overview 的平台汇总口径（错误明细列表可能只返回 Top N，会少算）
    n5xx = int(ov.get('call5xxErrorCount') or 0) or sum(
        v for (h, _), v in by_code.items() if h and h >= 500)
    n4xx = int(ov.get('call4xxErrorCount') or 0) or sum(
        v for (h, _), v in by_code.items() if h and 400 <= h < 500 and h != 429)

    recs = []
    todos: list[dict] = []
    ws_name = (deep.get('workspaceNames') or {}).get(
        deep.get('scope') or '') or deep.get('scope')

    def add(level: str, title: str, problem: str, tags: list[str] = None,
            process: list[str] = None, action: str = '', caution: str = '',
            links: list[dict] = None, evidence: list[str] = None,
            todo: dict | None = None, steps: list[str] = None,
            diagnostics: list[dict] = None):
        rec = {
            'level': level, 'title': title, 'problem': problem,
            'tags': tags or ['MaaS'], 'process': process or [], 'action': action, 'caution': caution,
            'links': links or [], 'evidence': evidence or [],
            # 客户视角的排查步骤（编号执行建议）与失败请求采样，禁止出现内部取数命令
            'actionSteps': steps or [], 'diagnostics': diagnostics or [],
        }
        recs.append(rec)
        if todo:
            todos.append(todo)

    # 1-6. 按《风险巡检项定义》逐模型判定：异常 / 容量 / 缓存 / 延迟 / 安全 / 流量
    evaluate_risk_rules(deep.get('riskMetrics'), deep,
                        deep.get('quotaByModel') or {}, days, add)

    # 7. 免费额度与 Token Plan
    free_risk = deep.get('freeTierRisk') or []
    if free_risk:
        items = []
        for f in free_risk[:4]:
            items.append(f'{f.get("model")} 已用 {f.get("usagePercent")}%'
                         + (f'（{f.get("expires")} 到期）' if f.get('expires') else ''))
        auto_stop = [f for f in free_risk if f.get('autoStop') is False]
        add('warning', f'{len(free_risk)} 个模型的免费额度即将用尽',
            '；'.join(items) + '。额度耗尽后调用会直接失败。',
            ['MaaS', '风险提示'],
            ['确认这些模型是否仍在生产使用', '决定付费续用 / 切付费模型 / 摘除调用',
             '确认不用的在控制台开启自动停止' if auto_stop else '核对到期时间，提前决策'],
            '确认模型是否仍在生产使用，决定付费续用、切付费模型或摘除调用。',
            '自动停止会中断调用，生产在用的模型不要开',
            [doc('免费额度说明', 'freeQuota')],
            items,
            todo={
                'priority': 'P1',
                'owner': '业务负责人 + 采购/财务',
                'title': f'处理 {len(free_risk)} 个免费额度将尽的模型',
                'action': '对生产在用的模型改付费或切同能力付费模型；确认不用的模型在控制台开启自动停止。',
                'evidence': '；'.join(items),
                'links': [doc('免费额度说明', 'freeQuota')],
            },
            steps=business_steps(
                f'免费额度到期/用尽时间见上（近 {days} 天口径）',
                '',
                ['这些模型里哪些还在生产使用？先让业务方逐个月确认，别等额度耗尽调用报错才发现'],
                ['生产在用的：提前改成付费或切同能力的付费模型，并做一次效果对比',
                 '已经不用/只在测试环境用的：在控制台开启自动停止，避免额度耗尽后继续产生失败调用',
                 '把额度到期时间记进业务排期，提前一周处理'],
                '验证：处理后在用量页确认额度消耗已按预期停止或转入付费。',
                [doc('免费额度说明', 'freeQuota')]))
    if deep.get('tokenPlanPercent') is not None and deep['tokenPlanPercent'] >= 80:
        plan_links = [doc('用量统计与性能监控', 'usageMonitor')]
        add('warning', f'Token Plan 本月已用 {deep["tokenPlanPercent"]:.0f}%',
            '额度见底后超额部分会按量计费或调用失败，需提前决策。',
            ['MaaS', '风险提示'], [
                '核对余量', '评估是否升级套餐'], '核对剩余额度，按业务重要度决定是否续购或升级套餐。', '按业务重要度决定是否续购',
            plan_links,
            [f'本月已用 {deep["tokenPlanPercent"]:.1f}%'],
            steps=business_steps(
                f'本月已用 {deep["tokenPlanPercent"]:.1f}%',
                '',
                ['按业务重要度排一下：哪些场景必须在高峰继续跑，哪些可以降档或挪到非高峰'],
                ['估算本月剩余天数的消耗，判断现有套餐是否够用',
                 '不够就提前续购/升级套餐，避免月底被降级或超额计费',
                 '同时评估用量结构，看是否有可以合并请求、开启缓存来省额度的空间'],
                '验证：续购或降档后确认本月消耗曲线回到安全区间。',
                plan_links))

    # 8. 多业务空间：只覆盖默认空间
    ws_count = len(deep.get('workspaceNames') or {})
    if ws_count > 1:
        others = [n for k, n in (deep.get('workspaceNames') or {
        }).items() if k != deep.get('scope')]
        add('info', f'本结论仅覆盖 {ws_name or "当前业务空间"}',
            f'账号下共 {ws_count} 个业务空间，监控接口对非默认空间返回的是默认空间数据，{("、".join(others[:5]))} 未纳入本次研判。',
            ['MaaS'],
            ['对其他空间分别执行一次研判', '多空间统一看板需要开启监控投递后自建'],
            '对其余业务空间分别执行一次研判，再汇总结果。',
            '本次只统计了当前业务空间，其余空间可能另有风险',
            [doc('用量统计与性能监控', 'usageMonitor')],
            [f'账号空间：{"、".join(list((deep.get("workspaceNames") or {}).values())[:6])}'],
            steps=business_steps(
                f'本次只覆盖 {ws_name or "当前业务空间"}',
                '',
                [f'账号下还有 {len(others)} 个业务空间（{"、".join(others[:5])}）没有纳入本次统计，不代表它们没有风险'],
                ['按业务重要度给其余空间排队，逐个做一次同样的研判',
                 '多空间想统一看趋势，需要先开监控投递，再把指标汇总到自建看板'],
                '验证：所有生产业务空间都有对应的研判结论后，再对外宣称“稳定性已巡检”。',
                [doc('用量统计与性能监控', 'usageMonitor')]))

    if not recs:
        ok_links = [doc('监控告警配置', 'monitoring')]
        recs.append({
            'level': 'info', 'title': '当前未检测到高风险稳定性问题',
            'problem': f'近 {days} 天调用 {fmt_num(total)} 次，成功率 {fmt_pct(sr, 2)}，无明显限流或异常错误码。',
            'action': '保持现有调用配置，继续按周复核 429、5xx 与失败率趋势。',
            'tags': ['MaaS'], 'links': ok_links, 'evidence': [],
            'actionSteps': business_steps(
                f'近 {days} 天，调用 {fmt_num(total)} 次，成功率 {fmt_pct(sr, 2)}',
                '',
                ['当前没有明显限流或异常错误码，属于正常运行区间'],
                ['保持现有调用配置；把 429、5xx、失败率纳入日常周报，重点看趋势拐点',
                 '确认告警规则已覆盖核心模型，避免“没告警”被误解成“没问题”'],
                '验证：下周同一时间再跑一次比对趋势，波动超过 20% 时再深入排查。',
                ok_links),
            'diagnostics': [],
            'process': [],
            'caution': '',
        })

    recs.sort(key=lambda r: {'alert': 0, 'warning': 1,
              'info': 2}.get(r['level'], 2))
    order = {'P0': 0, 'P1': 1, 'P2': 2}
    todos.sort(key=lambda t: order.get(t.get('priority'), 3))
    headline = (f'发现 {len(recs)} 条稳定性优化建议' if len(recs) > 1
                else recs[0]['title'])
    summary = (f"近 {days} 天 {fmt_num(total)} 次调用，成功率 {fmt_pct(sr, 2)}，"
               f"429 {n429} 次，5xx {n5xx} 次，4xx {n4xx} 次。"
               f"{recs[0]['title']}。")
    return {
        'ok': True,
        'state': 'ready',
        'headline': headline,
        'summary': summary,
        'recommendations': recs,
        'todos': todos[:8],
        'coverage': {
            'workspaceId': deep.get('scope'),
            'workspaceName': ws_name,
            'workspaceCount': ws_count or None,
            'onlyDefaultWorkspaceMonitored': ws_count > 1,
        },
        'analysis': {
            'quotaSampledModels': len(deep.get('quotaByModel') or {}),
            'drilledModels': list((deep.get('models') or {}).keys()),
            'deepDiveOk': deep.get('available') or [],
            'deepDiveMissing': notes,
        },
        'generatedAt': datetime.now(timezone.utc).isoformat(),
    }


def main() -> int:
    p = argparse.ArgumentParser(
        description='百炼稳定性首页研判：输出 StabilityInsightData 格式')
    p.add_argument('--config-file', help=f'bl 配置文件路径（默认 {CONFIG_FILE}）')
    p.add_argument('--workspace-id', help='限定业务空间')
    p.add_argument('--days', type=int, default=DEFAULT_DAYS,
                   help=f'统计近 N 天（默认 {DEFAULT_DAYS}）')
    p.add_argument('--fast', action='store_true',
                   help='跳过多花时间的下钻（限流余量、审计日志、告警覆盖等）')
    p.add_argument('--output', choices=['json'], default='json', help='输出格式')
    a = p.parse_args()

    config_path = Path(a.config_file).expanduser(
    ).resolve() if a.config_file else CONFIG_FILE
    try:
        config = load_bl_config(config_path)
    except RuntimeError as exc:
        print(json.dumps({'ok': False, 'state': 'unconfigured',
              'headline': str(exc)}, ensure_ascii=False))
        return 1

    client = BlClient(config, config_path, a.workspace_id or None)
    # 指标小时桶缓存落在账号配置目录旁：同一账号反复巡检时基线只拉一次
    open_metric_cache(config_path.parent)
    try:
        overview = client.monitor_overview(days=a.days)
        errors = client.monitor_errors(days=a.days)
        # 时序指标：取与 overview 相同窗口，小时粒度
        metrics = client.monitor_metrics(
            'model_call_count,model_call_failed_count,model_call_429_count',
            days=a.days, step=3600,
        )
        models = client.monitor_models(days=a.days)

        notes: list[str] = []
        deep: dict = {'notes': notes, 'scope': client.workspace_id}
        if not a.fast:
            model_rows = rows_of(models)
            top = sorted(model_rows, key=lambda m: -
                         (m.get('callCount') or 0))[:5]
            bad = [m for m in model_rows if (m.get('callCount') or 0) >= 5 and
                   pct(m.get('callSuccessCount'), m.get('callCount')) is not None and
                   pct(m.get('callSuccessCount'), m.get('callCount')) < 50]
            deep = collect_deep(client, a.days, top, bad, notes)
            deep['scope'] = client.workspace_id
            # 文档口径的巡检项要逐模型拉当期与基线窗口，复用 collect_deep 取到的 quotaByModel
            deep['riskMetrics'] = collect_risk_metrics(
                client, rows_of(models), a.days, notes)
        result = analyze(overview, errors, metrics, models, a.days, deep)
    except RuntimeError as exc:
        result = {'ok': False, 'state': 'error', 'headline': str(exc)}
    finally:
        # 取数成功与否都把已回源的小时桶落盘，下次巡检省掉这批调用
        flush_metric_cache()
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result.get('ok') else 1


if __name__ == '__main__':
    sys.exit(main())

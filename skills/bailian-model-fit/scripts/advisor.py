"""基于真实用量给出模型选型与档位诊断建议。标准库 only，Python 3.8+。

定位：模型选型与档位诊断（monitor models 的调用量/平均耗时是主口径，推理日志只补 token 结构
与任务证据）。回答“当前档位是否匹配任务、调用是否过度集中、要不要按任务拆分或换档位”。
金额、账单、余额、缓存/Batch/长上下文降本测算属于 bailian-cost-check；失败率/限流/错误码
属于 bailian-api-health，本脚本都不做。
bl advisor recommend 只作为可选参考（--with-advisor），默认关闭；它的结论按模型目录生成，
不评估真实流量，且必须通过模态合理性过滤后才输出。

可独立运行，不依赖任何宿主应用代码：
  python3 scripts/advisor.py [--hours 24] [--max-results 20] [--top-models 3] [--with-advisor]

凭证只有一个来源：运行环境已把 access_token 写入 ~/.bailian/config.json。
本脚本不登录、不换 token、不扫描其它凭证文件，只把 BAILIAN_CONFIG_DIR 指向该文件所在目录，
让所有 bl 子命令复用同一份登录态。--with-advisor 额外需要 DASHSCOPE_API_KEY 或 --api-key 登录，
它由 bl 自己读取，本脚本不做探测。
"""
from __future__ import annotations

import argparse, json, os, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_HOURS = 24
DEFAULT_MAX_RESULTS = 20
DEFAULT_TOP_MODELS = 3
DEFAULT_TIMEOUT = 60

MONITOR_DAYS = 7          # 定位 Top 模型时固定看近 7 天
FETCH_EXTRA = 2           # 先多取几条，排除 embedding 后再保留目标数量

CONFIG_FILE = Path.home() / '.bailian' / 'config.json'

_config_file: Path = CONFIG_FILE
_console_region: str | None = None


def set_config_file(path: str | None) -> None:
    global _config_file
    _config_file = Path(path).expanduser().resolve() if path else CONFIG_FILE


def set_console_region(region: str | None) -> None:
    global _console_region
    _console_region = region or None


# ---------- 凭证：精确读 config.json ----------

def load_bl_config() -> dict:
    """读 bl 配置文件，校验 access_token 存在，并返回非敏感字段。

    文件是顶层扁平结构：access_token / access_key_id / access_key_secret /
    base_url / workspace_id / console_site / console_region / console_switch_agent。
    """
    try:
        with open(_config_file, encoding='utf-8') as fh:
            data = json.load(fh)
    except FileNotFoundError:
        raise RuntimeError(
            f'bl 配置文件不存在：{_config_file}。运行环境应把 access_token 写入该文件。'
        ) from None
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'bl 配置文件无法读取或不是合法 JSON（{_config_file}）：{exc}') from None
    if not isinstance(data, dict):
        raise RuntimeError(f'bl 配置文件顶层不是对象：{_config_file}')
    token = data.get('access_token')
    if not isinstance(token, str) or not token.strip():
        raise RuntimeError(f'bl 配置文件中没有 access_token 字段：{_config_file}')
    return {
        'console_region': data.get('console_region'),
        'console_site': data.get('console_site'),
        'workspace_id': data.get('workspace_id'),
    }


# ---------- bl CLI 调用 ----------

def _candidate_bins() -> list:
    """按优先级列出 bl 入口候选：宿主注入 > PATH > 常见安装位置。"""
    home = Path.home()
    cands = [
        os.environ.get('BAILIAN_BIN'),
        shutil.which('bl'),
        '/opt/homebrew/bin/bl',
        '/usr/local/bin/bl',
        str(home / '.npm-global' / 'bin' / 'bl'),
    ]
    try:
        cands.extend(str(p) for p in sorted((home / '.nvm' / 'versions' / 'node').glob('*/bin/bl'), reverse=True))
    except OSError:
        pass
    return [c for c in cands if c]


def bailian_argv() -> list:
    """bl 启动参数：优先 BAILIAN_BIN（随包 vendor 的 bailian.mjs 没有执行位，用 BAILIAN_NODE 或本机 node 启动），
    该路径不可用时继续找 PATH 与常见安装位置，避免宿主只给了一个失效路径就拿不到 bl。"""
    for raw in _candidate_bins():
        if not os.path.isfile(raw):
            continue
        if raw.endswith(('.mjs', '.js')):
            node = os.environ.get('BAILIAN_NODE') or shutil.which('node')
            if node and os.path.isfile(node):
                return [node, raw]
            continue
        if os.access(raw, os.X_OK):
            return [raw]
    raise RuntimeError(
        '未找到可运行的 bl CLI：已检查 BAILIAN_BIN、PATH、/opt/homebrew/bin、/usr/local/bin、'
        '~/.npm-global/bin、~/.nvm/versions/node/*/bin；请安装 bl 或用 BAILIAN_BIN 指定入口'
    )


def _run_bl(args: list, timeout: int) -> tuple[int, str, str]:
    env = dict(os.environ)
    env['BAILIAN_CONFIG_DIR'] = str(_config_file.parent)
    cmd = [*bailian_argv(), *args]
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"bl {' '.join(args[:2])} 执行超时（{timeout}s）") from None
    return (
        done.returncode,
        (done.stdout or b'').decode('utf-8', 'replace'),
        (done.stderr or b'').decode('utf-8', 'replace'),
    )


def _console_args(args: list) -> list:
    """console 网关区域只对 monitor/log 系命令生效，auth/advisor 不接受该 flag。"""
    if _console_region and args and args[0] in ('monitor', 'log'):
        return [*args, '--console-region', _console_region]
    return args


def bl_json(args: list, timeout: int, what: str):
    """执行一条输出 JSON 的 bl 命令：非 0 退出或非法 JSON 都当作错误抛出。"""
    code, out, err = _run_bl(_console_args(args), timeout)
    if code != 0:
        raise RuntimeError(f"{what} 失败（exit {code}）：{(err or out).strip()[-300:]}")
    try:
        return json.loads(out)
    except ValueError:
        raise RuntimeError(f'{what} 的输出不是合法 JSON：{out.strip()[:200]}') from None


def _field(obj: dict, key: str, where: str):
    if not isinstance(obj, dict) or key not in obj:
        raise RuntimeError(f'{where} 缺少字段 {key}，实际字段：{sorted(obj) if isinstance(obj, dict) else type(obj).__name__}')
    return obj[key]


# ---------- Top 模型定位 ----------

def is_embedding_model(name: str) -> bool:
    """过滤 embedding 模型：名称里含 embedding 即判定为 embedding。"""
    return 'embedding' in name.lower()


def is_light_tier(name: str) -> bool:
    """已经是 flash / lite 档位的模型没有更轻的档位可选，耗时高属于性能问题而非选型问题。"""
    low = name.lower()
    return 'flash' in low or 'lite' in low


def list_top_models(workspace_id: str | None, days: int, fetch_n: int) -> list:
    """bl monitor models 返回 {period, totalCount, list[]}，服务端已按调用量降序。"""
    args = ['monitor', 'models', '--days', str(days), '--sort-by', 'callCount', '--order', 'DESC',
            '--max-results', str(fetch_n), '--output', 'json']
    if workspace_id:
        args += ['--workspace-id', workspace_id]
    data = bl_json(args, 60, 'bl monitor models')
    rows = _field(data, 'list', 'bl monitor models')
    if not isinstance(rows, list):
        raise RuntimeError(f'bl monitor models 的 list 不是数组：{type(rows).__name__}')

    models = []
    for row in rows:
        where = 'bl monitor models list[]'
        models.append({
            'model': _field(row, 'model', where),
            'workspaceId': _field(row, 'workspaceId', where),
            'callCount': _field(row, 'callCount', where),
            'avgCallDuration': _field(row, 'avgCallDuration', where),
            'avgFirstTokenDuration': row.get('avgFirstTokenDuration'),
        })
    return models


def select_top_models(workspace_id: str | None, top_n: int) -> list:
    """取近 7 天用量最高的 (top_n+2) 个模型，排除 embedding 后保留 top_n。"""
    fetch_n = max(top_n + FETCH_EXTRA, 5)
    candidates = list_top_models(workspace_id, MONITOR_DAYS, fetch_n)
    filtered = [m for m in candidates if not is_embedding_model(m['model'])]
    filtered.sort(key=lambda m: m['callCount'], reverse=True)
    if not filtered:
        raise RuntimeError(f'近 {MONITOR_DAYS} 天没有非 embedding 模型调用记录。')
    return filtered[:top_n]


# ---------- 推理日志采样 ----------

def inference_log_enabled() -> bool:
    """bl log status 的顶层字段 inferenceSwitch 表示推理日志投递开关。"""
    data = bl_json(['log', 'status', '--output', 'json'], 30, 'bl log status')
    return _field(data, 'inferenceSwitch', 'bl log status') is True


def list_inference_logs(workspace_id: str | None, hours: int, max_results: int, model: str):
    args = ['log', 'inference', 'list', '--hours', str(hours), '--max-results', str(max_results),
            '--status-code', 'SUCCESS', '--model', model, '--output', 'json']
    if workspace_id:
        args += ['--workspace-id', workspace_id]
    data = bl_json(args, 60, 'bl log inference list')
    items = _field(data, 'list', 'bl log inference list')
    if not isinstance(items, list):
        raise RuntimeError(f'bl log inference list 的 list 不是数组：{type(items).__name__}')
    return items


def get_inference_log(request_id: str, workspace_id: str | None, hours: int) -> dict:
    args = ['log', 'inference', 'get', '--request-id', request_id, '--hours', str(hours), '--output', 'json']
    if workspace_id:
        args += ['--workspace-id', workspace_id]
    return bl_json(args, 30, 'bl log inference get')


def _json_field(detail: dict, key: str, where: str):
    raw = _field(detail, key, where)
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except ValueError:
        raise RuntimeError(f'{where} 的 {key} 不是合法 JSON') from None


def _content_text(content, limit: int | None) -> str:
    """把 message content（字符串或 parts 列表）转成文本；limit=None 表示不截断。"""
    if isinstance(content, str):
        return content[:limit] if limit is not None else content
    if isinstance(content, list):
        parts = [part.get('text') for part in content if isinstance(part, dict) and isinstance(part.get('text'), str)]
        text = ' '.join(parts)
        return text[:limit] if limit is not None else text
    return ''


def _full_text(content) -> str:
    return _content_text(content, limit=None)


def summarize_sample(detail: dict) -> dict:
    """按 bl log inference get 的固定结构提取选型所需字段。

    结构：model / modelRequestId / callDuration / firstTokenDuration / httpStatusCode /
    usage（JSON 字符串，含 input_tokens、output_tokens）/
    request（JSON 字符串，body.messages[]）/ response（JSON 字符串，body.choices[]）。

    原始提示词（prompt）取全文不截断，供逐条 advisor 测试使用。
    """
    where = 'bl log inference get'
    usage = _json_field(detail, 'usage', where)

    prompt_full = ''
    prompt_role = None
    prompt_truncated = False
    if 'request' in detail:
        request_body = _field(_json_field(detail, 'request', where), 'body', f'{where}.request')
        messages = _field(request_body, 'messages', f'{where}.request.body')
        if isinstance(messages, list) and messages:
            last = _field(messages[-1], 'content', f'{where}.request.body.messages[]')
            if isinstance(messages[-1], dict):
                prompt_role = messages[-1].get('role')
            prompt_full = _full_text(last)
        elif isinstance(messages, str) and messages.strip():
            # 部分模型的日志里 messages 是网关截断后的序列化字符串（实测 1000 字符），拿不到全文和角色
            prompt_full = messages
            prompt_truncated = True

    output_preview, finish_reason = '', None
    choices = []
    if 'response' in detail:
        response_body = _field(_json_field(detail, 'response', where), 'body', f'{where}.response')
        choices = _field(response_body, 'choices', f'{where}.response.body')
    if isinstance(choices, list) and choices:
        choice = choices[0]
        finish_reason = choice.get('finish_reason')
        message = _field(choice, 'message', f'{where}.response.body.choices[]')
        output_preview = _content_text(message.get('content'), 300)
        if not output_preview:
            # 工具调用 / 纯推理回复没有 content，用同一条日志里的 reasoning_content 作预览
            output_preview = _content_text(message.get('reasoning_content'), 300)

    return {
        'model': _field(detail, 'model', where),
        'status': _field(detail, 'httpStatusCode', where),
        'latencyMs': _field(detail, 'callDuration', where),
        'firstTokenMs': detail.get('firstTokenDuration'),
        'inputTokens': _field(usage, 'input_tokens', f'{where}.usage'),
        'outputTokens': _field(usage, 'output_tokens', f'{where}.usage'),
        'finishReason': finish_reason,
        'prompt': prompt_full,
        'promptRole': prompt_role,
        'promptTruncated': prompt_truncated,
        'outputPreview': output_preview,
    }


def sample_model(workspace_id: str | None, hours: int, model: str, limit: int):
    """采单个模型的日志详情。返回 (samples, warnings)；列表级失败直接抛错。"""
    items = list_inference_logs(workspace_id, hours, limit, model)
    samples, warnings = [], []
    for item in items:
        request_id = _field(item, 'modelRequestId', 'bl log inference list list[]')
        try:
            samples.append(summarize_sample(get_inference_log(str(request_id), workspace_id, hours)))
        except RuntimeError as exc:
            warnings.append(f'{model} / {request_id}：{exc}')
    if not samples:
        warnings.append(f'{model}：近 {hours} 小时没有可用的 SUCCESS 推理日志详情')
    return samples, warnings


def collect_samples(workspace_id: str | None, hours: int, max_results: int, top_models: int):
    """定位近 7 天用量 Top N 模型（排除 embedding）→ 逐个模型采样。

    推理日志只是补充证据：未开启或状态查询失败时跳过采样，仍用 monitor models 的调用量/平均耗时
    输出档位与调用集中度结论。Returns: (samples, warnings, models)
    """
    models = select_top_models(workspace_id, top_models)
    if not models:
        raise RuntimeError(f'近 {MONITOR_DAYS} 天没有非 embedding 模型调用记录。')

    try:
        enabled = inference_log_enabled()
    except RuntimeError as exc:
        return [], [f'无法确认推理日志开关（{exc}），已跳过日志采样；token 结构与任务证据不可用'], models
    if not enabled:
        return [], ['推理日志未开启，已跳过日志采样；token 结构与任务证据不可用'], models

    per_model = max(1, max_results // len(models))
    samples, warnings = [], []
    for info in models:
        try:
            got, notes = sample_model(workspace_id, hours, info['model'], per_model)
            samples.extend(got)
            warnings.extend(notes)
        except RuntimeError as exc:
            warnings.append(f"{info['model']}：{exc}")
    return samples, warnings, models


# ---------- advisor 可选参考：调用、模态过滤 ----------

# 只讨论文本生成模型：命中这些片段的候选不作为替代建议输出
NON_TEXT_MODEL_TOKENS = (
    'embedding', 'rerank', 'tts', 'asr', 'speech', 'cosyvoice', 'omni',
    'video', 't2v', 'i2v', 'r2v', 'image', 'wanx', 'wan-', '/wan',
)


def is_non_text_model(name: str) -> bool:
    low = name.lower()
    if 'qwen-mt' in low or '-mt-' in low:
        return True
    return any(tok in low for tok in NON_TEXT_MODEL_TOKENS)


def advisor_recommend_for_prompt(prompt: str, timeout: int) -> dict:
    """用原始提示词直接跑 bl advisor recommend --message，不拼接任何额外文案。

    取 Top 3 是为了在过滤掉模态不符的候选后仍有可用的替代项。
    """
    args = ['advisor', 'recommend', '--message', prompt, '--top', '3', '--output', 'json']
    data = bl_json(args, timeout, 'bl advisor recommend')
    if not isinstance(data, dict):
        raise RuntimeError(f'bl advisor recommend 返回的不是对象：{type(data).__name__}')
    if 'error' in data:
        error = data['error']
        message_text = _field(error, 'message', 'bl advisor recommend error') if isinstance(error, dict) else str(error)
        raise RuntimeError(f'bl advisor recommend 失败：{message_text}')
    return data


def advisor_candidate(advisor: dict) -> tuple:
    """从 advisor 返回里挑第一个模态合理的候选。

    返回 (model, None) 或 (None, 拒绝原因)。advisor 是模型目录推荐器，
    当它把输入判成视频/翻译/多模态任务时，推荐结果对文本模型降本没有参考价值。
    """
    intent = advisor.get('intent') if isinstance(advisor.get('intent'), dict) else {}
    outputs = intent.get('outputModality')
    if isinstance(outputs, list) and outputs and 'Text' not in outputs:
        return None, f"advisor 判定输出模态为 {'/'.join(str(x) for x in outputs)}，超出文本模型选型范围"

    result = advisor.get('result') if isinstance(advisor.get('result'), dict) else {}
    recs = result.get('recommendations') if isinstance(result.get('recommendations'), list) else []
    rejected = []
    for rec in recs:
        if not isinstance(rec, dict):
            continue
        model = rec.get('model')
        if not isinstance(model, str) or not model:
            continue
        if is_non_text_model(model):
            rejected.append(model)
            continue
        return model, None
    if rejected:
        return None, f"候选均为非文本模型：{'、'.join(rejected)}"
    return None, 'advisor 未返回可用候选'


def advisor_reference_for_sample(sample: dict, timeout: int) -> dict:
    """对单条样本生成可选参考。只有 role=user 的完整输入才值得送进 advisor。"""
    prompt = (sample.get('prompt') or '').strip()
    role = sample.get('promptRole')
    base = {'promptRole': role, 'promptTruncated': sample.get('promptTruncated', False), 'candidateModel': None}
    if not prompt:
        return {**base, 'skippedReason': '原始输入为空'}
    if sample.get('promptTruncated'):
        return {**base, 'skippedReason': '日志中的 messages 为网关截断字符串，拿不到完整输入与角色'}
    if role != 'user':
        return {**base, 'skippedReason': f'最后一条消息角色为 {role or "未知"}，不是用户需求'}
    try:
        advisor = advisor_recommend_for_prompt(prompt, timeout)
    except (RuntimeError, FileNotFoundError) as exc:
        return {**base, 'advisorError': str(exc)}
    candidate, rejected = advisor_candidate(advisor)
    item = {**base, 'candidateModel': candidate, 'advisor': advisor}
    if rejected:
        item['rejectedReason'] = rejected
    return item


def _avg(values: list) -> float:
    filtered = [v for v in values if v is not None]
    return sum(filtered) / len(filtered) if filtered else 0.0


def rule_recommendations_for_model(model: str, model_samples: list, monitor_row: dict, top_call_total: int, model_count: int) -> list:
    """单个模型的选型规则诊断：只看档位是否偏重、调用是否过度集中。

    金额、账单、余额、缓存/Batch/长上下文降本测算属于 bailian-cost-check；失败率/限流/错误码
    属于 bailian-api-health，本函数都不产出。
    actionSteps 是面向客户的 1/2/3 分步执行建议：只讲业务侧去哪里看、找谁确认、改什么、怎么验证，
    不出现任何取数命令、CLI 参数、金额或节省测算。
    """
    count = len(model_samples)
    calls = monitor_row.get('callCount')
    recs = []

    avg_latency = monitor_row.get('avgCallDuration')
    if isinstance(avg_latency, (int, float)):
        latency_source = f'近 {MONITOR_DAYS} 天全量调用的 callDuration 均值'
    elif model_samples:
        avg_latency = _avg([s['latencyMs'] for s in model_samples])
        latency_source = f'{count} 条样本的 callDuration 均值'
    else:
        avg_latency = None
        latency_source = ''

    if isinstance(avg_latency, (int, float)) and avg_latency > 2000 and not is_light_tier(model):
        first_token = monitor_row.get('avgFirstTokenDuration')
        if isinstance(first_token, (int, float)) and avg_latency > 0:
            ttft_step = (
                f'1、先看耗时构成：{model} 近 {MONITOR_DAYS} 天平均耗时 {avg_latency:.0f}ms，'
                f'首 token 平均 {first_token:.0f}ms（占 {first_token / avg_latency * 100:.0f}%）。'
                '首 token 占比高说明卡在排队或输入侧预填充，总耗时才高说明输出太长或模型本身慢，先定位再判断档位。'
            )
        else:
            ttft_step = (
                f'1、先看耗时构成：{model} 平均耗时 {avg_latency:.0f}ms，'
                '拆开看首 token 时间与生成时间，判断是排队、输入侧预填充还是输出太长。'
            )
        recs.append({
            'priority': 'orange',
            'title': f'{model} 平均耗时 {avg_latency:.0f}ms，当前档位可能偏重',
            'action': '用真实请求验证更轻档位能否满足质量要求，再灰度切换。',
            'actionSteps': [
                ttft_step,
                '2、用真实请求做对比测试：从线上抽 20–50 条真实输入（脱敏后），在测试环境用同系列更轻的档位跑同一套提示词，记录 P95 延迟与答案质量（人工评分或业务指标），确认更轻档位是否够用。',
                '3、按任务分层验证：把简单任务和复杂任务分开跑，确认是否所有任务都需要当前档位；只为复杂任务保留重档位。',
                '4、灰度切换并验证：按 5%–10% 流量灰度到更轻档位，观察 P95 延迟、答案质量和业务指标（回答采纳率、人工返工率）一周，无退化再逐步放量，有退化立即回滚。',
            ],
            'problem': f'{latency_source}为 {avg_latency:.0f}ms，说明当前档位可能重于任务实际需要，可评估同系列更轻的档位。',
            'caution': '切换前必须验证效果；更轻的档位在复杂指令、长文推理上可能退化。',
            'tags': ['MaaS', '模型选型'],
            'source': 'monitor models' if isinstance(monitor_row.get('avgCallDuration'), (int, float)) else 'log inference 采样',
        })

    if model_count >= 2 and isinstance(calls, int) and top_call_total > 0:
        call_share = calls / top_call_total * 100
        if call_share > 70:
            recs.append({
                'priority': 'yellow',
                'title': f'{model} 占选中的 Top 模型调用量 {call_share:.1f}%，建议按任务拆分模型',
                'action': '先按任务难度盘点流量，再把简单任务路由到更轻的档位。',
                'actionSteps': [
                    f'1、先按任务类型盘点：把 {model} 承载的请求拆成简单任务（分类、抽取、意图识别、摘要）和复杂任务（多步推理、长文生成），列出各自的调用量占比。',
                    '2、对简单任务做替换测试：抽 100–200 条真实样本，用同系列更轻的档位跑同一套提示词，比较准确率、P95 延迟和单次 token 用量。',
                    '3、在应用层做路由：按任务类型把请求分别路由到更轻档位和强档位，先从占比最高的单一场景灰度 10% 流量。',
                    '4、验证再扩量：观察分流后各模型调用量占比、准确率、P95 延迟和业务指标 1–2 周，确认质量不掉再扩大路由范围。',
                ],
                'problem': f'近 {MONITOR_DAYS} 天该模型 {calls} 次调用，占选中的 {model_count} 个模型合计 {top_call_total} 次中的 {call_share:.1f}%。',
                'caution': '任务拆分需要业务场景标注，不能仅凭调用量判断。',
                'tags': ['MaaS', '模型选型'],
                'source': 'monitor models',
            })

    return recs


def _sample_avg(group: list, key: str):
    return round(_avg([s[key] for s in group]), 1) if group else None


def analyze_by_model(samples: list, timeout: int, models_by_name: dict, with_advisor: bool):
    """按模型维度聚合：monitor models 的调用量/平均耗时 + 可选的采样 token 结构 + 选型规则诊断。

    遍历 Top 模型列表而不是采样结果：推理日志未开启时仍能输出档位与调用集中度结论。
    """
    by_model: dict[str, list] = {}
    for s in samples:
        by_model.setdefault(s['model'], []).append(s)

    total = len(samples)
    model_names = list(models_by_name.keys())
    top_call_total = sum(m.get('callCount') or 0 for m in models_by_name.values())
    results = []
    for model in model_names:
        group = by_model.get(model, [])
        monitor_row = models_by_name.get(model) or {}
        calls = monitor_row.get('callCount')

        references = []
        if with_advisor:
            references = [advisor_reference_for_sample(s, timeout) for s in group]

        results.append({
            'model': model,
            'callCount': calls,
            'callShareAmongTopPercent': round(calls / top_call_total * 100, 1) if isinstance(calls, int) and top_call_total else None,
            'monitorAvgCallDurationMs': monitor_row.get('avgCallDuration'),
            'monitorAvgFirstTokenDurationMs': monitor_row.get('avgFirstTokenDuration'),
            'sampleCount': len(group),
            'sampleSharePercent': round(len(group) / total * 100, 1) if total else None,
            'avgLatencyMs': _sample_avg(group, 'latencyMs'),
            'avgFirstTokenMs': _sample_avg(group, 'firstTokenMs'),
            'avgInputTokens': _sample_avg(group, 'inputTokens'),
            'avgOutputTokens': _sample_avg(group, 'outputTokens'),
            'ruleRecommendations': rule_recommendations_for_model(model, group, monitor_row, top_call_total, len(model_names)),
            'advisorReferences': references,
        })
    return results


def analyze(workspace_id: str | None, hours: int, max_results: int, top_models: int, timeout: int, with_advisor: bool):
    try:
        samples, warnings, models = collect_samples(workspace_id, hours, max_results, top_models)
    except RuntimeError as e:
        return {'ok': False, 'state': 'error', 'message': str(e)}

    workspace_label = f'业务空间 {workspace_id}' if workspace_id else '账号全部业务空间'
    model_names = [m['model'] for m in models]
    result = {
        'ok': True,
        'state': 'ready',
        'topModels': models,
        'samples': samples,
        'warnings': warnings,
        'recommendationsByModel': [],
        'generatedAt': datetime.now(timezone.utc).isoformat(),
    }

    models_by_name = {m['model']: m for m in models}
    recommendations_by_model = analyze_by_model(samples, timeout, models_by_name, with_advisor)

    advisor_summary = {'requested': with_advisor, 'attempted': 0, 'succeeded': 0, 'failed': 0, 'rejected': 0, 'skipped': 0}
    if with_advisor:
        for rec in recommendations_by_model:
            for item in rec['advisorReferences']:
                if 'advisorError' in item:
                    advisor_summary['failed'] += 1
                    warnings.append(f"{rec['model']}：bl advisor recommend 失败：{item['advisorError']}")
                elif 'skippedReason' in item:
                    advisor_summary['skipped'] += 1
                else:
                    advisor_summary['attempted'] += 1
                    if item.get('candidateModel'):
                        advisor_summary['succeeded'] += 1
                    else:
                        advisor_summary['rejected'] += 1

    sample_note = (
        f'近 {hours} 小时共采样 {len(samples)} 条 SUCCESS 日志'
        if samples else '推理日志未采样，token 结构与任务证据留空'
    )
    result.update({
        'headline': f'已完成 {len(model_names)} 个模型的选型诊断',
        'summary': (
            f'{workspace_label} 近 {MONITOR_DAYS} 天按调用量取 Top {len(model_names)} 非 embedding 模型'
            f'（{"、".join(model_names)}），{sample_note}；'
            f'档位与调用集中度结论来自 monitor models 的真实调用量与平均耗时'
            f'{"，advisor 参考已开启并通过模态过滤" if with_advisor else "；advisor 未启用（加 --with-advisor 可开启可选参考）"}。'
        ),
        'advisor': advisor_summary,
        'recommendationsByModel': recommendations_by_model,
    })
    return result


def main() -> int:
    p = argparse.ArgumentParser(description='百炼选型诊断：近 7 天 Top 非 embedding 模型 → 调用量/平均耗时（+ 可选推理日志 token 结构）→ 档位偏重/调用集中/按任务拆分建议（可选 advisor 参考）。不涉及金额与账单。')
    p.add_argument('--config-file', help=f'bl 配置文件路径（默认 {CONFIG_FILE}）')
    p.add_argument('--workspace-id', help='限定业务空间（默认全部空间）')
    p.add_argument('--hours', type=int, default=DEFAULT_HOURS, help=f'采样近 N 小时的 SUCCESS 日志（默认 {DEFAULT_HOURS}）')
    p.add_argument('--max-results', type=int, default=DEFAULT_MAX_RESULTS, help=f'采样总条数（默认 {DEFAULT_MAX_RESULTS}）')
    p.add_argument('--top-models', type=int, default=DEFAULT_TOP_MODELS, help=f'近 7 天用量前 N 的非 embedding 模型（默认 {DEFAULT_TOP_MODELS}）')
    p.add_argument('--timeout', type=int, default=DEFAULT_TIMEOUT, help=f'advisor recommend 超时秒数（默认 {DEFAULT_TIMEOUT}）')
    p.add_argument('--with-advisor', action='store_true',
                   help='额外调用 bl advisor recommend 作为可选参考（需 API Key，结果会做模态过滤）')
    a = p.parse_args()

    set_config_file(a.config_file)
    try:
        cfg = load_bl_config()
    except RuntimeError as exc:
        print(json.dumps({'ok': False, 'state': 'unconfigured', 'message': str(exc)}, ensure_ascii=False))
        return 1
    set_console_region(cfg['console_region'])

    try:
        result = analyze(a.workspace_id, a.hours, a.max_results, a.top_models, max(30, a.timeout), a.with_advisor)
    except RuntimeError as exc:
        result = {'ok': False, 'state': 'error', 'message': str(exc)}
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result.get('ok') else 1


if __name__ == '__main__':
    sys.exit(main())

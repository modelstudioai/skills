"""Convert text-only Swift trajectories to a candidate Bailian SFT ZIP, without claiming token parity."""

import argparse
import hashlib
import json
import math
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique_object(items):
    value = dict(items)
    require(len(value) == len(items), "JSON 对象有重复键")
    return value


def finite_number(text):
    value = float(text)
    require(math.isfinite(value), "JSON 数值必须有限")
    return value


def parse(value, field):
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value, object_pairs_hook=unique_object, parse_constant=finite_number, parse_float=finite_number)
    except json.JSONDecodeError:
        raise ValueError(f"{field} 中的 JSON 无效") from None


def read_json(path, field):
    raw = path.read_bytes()
    return parse(raw.decode("utf-8"), field), hashlib.sha256(raw).hexdigest()


class Policy:
    """Swift 4.6.0, swift backend. Resolve supervision before merging target messages."""

    def __init__(self, config, mode, target):
        require(mode in ("strict", "intent") and target in ("standard", "per_message", "tool_boundary"),
                "mode 或 target 不支持")
        require(target != "tool_boundary" or mode == "intent", "tool_boundary 改变决策权重，仅允许 intent")
        self.mode, self.target = mode, target
        self.configured = config is not None
        self.risks = set()
        if config is None:
            require(mode == "strict" and target == "standard", "请通过 --config 确认源训练策略")
            self.risks.add("source_config_unverified")
            config = {}
        else:
            require(isinstance(config, dict), "--config 需要 JSON 对象")
            require(config.get("swift_version") == "4.6.0", "需要核实 swift_version，目前仅核对了 4.6.0")
            require(config.get("template") == config.get("agent_template") == "qwen3_5"
                    and config.get("template_backend", "swift") == "swift" and config.get("use_chat_template", True) is True,
                    "需要核实 template、agent_template 和 swift 模板后端")
            require(config.get("loss_scale") in ("default", "last_round", "ignore_empty_think",
                                                 "default+ignore_empty_think", "last_round+ignore_empty_think"),
                    "源 loss_scale 缺失或策略未核实，不能推断权重")
            require(type(config.get("is_binary_loss_scale")) is bool, "请明确布尔值 is_binary_loss_scale")
            for key in ("external_plugins", "custom_register_path", "plugins", "custom_loss", "loss_type", "loss_func"):
                require(not config.get(key), f"{key} 非空，无法按原生 Swift 策略推断")
            for key in ("common_tools_confirmed", "add_non_thinking_prefix", "enable_channel_loss"):
                require(key not in config or type(config[key]) is bool, f"{key} 需要布尔值")
        self.common_tools = config.get("common_tools_confirmed", False)
        self.binary = config.get("is_binary_loss_scale")
        strategy = config.get("loss_scale", "default")
        self.base = "last_round" if strategy.startswith("last_round") else "default"
        if target == "tool_boundary":
            self.risks.add("target_decision_token_reweighted")
        if target != "standard" and "ignore_empty_think" not in strategy:
            self.risks.add("target_masks_empty_think")
        if self.base == "last_round" and target != "standard":
            self.risks.add("last_round_history_and_suffix")

    def check_message(self, msg, path):
        require(isinstance(msg, dict), f"{path} 应为对象")
        role = msg.get("role")
        require("tool_calls" not in msg, f"{path} 已有百炼工具字段或混用了两种格式，请先按原协议核对")
        require(role in ("system", "user", "assistant", "tool_call", "tool_response"),
                f"{path}.role 不属于支持的 Swift 角色")
        fields = {"role", "content", "loss", "loss_scale", "loss_weight"}
        if role == "tool_call":
            fields.update(("id", "tool_call_id"))
        elif role == "tool_response":
            fields.add("tool_call_id")
        require(not msg.keys() - fields, f"{path} 有未映射字段")
        output = role in ("assistant", "tool_call")
        require("loss" not in msg or type(msg["loss"]) is bool, f"{path}.loss 应为布尔值")
        require(output or not msg.get("loss"), f"{path}.loss 输入与工具结果不能参与监督")
        keys = msg.keys() & {"loss_scale", "loss_weight"}
        if not self.configured:
            require(not keys, f"{path} 含独立权重，请先用 --config 核实源策略")
            require(msg.get("loss", output) is output, f"{path}.loss 与默认监督范围不一致，请先提供 --config")
        require(len(keys) <= 1, f"{path} 权重字段冲突")
        if keys:
            key = next(iter(keys))
            if key == "loss_weight":
                require(self.mode == "intent", f"{path}.loss_weight 非 Swift 原生权重，仅允许 intent")
                self.risks.add("non_native_loss_weight")
            value = msg[key]
            require(type(value) in (float, int) and value >= 0 and value <= sys.float_info.max,
                    f"{path}.{key} 权重应为非负有限数")
            require(output or value == 0, f"{path} 非输出消息不能有正权重")
            if msg.get("loss") is False and value:
                require(self.mode == "strict", f"{path}.loss=false 与正权重意图冲突")
                self.risks.add("disabled_positive_scale")
        if role != "tool_call":
            require(isinstance(msg.get("content"), str), f"{path}.content 仅支持文本字符串")
        if role == "tool_response":
            require(msg["content"].strip(), f"{path} 工具返回为空")

    def weight(self, msg, index, last=False):
        # Swift includes tools in get_last_user_round. On a complete trajectory the last response is final.
        default = last or self.base == "default"
        enabled = msg.get("loss", default)
        if msg.get("loss") is False and msg.get("loss_scale"):
            # Merging a parallel group may combine fields from different source messages.
            self.risks.add("disabled_positive_scale")
        value = msg.get("loss_scale", msg.get("loss_weight", 1)) if enabled else 0
        if value and "loss_scale" in msg:
            # Explicit native weights bypass get_loss_scale, including its empty-think filter.
            self.risks.add("explicit_scale_bypasses_empty_think_filter")
        if self.binary and value not in (0, 1):
            if self.mode == "strict":
                value = 1
                self.risks.add("binary_positive_scale_collapsed")
            else:
                self.risks.add("intent_preserves_nonbinary_scale")
        if self.target == "standard":
            require(value == int(default), f"messages[{index}].loss 或权重无法按标准策略表示，请核实 per_message 能力")
            return {}
        return {"loss_weight": value}


def definitions(tools):
    require(isinstance(tools, list), "tools 需要工具定义数组")
    schemas = {}
    for i, tool in enumerate(tools):
        path = f"tools[{i}]"
        require(isinstance(tool, dict) and tool.get("type") == "function", f"{path}.type 应为 function")
        func = tool.get("function")
        require(isinstance(func, dict), f"{path} 缺 function")
        name, schema = func.get("name"), func.get("parameters")
        require(isinstance(name, str) and name.strip() and name not in schemas, f"{path} 工具名无效或重复")
        require(isinstance(func.get("description"), str) and isinstance(schema, dict)
                and schema.get("type", "object") == "object", f"{path}.function 缺 description 或对象 parameters")
        schemas[name] = schema
    return schemas


def check_argument(value, schema, path):
    """Check required fields and JSON types locally. Do not resolve external schemas."""
    require(isinstance(schema, dict), f"{path} 参数定义应为对象")
    types = {"object": dict, "array": list, "string": str, "boolean": bool,
             "integer": int, "number": (int, float), "null": type(None)}
    if "type" in schema:
        allowed = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        require(all(isinstance(t, str) and t in types for t in allowed), f"{path} 未知参数类型")
        require(any(isinstance(value, types[t]) and (type(value) is not bool or t == "boolean")
                    for t in allowed), f"{path} 参数类型与定义不符")
    if isinstance(value, dict):
        required, properties = schema.get("required", []), schema.get("properties", {})
        require(isinstance(required, list) and all(isinstance(k, str) for k in required)
                and isinstance(properties, dict), f"{path} 参数定义有误")
        require(all(k in value for k in required), f"{path} 缺必填参数")
        for key, item in value.items():
            if key in properties:
                check_argument(item, properties[key], path)
            else:
                extra = schema.get("additionalProperties", True)
                require(extra is not False, f"{path} 含未声明的参数")
                if isinstance(extra, dict):
                    check_argument(item, extra, path)
    elif isinstance(value, list) and "items" in schema:
        for item in value:
            check_argument(item, schema["items"], path)


def parse_call(msg, schemas, path):
    require(schemas, f"{path} 缺真实工具定义，请核实 tools，不能覆盖显式空数组")
    call = parse(msg.get("content"), f"{path}.content")
    require(isinstance(call, dict) and {"name", "arguments"} <= call.keys() <= {"name", "arguments", "id"},
            f"{path}.content 需要 name 和 arguments")
    name = call["name"]
    require(isinstance(name, str) and name in schemas, f"{path} 工具名未在 tools 中声明，不能提前补入动态工具")
    args = parse(call["arguments"], f"{path}.arguments")
    require(isinstance(args, dict), f"{path}.arguments 应为 JSON 对象")
    check_argument(args, schemas[name], f"{path}.arguments")
    ids = [obj[key] for obj, key in ((msg, "id"), (msg, "tool_call_id"), (call, "id")) if key in obj]
    require(all(isinstance(v, str) and v.strip() and v == ids[0] for v in ids), f"{path} 调用 ID 无效或冲突")
    function = {"name": name, "arguments": json.dumps(args, ensure_ascii=False, allow_nan=False)}
    return ids[0] if ids else None, function


def call_group(messages, start, schemas, policy, used_ids):
    end = start + 1
    while end < len(messages) and messages[end]["role"] == "tool_call":
        end += 1
    group = messages[start:end]
    responses = messages[end:end + len(group)]
    require(len(group) == len(responses) and all(m["role"] == "tool_response" for m in responses),
            f"messages[{start}] 需要等量紧邻的 tool_response")
    if len(group) > 1:
        require(policy.configured, f"messages[{start}] 并行调用须用 --config 确认源策略")
        policy.risks.add("parallel_call_separators")
    # Swift merges consecutive tool_call messages, taking each field from its first occurrence.
    shared = {}
    if policy.mode == "strict":
        for msg in group:
            for key in ("loss", "loss_scale"):
                if key in msg:
                    shared.setdefault(key, msg[key])
    elif len(group) > 1:
        policy.risks.add("intent_independent_call_weights")
    replies = {}
    for i, response in enumerate(responses, end):
        rid = response.get("tool_call_id")
        if len(group) > 1 or "tool_call_id" in response:
            require(isinstance(rid, str) and rid.strip() and rid not in replies,
                    f"messages[{i}] 返回 ID 缺失或重复，无法配对")
        replies[rid] = response["content"]
    calls, tools = [], []
    for i, msg in enumerate(group, start):
        path = f"messages[{i}]"
        cid, function = parse_call(msg, schemas, path)
        require(cid in replies and cid not in used_ids, f"{path} 调用 ID 缺失、重复或与返回不匹配")
        body = replies.pop(cid)
        if cid is None:
            cid = f"call_{len(used_ids) + 1}"
            require(cid not in used_ids, f"{path} 生成的调用 ID 冲突")
        used_ids.add(cid)
        weight = policy.weight(shared if policy.mode == "strict" else msg, i)
        calls.append({"type": "function", "id": cid, "function": function, **weight})
        tools.append({"role": "tool", "tool_call_id": cid, "content": [{"text": body}]})
    if len(group) > 1 and any(reply["tool_call_id"] != call["id"] for reply, call in zip(responses, calls)):
        policy.risks.add("responses_reordered_by_id")
    return calls, tools, end + len(group)


def check_extra(value):
    if isinstance(value, dict):
        require(not value.keys() & {"loss", "weight", "loss_weight", "lossWeight", "loss_scale", "lossScale"},
                "extra 含无法消费的监督或权重字段")
        for item in value.values():
            check_extra(item)
    elif isinstance(value, list):
        for item in value:
            check_extra(item)


def convert(row, fallback, policy=None):
    policy = policy or Policy(None, "strict", "standard")
    require(isinstance(row, dict), "每行需要一个 JSON 对象")
    require(not row.keys() - {"tools", "messages", "channel", "extra"}, "有无法映射的顶层字段，请保留原件核对")
    messages = row.get("messages")
    require(isinstance(messages, list) and messages, "messages 应为非空数组")
    # Swift accepts either spelling. Only a response immediately paired with native tool_call can pass.
    messages = [{**m, "role": "tool_response"} if isinstance(m, dict) and m.get("role") == "tool" else m
                for m in messages]
    for index, msg in enumerate(messages):
        policy.check_message(msg, f"messages[{index}]")

    output = []
    result = {"messages": output}
    if "tools" in row:
        result["tools"] = parse(row["tools"], "tools")
    elif fallback and any(m["role"] == "tool_call" for m in messages):
        require(policy.common_tools, "缺真实工具定义，--tools 须用 common_tools_confirmed 确认从对话开始共用")
        result["tools"] = fallback
        policy.risks.add("external_common_tools")
    schemas = definitions(result.get("tools", []))
    extra = row.get("extra", {})
    require(isinstance(extra, dict), "extra 应为对象")
    check_extra(extra)
    if "channel" in row:
        require(extra.get("channel", row["channel"]) == row["channel"], "channel 与 extra.channel 冲突")
        extra = {**extra, "channel": row["channel"]}
    if "channel" in extra:
        require(isinstance(extra["channel"], str) and extra["channel"].strip(), "channel 需要非空字符串")
    if extra or "extra" in row:
        result["extra"] = extra

    used_ids = set()
    previous = None
    index = 0
    while index < len(messages):
        msg = messages[index]
        path = f"messages[{index}]"
        role = msg["role"]
        if role == "tool_call":
            require(previous in ("user", "tool_response", "assistant"), f"{path} 缺少调用上下文")
            calls, tools, index = call_group(messages, index, schemas, policy, used_ids)
            if previous != "assistant":
                # Keep a text slot for loaders that require content, without inventing a reply.
                output.append({"role": "assistant", "content": [{"text": ""}]})
                if "loss_weight" in calls[0]:
                    output[-1]["loss_weight"] = calls[0]["loss_weight"]
            elif calls[0].get("loss_weight") != output[-1].get("loss_weight"):
                policy.risks.add("text_call_separator_weight")
            output[-1]["tool_calls"] = calls
            output.extend(tools)
            previous = "tool_response"
            continue

        message = {"role": role, "content": [{"text": msg["content"]}]}
        if role == "tool_response":
            raise ValueError(f"{path} 找不到对应调用")
        if role == "system":
            require(index == 0, f"{path} system 只能放在首条")
        elif role == "user":
            require(previous in (None, "system", "assistant"), f"{path} 用户轮次不完整")
        else:
            require(previous in ("user", "tool_response"), f"{path} 缺少提问或工具返回")
            message.update(policy.weight(msg, index, last=index == len(messages) - 1))
        output.append(message)
        previous = role
        index += 1
    require(previous == "assistant" and output[-1]["content"][0]["text"].strip(), "缺少最终 assistant 答复")
    return result, len(used_ids)


def prepare(source, destination, tools_file=None, *, config=None, mode="strict", target="standard"):
    require(not destination.exists(), "输出目录已存在，请指定新目录")
    config_digest = tools_digest = None
    if isinstance(config, Path):
        config, config_digest = read_json(config, "--config")
        require(isinstance(config, dict), "--config 需要 JSON 对象")
    elif config is not None:
        config_digest = hashlib.sha256(json.dumps(config, sort_keys=True, allow_nan=False).encode()).hexdigest()
    policy = Policy(config, mode, target)
    fallback = []
    if tools_file:
        fallback, tools_digest = read_json(tools_file, "--tools")
        require(definitions(fallback), "--tools 需要非空工具定义")
    stats = {"rows": 0, "tool_rows": 0, "calls": 0, "channels_in_extra": 0,
             "mode": mode, "target": target, "config_sha256": config_digest, "tools_sha256": tools_digest,
             "status": "STRUCTURE_VERIFIED", "check_before_training": "loss_scale=" + (
                 policy.base if target == "standard" else target),
             "encoding_checks": ["input_ids", "labels", "loss_scale", "empty_think", "separators",
                                 "suffix", "truncation", "channel"]}
    source_hash, data_hash = hashlib.sha256(), hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        folder = Path(tmp) / "output"
        folder.mkdir(mode=0o700)
        data = folder / "data.jsonl"
        with source.open("rb") as lines, data.open("xb") as out:
            for number, line in enumerate(lines, 1):
                source_hash.update(line)
                try:
                    result, count = convert(parse(line.decode("utf-8"), "记录"), fallback, policy)
                    encoded = (json.dumps(result, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
                except (UnicodeError, RecursionError, OverflowError):
                    raise ValueError(f"第 {number} 行 文本编码、嵌套深度或数值无效") from None
                except ValueError as exc:
                    raise ValueError(f"第 {number} 行 {exc}") from None
                out.write(encoded)
                data_hash.update(encoded)
                stats["rows"] += 1
                stats["tool_rows"] += int(count > 0)
                stats["calls"] += count
                stats["channels_in_extra"] += int("channel" in result.get("extra", {}))
        require(stats["rows"], "输入文件为空")
        stats.update(source_sha256=source_hash.hexdigest(), data_sha256=data_hash.hexdigest(),
                     encoding_risks=sorted(policy.risks))
        if stats["calls"]:
            stats["verify_call_supervision"] = True
        info = zipfile.ZipInfo("data.jsonl")
        info.compress_type = zipfile.ZIP_DEFLATED
        with zipfile.ZipFile(folder / "data.zip", "x") as archive:
            with data.open("rb") as src, archive.open(info, "w", force_zip64=True) as dst:
                shutil.copyfileobj(src, dst)
        (folder / "manifest.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
        folder.rename(destination)
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Swift Agent JSONL")
    parser.add_argument("destination", type=Path, help="new output directory")
    parser.add_argument("--tools", type=Path, help="confirmed static definitions for missing tools on call rows only")
    parser.add_argument("--config", type=Path, help="verified Swift settings, a JSON object")
    parser.add_argument("--mode", choices=("strict", "intent"), default="strict")
    parser.add_argument("--target", choices=("standard", "per_message", "tool_boundary"), default="standard")
    parser.add_argument("--summary", action="store_true", help="print a delivery receipt and keep full checks in manifest.json")
    args = parser.parse_args()
    try:
        receipt = prepare(args.source, args.destination, args.tools,
                          config=args.config, mode=args.mode, target=args.target)
        if args.summary:
            # Keep the full manifest for replay. Only routine template checks stay out of the handoff.
            routine = {"target_masks_empty_think", "explicit_scale_bypasses_empty_think_filter"}
            receipt = {key: receipt[key] for key in (
                "status", "mode", "target", "rows", "tool_rows", "calls", "channels_in_extra",
                "check_before_training", "source_sha256", "data_sha256", "config_sha256", "tools_sha256"
            )} | {"manifest": "manifest.json",
                  "review_items": [item for item in receipt["encoding_risks"] if item not in routine]}
        print(json.dumps(receipt))
    except (OSError, ValueError, RecursionError) as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()

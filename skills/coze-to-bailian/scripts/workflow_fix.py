#!/usr/bin/env python3
"""Offline migration audit and guarded edits. No cloud calls or credential values in reports."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile

MAX_BYTES = 20 * 1024 * 1024
REF = re.compile(r"\$\{([^{}.]+)\.([^{}]+)\}")
SECRET_KEYS = {"apikey", "accesstoken", "refreshtoken", "password", "secretkey", "clientsecret", "authorization", "privatekey"}
SECRET_LITERAL = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{12,}")
PLACEHOLDER = re.compile(r"^(?:\$\{[^}]+\}|\{\{[^}]+\}\}|<[^>]+>|REDACTED|MASKED|YOUR_[A-Z0-9_]+|API_KEY|ACCESS_TOKEN|SECRET|PASSWORD|TOKEN|\*+)$")


class SafeError(Exception):
    pass


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pointer_part(value):
    return str(value).replace("~", "~0").replace("/", "~1")


def walk(value, path=""):
    yield path, value
    if isinstance(value, dict):
        for key, item in value.items():
            yield from walk(item, path + "/" + pointer_part(key))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from walk(item, path + "/" + str(i))


def read_bytes(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise SafeError("Input exceeds the 20 MiB local audit limit; inspect it separately.")
    return path.read_bytes()


def parse(raw, suffix):
    try:
        text = raw.decode("utf-8-sig")
        if suffix.lower() in (".yaml", ".yml"):
            # JSON is a YAML subset; keep JSON-only artifacts dependency-free.
            try:
                return json.loads(text)
            except ValueError:
                pass
            try:
                import yaml
            except ImportError:
                raise SafeError("YAML mode needs PyYAML; use a target canvas JSON or an available runtime.")
            try:
                return yaml.safe_load(text)
            except yaml.YAMLError:
                raise SafeError("Invalid YAML; source text omitted to protect secrets.")
        return json.loads(text)
    except (ValueError, UnicodeError):
        raise SafeError("Invalid UTF-8 JSON; source text omitted to protect secrets.")


def load(path):
    raw = read_bytes(path)
    if Path(path).suffix.lower() != ".zip":
        return parse(raw, Path(path).suffix), digest(raw)
    try:
        with zipfile.ZipFile(path) as z:
            names = [i for i in z.infolist() if not i.is_dir() and Path(i.filename).name == "template.yml"]
            if len(names) != 1:
                raise SafeError("ZIP needs exactly one template.yml for target audit; convert source ZIP first.")
            info = names[0]
            if info.file_size > MAX_BYTES or info.file_size > max(1, info.compress_size) * 1000:
                raise SafeError("ZIP payload exceeds safe local audit limits.")
            payload = z.read(info)
            return parse(payload, ".yml"), digest(raw)
    except (zipfile.BadZipFile, RuntimeError):
        raise SafeError("Unreadable ZIP; no files were extracted.")


def canvas_of(value):
    if isinstance(value, dict) and isinstance(value.get("nodes"), list) and isinstance(value.get("edges"), list):
        return value
    workflow = value.get("workflow") if isinstance(value, dict) else None
    graph = workflow.get("graph") if isinstance(workflow, dict) else None
    if isinstance(graph, dict) and isinstance(graph.get("nodes"), list) and isinstance(graph.get("edges"), list):
        return graph
    raise SafeError("No target nodes/edges canvas found; obtain a parsed canvas or workflow.graph.")


def graph_scopes(graph, path=""):
    yield path, graph
    for i, node in enumerate(graph["nodes"]):
        if not isinstance(node, dict):
            continue
        config = node.get("config", {})
        param = config.get("nodeParam", {}) if isinstance(config, dict) else {}
        block = param.get("block") if isinstance(param, dict) else None
        if isinstance(block, dict) and isinstance(block.get("nodes"), list) and isinstance(block.get("edges"), list):
            yield from graph_scopes(block, f"{path}/nodes/{i}/config/nodeParam/block")


def audit(value, sha=""):
    findings = []

    def add(case, level, kind, path):
        item = {"case": case, "level": level, "kind": kind, "path": path}
        if item not in findings:
            findings.append(item)

    # Never include source values in diagnostic output.
    for path, item in walk(value):
        if isinstance(item, dict):
            for key, val in item.items():
                norm = re.sub(r"[^a-z]", "", str(key).lower())
                if norm in SECRET_KEYS and isinstance(val, str) and val.strip() and not PLACEHOLDER.fullmatch(val.strip()):
                    add("W06", "error", "possible_literal_credential", path + "/" + pointer_part(key))
            # Header descriptors often encode the sensitive key as data, not a dict key.
            header_name = item.get("key", item.get("name"))
            header_value = item.get("value")
            if isinstance(header_name, str) and re.sub(r"[^a-z]", "", header_name.lower()) in SECRET_KEYS:
                if isinstance(header_value, str) and header_value.strip() and not PLACEHOLDER.fullmatch(header_value.strip()):
                    add("W06", "error", "possible_literal_credential", path + "/value")
        if isinstance(item, str):
            if re.search(r"(?:https?://[^\s/]+\.invalid\b|\bUnknown_[A-Za-z0-9_-]+)", item):
                add("W02", "error", "unresolved_placeholder", path)
            if SECRET_LITERAL.search(item):
                add("W06", "error", "possible_secret_in_text", path)
            if re.search(r"https?://\S+[?&](?:signature|token|expires|x-oss-signature|x-amz-signature)=", item, re.I):
                add("W17", "warning", "temporary_or_signed_url", path)
            if re.search(r"\bparams\s*=\s*params\b|\bargs\.params\b|async\s+(?:def|function)\s+main\s*\(", item):
                add("W09", "warning", "source_entrypoint_needs_review", path)
            if re.search(r"\.slice\([^)]*indexOf\(['\"]\[['\"]\)|\.lastIndexOf\(['\"]\]['\"]\)", item):
                add("W10", "warning", "json_substring_parser_needs_review", path)

    try:
        graph = canvas_of(value)
    except SafeError:
        add("W14", "error", "unsupported_input", "")
        return {"input_sha256": sha, "target_canvas_found": False, "findings": findings, "static_pass": False}
    scopes = list(graph_scopes(graph))
    nodes = {}
    top_types = [n.get("type") for n in graph["nodes"] if isinstance(n, dict)]
    if "Start" not in top_types or "End" not in top_types:
        add("W14", "error", "target_start_or_end_missing", "/nodes")
    for path, scope in scopes:
        local_ids = set()
        for i, node in enumerate(scope["nodes"]):
            np = f"{path}/nodes/{i}"
            if not isinstance(node, dict) or not isinstance(node.get("id"), str) or not node["id"]:
                add("W14", "error", "invalid_node", np)
                continue
            nid = node["id"]
            local_ids.add(nid)
            if not isinstance(node.get("type"), str) or not re.match(r"^[A-Z]", node["type"]):
                add("W02", "error", "source_or_unconfirmed_node_type", np + "/type")
            if nid in nodes:
                add("W14", "error", "duplicate_node_id", np + "/id")
            nodes[nid] = node
            if str(node.get("type", "")).lower().startswith("unknown"):
                add("W02", "error", "unknown_node_type", np + "/type")
            config = node.get("config", {})
            param = config.get("nodeParam", {}) if isinstance(config, dict) else {}
            if not isinstance(param, dict):
                add("W14", "error", "invalid_node_param", np + "/config/nodeParam")
                continue
            if node.get("type") == "Retrieval" and not param.get("knowledgeBaseCodeList"):
                add("W07", "error", "knowledge_binding_empty", np + "/config/nodeParam/knowledgeBaseCodeList")
            if node.get("type") == "MCP" and (not param.get("serverCode") or not param.get("toolName")):
                add("W05", "error", "mcp_target_missing", np + "/config/nodeParam")
            if node.get("type") == "Iterator" and not isinstance(param.get("block"), dict):
                add("W10", "error", "iterator_block_missing", np + "/config/nodeParam")
            if node.get("type") in ("Judge", "Classifier"):
                add("W11", "warning", "branch_semantics_require_runtime_test", np)
            if node.get("type") == "Script":
                add("W09", "warning", "code_requires_target_execution", np)
            if node.get("type") == "Iterator":
                add("W10", "warning", "iterator_contract_requires_runtime_test", np)
            if node.get("type") == "LLM":
                add("W08", "warning", "model_and_output_require_runtime_test", np)
        edge_ids = set()
        for i, edge in enumerate(scope["edges"]):
            ep = f"{path}/edges/{i}"
            if not isinstance(edge, dict):
                add("W14", "error", "invalid_edge", ep)
                continue
            if edge.get("id") is not None:
                eid = str(edge["id"])
                if eid in edge_ids:
                    add("W14", "error", "duplicate_edge_id", ep + "/id")
                edge_ids.add(eid)
            for field in ("source", "target"):
                if edge.get(field) not in local_ids:
                    add("W11", "error", "edge_endpoint_missing_in_scope", ep + "/" + field)
    for path, item in walk(graph):
        if not isinstance(item, str):
            continue
        for nid, field in REF.findall(item):
            if nid == "sys":
                continue
            if nid not in nodes:
                add("W08", "error", "reference_node_missing", path)
                continue
            node = nodes[nid]
            conf = node.get("config", {})
            known = set()
            if isinstance(conf, dict):
                for group in ("inputParams", "outputParams"):
                    for entry in conf.get(group, []) if isinstance(conf.get(group, []), list) else []:
                        if isinstance(entry, dict) and isinstance(entry.get("key"), str):
                            known.add(entry["key"])
            head = field.split(".", 1)[0].strip("[]")
            if head not in known and not (node.get("type") == "Iterator" and head == "index"):
                add("W08", "warning", "reference_field_needs_schema_review", path)
    return {"input_sha256": sha, "target_canvas_found": True, "nodes_including_blocks": len(nodes), "graph_scopes": len(scopes), "findings": findings, "static_pass": not any(f["level"] == "error" for f in findings), "runtime_verified": False}


def strict_equal(a, b):
    return json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)


def tokens(pointer):
    if not isinstance(pointer, str) or not pointer.startswith("/") or re.search(r"~(?![01])", pointer):
        raise SafeError("Patch path must be a non-root JSON Pointer.")
    result = [t.replace("~1", "/").replace("~0", "~") for t in pointer[1:].split("/")]
    if result[0] not in ("nodes", "edges", "globalConfig", "isNewWorkFlow"):
        raise SafeError("Patch path must be within the target canvas.")
    return result


def locate(container, token):
    if isinstance(container, dict) and token in container:
        return container[token]
    if isinstance(container, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and int(token) < len(container):
        return container[int(token)]
    raise SafeError("Patch path does not exist.")


def apply_patch(value, plan, sha):
    if not isinstance(plan, dict) or plan.get("source_sha256") != sha:
        raise SafeError("Patch source_sha256 does not match the current input.")
    operations = plan.get("operations")
    if not isinstance(operations, list) or not operations:
        raise SafeError("Patch needs a nonempty operations array.")
    canvas_of(value)
    result = copy.deepcopy(value)
    changed = []
    for op in operations:
        if not isinstance(op, dict) or op.get("op") not in ("test", "replace", "add", "remove"):
            raise SafeError("Unsupported patch operation.")
        parts = tokens(op.get("path"))
        parent = result
        for part in parts[:-1]:
            parent = locate(parent, part)
        last = parts[-1]
        action = op["op"]
        if action == "add":
            if "value" not in op:
                raise SafeError("Add requires value.")
            if isinstance(parent, dict) and last not in parent:
                parent[last] = copy.deepcopy(op["value"])
            elif isinstance(parent, list) and last == "-":
                parent.append(copy.deepcopy(op["value"]))
            else:
                raise SafeError("Add needs a new object key or array append '-'.")
        else:
            old = locate(parent, last)
            check = "value" if action == "test" else "expected"
            if check not in op or not strict_equal(old, op[check]):
                raise SafeError("Patch precondition failed; source values omitted.")
            if action == "test":
                continue
            if action == "replace" and "value" not in op:
                raise SafeError("Replace requires value.")
            key = int(last) if isinstance(parent, list) else last
            if action == "replace":
                parent[key] = copy.deepcopy(op["value"])
            else:
                del parent[key]
        changed.append({"op": action, "path": op["path"]})
    before = audit(value)
    after = audit(result)
    # Conservative gate: no newly detected error at a different location.
    # Reindexing unresolved errors may require fixing those errors before writing.
    def errors(report):
        counts = {}
        for f in report["findings"]:
            if f["level"] == "error":
                sig = (f["case"], f["kind"], f["path"])
                counts[sig] = counts.get(sig, 0) + 1
        return counts
    b, a = errors(before), errors(after)
    if any(count > b.get(sig, 0) for sig, count in a.items()):
        raise SafeError("Patch introduces new static errors; no output written.")
    return result, changed, after


def normalized_canvas(value, ignore_layout=False):
    graph = copy.deepcopy(canvas_of(value))
    for _, scope in graph_scopes(graph):
        if ignore_layout:
            for node in scope["nodes"]:
                if isinstance(node, dict):
                    for k in ("x", "y", "width", "height", "selected", "position"):
                        node.pop(k, None)
            for edge in scope["edges"]:
                if isinstance(edge, dict):
                    edge.pop("selected", None)
        scope["nodes"].sort(key=lambda n: str(n.get("id", "")) if isinstance(n, dict) else "")
        scope["edges"].sort(key=lambda e: json.dumps(e, sort_keys=True, ensure_ascii=False))
    return graph


def diff_paths(a, b, path=""):
    if type(a) is not type(b):
        return [path]
    if isinstance(a, dict):
        result = []
        for key in sorted(a.keys() | b.keys()):
            p = path + "/" + pointer_part(key)
            result.extend([p] if key not in a or key not in b else diff_paths(a[key], b[key], p))
        return result
    if isinstance(a, list):
        if len(a) != len(b):
            return [path]
        return [p for i, (x, y) in enumerate(zip(a, b)) for p in diff_paths(x, y, path + "/" + str(i))]
    return [] if a == b else [path]


def classify_response(value):
    signals = []
    failures, pending, successes, uncertain = [], [], [], []

    def signal(group, kind, path):
        group.append(kind)
        signals.append({"kind": kind, "path": path})

    def inspect(v, path="", depth=0):
        if depth > 30:
            signal(uncertain, "nesting_limit", path)
            return
        if isinstance(v, dict):
            for key, item in v.items():
                p = path + "/" + pointer_part(key)
                norm = re.sub(r"[^a-z]", "", key.lower())
                if norm in ("success", "ok"):
                    if item is False or item == "false":
                        signal(failures, "business_false", p)
                    elif item is True or item == "true":
                        signal(successes, "positive_flag", p)
                if norm == "iserror" and (item is True or item == "true"):
                    signal(failures, "tool_error", p)
                if norm in ("error", "errormessage", "errmsg") and item not in (None, "", False, 0, [], {}):
                    signal(failures, "nonempty_error", p)
                if norm in ("code", "errorcode", "statuscode") and not isinstance(item, (dict, list)):
                    token = str(item).upper()
                    if token in ("0", "200", "OK", "SUCCESS"):
                        signal(successes, "recognized_success_code", p)
                    elif token in ("401", "403", "400", "404", "429", "500", "100004") or re.search(r"FAIL|ERROR|INVALID|DENIED|UNAUTH", token):
                        signal(failures, "recognized_failure_code", p)
                    elif item not in (None, ""):
                        signal(uncertain, "unknown_code", p)
                if norm in ("status", "state", "taskstatus") and isinstance(item, str):
                    token = item.upper()
                    if token in ("PENDING", "RUNNING", "PROCESSING", "QUEUED", "SUBMITTED", "IN_PROGRESS"):
                        signal(pending, "task_not_terminal", p)
                    elif token in ("FAILED", "ERROR", "CANCELED", "CANCELLED", "REJECTED", "TIMEOUT"):
                        signal(failures, "task_failed", p)
                    elif token in ("SUCCESS", "SUCCEEDED", "COMPLETED", "DONE"):
                        signal(successes, "terminal_success_signal", p)
                    else:
                        signal(uncertain, "unknown_status", p)
                elif norm in ("status", "state", "taskstatus") and item is not None:
                    signal(uncertain, "unknown_status", p)
                if norm in ("taskid", "traceid") and item:
                    signal(uncertain, "task_id_requires_terminal_check", p)
                inspect(item, p, depth + 1)
        elif isinstance(v, list):
            for i, item in enumerate(v):
                inspect(item, path + "/" + str(i), depth + 1)
        elif isinstance(v, str):
            try:
                decoded = json.loads(v)
            except ValueError:
                if re.search(r"\b(?:APIKEY|Unauthorized|AUTHENTICATION_FAILED)\b|\b401\b|\bsuccess\s*[:=]\s*false\b", v, re.I):
                    signal(failures, "error_in_tool_text", path)
                return
            if isinstance(decoded, (dict, list)):
                inspect(decoded, path + "/@json", depth + 1)

    inspect(value)
    state = "failed" if failures else "pending" if pending else "unconfirmed" if uncertain else "success_candidate" if successes else "unconfirmed"
    return {"state": state, "signals": signals, "artifact_verified": False, "note": "Positive response signals never prove a saved canvas or a valid final artifact."}


def write_new(path, raw):
    path = Path(path)
    if path.exists() or path.is_symlink():
        raise SafeError("Output already exists; choose a new path.")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".workflow-fix-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        # Link creates the final name atomically, without replacing a raced-in file.
        os.link(temp, path)
    finally:
        os.unlink(temp)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def pack(path, output):
    raw = read_bytes(path)
    value = parse(raw, ".yml")
    report = audit(value, digest(raw))
    if not report["static_pass"]:
        raise SafeError("DSL has static errors; audit and repair it before packing.")
    import io
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("template.yml", raw)
        z.writestr("md5.txt", hashlib.md5(raw).hexdigest())
    write_new(output, buf.getvalue())
    return {"packed": True, "template_sha256": digest(raw), "md5": hashlib.md5(raw).hexdigest(), "warning_count": sum(f["level"] == "warning" for f in report["findings"]), "runtime_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("audit")
    p.add_argument("input")
    p.add_argument("--out")
    p = sub.add_parser("patch")
    p.add_argument("input")
    p.add_argument("plan")
    p.add_argument("--out", required=True)
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("expected")
    p.add_argument("actual")
    p.add_argument("--ignore-layout", action="store_true")
    p = sub.add_parser("response")
    p.add_argument("input")
    p = sub.add_parser("pack")
    p.add_argument("input")
    p.add_argument("--out", required=True)
    args = parser.parse_args()
    code = 0
    try:
        if args.command == "audit":
            value, sha = load(args.input)
            result = audit(value, sha)
            if args.out:
                write_new(args.out, json_bytes(result))
            code = 0 if result["static_pass"] else 2
        elif args.command == "patch":
            if Path(args.input).resolve() == Path(args.out).resolve():
                raise SafeError("Cannot overwrite the source canvas.")
            value, sha = load(args.input)
            # Patches target JSON canvas only, not the whole YAML template wrapper.
            if canvas_of(value) is not value:
                raise SafeError("Patch needs root nodes/edges canvas JSON.")
            plan, _ = load(args.plan)
            revised, changes, report = apply_patch(value, plan, sha)
            if args.write:
                write_new(args.out, json_bytes(revised))
            result = {"dry_run": not args.write, "written": args.write, "source_sha256": sha, "changes": changes, "after_audit": report}
        elif args.command == "compare":
            a, _ = load(args.expected)
            b, _ = load(args.actual)
            paths = diff_paths(normalized_canvas(a, args.ignore_layout), normalized_canvas(b, args.ignore_layout))
            result = {"equal": not paths, "ignore_layout": args.ignore_layout, "changed_paths": paths, "runtime_verified": False}
            code = 0 if not paths else 2
        elif args.command == "response":
            value, _ = load(args.input)
            result = classify_response(value)
            code = {"failed": 2, "pending": 3, "unconfirmed": 4, "success_candidate": 0}[result["state"]]
        else:
            result = pack(args.input, args.out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return code
    except SafeError as e:
        print(json.dumps({"error": str(e), "written": False}, ensure_ascii=False))
        return 2
    except (OSError, TypeError, KeyError, AttributeError):
        print(json.dumps({"error": "Input shape or filesystem failure; sensitive details omitted.", "written": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

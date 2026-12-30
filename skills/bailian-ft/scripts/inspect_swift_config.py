"""Read resolved Swift arguments without executing a command or copying arbitrary fields."""

import argparse
import json
import re
import shlex
import sys
from pathlib import Path


STRINGS = {"swift_version", "template", "agent_template", "tokenizer", "loss_scale", "truncation_strategy"}
BOOL = {"is_binary_loss_scale", "add_non_thinking_prefix", "enable_channel_loss"}
REQUIRED = STRINGS | BOOL | {"max_length"}
OPTIONAL = {"template_backend", "use_chat_template", "common_tools_confirmed", "enable_thinking"}
CUSTOM = {"plugins", "external_plugins", "custom_register_path", "loss_type", "loss_func", "custom_loss"}
KNOWN = REQUIRED | OPTIONAL | CUSTOM


def require(ok, code):
    if not ok:
        raise ValueError(code)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), "duplicate_option")
    return d


def parse_cli(text):
    words = shlex.split(text.replace("\\\n", " "), comments=True)
    require(words and any(w in {"sft", "swift", "megatron"} for w in words), "expected_swift_command")
    options = []
    for index, token in enumerate(words):
        require(not any(x in token for x in (";", "|", "&", "`", "$(", "\n")), "use_resolved_arguments")
        if not token.startswith("--"):
            continue
        key, sep, value = token[2:].partition("=")
        key = key.replace("-", "_")
        if key not in KNOWN:
            continue
        if not sep:
            require(index + 1 < len(words) and not words[index + 1].startswith("--"), "missing_argument")
            value = words[index + 1]
        if key in BOOL | {"use_chat_template", "common_tools_confirmed", "enable_thinking"}:
            require(value.lower() in {"true", "false"}, "unresolved_boolean")
            value = value.lower() == "true"
        elif key == "max_length":
            require(value.isdecimal(), "unresolved_length")
            value = int(value)
        options.append((key, value))
    return unique(options)


def inspect(text):
    if text.lstrip().startswith("{"):
        args = json.loads(text, object_pairs_hook=unique)
    else:
        args = parse_cli(text)
    require(not any(args.get(key) for key in CUSTOM), "custom_training_code")
    out = {key: args[key] for key in sorted(REQUIRED | OPTIONAL) if key in args}
    for key, value in out.items():
        if key == "max_length":
            require(type(value) is int and value > 0, "invalid_max_length")
        elif key in STRINGS | {"template_backend"}:
            require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_+./:@-]+", value)
                    and "://" not in value, "unresolved_string")
        else:
            require(type(value) is bool, "unresolved_boolean")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("training_args", type=Path, help="resolved JSON or a single inert Swift command")
    p.add_argument("output", type=Path, help="new local JSON file")
    a = p.parse_args()
    try:
        args = inspect(a.training_args.read_text(encoding="utf-8"))
        missing = sorted(REQUIRED - args.keys())
        if missing:
            print(json.dumps({"status": "BLOCKED", "missing": missing}))
            return 1
        with a.output.open("x", encoding="utf-8") as stream:
            json.dump(args, stream, ensure_ascii=False, sort_keys=True)
            stream.write("\n")
        print(json.dumps({"status": "CONFIG_EXTRACTED", "fields": sorted(args)}))
        return 0
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        # Parser errors may include user inputs. Never copy the command into reports.
        code = str(exc) if type(exc) is ValueError and re.fullmatch("[a-z_]{3,40}", str(exc)) else type(exc).__name__
        print(json.dumps({"status": "BLOCKED", "error": code}))
        return 1


if __name__ == "__main__":
    sys.exit(main())

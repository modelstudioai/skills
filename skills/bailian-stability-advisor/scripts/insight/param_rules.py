# -*- coding: utf-8 -*-
"""PARAM_RULES 执行体：由失败请求采样在本地解析出 parameter / value / issue / fix。
规则表在 data.PARAM_RULES；拿不到请求体时返回 None，由上层标 contentAvailable=false。"""

from . import data

__all__ = ['diagnose_params']


def _match(rule, code, msg):
    w = rule["when"]
    if w.get("code") and w["code"] != code:
        return False
    if w.get("msg_contains") and w["msg_contains"].lower() not in (msg or "").lower():
        return False
    return True


def diagnose(code, msg, request_body=None):
    """命中第一条规则；返回 {parameter, value, issue, fix, provenance} 或 None。"""

    for rule in data.PARAM_RULES:
        if _match(rule, code, msg):
            parameter = rule["parameter"]
            value = None
            if request_body and isinstance(request_body, dict) and isinstance(parameter, str):
                for field in parameter.split("/"):
                    field = field.strip().strip("<>")
                    if field in request_body:
                        value = request_body[field]
                        parameter = field
                        break
            return {"parameter": parameter, "value": value,
                    "issue": rule["issue"], "fix": rule["fix"],
                    "provenance": rule["provenance"]}
    return None
if __name__ == "__main__":
    import sys
    print("param_rules: library module imported by stability_insight.py, not a standalone script", file=sys.stderr)
    sys.exit(0)


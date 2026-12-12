#!/usr/bin/env python3
"""Decision skill entry command — call Bailian decision-model-preview (System One).

Usage:
    python3 scripts/decision.py <request.json> [--base-url URL] [--model M] [--timeout S] [--raw]

Reads the API key from the DASHSCOPE_API_KEY environment variable and POSTs
{model, state, questions} to {BASE_URL}/compatible-mode/v1/systemone, then
parses and validates the response before printing it as JSON.

Exit codes: 0 success, 2 invalid request, 3 API/network error, 4 response validation failed.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://ws-zginl5mzcgteei09.cn-beijing.maas.aliyuncs.com"
DEFAULT_MODEL = "decision-model-preview"
ENDPOINT_PATH = "/compatible-mode/v1/systemone"
QUESTION_TYPES = ("choice", "noul", "score")
NUL_THRESHOLD = 0.5  # noul >= 0.5 means "yes"


def eprint(payload):
    sys.stderr.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def fail(code, message, **details):
    eprint({"ok": False, "error": {"code": code, "message": message, **details}})
    sys.exit(code)


def load_request(path):
    try:
        if path == "-":
            raw = sys.stdin.read()
        else:
            with open(path, "rb") as f:
                raw = f.read().decode("utf-8")
        return json.loads(raw)
    except (OSError, ValueError) as exc:
        fail(2, f"Cannot read request file: {exc}", request_file=path)


def validate_request(request):
    """Validate the request structure; returns (state, questions)."""
    if not isinstance(request, dict):
        fail(2, "Request root must be a JSON object.")
    state = request.get("state")
    if not isinstance(state, dict) or not state:
        fail(2, "'state' must be a non-empty object describing the business context.")
    questions = request.get("questions")
    if not isinstance(questions, dict) or not questions:
        fail(2, "'questions' must be a non-empty object of decision questions.")
    for key, question in questions.items():
        where = f"questions.{key}"
        if not isinstance(question, dict):
            fail(2, f"{where} must be an object.")
        qtype = question.get("type")
        if qtype not in QUESTION_TYPES:
            fail(2, f"{where}.type must be one of {QUESTION_TYPES}; got {qtype!r}.")
        instructions = question.get("instructions")
        if not isinstance(instructions, str) or not instructions.strip():
            fail(2, f"{where}.instructions must be a non-empty string.")
        criteria = question.get("criteria")
        if qtype == "choice":
            if not isinstance(criteria, dict) or not criteria:
                fail(2, f"{where} (choice) requires a non-empty criteria map of {{option_key: description}}.")
            for option_key, desc in criteria.items():
                if not isinstance(option_key, str) or not option_key:
                    fail(2, f"{where}.criteria option keys must be non-empty strings.")
                if not isinstance(desc, str) or not desc.strip():
                    fail(2, f"{where}.criteria[{option_key!r}] description must be a non-empty string.")
        elif qtype == "score":
            if not isinstance(criteria, list) or not criteria:
                fail(2, f"{where} (score) requires a non-empty ordered criteria array of level descriptions "
                        "(from mildest to most severe).")
            for index, desc in enumerate(criteria):
                if not isinstance(desc, str) or not desc.strip():
                    fail(2, f"{where}.criteria[{index}] must be a non-empty level description.")
        else:  # noul
            if criteria is not None:
                fail(2, f"{where} (noul) must not carry criteria.")
    return state, questions


def build_payload(request, model):
    state, questions = validate_request(request)
    payload_model = request.get("model", model)
    if not isinstance(payload_model, str) or not payload_model.strip():
        fail(2, "'model', when present, must be a non-empty string.")
    return {"model": payload_model, "state": state, "questions": questions}


def call_api(payload, base_url, timeout):
    api_key = os.environ.get("DASHSCOPE_API_KEY", "").strip()
    if not api_key:
        fail(3, "DASHSCOPE_API_KEY environment variable is not set; "
                "provide it through the bl CLI auth chain (--api-key > DASHSCOPE_API_KEY > bl auth login) "
                "or ask the operator to inject it into the runtime environment.")
    url = base_url.rstrip("/") + ENDPOINT_PATH
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "Authorization": api_key,  # raw key, per the official example
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001 - best effort error body
            pass
        message = "decision model API returned HTTP %s." % exc.code
        if exc.code in (401, 403):
            message += " Check the DASHSCOPE_API_KEY auth header and workspace endpoint access."
        fail(3, message, http_status=exc.code, url=url, response=detail[:2000])
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        fail(3, f"Cannot reach decision model API: {exc}", url=url)
    except ValueError as exc:
        fail(3, f"Response is not valid JSON: {exc}", url=url)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_answers(questions, answers):
    """Validate each answer against its question; returns (checked, problems, notes)."""
    checked, problems, notes = {}, [], []
    for key, question in questions.items():
        where = f"answers.{key}"
        answer = answers.get(key)
        if not isinstance(answer, dict):
            problems.append(f"{where}: missing or not an object.")
            continue
        qtype, criteria = question["type"], question.get("criteria")
        if answer.get("type") != qtype:
            problems.append(f"{where}.type is {answer.get('type')!r}, expected {qtype!r}.")
            continue
        checked[key] = qtype
        confidence = answer.get("confidence")
        if confidence is not None and (not _is_number(confidence) or not 0.0 <= confidence <= 1.0):
            problems.append(f"{where}.confidence must be within [0, 1].")
        probabilities = answer.get("probabilities")
        if qtype == "choice":
            picked = answer.get("choice")
            if picked not in criteria:
                problems.append(f"{where}.choice {picked!r} is not one of the criteria keys {sorted(criteria)}.")
            if probabilities is not None:
                if not isinstance(probabilities, dict):
                    problems.append(f"{where}.probabilities must be an object.")
                else:
                    unknown = [str(k) for k in probabilities if k not in criteria]
                    if unknown:
                        problems.append(f"{where}.probabilities has unknown options: {unknown}.")
        elif qtype == "noul":
            noul = answer.get("noul")
            if not _is_number(noul) or not 0.0 <= noul <= 1.0:
                problems.append(f"{where}.noul must be a number within [0, 1].")
        else:  # score
            score, top = answer.get("score"), len(criteria) - 1
            if not _is_number(score) or not 0.0 <= score <= float(top):
                problems.append(f"{where}.score must be a number within [0, {top}].")
            if probabilities is not None:
                if not isinstance(probabilities, dict):
                    problems.append(f"{where}.probabilities must be an object.")
                else:
                    allowed = {str(i) for i in range(len(criteria))}
                    unknown = [str(k) for k in probabilities if str(k) not in allowed]
                    if unknown:
                        problems.append(f"{where}.probabilities has unknown levels: {unknown}.")
    extra = [k for k in answers if k not in questions]
    if extra:
        notes.append(f"Unrequested answer keys ignored: {extra}.")
    return checked, problems, notes


def main():
    parser = argparse.ArgumentParser(description="Call decision-model-preview with a state/questions request.")
    parser.add_argument("request", help="Path to the request JSON file (or - for stdin).")
    parser.add_argument("--base-url", default=os.environ.get("DECISION_BASE_URL", DEFAULT_BASE_URL),
                        help="API base URL (default: $DECISION_BASE_URL or the example workspace endpoint).")
    parser.add_argument("--model", default=os.environ.get("DECISION_MODEL", DEFAULT_MODEL),
                        help="Model id (default: decision-model-preview).")
    parser.add_argument("--timeout", type=float, default=float(os.environ.get("DECISION_TIMEOUT", "60")),
                        help="Request timeout in seconds (default: 60).")
    parser.add_argument("--raw", action="store_true", help="Print the raw API response without validation output.")
    args = parser.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 - older runtimes
        pass

    request = load_request(args.request)
    payload = build_payload(request, args.model)
    response = call_api(payload, args.base_url, args.timeout)

    if args.raw:
        sys.stdout.write(json.dumps(response, ensure_ascii=False, indent=2) + "\n")
        sys.exit(0)

    if not isinstance(response, dict) or not isinstance(response.get("answers"), dict):
        fail(4, "Response is missing the 'answers' object.", response=response)

    questions = payload["questions"]
    checked, problems, notes = validate_answers(questions, response["answers"])
    if problems:
        fail(4, "Response failed validation against the request.",
             problems=problems, answers=response["answers"], request_id=response.get("request_id"))

    for note in notes:
        sys.stderr.write(json.dumps({"note": note}, ensure_ascii=False) + "\n")

    noul_hint = {}
    for key, qtype in checked.items():
        if qtype == "noul":
            value = response["answers"][key].get("noul")
            if _is_number(value):
                noul_hint[key] = "yes" if value >= NUL_THRESHOLD else "no"

    result = {
        "ok": True,
        "request_id": response.get("request_id"),
        "model": response.get("model", payload["model"]),
        "answers": response["answers"],
        "validation": {"valid": True, "checked": checked, **({"noul_hint": noul_hint} if noul_hint else {})},
        "usage": response.get("usage"),
        "latency_ms": response.get("latency_ms"),
    }
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

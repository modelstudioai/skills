"""Check a running local Rollout's response to one credential-free model call."""

import argparse
from http.client import HTTPConnection, HTTPException
import json
import re
import sys
from urllib.parse import urlsplit


def request(port, path, payload=None):
    # Only talk to the operator's loopback SDK. Do not use proxies or follow redirects.
    conn = HTTPConnection("127.0.0.1", port, timeout=60)
    try:
        if payload is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, json.dumps(payload), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            return response.status, {}
        body = response.read(1_048_577)
        if len(body) > 1_048_576:
            raise ValueError
        data = json.loads(body)
        if not isinstance(data, dict):
            raise ValueError
        return response.status, data
    finally:
        conn.close()


def verdict(http, result):
    if http != 200:
        return "component_http_error"
    if result.get("status") != "failed":
        return "expected_failed"
    output = result.get("agent_output")
    if not isinstance(output, dict) or output.get("messages") != []:
        return "expected_empty_messages"
    if output.get("reward_score") is not None:
        return "unexpected_reward"
    # Only accept short, sanitized error codes. Never print a handler's error text.
    error = result.get("error")
    if not isinstance(error, str) or not re.fullmatch(
        r"model_http_401|(?:(?:Rollout|Inference) failed: )?(?:\w*AuthenticationError )?HTTP 401",
        error, re.I
    ):
        return "model_401_unverified"
    return "expected_denial_handled"


def check(args, sample):
    url = urlsplit(args.base_url)
    if (url.scheme != "https" or not url.hostname or url.username is not None or url.query
            or url.fragment or not 1 <= args.port <= 65535 or not args.model.strip()
            or not isinstance(sample, dict) or not sample.get("messages")
            or not isinstance(sample["messages"], list)
            or set(sample) - {"messages", "rollout_extra", "request_metadata"}):
        raise ValueError
    http, info = request(args.port, "/health")
    if (http != 200 or info.get("status") != "healthy" or info.get("func_type") != "rollout"
            or info.get("processor") != args.processor.rsplit(".", 1)[-1]):
        return {"component_http": None, "result": "wrong_or_unhealthy_processor"}
    resource = dict(model_name=args.model, base_url=args.base_url, api_key="")
    http, response = request(args.port, "/api/v1", dict(sample, model_resource=resource))
    result = verdict(http, response)
    report = {"component_http": http, "result": result}
    if result == "expected_denial_handled":
        report.update(status=response["status"], messages=len(response["agent_output"]["messages"]),
                      model_http=401, reward_present=False)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--processor", required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--model", required=True)
    args = parser.parse_args()
    try:
        report = check(args, json.load(sys.stdin))
    except (HTTPException, OSError, ValueError, TypeError, RecursionError):
        sys.exit("Unverified: check the public sample, model endpoint and local SDK service.")
    print(json.dumps(report))
    sys.exit(int(report["result"] != "expected_denial_handled"))

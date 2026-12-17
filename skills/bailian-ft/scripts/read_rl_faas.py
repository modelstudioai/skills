"""Read one page of Beijing RL function logs without printing log messages."""

import argparse
from datetime import datetime, timedelta, timezone
import http.client
import json
import os
import re
import subprocess
import sys

from resolve_route import profile_fields
from upload_eval_file import business_ok, gateway_ok, switch_agent_id


class QueryError(Exception):
    """Safe to display. Never echo a request, response or credential."""


def check(ok, message):
    if not ok:
        raise QueryError(message)


def choose_route(config, agent, key_available):
    if config is not None or agent is not None:
        check(config and agent, "请同时指定原空间的 --config 和 --switch-agent。")
        return "zelda"
    check(key_available, "请为本次查询注入原空间 DASHSCOPE_API_KEY，或指定已核实的控制台身份。")
    return "openapi"


def epoch(value):
    # Job receipts use local wall time. The host may run outside China.
    wall = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    return int(wall.replace(tzinfo=timezone(timedelta(hours=8))).timestamp())


def window(created, ended, status, start=None, end=None):
    first = epoch(created) if start is None else start
    if end is None:
        if ended:
            end = epoch(ended) + 8 * 3600
        else:
            active = {"RUNNING", "PENDING", "QUEUING", "UNDER_REVIEW", "PROCESSING", "CANCELING",
                      "CREATING", "WAITING", "TRAINING", "TRANSFERRING", "DELIVERING", "DISTRIBUTING"}
            check(status.upper() in active, "缺少可靠的任务结束时间，请核实状态或指定结束秒数。")
            end = int(datetime.now(timezone.utc).timestamp())
    check(0 < first < end < 10**11, "起止时间应为递增的 Unix 秒。")
    return first, end


def openapi(args, path, body=None):
    conn = http.client.HTTPSConnection("dashscope.aliyuncs.com", timeout=45)
    headers = {"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"],
               "X-DashScope-WorkSpace": args.workspace_id, "Content-Type": "application/json"}
    try:
        conn.request("GET" if body is None else "POST", "/api/v1/fine-tunes/" + path,
                     None if body is None else json.dumps(body), headers)
        with conn.getresponse() as response:
            check(response.status == 200, f"OpenAPI HTTP {response.status}，请核对原任务、空间和授权。")
            data = json.load(response)
    finally:
        conn.close()
    check(gateway_ok(data) and data.get("code") in (None, "", 0, "0", 200, "200", "SUCCESS")
          and isinstance(data.get("output"), dict), "OpenAPI 业务回执未成功。")
    return data["output"]


def console(args, path, fields):
    wrapper = "input" if path == "job/list" else "reqDTO"
    env = {k: v for k, v in os.environ.items() if k not in ("DASHSCOPE_API_KEY", "DASHSCOPE_BASE_URL")}
    result = subprocess.run([
        "bl", "console", "call", "--config", args.config, "--console-site", args.site,
        "--console-region", args.region, "--workspace-id", args.workspace_id,
        "--console-switch-agent", str(args.switch_agent), "--output", "json", "--biz-from", "bailian-ft",
        "--api", "zeldaHttp.dashscopeFinetune./zelda/api/v1/finetune/" + path,
        "--data", json.dumps({wrapper: fields}),
    ], capture_output=True, env=env, timeout=90, stdin=subprocess.DEVNULL)
    check(result.returncode == 0, "控制台查询失败，请核对原登录和空间权限。")
    layer = json.loads(result.stdout)
    for key in ("data", "DataV2", "data"):
        check(gateway_ok(layer), "控制台网关异常。")
        layer = layer[key]
    check(gateway_ok(layer) and business_ok(layer), "控制台业务回执未成功。")
    return layer["data"]


def lookup(args, source):
    job = args.job_id
    if source == "openapi":
        task = openapi(args, job)
        check(task["job_id"] == job and task["workspace_id"] == args.workspace_id
              and task["training_type"] == "reinforcement", "未命中原空间的 RL 任务。")
        times = window(task["create_time"], task.get("end_time"), task["status"], args.start_time, args.end_time)
        rows = openapi(args, "query/faas/list/" + job)["instances"]
        return times, [(row["func_type"], row["instance_id"]) for row in rows]
    jobs = console(args, "job/list", dict(jobId=job, page=1, itemsPerPage=1))
    check(jobs["items"] == len(jobs["records"]) == 1, "请核对原空间和任务 ID。")
    task = jobs["records"][0]
    check(task["jobId"] == job and task["trainingType"] == "reinforcement", "未命中原 RL 任务。")
    times = window(task["gmtCreate"], task.get("gmtEnd"), task["status"], args.start_time, args.end_time)
    rows = console(args, "reinforcement/query_faas_runtimes", {"jobId": job})["instances"]
    return times, [(row["funcType"], row["instanceId"]) for row in rows]


def read(args):
    check(os.getenv("BAILIAN_PRE", "").strip().lower() in ("", "0", "false"), "仅适用于生产环境。")
    check(os.getenv("BAILIAN_WORKSPACE_ID", args.workspace_id) == args.workspace_id, "工作空间与环境不一致。")
    check(re.fullmatch(r"ft-[A-Za-z0-9_-]+", args.job_id), "请核实任务 ID。")
    scope = profile_fields(args.site, args.region, args.workspace_id)
    source = choose_route(args.config, args.switch_agent, bool(os.getenv("DASHSCOPE_API_KEY")))
    if source == "openapi":
        check(os.getenv("DASHSCOPE_BASE_URL", "").rstrip("/") in ("", scope["base_url"]),
              "模型端点与北京生产环境不一致。")
    times, instances = lookup(args, source)
    query = dict(pageNumber=args.page, pageSize=args.page_size, startTime=times[0], endTime=times[1])
    if args.keyword:
        query["keywords"] = args.keyword
    pages, summary = [], []
    for kind, instance in instances:
        if kind not in ("rollout", "reward") or args.function and kind != args.function:
            continue
        check(re.fullmatch(r"[A-Za-z0-9_-]+", instance), "函数实例 ID 格式待核。")
        if source == "openapi":
            page = openapi(args, "query/faas/log/" + instance, query)
            number, size = page["page_number"], page["page_size"]
            total, rows = page["total_count"], page["log_entries"]
        else:
            page = console(args, "reinforcement/query_faas_log", dict(query, instanceId=instance))
            number, size = page["pageNumber"], page["pageSize"]
            total, rows = page["totalCount"], page["logEntries"]
        check(number == args.page and size == args.page_size and type(total) is int and total >= 0
              and isinstance(rows, list) and len(rows) <= min(size, total)
              and all(row.get("timestamp") and isinstance(row.get("message"), str) for row in rows),
              "函数日志分页或字段异常。")
        check(rows or (number - 1) * size >= total, "日志提前返回空页，请复核时间与分页。")
        summary.append(dict(function=kind, instance_id=instance, total=total, returned=len(rows)))
        pages.append(dict(instance_id=instance, entries=rows))
    check(summary, "该任务未找到所选函数实例，请核实函数类型和任务。")
    if args.save_page:
        # Raw messages stay in a new owner-only file at the user's chosen path.
        with open(args.save_page, "x", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)) as out:
            json.dump(pages, out, ensure_ascii=False)
    return dict(source=source, startTime=times[0], endTime=times[1],
                page=args.page, page_size=args.page_size, instances=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--site", required=True, choices=["domestic"])
    parser.add_argument("--region", required=True, choices=["cn-beijing"])
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--config")
    parser.add_argument("--switch-agent", type=switch_agent_id)
    parser.add_argument("--function", choices=["rollout", "reward"])
    parser.add_argument("--start-time", type=int)
    parser.add_argument("--end-time", type=int)
    parser.add_argument("--keyword", action="append")
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--page-size", type=int, default=10)
    parser.add_argument("--save-page")
    args = parser.parse_args()
    if args.page < 1 or not 1 <= args.page_size <= 1000 or any(not k.strip() for k in args.keyword or []):
        parser.error("请核实页号、每页条数（1–1000）及非空关键词。")
    print(json.dumps(read(args), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except QueryError as exc:
        sys.exit(str(exc))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException, subprocess.TimeoutExpired):
        sys.exit("查询未完成，请核实原任务、登录、时间格式、响应字段或私有文件路径。")

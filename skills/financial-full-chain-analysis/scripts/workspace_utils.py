#!/usr/bin/env python3
"""
沙箱路径管理与边界防护 (Sandbox Path Management & Boundary Protection)

所有交易复盘任务的上传、输入、计算结果和报告必须位于：
  $DUMATE_WORKSPACE/.investment_review/<task_id>/

本模块提供：
  - 沙箱路径解析与创建
  - 路径越界检测（SecurityError）
  - 沙箱内 JSON 文件的读写
  - 产物清单列举

用法（作为模块导入）:
  from workspace_utils import get_sandbox_path, ensure_sandbox, read_task_json
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# 异常
# ---------------------------------------------------------------------------

class SecurityError(Exception):
    """路径越界或非法 task_id 时抛出"""
    pass


class SandboxError(Exception):
    """沙箱不存在或状态异常时抛出"""
    pass


# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

SANDBOX_ROOT_NAME = ".investment_review"
TASK_ID_PATTERN = re.compile(r"^\d{14}-[A-Za-z0-9]{6}$")
# task_id 示例: 20260726143025-a1b2c3

REQUIRED_SUBDIRS = ("uploads", "outputs")


# ---------------------------------------------------------------------------
# 工作区根目录
# ---------------------------------------------------------------------------

def _workspace_root() -> str:
    """
    返回工作区根目录。
    优先使用环境变量 DUMATE_WORKSPACE；缺省回退到当前工作目录。
    """
    return os.environ.get("DUMATE_WORKSPACE", os.getcwd())


def _sandbox_root() -> str:
    """返回 .investment_review 根目录的绝对路径"""
    return os.path.join(_workspace_root(), SANDBOX_ROOT_NAME)


# ---------------------------------------------------------------------------
# task_id 校验
# ---------------------------------------------------------------------------

def _validate_task_id(task_id: str) -> None:
    """
    校验 task_id 格式。
    合法格式: 14位时间戳 + '-' + 6位字母数字，例如 20260726143025-a1b2c3
    """
    if not task_id or not isinstance(task_id, str):
        raise SecurityError("task_id 不能为空")
    if not TASK_ID_PATTERN.match(task_id):
        raise SecurityError(
            f"task_id 格式非法: '{task_id}'，"
            f"期望格式: YYYYMMDDHHmmss-XXXXXX（如 20260726143025-a1b2c3）"
        )


# ---------------------------------------------------------------------------
# 核心函数
# ---------------------------------------------------------------------------

def get_sandbox_path(task_id: str) -> str:
    """
    返回指定 task_id 的沙箱目录绝对路径。
    仅做格式校验，不检查目录是否存在。
    """
    _validate_task_id(task_id)
    return os.path.join(_sandbox_root(), task_id)


def ensure_sandbox(task_id: str) -> str:
    """
    确保沙箱目录及子目录存在；不存在则创建。
    返回沙箱绝对路径。
    """
    sandbox = get_sandbox_path(task_id)
    os.makedirs(sandbox, exist_ok=True)
    for sub in REQUIRED_SUBDIRS:
        os.makedirs(os.path.join(sandbox, sub), exist_ok=True)
    return sandbox


def validate_path(task_id: str, relative_path: str) -> str:
    """
    校验 relative_path 解析后仍在沙箱内。
    返回安全的绝对路径。

    安全规则:
      1. 拒绝包含 '..' 的路径分量
      2. 拒绝绝对路径
      3. 解析后的真实路径必须在沙箱目录下
    """
    _validate_task_id(task_id)

    if os.path.isabs(relative_path):
        raise SecurityError(f"拒绝绝对路径: '{relative_path}'")

    # 逐分量检查 '..'
    parts = Path(relative_path).parts
    if ".." in parts:
        raise SecurityError(
            f"路径包含 '..' 分量，拒绝越界: '{relative_path}'"
        )

    sandbox = get_sandbox_path(task_id)
    resolved = os.path.realpath(os.path.join(sandbox, relative_path))

    # 最终检查：解析后路径必须以沙箱为前缀
    sandbox_real = os.path.realpath(sandbox)
    if not resolved.startswith(sandbox_real + os.sep) and resolved != sandbox_real:
        raise SecurityError(
            f"路径越界: '{relative_path}' 解析后位于沙箱之外"
        )

    return resolved


def read_task_json(task_id: str, filename: str) -> dict:
    """
    读取沙箱内的 JSON 文件并返回解析后的 dict。
    filename 为相对于沙箱根的路径（如 'input.json' 或 'uploads/data.json'）。
    """
    filepath = validate_path(task_id, filename)
    if not os.path.isfile(filepath):
        raise SandboxError(f"文件不存在: {filename}（task_id={task_id}）")
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        raise SandboxError(
            f"JSON 解析失败: {filename} — {exc}"
        ) from exc
    except OSError as exc:
        raise SandboxError(
            f"读取文件失败: {filename} — {exc}"
        ) from exc


def write_task_json(task_id: str, filename: str, data: dict) -> str:
    """
    将 dict 序列化为 JSON 并写入沙箱。
    返回写入文件的绝对路径。
    """
    filepath = validate_path(task_id, filename)
    # 确保父目录存在
    parent = os.path.dirname(filepath)
    os.makedirs(parent, exist_ok=True)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filepath
    except OSError as exc:
        raise SandboxError(
            f"写入文件失败: {filename} — {exc}"
        ) from exc


def list_artifacts(task_id: str) -> list:
    """
    列举沙箱内所有文件，返回相对路径列表（按字母排序）。
    沙箱不存在时返回空列表。
    """
    sandbox = get_sandbox_path(task_id)
    if not os.path.isdir(sandbox):
        return []

    results = []
    for dirpath, _dirnames, filenames in os.walk(sandbox):
        for fn in filenames:
            abs_path = os.path.join(dirpath, fn)
            rel_path = os.path.relpath(abs_path, sandbox)
            results.append(rel_path)
    results.sort()
    return results


def generate_task_id() -> str:
    """
    生成基于时间戳的唯一 task_id。
    格式: YYYYMMDDHHmmss-XXXXXX（6位随机字母数字）
    """
    import random
    import string
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{ts}-{suffix}"


# ---------------------------------------------------------------------------
# CLI 入口（便于独立调试）
# ---------------------------------------------------------------------------

def _cli_main():
    """简单的命令行入口，用于调试和验证"""
    import argparse

    parser = argparse.ArgumentParser(
        description="沙箱路径管理工具（调试用）"
    )
    sub = parser.add_subparsers(dest="command")

    p_path = sub.add_parser("path", help="显示沙箱路径")
    p_path.add_argument("--task-id", required=True)

    p_ensure = sub.add_parser("ensure", help="创建沙箱目录")
    p_ensure.add_argument("--task-id", required=True)

    p_list = sub.add_parser("list", help="列出沙箱内文件")
    p_list.add_argument("--task-id", required=True)

    p_validate = sub.add_parser("validate", help="校验路径安全性")
    p_validate.add_argument("--task-id", required=True)
    p_validate.add_argument("--path", required=True)

    args = parser.parse_args()

    try:
        if args.command == "path":
            result = {"sandbox": get_sandbox_path(args.task_id)}
        elif args.command == "ensure":
            sandbox = ensure_sandbox(args.task_id)
            result = {"sandbox": sandbox, "status": "ok"}
        elif args.command == "list":
            result = {"task_id": args.task_id, "files": list_artifacts(args.task_id)}
        elif args.command == "validate":
            safe = validate_path(args.task_id, args.path)
            result = {"safe_path": safe}
        else:
            parser.print_help()
            sys.exit(0)

        print(json.dumps(result, ensure_ascii=False, indent=2))

    except (SecurityError, SandboxError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    _cli_main()

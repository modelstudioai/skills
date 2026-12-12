#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""whitespace_gate.py — 营销图留白/纯净区 gate 像素复核（需要执行，不是阅读材料）

用法:
    python3 scripts/whitespace_gate.py scenes/m3-social.png --classifier sky \
        --x0 0 --y0 0 --x1 0.30 --y1 0.45
    python3 scripts/whitespace_gate.py scenes/s4-poster.png --classifier dark \
        --x0 0 --y0 0.75 --x1 1 --y1 1
    python3 scripts/whitespace_gate.py scenes/m3-social.png --probe

退出码:
    0 = gate 矩形内 0 个非纯净采样点（判定通过）
    1 = 存在非纯净采样点（gate 不达标，按护栏回传审计原文后定向重渲）
    2 = 参数错误（矩形比例越界、宽高为 0、分类器未知）
    3 = 依赖缺失或图片读取失败（降级人工目验，并在 audit.md 注明"目验估计"）

依赖: python3 >= 3.8 与 Pillow（见同目录 requirements.txt）。
阈值口径来自源案例 2026-11-16 实测（天空 B-R>30 且 B-G>15，抗天空渐变）；
换背景色必须先用 --probe 采样定阈值，不要沿用蓝天阈值。
"""

import argparse
import sys

CLASSIFIERS = ("sky", "dark", "light")


def build_classifier(name):
    """返回 (判定函数, 说明)。分类器只做通道差/极差判断，不访问网络。"""
    if name == "sky":
        return (lambda r, g, b: (b - r) > 30 and (b - g) > 15), "B-R>30 且 B-G>15"
    if name == "dark":
        return (lambda r, g, b: max(r, g, b) < 90 and (max(r, g, b) - min(r, g, b)) < 25), \
            "三通道均<90 且极差<25"
    if name == "light":
        return (lambda r, g, b: min(r, g, b) > 210 and (max(r, g, b) - min(r, g, b)) < 25), \
            "三通道均>210 且极差<25"
    return None, ""


def parse_args(argv):
    p = argparse.ArgumentParser(description="留白/纯净区 gate 像素复核")
    p.add_argument("image", help="待复核成图路径（png/jpg）")
    p.add_argument("--classifier", default="sky", choices=CLASSIFIERS,
                   help="纯净区分类器（默认 sky；底部深色台面用 dark）")
    p.add_argument("--x0", type=float, default=0.0, help="gate 矩形左边界比例 0..1")
    p.add_argument("--y0", type=float, default=0.0, help="gate 矩形上边界比例 0..1")
    p.add_argument("--x1", type=float, default=0.30, help="gate 矩形右边界比例 0..1")
    p.add_argument("--y1", type=float, default=0.45, help="gate 矩形下边界比例 0..1")
    p.add_argument("--step", type=int, default=4, help="采样步长（像素，默认 4）")
    p.add_argument("--probe", action="store_true",
                   help="只打印矩形内通道分布，用于为新背景定阈值，不做判定")
    ns = p.parse_args(argv)
    for key in ("x0", "y0", "x1", "y1"):
        val = getattr(ns, key)
        if not 0.0 <= val <= 1.0:
            p.error("%s=%s 不在 0..1 之间" % (key, val))
    if ns.x1 <= ns.x0 or ns.y1 <= ns.y0:
        p.error("矩形需满足 x1>x0 且 y1>y0")
    if ns.step < 1:
        p.error("--step 至少为 1")
    return ns


def main(argv=None):
    ns = parse_args(sys.argv[1:] if argv is None else argv)

    try:
        from PIL import Image
    except ImportError:
        print("缺少 Pillow：python3 -m pip install -r scripts/requirements.txt；"
              "环境不允许安装时降级人工目验，并在 audit.md 注明「目验估计」", file=sys.stderr)
        return 3

    try:
        with Image.open(ns.image) as im:
            rgb = im.convert("RGB")
            width, height = rgb.size
            pixels = rgb.load()
    except OSError as exc:
        print("图片读取失败：%s（%s）" % (ns.image, exc), file=sys.stderr)
        return 3
    except Exception as exc:  # 解码器异常等，按依赖不可用处理
        print("图片解码失败：%s（%s）" % (ns.image, exc), file=sys.stderr)
        return 3

    if width < 2 or height < 2:
        print("图片尺寸过小（%dx%d），无法采样" % (width, height), file=sys.stderr)
        return 2

    xs = list(range(int(ns.x0 * width), max(int(ns.x0 * width), int(ns.x1 * width)), ns.step))
    ys = list(range(int(ns.y0 * height), max(int(ns.y0 * height), int(ns.y1 * height)), ns.step))
    if not xs or not ys:
        print("gate 矩形内无采样点，请放宽比例或减小 --step", file=sys.stderr)
        return 2

    if ns.probe:
        print("probe %s  矩形 x[%.2f,%.2f] y[%.2f,%.2f]  采样点 %d"
              % (ns.image, ns.x0, ns.x1, ns.y0, ns.y1, len(xs) * len(ys)))
        stats = {i: [] for i in range(3)}
        for y in ys:
            for x in xs:
                px = pixels[x, y]
                for i in range(3):
                    stats[i].append(px[i])
        names = ("R", "G", "B")
        for i in range(3):
            vals = stats[i]
            print("  %s: min=%d mean=%.1f max=%d" % (names[i], min(vals),
                  sum(vals) / len(vals), max(vals)))
        print("  角点取样：左上%s 右上%s 左下%s 右下%s" % (
            pixels[xs[0], ys[0]], pixels[xs[-1], ys[0]],
            pixels[xs[0], ys[-1]], pixels[xs[-1], ys[-1]]))
        print("按分布选定或调整分类器阈值后，去掉 --probe 重跑判定。")
        return 0

    ok, rule = build_classifier(ns.classifier)
    if ok is None:
        print("未知分类器：%s" % ns.classifier, file=sys.stderr)
        return 2

    bad = []
    for y in ys:
        for x in xs:
            r, g, b = pixels[x, y][:3]
            if not ok(r, g, b):
                bad.append((x, y))

    total = len(xs) * len(ys)
    print("gate: %s  分类器=%s(%s)  矩形 x[%.2f,%.2f] y[%.2f,%.2f]  采样点=%d"
          % (ns.image, ns.classifier, rule, ns.x0, ns.x1, ns.y0, ns.y1, total))
    print("非纯净采样点：%d / %d" % (len(bad), total))
    if bad:
        first_y = min(y for _, y in bad)
        print("首个非纯净行：%d（图高 %.1f%%）" % (first_y, 100.0 * first_y / height))
        print("示例坐标（最多 5 个）：%s" % bad[:5])
        print("判定：不达标 → 回传审计原文，经用户确认后改构图行定向重渲（单图 ≤2 次）")
        return 1

    print("判定：通过（0 个非纯净采样点）→ 写入 audit.md「构图与留白（实测）」列并注明「像素」")
    return 0


if __name__ == "__main__":
    sys.exit(main())

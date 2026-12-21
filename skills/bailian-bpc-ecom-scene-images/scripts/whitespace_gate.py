#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 阈值口径来自源案例 2026-11-16 实测（天空 B-R>30 且 B-G>15，抗天空渐变），不是通用常数。
"""whitespace_gate.py — 营销图留白/纯净区的像素采样复核（需要执行，不是阅读材料）。

参数见 --help。退出码：0 该颜色分类器下 0 个非纯净采样点；1 存在非纯净采样点；
2 参数错误；3 依赖缺失或图片读取失败（按 SKILL.md 降级人工目验并在 audit.md 注明）。
本脚本只做像素采样，不是 OCR、未知异常检测或整图合格判定。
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

    # 环境分层：像素采样依赖 requirements.txt 固定的 Pillow 候选，该候选要求 Python>=3.11。
    # 不满足时阻断并给出降级口径，不静默跳过依赖后声称功能可用。
    if sys.version_info < (3, 11):
        print("像素采样路径需要 Python >= 3.11（requirements.txt 固定的 Pillow 候选要求），当前 %d.%d。"
              % sys.version_info[:2], file=sys.stderr)
        print("请在满足版本的环境安装依赖，或降级人工目验并在 audit.md 注明「目验估计」。", file=sys.stderr)
        return 3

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
        print("从既有分类器（%s）中选与实际背景色相符的一个，去掉 --probe 重跑。" % "、".join(CLASSIFIERS))
        print("三者都不适配时不要改阈值放宽判定，转人工目验并在 audit.md 注明方法与限制。")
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
        print("颜色采样不通过：矩形内存在不符合该分类器的采样点 → 回传审计原文，"
              "经用户确认后改构图行定向重渲（单图 ≤2 次）")
        return 1

    print("颜色采样通过：当前矩形、分类器与步长下未发现不符合的采样点。"
          "这不等于整图合格——商品锚、品类项与开放式审查仍须各自完成。")
    print("→ 写入 audit.md「构图与留白（注明方法）」列，方法记「像素」，并记录矩形、分类器、步长与采样点数")
    return 0


if __name__ == "__main__":
    sys.exit(main())

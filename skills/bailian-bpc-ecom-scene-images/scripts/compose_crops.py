#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""compose_crops.py — 把多张裁剪图本地拼成单图（需要执行，不是阅读材料）

为什么需要：`bl vision describe` 的 --image **不支持重复**（实测 exit 2：参数 --image 不能重复指定。
2026-11-30，bailian-cli 2.13.0；对照 `bl image edit --image` 可重复，两命令语义不通用）。
多图核对（面部三方比对、脚部/胸口多区并列）改为本地拼成一张有序单图，再用单个 --image 送
vision，并在 prompt 开头按左右顺序声明每张图的角色。全程本地，无网络、无计费。

用法:
    python3 scripts/compose_crops.py crops/face-ref.png crops/face-m2.png crops/face-m3.png \
        --box 30,10,70,55 --out crops/face-montage.png
    python3 scripts/compose_crops.py a.png b.png --height 512 --gap 16 --out crops/m.png
    python3 scripts/compose_crops.py a.png b.png --guide-only     # 只要左右顺序说明

--box ＝ 统一裁剪框 左,上,右,下（单位＝各自图的百分比 0-100），对每张输入图同框；不传用整图。
拼接顺序＝命令行参数顺序（从左到右）。

退出码: 0 = 已写出拼接图（或 --guide-only 成功）；2 = 参数错误；3 = 依赖缺失或图片读写失败。
依赖: python3 >= 3.8 与 Pillow（见同目录 requirements.txt）。
"""
import argparse
import sys


def parse_box(text):
    parts = [x.strip() for x in text.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("--box 需要四个值：左,上,右,下（百分比）")
    try:
        left, top, right, bottom = [float(x) for x in parts]
    except ValueError:
        raise argparse.ArgumentTypeError("--box 四项必须都是数字")
    if not (0 <= left < right <= 100 and 0 <= top < bottom <= 100):
        raise argparse.ArgumentTypeError("--box 需满足 0<=左<右<=100 且 0<=上<下<=100")
    return left, top, right, bottom


def build_parser():
    p = argparse.ArgumentParser(
        description="本地拼接多张裁剪图为单图，供 bl vision describe 单 --image 使用")
    p.add_argument("images", nargs="+", help="输入图（顺序＝拼接后从左到右）")
    p.add_argument("--out", help="输出路径（建议 crops/<名>-montage.png）")
    p.add_argument("--box", type=parse_box,
                   help="统一裁剪框 左,上,右,下（百分比 0-100）；不传用整图")
    p.add_argument("--height", type=int, default=768, help="统一高度（默认 768）")
    p.add_argument("--gap", type=int, default=12, help="图间隔像素（默认 12）")
    p.add_argument("--bg", default="#ffffff", help="间隔与画布底色（默认白色）")
    p.add_argument("--guide-only", action="store_true",
                   help="只打印送入 vision 的左右顺序说明，不做拼接")
    return p


def guide_text(images):
    order = "、".join("第%d张=%s" % (i + 1, name) for i, name in enumerate(images))
    return ("拼接后从左到右顺序：%s。送 vision 时在 prompt 开头按此顺序声明每张图的角色，"
            "并要求结论按位置逐张给出（防止模型把左右对象混淆）。" % order)


def main(argv=None):
    ns = build_parser().parse_args(argv if argv is not None else sys.argv[1:])
    if len(ns.images) < 2:
        print("至少需要 2 张图才能拼接", file=sys.stderr)
        return 2
    if ns.guide_only:
        print(guide_text(ns.images))
        return 0
    if not ns.out:
        print("需要 --out 指定输出路径（或改用 --guide-only）", file=sys.stderr)
        return 2

    try:
        from PIL import Image, ImageOps
    except ImportError:
        print("缺少 Pillow：python3 -m pip install -r scripts/requirements.txt；"
              "环境不允许安装时改为主观逐图核对，并在 audit.md 注明降级", file=sys.stderr)
        return 3

    cells = []
    for path in ns.images:
        try:
            im = Image.open(path)
            im = ImageOps.exif_transpose(im).convert("RGB")
            if ns.box:
                w, h = im.size
                left, top, right, bottom = ns.box
                im = im.crop((int(w * left / 100.0), int(h * top / 100.0),
                              int(w * right / 100.0), int(h * bottom / 100.0)))
            if im.width < 2 or im.height < 2:
                print("裁剪结果过小（%dx%d）：%s，请放宽 --box"
                      % (im.width, im.height, path), file=sys.stderr)
                return 2
            scale = float(ns.height) / im.height
            im = im.resize((max(1, int(im.width * scale)), ns.height), Image.LANCZOS)
            cells.append(im)
        except OSError as exc:
            print("图片读取失败：%s（%s）" % (path, exc), file=sys.stderr)
            return 3
        except Exception as exc:  # 解码器差异等，按依赖不可用处理
            print("图片处理失败：%s（%s）" % (path, exc), file=sys.stderr)
            return 3

    total_w = sum(c.width for c in cells) + ns.gap * (len(cells) - 1)
    canvas = Image.new("RGB", (total_w, ns.height), ns.bg)
    x = 0
    for c in cells:
        canvas.paste(c, (x, 0))
        x += c.width + ns.gap
    try:
        canvas.save(ns.out)
    except (OSError, ValueError) as exc:
        print("写出失败：%s（%s）" % (ns.out, exc), file=sys.stderr)
        return 3

    print("已写出 %s（%dx%d，%d 格）" % (ns.out, canvas.width, canvas.height, len(cells)))
    print(guide_text(ns.images))
    print("下一步：bl vision describe --image %s --prompt \"<按左右顺序声明角色 + 逐项比对>\""
          % ns.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

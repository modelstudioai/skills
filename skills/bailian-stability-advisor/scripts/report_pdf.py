#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""百炼稳定性全局研判 · PDF 报告产出物。

把 stability_insight.py 的 StabilityInsightData JSON（可选叠加宿主 agent 按
SKILL「回报」结构撰写的 Markdown 综述）渲染成一份中文 PDF 全面分析报告：
核心结论 → 研判综述 → 覆盖与数据口径 → 分模型定性与可执行建议（含证据与失败采样）
→ 待办清单（P0/P1/P2）→ 证据缺口与校验 → 参考文档（白名单）。

版式对齐《模型调用失败率异常分析报告》客户版样式：白底、顶部短藏青色条 +
黑色加粗大标题、灰色元信息两行、藏青小节标题、无竖线浅灰表头表格、
页脚「报告名 | 日期」+「n / N」页码。

用法：
    python3 scripts/stability_insight.py --days 30 > insight.json
    python3 scripts/report_pdf.py --insight-json insight.json \
        [--report-md report.md] [--output stability-report.pdf] [--demo]

只读：本脚本不访问网络、不调用 bl、不修改任何云资源；只读取入参文件并写一个 PDF。
依赖：reportlab（缺失时按 Python 版本提示安装命令）。
中文字体：优先注册系统 CJK 字体（ regular + bold 两个字重），
找不到时回退 reportlab 内置 CID 字体 STSong-Light（无需字体文件）。
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta

BJ = timezone(timedelta(hours=8))

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.pdfgen import canvas as _canvas
    from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, KeepTogether,
                                    PageTemplate, Paragraph, Spacer, Table, TableStyle)
except ImportError:
    _pip = ("python3 -m pip install --user 'reportlab<5'" if sys.version_info < (3, 10)
            else "python3 -m pip install --user reportlab")
    sys.stderr.write(
        "错误：缺少 reportlab（或版本与当前 Python 不兼容，reportlab 5.x 需 Python 3.10+）。\n"
        "请先安装：%s\n"
        "（Windows 若无 python3 改用 python；安装后重跑本脚本即可）\n" % _pip)
    sys.exit(3)

# ---------------------------------------------------------------- 版式常量（对齐客户版报告样式）
INK = colors.HexColor("#182038")        # 正文近黑
TITLE_INK = colors.HexColor("#1a2437")  # 大标题
MUTED = colors.HexColor("#5d697a")      # 元信息/说明灰
ACCENT = colors.HexColor("#3c4c89")     # 藏青：顶部色条、小节标题、强调
LINE = colors.HexColor("#e3e7ef")       # 表格横线/页脚线
HEAD_BG = colors.HexColor("#eef2f9")    # 表头浅灰蓝

# (regular 路径, subfont, bold 路径, subfont)；bold 缺失时与 regular 相同
CJK_FONT_PAIRS = [
    ("/System/Library/Fonts/STHeiti Light.ttc", 1, "/System/Library/Fonts/STHeiti Medium.ttc", 1),
    ("/System/Library/Fonts/STHeiti Light.ttc", 0, "/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0, "/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
    ("/Library/Fonts/Arial Unicode.ttf", None, "/Library/Fonts/Arial Unicode.ttf", None),
    ("C:/Windows/Fonts/msyh.ttc", 0, "C:/Windows/Fonts/msyhbd.ttc", 0),
    ("C:/Windows/Fonts/simhei.ttf", None, "C:/Windows/Fonts/simhei.ttf", None),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0,
     "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    ("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 0,
     "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 0),
]


def _try_reg(name, path, idx):
    if not os.path.exists(path):
        return False
    try:
        if idx is None:
            pdfmetrics.registerFont(TTFont(name, path))
        else:
            pdfmetrics.registerFont(TTFont(name, path, subfontIndex=idx))
        return True
    except Exception:
        return False


def register_cjk_font():
    for rp, ri, bp, bi in CJK_FONT_PAIRS:
        if not _try_reg("CJK", rp, ri):
            continue
        bold = "CJK-Bold" if _try_reg("CJK-Bold", bp, bi) else "CJK"
        pdfmetrics.registerFontFamily("CJK", normal="CJK", bold=bold,
                                      italic="CJK", boldItalic=bold)
        return "CJK", bold
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    pdfmetrics.registerFontFamily("STSong-Light", normal="STSong-Light",
                                  bold="STSong-Light", italic="STSong-Light",
                                  boldItalic="STSong-Light")
    return "STSong-Light", "STSong-Light"


FONT, FONT_BOLD = register_cjk_font()


def _style(name, **kw):
    base = dict(fontName=FONT, textColor=INK, wordWrap="CJK",
                spaceBefore=0, spaceAfter=5, leading=16, fontSize=10)
    base.update(kw)
    return ParagraphStyle(name, **base)


ST = {
    "title": _style("title", fontName=FONT_BOLD, fontSize=19, leading=27,
                    textColor=TITLE_INK, spaceAfter=8),
    "meta": _style("meta", fontSize=8.5, leading=13.5, textColor=MUTED, spaceAfter=1),
    "h1": _style("h1", fontName=FONT_BOLD, fontSize=12.5, leading=18,
                 textColor=ACCENT, spaceBefore=16, spaceAfter=7),
    "h2": _style("h2", fontName=FONT_BOLD, fontSize=11, leading=16,
                 textColor=TITLE_INK, spaceBefore=11, spaceAfter=4),
    "h3": _style("h3", fontName=FONT_BOLD, fontSize=10, leading=15,
                 textColor=TITLE_INK, spaceBefore=8, spaceAfter=3),
    "body": _style("body"),
    "bullet": _style("bullet", leftIndent=12, bulletIndent=2),
    "small": _style("small", fontSize=8.5, leading=13, textColor=MUTED),
    "code": _style("code", fontSize=8, leading=11.5, textColor=MUTED,
                   leftIndent=8, backcolor=colors.HexColor("#f5f7fa")),
    "headline": _style("headline", fontSize=10.5, leading=17),
    "cell": _style("cell", fontSize=8.5, leading=12.5, spaceAfter=0),
    "cell_r": _style("cell_r", fontSize=8.5, leading=12.5, spaceAfter=0, alignment=2),
    "cell_head": _style("cell_head", fontName=FONT_BOLD, fontSize=8.5, leading=12.5,
                        textColor=TITLE_INK, spaceAfter=0),
    "cell_head_r": _style("cell_head_r", fontName=FONT_BOLD, fontSize=8.5, leading=12.5,
                          textColor=TITLE_INK, spaceAfter=0, alignment=2),
}


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def inline(t):
    """Markdown 行内语法 → reportlab 富文本（先转义再还原标记）。"""
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`([^`]+?)`", r'<font color="#3c4c89">\1</font>', t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)",
               r'<link href="\2" color="#3c4c89">\1</link>', t)
    t = re.sub(r"(?<![\">=])(https?://[^\s<）)]+)",
               r'<link href="\1" color="#3c4c89">\1</link>', t)
    return t


def emph(t):
    """结论句关键信息加粗：百分比与「定性 = …」片段（对齐客户版报告的强调方式）。"""
    t = inline(t)
    t = re.sub(r"(\d[\d,]*\.\d+%)", r"<b>\1</b>", t)
    t = re.sub(r"(定性 = [^，。；<]+)", r"<b>\1</b>", t)
    return t


def P(text, style="body"):
    return Paragraph(inline(text), ST[style])


def clip(t, n):
    t = str(t)
    return t if len(t) <= n else t[:n] + "…"


_NUM_RE = re.compile(r"^[\d,]+(\.\d+)?%?$|^—$|^-$")


def make_table(header, rows, widths):
    """无竖线表格：浅灰表头 + 细横线；纯数字列右对齐（对齐客户版报告）。"""
    def cell(c, st):
        return c if isinstance(c, Paragraph) else Paragraph(inline(c), ST[st])
    ncol = len(header)
    numeric = []
    for j in range(ncol):
        vals = [str(r[j]) for r in rows if j < len(r) and not isinstance(r[j], Paragraph)]
        numeric.append(bool(vals) and all(_NUM_RE.match(v.strip()) for v in vals))
    data = [[cell(h, "cell_head_r" if numeric[j] else "cell_head")
             for j, h in enumerate(header)]]
    for r in rows:
        data.append([cell(c, "cell_r" if numeric[j] else "cell")
                     for j, c in enumerate(r)])
    tb = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(len(data)):
        style.append(("LINEBELOW", (0, i), (-1, i), 0.5, LINE))
    tb.setStyle(TableStyle(style))
    return tb


# ---------------------------------------------------------------- Markdown 迷你渲染
def md_flowables(md):
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):                      # 围栏代码块
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(esc(lines[i]))
                i += 1
            i += 1
            out.append(Paragraph("<br/>".join(buf) or "&nbsp;", ST["code"]))
            continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header = [c.strip() for c in s.strip("|").split("|")]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            n = max(1, len(header))
            def wlen(x):
                return sum(2 if ord(c) > 0x2E80 else 1 for c in str(x))
            weights = [min(60, max(6, max([wlen(header[j])] +
                        [wlen(r[j]) for r in rows if j < len(r)]))) for j in range(n)]
            total = float(sum(weights))
            out.append(make_table(header, rows, [170 * mm * w / total for w in weights]))
            out.append(Spacer(1, 4))
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            lvl = min(len(m.group(1)), 3)
            out.append(P(m.group(2), "h%d" % lvl))
            i += 1
            continue
        if s.startswith(">"):
            out.append(P(clip(s.lstrip("> "), 2000), "small"))
            i += 1
            continue
        m = re.match(r"^([-*]|\d+\.)\s+(.*)$", s)
        if m:
            bullet = "•" if m.group(1) in "-*" else m.group(1)
            out.append(Paragraph(inline(m.group(2)), ST["bullet"], bulletText=bullet))
            i += 1
            continue
        out.append(P(s))
        i += 1
    return out


# ---------------------------------------------------------------- 报告各节
def sec_conclusion(story, d, demo):
    story.append(P("一、核心结论", "h1"))
    if demo:
        story.append(P("样板声明：本报告为最佳实践配套样板，模型名与数值均为演示数据，"
                       "非真实账号数据；实际报告以你运行时的返回为准。", "small"))
    story.append(Paragraph(emph(d.get("headline") or "（headline 缺失）"), ST["headline"]))
    if d.get("summary"):
        story.append(Paragraph(emph(d["summary"]), ST["body"]))
    an = d.get("analysis") or {}
    if an.get("fast_mode"):
        story.append(P("注意：本次为 --fast 速览模式，未执行下钻，结论只到首层粒度。", "small"))


def sec_narrative(story, md):
    story.append(P("二、研判综述", "h1"))
    story.extend(md_flowables(md))


def sec_coverage(story, d, idx):
    cov = d.get("coverage") or {}
    story.append(P("%s、覆盖与数据口径" % idx, "h1"))
    sw = cov.get("log_switches") or {}
    rows = [
        ["业务空间", "、".join(cov.get("workspaces") or ["默认空间"])],
        ["告警规则数", str(cov.get("alert_rules")) if cov.get("alert_rules") is not None else "未核对（fast 模式）"],
        ["审计日志开关", sw.get("audit") or "未知"],
        ["推理日志开关", sw.get("inference") or "未知"],
        ["监控投递（云监控）", cov.get("delivery_switch") or "未知"],
        ["审计日志口径", cov.get("audit_sampling") or "默认 20 行 / 最多 168 小时，非全量"],
    ]
    story.append(make_table(["项目", "取值"], rows, [45 * mm, 125 * mm]))
    story.append(Spacer(1, 4))
    story.append(P("口径提醒：quota check 为当下 5 分钟瞬时用量，不代表历史峰值；成功率是平台口径"
                   "（含状态 0 用户中断），用于运行观察，不是合同 SLA；非默认业务空间的监控请求"
                   "会被平台固定返回默认空间数据，只汇总能独立查询的空间。", "small"))


def sec_recommendations(story, d, idx):
    recs = d.get("recommendations") or []
    story.append(P("%s、分模型定性与可执行建议（%d 个模型）" % (idx, len(recs)), "h1"))
    if not recs:
        story.append(P("窗口内无需要定性的失败模型。"))
        return
    for k, r in enumerate(recs, 1):
        level = r.get("level") or "info"
        head = Paragraph('%d. %s <font color="#5d697a" size="8.5">（%s）</font>'
                         % (k, inline(r.get("title") or ""), esc(level)), ST["h2"])
        block = [head]
        if r.get("problem"):
            block.append(Paragraph(emph(r["problem"]), ST["body"]))
        if r.get("caution"):
            block.append(P("提醒：" + r["caution"], "small"))
        story.append(KeepTogether(block))
        ev = r.get("evidence") or []
        if ev:
            story.append(P("证据", "h3"))
            for e in ev:
                story.append(Paragraph(inline(e), ST["bullet"], bulletText="•"))
        steps = r.get("actionSteps") or []
        if steps:
            story.append(P("可执行建议（按序执行）", "h3"))
            for j, s in enumerate(steps, 1):
                story.append(Paragraph(inline(s), ST["bullet"], bulletText="%d." % j))
        diags = r.get("diagnostics") or []
        if diags:
            story.append(P("失败请求采样", "h3"))
            rows = []
            for g in diags:
                rows.append([
                    clip(g.get("requestId") or "—", 36),
                    str(g.get("httpStatus") or "—"),
                    clip(g.get("errorCode") or "（无错误码）", 40),
                    clip(g.get("errorMessage") or "—", 160),
                    "有正文" if g.get("contentAvailable") else "无正文",
                ])
            story.append(make_table(["requestId", "HTTP", "错误码", "错误文本", "请求正文"],
                                    rows, [40 * mm, 12 * mm, 34 * mm, 66 * mm, 18 * mm]))
            for g in diags:
                if g.get("parameter"):
                    val = ("`%s`" % clip(g["value"], 80)) if g.get("value") is not None else "（未取到请求体中的取值）"
                    story.append(P("参数级诊断：`%s` = %s；问题：%s；改法：%s"
                                   % (g["parameter"], val,
                                      g.get("issue") or "—", g.get("fix") or "—"), "small"))
                if g.get("contentAvailable") and g.get("request"):
                    body = g["request"]
                    if not isinstance(body, str):
                        body = json.dumps(body, ensure_ascii=False)
                    story.append(Paragraph(esc(clip(body, 600)), ST["code"]))
            if any(not g.get("contentAvailable") for g in diags):
                story.append(P("contentAvailable=false 表示平台未保留该次请求正文"
                               "（supportedInferenceLog=false），证据只到错误码/错误文本粒度。", "small"))
        story.append(Spacer(1, 8))


def sec_todos(story, d, idx):
    todos = d.get("todos") or []
    story.append(P("%s、待办清单（P0/P1/P2，共 %d 条）" % (idx, len(todos)), "h1"))
    if not todos:
        story.append(P("无待办。"))
        return
    rows = []
    for t in todos:
        prio = t.get("priority") or "P2"
        rows.append([
            Paragraph("<b>%s</b>" % esc(prio), ST["cell"]),
            clip(t.get("title") or "", 80),
            clip(t.get("action") or "", 120),
            t.get("owner") or "—",
            clip(t.get("evidence") or "—", 100),
        ])
    story.append(KeepTogether([story.pop(),  # 标题与表同页
                               make_table(["优先级", "事项", "动作", "owner", "证据"],
                                          rows, [14 * mm, 46 * mm, 52 * mm, 20 * mm, 38 * mm])]))
    story.append(Spacer(1, 4))
    story.append(P("提额、建告警、开日志/投递等写操作仅列入待办，由对应 owner 执行，本报告不代为执行。", "small"))


def sec_gaps(story, d, idx):
    an = d.get("analysis") or {}
    story.append(P("%s、证据缺口与校验" % idx, "h1"))
    missing = an.get("deepDiveMissing") or []
    if missing:
        story.append(P("证据缺口（如实声明，不编造）", "h3"))
        for m in missing:
            story.append(Paragraph(inline(m), ST["bullet"], bulletText="•"))
    else:
        story.append(P("下钻未报告证据缺口。"))
    fe = an.get("fetch_errors") or {}
    if fe:
        story.append(P("取数错误（未中断，相关结论粒度受限）", "h3"))
        items = fe.items() if isinstance(fe, dict) else enumerate(fe)
        for k, v in items:
            story.append(Paragraph(inline("%s：%s" % (k, clip(v, 200))), ST["bullet"], bulletText="•"))
    val = an.get("validation")
    if val is not None:
        story.append(P("硬约束校验：" + ("通过（无违规）" if not val else "存在违规，见下"), "h3"))
        for v in val:
            story.append(Paragraph(inline(v), ST["bullet"], bulletText="•"))
    drilled = an.get("models_drilled") or []
    if drilled:
        story.append(P("已下钻模型：" + "、".join(drilled), "small"))


def sec_links(story, d, idx):
    story.append(P("%s、参考文档（白名单）" % idx, "h1"))
    seen, ordered = set(), []
    for r in (d.get("recommendations") or []):
        for l in r.get("links") or []:
            if l not in seen:
                seen.add(l)
                ordered.append(l)
    for t in (d.get("todos") or []):
        for l in t.get("links") or []:
            if l not in seen:
                seen.add(l)
                ordered.append(l)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from insight import data as _data
        for l in _data.LINKS.values():
            if l not in seen:
                seen.add(l)
                ordered.append(l)
    except Exception:
        pass
    for l in ordered:
        story.append(Paragraph(inline(l), ST["bullet"], bulletText="•"))
    story.append(Spacer(1, 4))
    story.append(P("报告引用链接只出自上表白名单，不编造地址。", "small"))


CN_NUM = ["一", "二", "三", "四", "五", "六", "七", "八"]


class NumberedCanvas(_canvas.Canvas):
    """页脚右侧「n / N」：先存页态，save 时知道总页数再补写。"""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            self.setFont(FONT, 8)
            self.setFillColor(MUTED)
            self.drawRightString(A4[0] - 20 * mm, 10 * mm,
                                 "%d / %d" % (self._pageNumber, total))
            super().showPage()
        super().save()


def build(insight, md, out_path, title, demo, source_note):
    now = datetime.now(tz=BJ)
    an = insight.get("analysis") or {}
    cov = insight.get("coverage") or {}
    doc = BaseDocTemplate(out_path, pagesize=A4,
                          leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=18 * mm,
                          title=title, author="bailian-stability-advisor")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    footer_left = "%s ｜ %s%s" % (title, now.strftime("%Y-%m-%d"),
                                  " ｜ 样板（演示数据）" if demo else "")

    def on_page(canvas, doc_):
        canvas.saveState()
        canvas.setFont(FONT, 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(20 * mm, 10 * mm, footer_left)
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.5)
        canvas.line(20 * mm, 13 * mm, A4[0] - 20 * mm, 13 * mm)
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])

    # 头部：短藏青色条 + 黑色加粗大标题 + 两行灰色元信息（对齐客户版报告）
    story = [HRFlowable(width=26, thickness=3, color=ACCENT, hAlign="LEFT",
                        spaceBefore=0, spaceAfter=10),
             P(title, "title")]
    meta1 = "业务空间：%s ｜ 研判窗口：近 %s 天 ｜ 模式：%s" % (
        "、".join(cov.get("workspaces") or ["默认空间"]), an.get("days", "—"),
        "fast 速览（未下钻）" if an.get("fast_mode") else "默认下钻")
    meta2 = "报告日期：%s ｜ 时区：北京时间（UTC+8） ｜ %s" % (
        now.strftime("%Y-%m-%d"), source_note)
    story.append(P(meta1, "meta"))
    story.append(P(meta2, "meta"))

    n = 0
    sec_conclusion(story, insight, demo)
    n += 1
    if md:
        n += 1
        sec_narrative(story, md)
    n += 1
    sec_coverage(story, insight, CN_NUM[n - 1])
    n += 1
    sec_recommendations(story, insight, CN_NUM[n - 1])
    n += 1
    sec_todos(story, insight, CN_NUM[n - 1])
    n += 1
    sec_gaps(story, insight, CN_NUM[n - 1])
    n += 1
    sec_links(story, insight, CN_NUM[n - 1])
    doc.build(story, canvasmaker=NumberedCanvas)


def main():
    ap = argparse.ArgumentParser(description="百炼稳定性研判 PDF 报告（只读，本地渲染）")
    ap.add_argument("--insight-json", required=True,
                    help="stability_insight.py 输出的 JSON 文件路径；传 - 表示读 stdin")
    ap.add_argument("--report-md", default=None,
                    help="可选：宿主 agent 按 SKILL「回报」结构撰写的 Markdown 综述，渲染为「研判综述」一节")
    ap.add_argument("--output", default=None,
                    help="输出 PDF 路径；默认 stability-report-<时间戳>.pdf")
    ap.add_argument("--title", default="百炼稳定性全局研判报告", help="报告标题")
    ap.add_argument("--demo", action="store_true",
                    help="样板模式：在报告中标注「演示数据，非真实账号数据」")
    ap.add_argument("--source-note", default="数据来源：bailian-cli 只读命令（monitor / log / quota / alert / usage）",
                    help="数据来源说明（印在报告头部元信息行）")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.insight_json == "-" else open(args.insight_json, encoding="utf-8").read()
    insight = json.loads(raw)
    if not isinstance(insight, dict) or "headline" not in insight:
        sys.stderr.write("错误：输入不是 StabilityInsightData JSON（缺 headline 字段）。"
                         "请先运行 stability_insight.py 并把 stdout 存为 JSON。\n")
        return 2
    md = None
    if args.report_md:
        md = open(args.report_md, encoding="utf-8").read()
    out = args.output or ("stability-report-%s.pdf" % datetime.now(tz=BJ).strftime("%Y%m%d-%H%M"))
    out = os.path.abspath(os.path.expanduser(out))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    build(insight, md, out, args.title, args.demo, args.source_note)
    print(json.dumps({"pdf": out, "font": FONT, "bold": FONT_BOLD, "demo": args.demo,
                      "bytes": os.path.getsize(out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

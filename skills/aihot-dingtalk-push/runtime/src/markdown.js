// 组装钉钉 markdown 消息。防止被 < > 注入，做轻度清洗。
// 每条标题链接：优先详情页（it.link），否则原文（it.url）。
"use strict";

function clean(s, max) {
  const t = String(s || "")
    .replace(/[<>\n\r\t]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  return max && t.length > max ? t.slice(0, max - 1) + "…" : t;
}

function buildMarkdown(items, cfg) {
  const now = new Date(Date.now() + 8 * 3600 * 1000);
  const dateLine = `${now.getUTCFullYear()}-${String(now.getUTCMonth() + 1).padStart(2, "0")}-${String(now.getUTCDate()).padStart(2, "0")}`;
  const title = `${cfg.titlePrefix} ${dateLine}`;
  const lines = [`## 📰 ${title}`, ""];

  items.forEach((it, idx) => {
    const t = clean(it.title, 60);
    const link = it.link || it.url;
    const linkText = link ? `[${t}](${link})` : t;
    lines.push(`### ${idx + 1}. ${linkText}`);
    if (it.summary) lines.push(`> ${clean(it.summary, 120)}`);
    const tags = [];
    if (it.source) tags.push(`来源：${clean(it.source, 20)}`);
    if (it.direct) {
      // AIHOT 条目本身已是完整阅读页，无需自建详情页
      tags.push(`[站内阅读](${link})`);
    } else {
      tags.push(`[📖 详情](${link})`);
      if (it.originalUrl && it.originalUrl !== link) tags.push(`[原文](${it.originalUrl})`);
    }
    lines.push(`<font color=#808080>${tags.join(" ｜ ")}</font>`);
    if (it.reason) lines.push(`<font color=#999999>💡 ${clean(it.reason, 80)}</font>`);
    lines.push("");
  });

  lines.push("---");
  lines.push(`<font color=#aaaaaa>— 由 AI 每日精选自动生成，内容仅供参考</font>`);
  return { title, text: lines.join("\n") };
}

module.exports = { buildMarkdown };
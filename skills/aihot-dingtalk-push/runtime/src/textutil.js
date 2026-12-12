// 文本处理小工具：HTML 去标签、空白规整、长度截断、HTML 转义。
"use strict";

function cleanText(s) {
  return String(s || "")
    .replace(/\u200b/g, "")
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{4,}/g, "\n\n\n")
    .replace(/[ \t]{2,}/g, " ")
    .trim();
}

/** 去掉 script/style/nav/footer/header 与标签，保留段落/标题/列表文本。 */
function stripHtml(html) {
  let h = String(html || "");
  h = h.replace(/<script[\s\S]*?<\/script>/gi, " ")
        .replace(/<style[\s\S]*?<\/style>/gi, " ")
        .replace(/<!--[\s\S]*?-->/g, " ")
        .replace(/<(nav|footer|header|aside|form|svg)[\s\S]*?<\/\1>/gi, " ")
        .replace(/<\/p>|<\/h[1-6]>|<\/li>|<\/tr>|<br\s*\/?>/gi, "\n")
        .replace(/<[^>]+>/g, " ");
  // 实体还原（常用）
  h = h.replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'");
  return h;
}

function truncate(s, max) {
  const t = String(s || "").trim();
  return t.length > max ? t.slice(0, max - 1) + "…" : t;
}

function escHtml(s) {
  return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

module.exports = { cleanText, stripHtml, truncate, escHtml };
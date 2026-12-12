// 极简 RSS 2.0 → item[] 解析器（零依赖）。
// 只取我们需要的字段：title / link / description(纯文本) / pubDate。
// 对描述里的 <a href="原文"> 尽量还原出原文链接。
"use strict";

function decodeEntities(s) {
  return String(s || "")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&amp;/g, "&")
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)));
}

/** 把 HTML 片段转成纯文本（去标签、去空白）。 */
function htmlToText(html) {
  return String(html || "")
    .replace(/<br\s*\/?>|<\/p>|<\/li>|<\/h[1-6]>|<\/tr>/gi, "\n")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function escContent(s) {
  return String(s || "").replace(/</g, "&lt;").replace(/&/g, "&amp;");
}

/** 从 <description> 里抓第一个 <a href="..."> 链接（AIHOT 的“阅读原文”入口）。 */
function firstLinkIn(html) {
  const m = String(html || "").match(/<a[^>]+href=["']([^"']+)["']/i);
  return m ? m[1] : "";
}

/** 解析 RSS 2.0 / Atom 的发布时间（RFC822 与 ISO8601 都能被 Date.parse 处理），返回毫秒时间戳或 null。 */
function parseDate(s) {
  const t = String(s || "").trim();
  if (!t) return null;
  const ms = Date.parse(t);
  return Number.isFinite(ms) ? ms : null;
}

/**
 * 解析 RSS XML 文本，返回 [{title, url, summary, originalUrl, date}]
 * @param {string} xml RSS XML
 * @param {number} max 最多取多少条
 */
function parseRss(xml, max) {
  const items = [];
  const itemRe = /<item(?:\s[^>]*)?>([\s\S]*?)<\/item>|<entry(?:\s[^>]*)?>([\s\S]*?)<\/entry>/gi;
  let m;
  while ((m = itemRe.exec(String(xml || ""))) !== null && items.length < (max || 50)) {
    const body = m[1] || m[2] || "";
    const field = (name) => {
      const r = body.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)<\\/${name}>`, "i"));
      return r ? decodeEntities(r[1]) : "";
    };
    const title = htmlToText(field("title"));
    // RSS 2.0 是 <link>URL</link>；Atom 是 <link href="URL"/>（自闭合，靠属性取）
    let link = field("link").trim();
    if (!link) {
      const lm = body.match(/<link[^>]+href=["']([^"']+)["']/i);
      if (lm) link = decodeEntities(lm[1]).trim();
    }
    if (!title || !link) continue;
    const descHtml = field("description") || field("summary") || field("content");
    const summary = htmlToText(descHtml);
    const originalUrl = firstLinkIn(descHtml);
    // 发布时间：RSS 的 pubDate / dc:date，或 Atom 的 published / updated
    const dateRaw = field("pubDate") || field("dc:date") || field("published") || field("updated");
    const date = parseDate(dateRaw);
    items.push({ title, url: link, summary, originalUrl, date });
  }
  return items;
}

module.exports = { parseRss, htmlToText, parseDate };
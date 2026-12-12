// 详情页 HTML 渲染（纯字符串拼接，无依赖）。输出：单条详情页 / 当日列表页。
"use strict";

const { escHtml } = require("./textutil.js");

const LAYOUT = `<style>
  :root{--bg:#f7f7f5;--card:#fff;--ink:#1a1a1a;--muted:#6b6b6b;--line:#e6e4df;--accent:#165dff;--guide-bg:#eef4ff}
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.75;font-size:16px}
  .wrap{max-width:720px;margin:0 auto;padding:20px 16px 64px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 18px;margin-bottom:16px}
  h1{font-size:22px;line-height:1.4;margin-bottom:6px}
  .original{color:var(--muted);font-size:14px;margin-bottom:14px;word-break:break-all}
  .meta{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;font-size:13px;color:var(--muted)}
  .badge{background:#f0f0ee;border:1px solid var(--line);border-radius:20px;padding:2px 10px}
  .guide{background:var(--guide-bg);border-left:4px solid var(--accent);border-radius:8px;padding:12px 14px;margin:14px 0}
  .guide h2{font-size:15px;color:var(--accent);margin-bottom:6px;font-weight:600}
  .guide p{font-size:15px}
  h2.sec{font-size:15px;color:var(--muted);margin:22px 0 10px;font-weight:600}
  .body p{margin-bottom:12px;text-align:justify}
  .body p:last-child{margin-bottom:0}
  .note{font-size:13px;color:var(--muted);background:#f4f2ee;border-radius:8px;padding:12px 14px;margin-top:14px}
  a{color:var(--accent);text-decoration:none}
  .btn{display:inline-block;margin-top:16px;font-size:14px}
  .list-item{display:block;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:14px 16px;margin-bottom:12px;color:var(--ink);text-decoration:none}
  .list-item .t{font-size:16px;font-weight:600;margin-bottom:4px}
  .list-item .s{font-size:14px;color:var(--muted)}
  .list-item .tag{font-size:12px;color:var(--accent)}
  .crown{font-size:12px;color:#999;margin-top:18px;text-align:center}
</style>`;

function paragraphsZh(zh) {
  return String(zh || "")
    .split(/\n+/)
    .map((s) => s.trim())
    .filter(Boolean)
    .map((s) => `<p>${escHtml(s)}</p>`)
    .join("\n");
}

function renderItemPage(item, day, index, baseUrl) {
  const hasBody = item.zh && item.zh.length > 20;
  const digest = item.summary ? escHtml(item.summary) : "";
  const reason = item.reason ? escHtml(item.reason) : "";
  const originalLink = item.url ? `<p class="original">原文链接：<a href="${escHtml(item.url)}">${escHtml(item.url)}</a></p>` : "";
  const listUrl = `${baseUrl}/d/${day}`;

  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<title>${escHtml(item.title)}</title>
${LAYOUT}
</head>
<body>
<div class="wrap">
  <div class="card">
    <h1>${escHtml(item.title)}</h1>
    ${originalLink}
    <div class="meta">
      <span class="badge">来源 ${escHtml(item.source || "精选")}</span>
      <span class="badge">第 ${index + 1} 条 / 共 ${day ? "当日" : ""}${item.total || ""}</span>
      <span class="badge">${day || ""}</span>
    </div>
    ${digest ? `<div class="guide"><h2>AI 导读</h2><p>${digest}${reason ? `<br>推荐理由：${reason}` : ""}</p></div>` : ""}
    ${hasBody ? `<h2 class="sec">正文 · AI 翻译</h2><div class="body">${paragraphsZh(item.zh)}</div>` : ""}
    ${!hasBody ? `<div class="note">本篇暂无独立正文（${escHtml(item.noTextReason || "原文未公开或不可达")}），可点击上方原文链接查看。</div>` : ""}
    ${originalLink ? "" : ""}
    <a class="btn" href="${listUrl}">← 返回今日精选列表</a>
  </div>
  <div class="crown">由 AI 每日精选自动生成 · 内容版权归原站所有</div>
</div>
</body>
</html>`;
}

function renderDayListPage(day, items, baseUrl) {
  const rows = items
    .map(
      (it, i) => `<a class="list-item" href="${baseUrl}/d/${day}/${i}">
  <div class="t">${i + 1}. ${escHtml(it.title)}</div>
  <div class="s">${escHtml(it.summary || "")}</div>
  <div class="tag">来源 ${escHtml(it.source || "精选")}</div>
</a>`
    )
    .join("\n");

  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>每日精选 ${day}</title>
${LAYOUT}
</head>
<body>
<div class="wrap">
  <h1 style="font-size:20px;margin-bottom:4px">📰 每日精选 ${day}</h1>
  <p class="original" style="margin-bottom:16px">共 ${items.length} 条 · AI 自动精选与翻译</p>
  ${rows}
  <div class="crown">由 AI 每日精选自动生成 · 内容版权归原站所有</div>
</div>
</body>
</html>`;
}

function renderNotFound(day) {
  return `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>未找到</title>${LAYOUT}</head>
<body><div class="wrap"><div class="card"><h1>404</h1><p>${escHtml(day ? `没有 ${day} 的精选记录` : "页面不存在")}，可能是当天尚未生成或被清理。</p></div></div></body></html>`;
}

function renderError(msg) {
  return `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>出错了</title>${LAYOUT}</head>
<body><div class="wrap"><div class="card"><h1>出错了</h1><p>${escHtml(msg)}</p></div></div></body></html>`;
}

module.exports = { renderItemPage, renderDayListPage, renderNotFound, renderError };
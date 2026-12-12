// 详情页 HTTP 处理：/d/{日期} 当日列表；/d/{日期}/{序号} 单条详情。
// 数据源：OSS（daily/{日期}/items.json）；本地调试可用 DETAIL_DATA_DIR 指向 JSON 目录。
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { loadConfig } = require("./config.js");
const { credsOf, ossGet } = require("./oss.js");
const { renderItemPage, renderDayListPage, renderNotFound, renderError } = require("./render.js");

function parseDetailPath(p) {
  const m = String(p || "").match(/^\/?d\/(\d{4}-\d{2}-\d{2})(?:\/(\d+))?\/?$/);
  if (!m) return null;
  return { day: m[1], index: m[2] !== undefined ? Number(m[2]) : null };
}

async function loadDay(day, cfg, credentials) {
  // 本地调试：从目录读 JSON（不走 OSS）
  if (cfg.detailDataDir) {
    const f = path.join(cfg.detailDataDir, `${day}.json`);
    if (!fs.existsSync(f)) return null;
    return JSON.parse(fs.readFileSync(f, "utf8"));
  }
  const creds = credsOf(credentials);
  if (!creds) throw new Error("未取得 OSS 凭证（需要给函数绑定 RAM 角色）");
  const r = await ossGet(creds, cfg, `daily/${day}/items.json`);
  if (!r.ok) return null;
  try {
    return JSON.parse(r.text);
  } catch {
    return null;
  }
}

function baseUrlOf(reqHeaders, cfg) {
  const proto = reqHeaders["x-forwarded-proto"] || "https";
  if (reqHeaders.host) return `${proto}://${reqHeaders.host}`;
  return (cfg.detailBaseUrl || "").replace(/\/$/, "");
}

async function handleDetail(reqPath, reqHeaders, credentials) {
  const cfg = loadConfig();
  const parsed = parseDetailPath(reqPath);
  if (!parsed || !/^\d{4}-\d{2}-\d{2}$/.test(parsed.day)) {
    return { statusCode: 404, headers: { "content-type": "text/html; charset=utf-8" }, body: renderNotFound("") };
  }
  let data = null;
  try {
    data = await loadDay(parsed.day, cfg, credentials);
  } catch (err) {
    console.error(`[detail] 读取失败: ${err.message}`);
    return { statusCode: 503, headers: { "content-type": "text/html; charset=utf-8" }, body: renderError(`数据读取失败：${err.message}`) };
  }
  if (!data || !Array.isArray(data.items) || !data.items.length) {
    return { statusCode: 404, headers: { "content-type": "text/html; charset=utf-8" }, body: renderNotFound(parsed.day) };
  }

  const baseUrl = baseUrlOf(reqHeaders, cfg);
  if (parsed.index === null) {
    return { statusCode: 200, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=600" }, body: renderDayListPage(parsed.day, data.items, baseUrl) };
  }
  const it = data.items[parsed.index];
  if (!it) {
    return { statusCode: 404, headers: { "content-type": "text/html; charset=utf-8" }, body: renderNotFound(parsed.day) };
  }
  const page = renderItemPage(it, parsed.day, parsed.index, baseUrl);
  return { statusCode: 200, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=3600" }, body: page };
}

module.exports = { handleDetail, parseDetailPath };
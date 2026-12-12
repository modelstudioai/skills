// 推送状态存储：记录“已推送过”的 URL/标题指纹，供实时增量推送去重。
// 生产用 OSS（state/pushed.json）；本地调试可用 STATE_FILE 指向本地 JSON。
"use strict";

const fs = require("node:fs");

/** URL 指纹：去锚点、去常见追踪参数(utm_* / ref / spm 等)、去尾斜杠、小写 */
function urlFp(u) {
  let s = String(u || "").trim();
  try {
    const url = new URL(s);
    url.hash = "";
    for (const p of ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "spm", "from", "share_token"]) {
      url.searchParams.delete(p);
    }
    s = url.toString();
  } catch {
    // 非标准 URL，保持原样
  }
  return s.replace(/#.*$/, "").replace(/\/$/, "").toLowerCase();
}

/** 标题指纹：小写 + 去非字母数字（中英文都归一），避免“同一事件不同链接”被重复推 */
function titleFp(t) {
  return String(t || "").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
}

function todayKey() {
  return new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
}

const EMPTY = { days: {} };

// 台账（多维表）后端：记账窗口天数 + 本次已载入台账的键（防止重复写入）
const LEDGER_DAYS = 7;
let ledgerKeys = null;
function rowKey(r) {
  return `${(r && r.urlFp) || ""}|${(r && r.titleFp) || ""}`;
}

/** 只保留最近 K 天，避免状态文件无限膨胀。 */
function prune(state, keepDays = 7) {
  const keep = new Set();
  const now = Date.now();
  for (let i = 0; i < keepDays; i++) keep.add(new Date(now + 8 * 3600 * 1000 - i * 86400000).toISOString().slice(0, 10));
  for (const d of Object.keys(state.days || {})) if (!keep.has(d)) delete state.days[d];
  return state;
}

async function loadPushedState(cfg, credentials) {
  const state = { days: {} };
  // 台账（钉钉多维表）后端：适合无常驻磁盘的运行环境（托管 Agent 沙箱）
  if (cfg.stateBackend === "table") {
    const { DingTable } = require("./dingtable.js");
    const dt = new DingTable(cfg);
    const dates = [];
    const nowMs = Date.now() + 8 * 3600 * 1000;
    for (let i = 0; i < LEDGER_DAYS; i++) dates.push(new Date(nowMs - i * 86400000).toISOString().slice(0, 10));
    const rows = await dt.queryDays(dates);
    ledgerKeys = new Set(rows.map(rowKey));
    for (const r of rows) {
      const d = r.date || todayKey();
      const day = (state.days[d] = state.days[d] || { urls: [], titles: [], texts: [], rows: [], pushed: 0, byChannel: {} });
      if (r.urlFp) day.urls.push(r.urlFp);
      if (r.titleFp) day.titles.push(r.titleFp);
      if (r.title) day.texts.push(r.title);
      day.rows.push(r);
      day.pushed++;
      // 按通道分别计数：实时配额不能把日报的行也算进去
      day.byChannel = day.byChannel || {};
      const ch = r.channel || "(未知)";
      day.byChannel[ch] = (day.byChannel[ch] || 0) + 1;
    }
    console.log(`[state] 台账已载入 ${rows.length} 条历史指纹（近 ${LEDGER_DAYS} 天）`);
    // 0 行时后续三层去重与实时配额会全部静默失效，此处必须显式告警
    if (!rows.length) {
      console.warn("[state] 台账未载入任何历史行，去重与每小时配额将失效：核验 DINGTABLE_* 配置、日期字段类型须为文本、字段名须逐字一致");
    }
    return state;
  }
  // 本地调试模式
  if (cfg.stateFile) {
    if (fs.existsSync(cfg.stateFile)) {
      try {
        const parsed = JSON.parse(fs.readFileSync(cfg.stateFile, "utf8"));
        if (parsed && parsed.days) return prune(parsed);
      } catch (e) {
        console.warn(`[state] 本地状态文件解析失败: ${e.message}`);
      }
    }
    return state;
  }
  // OSS 模式
  if (cfg.ossBucket) {
    const { credsOf, ossGet } = require("./oss.js");
    const creds = credsOf(credentials);
    if (creds) {
      const r = await ossGet(creds, cfg, "state/pushed.json");
      if (r.ok) {
        try {
          const parsed = JSON.parse(r.text);
          if (parsed && parsed.days) return prune(parsed);
        } catch (e) {
          console.warn(`[state] OSS 状态解析失败: ${e.message}`);
        }
      }
    }
  }
  return state;
}

async function savePushedState(cfg, credentials, state) {
  state = prune(state);
  // 台账（钉钉多维表）后端：只追加“本次新增”的行
  if (cfg.stateBackend === "table") {
    const { DingTable } = require("./dingtable.js");
    const dt = new DingTable(cfg);
    const rows = [];
    for (const [d, day] of Object.entries(state.days || {})) {
      for (const r of day.rows || []) {
        const k = rowKey(r);
        if (ledgerKeys && ledgerKeys.has(k)) continue;
        rows.push({ ...r, date: r.date || d });
        if (ledgerKeys) ledgerKeys.add(k);
      }
    }
    if (rows.length) {
      const res = await dt.appendRows(rows);
      console.log(`[state] 台账已记 ${res.created} 条`);
    }
    return true;
  }
  const payload = JSON.stringify(state);
  if (cfg.stateFile) {
    fs.writeFileSync(cfg.stateFile, payload);
    return true;
  }
  if (cfg.ossBucket) {
    const { credsOf, ossPut } = require("./oss.js");
    const creds = credsOf(credentials);
    if (!creds) throw new Error("无 OSS 凭证");
    await ossPut(creds, cfg, "state/pushed.json", payload, "application/json; charset=utf-8");
    return true;
  }
  return false;
}

module.exports = { urlFp, titleFp, todayKey, loadPushedState, savePushedState, EMPTY };
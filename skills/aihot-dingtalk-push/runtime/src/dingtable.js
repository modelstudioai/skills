// 钉钉 AI 表格(多维表)去重台账 —— MCP 客户端 + 读写。纯 Node,零依赖。
// 用途:托管 Agent 沙箱无常驻磁盘,把"已推送指纹"落到一张多维表里,跨天/跨轮去重仍成立。
"use strict";

// 台账字段名。字段 id 在运行时通过 get_fields 按名称解析，代码中不保存资源标识。
const FIELD_NAMES = {
  title: "标题",
  urlFp: "URL指纹",
  titleFp: "标题指纹",
  source: "来源",
  channel: "通道",
  date: "日期",
  time: "记录时间",
};

/** 解析 DINGTABLE_FIELDS_JSON，用于显式指定字段 id */
function parseFieldsEnv(raw) {
  if (!raw) return {};
  try {
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch (e) {
    console.warn(`[state] DINGTABLE_FIELDS_JSON 解析失败: ${e.message}`);
    return {};
  }
}

/** 单元格取值：单文本字段是字符串；singleSelect/人员等是对象或数组 */
function cellText(v) {
  if (v == null) return "";
  if (typeof v === "string") return v;
  if (typeof v === "number" || typeof v === "boolean") return String(v);
  if (Array.isArray(v)) return v.map(cellText).filter(Boolean).join(",");
  if (typeof v === "object") {
    for (const k of ["name", "text", "value", "title", "label", "displayName"]) {
      if (typeof v[k] === "string") return v[k];
    }
    return v.id != null ? String(v.id) : "";
  }
  return String(v);
}

/** 从 SSE 或纯 JSON 响应体里取出 JSON-RPC 结果 */
function parseRpcBody(text) {
  const s = String(text || "").trim();
  if (!s) throw new Error("空响应");
  if (s.startsWith("{")) return JSON.parse(s);
  for (const line of s.split(/\r?\n/)) {
    const t = line.trim();
    if (!t.startsWith("data:")) continue;
    const payload = t.slice(5).trim();
    if (!payload || payload === "[DONE]") continue;
    try {
      const j = JSON.parse(payload);
      if (j && (j.result !== undefined || j.error)) return j;
    } catch {
      /* 继续找下一行 */
    }
  }
  throw new Error(`无法解析 MCP 响应: ${s.slice(0, 200)}`);
}

/** 把 tools/call 的结果内容转成对象 */
function unwrapToolResult(rpc) {
  if (rpc.error) throw new Error(`MCP 错误 ${rpc.error.code || ""}: ${rpc.error.message || JSON.stringify(rpc.error)}`);
  const res = rpc.result || {};
  const parts = Array.isArray(res.content) ? res.content : [];
  const textPart = parts.find((p) => p && p.type === "text" && typeof p.text === "string");
  if (!textPart) {
    if (res.structuredContent) return res.structuredContent;
    throw new Error("MCP 结果里没有文本内容");
  }
  try {
    return JSON.parse(textPart.text);
  } catch {
    return { raw: textPart.text };
  }
}

class DingTable {
  constructor(cfg = {}) {
    this.url = cfg.dingtableMcpUrl || process.env.DINGTABLE_MCP_URL || process.env.DINGTALK_MCP_URL || "";
    this.baseId = cfg.dingtableBaseId || process.env.DINGTABLE_BASE_ID || "";
    this.tableId = cfg.dingtableTableId || process.env.DINGTABLE_TABLE_ID || "";
    // 字段 id 可由 DINGTABLE_FIELDS_JSON 显式指定，否则按名称解析
    this.fields = { ...parseFieldsEnv(process.env.DINGTABLE_FIELDS_JSON), ...(cfg.dingtableFields || {}) };
    this.timeoutMs = cfg.dingtableTimeoutMs || 60000;
    this._seq = 0;
    this._ready = false;
    this._fieldsReady = Object.keys(FIELD_NAMES).every((k) => !!this.fields[k]);
  }

  _assertConfig() {
    if (!this.url) throw new Error("缺少台账 MCP 地址，请配置 DINGTABLE_MCP_URL");
    if (!this.baseId) throw new Error("缺少台账 baseId，请配置 DINGTABLE_BASE_ID");
    if (!this.tableId) throw new Error("缺少台账 tableId，请配置 DINGTABLE_TABLE_ID");
  }

  /** 按字段名解析 fieldId，结果缓存于实例 */
  async _ensureFields() {
    if (this._fieldsReady) return;
    const data = await this.call("get_fields", { baseId: this.baseId, tableId: this.tableId });
    const list = (data && data.data && data.data.fields) || (data && data.fields) || [];
    const byName = new Map(list.map((f) => [String(f.fieldName || f.name || ""), f.fieldId || f.id]));
    const missing = [];
    for (const [key, name] of Object.entries(FIELD_NAMES)) {
      if (this.fields[key]) continue;
      const id = byName.get(name);
      if (id) this.fields[key] = id;
      else missing.push(name);
    }
    if (missing.length) {
      throw new Error(`台账缺少字段：${missing.join("、")}。请在多维表中补建，或通过 DINGTABLE_FIELDS_JSON 指定字段 id`);
    }
    this._fieldsReady = true;
  }

  async _post(body) {
    const res = await fetch(this.url, {
      method: "POST",
      headers: { "content-type": "application/json", accept: "application/json, text/event-stream" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(this.timeoutMs),
    });
    const text = await res.text();
    if (!res.ok) throw new Error(`台账网关 HTTP ${res.status}: ${text.slice(0, 200)}`);
    return parseRpcBody(text);
  }

  /** 首次调用前握手(该网关不返回 session,握手一次即可) */
  async _init() {
    if (this._ready) return;
    this._assertConfig();
    const rpc = await this._post({
      jsonrpc: "2.0",
      id: ++this._seq,
      method: "initialize",
      params: { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "dingtalk-daily-push", version: "1.0" } },
    });
    if (rpc.error) throw new Error(`台账握手失败: ${rpc.error.message || JSON.stringify(rpc.error)}`);
    await this._post({ jsonrpc: "2.0", method: "notifications/initialized" }).catch(() => {});
    this._ready = true;
  }

  /** 调用任意 MCP 工具 */
  async call(tool, args) {
    await this._init();
    const rpc = await this._post({ jsonrpc: "2.0", id: ++this._seq, method: "tools/call", params: { name: tool, arguments: args || {} } });
    return unwrapToolResult(rpc);
  }

  /** 把一条原始记录映射成统一结构 */
  _row(r) {
    const c = r.cells || {};
    return {
      recordId: r.recordId,
      title: cellText(c[this.fields.title]),
      urlFp: cellText(c[this.fields.urlFp]),
      titleFp: cellText(c[this.fields.titleFp]),
      source: cellText(c[this.fields.source]),
      channel: cellText(c[this.fields.channel]),
      date: cellText(c[this.fields.date]),
      time: cellText(c[this.fields.time]),
    };
  }

  /**
   * 查台账：按“日期 eq”取记录（可多天，OR 组合）。
   * @returns {Promise<Array<{recordId:string, date:string, title:string, urlFp:string, titleFp:string, source:string, channel:string, time:string}>>}
   */
  async queryDays(dates, limit = 100) {
    await this._ensureFields();
    const list = (dates || []).filter(Boolean);
    if (!list.length) return [];
    // 服务端不支持游标分页：query_records 返回的 meta 为空对象，多日期合并查询只能取回
    // 前 limit 条（最旧的），导致当天记录载入不到。改为按日期逐天查询，单日量级远低于 limit。
    const out = [];
    for (const d of list) {
      const filters = { operator: "and", operands: [{ operator: "eq", operands: [this.fields.date, d] }] };
      const data = await this.call("query_records", { baseId: this.baseId, tableId: this.tableId, filters, limit });
      const recs = (data && data.data && data.data.records) || [];
      if (recs.length >= limit) console.warn(`[dingtable] ${d} 的记录达到查询上限 ${limit}，可能不完整`);
      for (const r of recs) out.push(this._row(r));
    }
    return out;
  }

  /**
   * 查“早于 cutoffDate（YYYY-MM-DD）”的行，用于台账清理。
   * 按日期升序取，遇到第一条 >= cutoff 就停（避免扫全表）。
   * @param {string} cutoffDate 截止日期（不含）
   * @param {number} maxPages 最多翻几页（每页 100 条）
   */
  async queryBefore(cutoffDate, maxPages = 5) {
    await this._ensureFields();
    const out = [];
    let cursor;
    for (let page = 0; page < maxPages; page++) {
      const args = {
        baseId: this.baseId,
        tableId: this.tableId,
        sort: [{ fieldId: this.fields.date, direction: "ASC" }],
        limit: 100,
      };
      if (cursor) args.cursor = cursor;
      const data = await this.call("query_records", args);
      const recs = (data && data.data && data.data.records) || [];
      if (!recs.length) break;
      let reachedCutoff = false;
      for (const r of recs) {
        const row = this._row(r);
        // 空日期 或 早于截止日 → 待清理
        if (!row.date || row.date < cutoffDate) out.push(row);
        else {
          reachedCutoff = true;
          break;
        }
      }
      if (reachedCutoff) break;
      cursor = data && data.meta ? data.meta.next_page || data.meta.nextPage : null;
      if (!cursor) break;
    }
    return out;
  }

  /**
   * 写台账：一行一条已推送内容。
   * @param {Array<{title:string,urlFp?:string,titleFp?:string,source?:string,channel?:string,date:string,time?:string}>} rows
   */
  async appendRows(rows) {
    await this._ensureFields();
    const list = (rows || []).filter((r) => r && (r.title || r.urlFp));
    if (!list.length) return { created: 0 };
    let created = 0;
    for (let i = 0; i < list.length; i += 100) {
      const batch = list.slice(i, i + 100).map((r) => {
        const cells = {};
        cells[this.fields.title] = String(r.title || "").slice(0, 900);
        if (r.urlFp) cells[this.fields.urlFp] = String(r.urlFp).slice(0, 900);
        if (r.titleFp) cells[this.fields.titleFp] = String(r.titleFp).slice(0, 900);
        if (r.source) cells[this.fields.source] = String(r.source).slice(0, 200);
        if (r.channel) cells[this.fields.channel] = String(r.channel);
        cells[this.fields.date] = String(r.date || "");
        cells[this.fields.time] = String(r.time || new Date().toISOString());
        return { cells };
      });
      const data = await this.call("create_records", { baseId: this.baseId, tableId: this.tableId, records: batch });
      const ids = (data && data.data && data.data.newRecordIds) || [];
      created += ids.length || batch.length;
    }
    return { created };
  }

  /** 删记录(用于台账清理,自动分批 ≤100) */
  async deleteRecords(recordIds) {
    const ids = (recordIds || []).filter(Boolean);
    if (!ids.length) return { deleted: 0 };
    let deleted = 0;
    for (let i = 0; i < ids.length; i += 100) {
      const batch = ids.slice(i, i + 100);
      await this.call("delete_records", { baseId: this.baseId, tableId: this.tableId, recordIds: batch });
      deleted += batch.length;
    }
    return { deleted };
  }
}

module.exports = { DingTable, FIELD_NAMES, parseRpcBody, unwrapToolResult, cellText };
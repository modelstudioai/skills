// 托管 Agent 部署巡检（模块版）：本地 CLI 与托管 Agent 沙箱共用。
// 检查两个部署是否还活着、最近几轮有没有失败；有问题就发钉钉告警，正常则静默。
"use strict";

const { execFileSync } = require("node:child_process");
const { pushToDingTalk } = require("./dingpush.js");

/** 解析 AgentStudio 基础地址：优先配置项，其次尝试 `bl config show`（沙箱里没有 bl，会静默跳过） */
function resolveBaseUrl(cfg) {
  const direct = cfg.agentstudioBaseUrl || process.env.AGENTSTUDIO_BASE_URL || "";
  if (direct && /agentstudio/.test(direct)) return direct.replace(/\/$/, "");
  try {
    const out = execFileSync("bl", ["config", "show"], { encoding: "utf8", timeout: 30000 });
    const ws = (out.match(/^workspace_id:\s*(\S+)/m) || [])[1];
    const region = (out.match(/^console_region:\s*(\S+)/m) || [])[1] || "cn-beijing";
    if (ws) return `https://${ws}.${region}.maas.aliyuncs.com/api/v1/agentstudio`;
  } catch {
    /* 忽略 */
  }
  return "";
}

/** 解析待巡检部署："名称=id,名称=id"（兼容中文逗号） */
function parseDeployments(raw) {
  return String(raw || "")
    .split(/[,，]/)
    .map((s) => s.trim())
    .filter(Boolean)
    .map((s) => {
      const i = s.indexOf("=");
      return i > 0 ? { name: s.slice(0, i).trim(), id: s.slice(i + 1).trim() } : { name: s, id: s };
    });
}

async function api(base, key, p) {
  const r = await fetch(base + p, { headers: { Authorization: "Bearer " + key }, signal: AbortSignal.timeout(30000) });
  const t = await r.text();
  if (!r.ok) throw new Error(`HTTP ${r.status} ${t.slice(0, 160)}`);
  return JSON.parse(t);
}

/** 巡检单个部署 */
async function checkDeployment(base, key, { name, id }, checkRuns) {
  const problems = [];
  const lines = [];
  let dep;
  try {
    dep = await api(base, key, `/deployments/${id}`);
  } catch (e) {
    return { name, id, ok: false, problems: [`查不到部署：${e.message}`], lines };
  }

  const status = dep.status || "?";
  lines.push(`状态：${status}`);
  if (status !== "active") {
    let why = "";
    if (dep.paused_reason) {
      const pr = dep.paused_reason;
      why = pr.type === "manual" ? "（手动暂停）" : `（${pr.error ? JSON.stringify(pr.error).slice(0, 200) : "原因见平台"}）`;
    }
    problems.push(status === "paused" ? `已被暂停 ${why}` : `状态异常：${status}`);
  }

  const sch = dep.schedule || {};
  lines.push(`时间表：${sch.expression || "-"} ${sch.timezone || ""}`);
  if (sch.next_run_at) {
    lines.push(`下次运行：${sch.next_run_at}`);
    const nextMs = Date.parse(sch.next_run_at);
    if (Number.isFinite(nextMs) && nextMs < Date.now() - 90 * 60000) {
      problems.push(`下次运行时间已过期 90 分钟以上（${sch.next_run_at}），调度可能未推进`);
    }
  } else if (status === "active") {
    problems.push("没有 next_run_at（可能未配置 schedule）");
  }

  try {
    const j = await api(base, key, `/deployments/${id}/runs`);
    const runs = Array.isArray(j.data) ? j.data : (j.data && j.data.runs) || [];
    const recent = runs.slice(0, checkRuns);
    const failed = recent.filter((r) => r.status === "failed");
    lines.push(`最近 ${recent.length} 轮：成功 ${recent.filter((r) => r.status === "succeeded").length}｜失败 ${failed.length}｜进行中 ${recent.filter((r) => r.status === "running").length}`);
    if (recent[0]) lines.push(`最新一轮：${recent[0].status}（${recent[0].trigger_source || "-"}）${String(recent[0].started_at || "").slice(0, 19)}`);
    if (failed.length) problems.push(`最近 ${recent.length} 轮里有 ${failed.length} 轮失败：${failed[0].error ? JSON.stringify(failed[0].error).slice(0, 220) : "无错误详情"}`);
    if (!recent.length) problems.push("没有任何运行记录（可能从未触发过）");
  } catch (e) {
    problems.push(`拉运行记录失败：${e.message}`);
  }

  return { name, id, ok: problems.length === 0, problems, lines };
}

/**
 * 跑一次巡检。
 * @param {object} cfg loadConfig() 的结果（需 dashscopeApiKey / agentstudioBaseUrl / monitorDeployments / 钉钉配置）
 * @param {object} opts { always?:boolean 正常也发, checkRuns?:number, dryRun?:boolean 只算不发 }
 * @returns {Promise<{ok:boolean, skipped?:string, results:Array, title:string, text:string, sent:string}>}
 */
async function runHealthcheck(cfg, opts = {}) {
  const base = resolveBaseUrl(cfg);
  const key = cfg.dashscopeApiKey || "";
  const deps = parseDeployments(cfg.monitorDeployments);
  const checkRuns = opts.checkRuns || 5;

  const missing = [];
  if (!base) missing.push("缺少 AGENTSTUDIO_BASE_URL（托管 Agent 基础地址）");
  if (!key) missing.push("缺少 DASHSCOPE_API_KEY");
  if (!deps.length) missing.push('缺少 MONITOR_DEPLOYMENTS（"名称=部署id,名称=部署id"）');
  if (missing.length) {
    const text = ["巡检配置不完整：", ...missing.map((m) => `- ${m}`)].join("\n");
    console.warn("[healthcheck] " + text.replace(/\n/g, " | "));
    return { ok: false, skipped: "config", results: [], title: "⚠️ AIHOT 巡检无法运行", text, sent: "skipped" };
  }

  const results = [];
  for (const d of deps) results.push(await checkDeployment(base, key, d, checkRuns));
  const bad = results.filter((r) => !r.ok);
  const now = new Date(Date.now() + 8 * 3600 * 1000).toISOString().replace("T", " ").slice(0, 19);

  const title = bad.length ? "⚠️ AIHOT 巡检告警" : "✅ AIHOT 巡检正常";
  const text = [
    `> 检查时间：${now}（北京）`,
    "",
    ...results.map((r) => {
      const head = `### ${r.ok ? "✅" : "⚠️"} ${r.name}`;
      const detail = r.lines.map((l) => `- ${l}`).join("\n");
      const probs = r.problems.map((p) => `- **‼️ ${p}**`).join("\n");
      return [head, detail, probs].filter(Boolean).join("\n");
    }),
    "",
    bad.length ? `**发现 ${bad.length} 个部署异常，请及时处理。**` : "所有部署运行正常。",
  ].join("\n");

  // 只有异常（或显式 always）才发钉钉；正常则静默
  let sent = "not-needed";
  if (bad.length || opts.always) {
    if (opts.dryRun) sent = "dry-run";
    else {
      try {
        const r = await pushToDingTalk(title, text, cfg);
        sent = r.status;
      } catch (e) {
        sent = "failed: " + e.message;
      }
    }
  }

  return { ok: bad.length === 0, results, title, text, sent, bad: bad.length, now };
}

module.exports = { runHealthcheck, resolveBaseUrl, parseDeployments };
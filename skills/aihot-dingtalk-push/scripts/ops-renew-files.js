// File 资源续期：检查部署所引用文件的创建时间，超过阈值时重新上传并更新部署
//
// 背景：百炼 File 资源保存时效为 30 天，超期可能被清理。文件失效后
// 部署触发将因挂载失败而中断。
//
// 工作方式：
//   1. 读取三项部署引用的 file_id
//   2. 查询各文件的创建时间
//   3. 存在超过阈值的文件时，重新上传程序与配置并更新部署
//
// 用法：
//   node scripts/ops-renew-files.js              检查并在需要时续期
//   node scripts/ops-renew-files.js --check      仅检查并输出剩余天数
//   node scripts/ops-renew-files.js --force      忽略时间，强制续期
//
// 环境变量：
//   ENV_FILE          环境变量文件路径
//   PROJECT_DIR       托管工程目录
//   RENEW_AFTER_DAYS  续期阈值，默认 25
//   REALTIME_NAME / DAILY_NAME / MONITOR_NAME  部署名称
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const PROJECT_DIR = path.join(ROOT, process.env.PROJECT_DIR || "managed-agent");
const ENV_FILE = process.env.ENV_FILE ? path.resolve(ROOT, process.env.ENV_FILE) : path.join(ROOT, ".env");
const CHECK_ONLY = process.argv.includes("--check");
const FORCE = process.argv.includes("--force");
const RENEW_AFTER_DAYS = parseInt(process.env.RENEW_AFTER_DAYS || "25", 10);
const VALID_DAYS = 30;

const env = {};
if (fs.existsSync(ENV_FILE)) {
  for (const line of fs.readFileSync(ENV_FILE, "utf8").split(/\r?\n/)) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m) env[m[1]] = m[2];
  }
}

const KEY = env.DASHSCOPE_API_KEY || process.env.DASHSCOPE_API_KEY || "";
const BASE = (env.AGENTSTUDIO_BASE_URL || process.env.AGENTSTUDIO_BASE_URL || "").replace(/\/$/, "");
const HEADERS = { Authorization: "Bearer " + KEY, "content-type": "application/json" };

const DEPLOY_NAMES = [
  process.env.REALTIME_NAME || "aihot-实时速递",
  process.env.DAILY_NAME || "aihot-每日精选",
  process.env.MONITOR_NAME || "aihot-部署巡检",
];

async function api(method, endpoint, body) {
  const res = await fetch(BASE + endpoint, {
    method,
    headers: HEADERS,
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(60000),
  });
  const text = await res.text();
  let json = null;
  try { json = text ? JSON.parse(text) : null; } catch { /* 非 JSON 响应 */ }
  if (!res.ok) {
    const detail = json && json.error ? JSON.stringify(json.error) : text.slice(0, 200);
    throw new Error(`${method} ${endpoint} 返回 ${res.status}：${detail}`);
  }
  return json;
}

function daysSince(iso) {
  const ms = Date.parse(iso);
  if (!Number.isFinite(ms)) return null;
  return Math.floor((Date.now() - ms) / 86400000);
}

async function uploadFile(filePath, filename, mimeType) {
  const form = new FormData();
  form.append("file", new Blob([fs.readFileSync(filePath)], { type: mimeType }), filename);
  const res = await fetch(BASE + "/files", { method: "POST", headers: { Authorization: "Bearer " + KEY }, body: form });
  const json = JSON.parse(await res.text());
  if (!json.id) throw new Error(`上传失败：${JSON.stringify(json).slice(0, 200)}`);
  let status = json.status;
  for (let i = 0; i < 20 && status !== "available"; i++) {
    await new Promise((r) => setTimeout(r, 4000));
    const detail = await api("GET", "/files/" + json.id);
    status = detail.status;
  }
  if (status !== "available") throw new Error(`文件 ${filename} 审核未通过，状态 ${status}`);
  console.log(`[renew] 已上传 ${filename} → ${json.id}`);
  return json.id;
}

(async () => {
  const fatal = [];
  if (!KEY) fatal.push("缺少 DASHSCOPE_API_KEY");
  if (!BASE) fatal.push("缺少 AGENTSTUDIO_BASE_URL");
  const bundlePath = path.join(ROOT, "dist", "aihot-bundle.js");
  const secretsPath = path.join(PROJECT_DIR, "agents", "aihot", "files", "aihot-secrets", "secrets.json");
  if (!fs.existsSync(bundlePath)) fatal.push("缺少 dist/aihot-bundle.js");
  if (!fs.existsSync(secretsPath)) fatal.push(`缺少 ${path.relative(ROOT, secretsPath)}`);
  if (fatal.length) {
    console.error("[renew] 前置条件不满足：");
    fatal.forEach((f) => console.error("  -", f));
    process.exit(2);
  }

  const res = await api("GET", "/deployments");
  const all = Array.isArray(res.data) ? res.data : [];
  const targets = all.filter((d) => DEPLOY_NAMES.includes(d.name));
  if (!targets.length) {
    console.error("[renew] 未找到目标部署。当前部署名称：", all.map((d) => d.name).join(", ") || "无");
    console.error("[renew] 可通过 REALTIME_NAME 等变量指定名称。");
    process.exit(2);
  }

  // 收集部署引用的文件
  const fileIds = new Set();
  for (const d of targets) {
    for (const r of d.resources || []) if (r.file_id) fileIds.add(r.file_id);
  }

  console.log(`[renew] 目标部署 ${targets.length} 个，引用文件 ${fileIds.size} 个`);
  console.log(`[renew] 续期阈值 ${RENEW_AFTER_DAYS} 天，文件有效期 ${VALID_DAYS} 天`);

  let oldest = 0;
  let needRenew = FORCE;
  for (const id of fileIds) {
    let detail;
    try {
      detail = await api("GET", "/files/" + id);
    } catch (e) {
      console.log(`  ${id} 查询失败：${e.message}`);
      needRenew = true;
      continue;
    }
    const age = daysSince(detail.created_at);
    const remain = age === null ? null : VALID_DAYS - age;
    if (age !== null) oldest = Math.max(oldest, age);
    console.log(`  ${id}  ${detail.filename || "-"}  创建于 ${String(detail.created_at).slice(0, 10)}  已用 ${age} 天  剩余 ${remain === null ? "未知" : remain} 天`);
    if (age !== null && age >= RENEW_AFTER_DAYS) needRenew = true;
  }

  if (CHECK_ONLY) {
    console.log(`[renew] 检查完毕。最旧文件已使用 ${oldest} 天。${needRenew ? "需要续期。" : "尚未达到续期阈值。"}`);
    process.exit(0);
  }

  if (!needRenew) {
    console.log(`[renew] 不需要续期。最旧文件已使用 ${oldest} 天，距阈值 ${RENEW_AFTER_DAYS} 天尚有 ${RENEW_AFTER_DAYS - oldest} 天。`);
    return;
  }

  console.log("[renew] 执行续期。");
  const bundleId = await uploadFile(bundlePath, "aihot-bundle.js", "application/javascript");
  const secretsId = await uploadFile(secretsPath, "secrets.json", "application/json");
  const resources = [
    { type: "file", file_id: bundleId, mount_path: "/uploads/aihot-bundle.js" },
    { type: "file", file_id: secretsId, mount_path: "/uploads/secrets.json" },
  ];

  for (const d of targets) {
    // 修改部署须显式传入 agent 与版本，避免 Agent 版本自动升级
    const payload = { agent: { id: d.agent.id, version: d.agent.version }, resources };
    if (d.schedule && d.schedule.expression) {
      payload.schedule = { type: "cron", expression: d.schedule.expression, timezone: d.schedule.timezone };
    }
    const updated = await api("POST", "/deployments/" + d.id, payload);
    console.log(`[renew] 已更新 ${d.name} → ${updated.id}`);
  }

  console.log("[renew] 续期完成。");
})().catch((e) => {
  console.error("[renew] 失败:", e && e.message ? e.message : e);
  process.exit(1);
});
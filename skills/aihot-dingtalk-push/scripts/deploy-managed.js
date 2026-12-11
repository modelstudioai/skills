// 部署托管 Agent：上传程序与配置，创建或更新三项定时部署
//
// 完成以下工作：
//   1. 上传 dist/aihot-bundle.js 与工程内的 secrets.json，取得 file_id
//   2. 等待文件状态变为 available
//   3. 定位 Agent 及其版本
//   4. 按名称查找三项部署，存在则更新，不存在则创建
//
// 部署的 resources 必须通过 API 提交。命令行工具要求挂载路径以 /mnt/ 开头，
// 与服务端要求的 /uploads/ 冲突，无法通过校验。
//
// 用法：
//   node scripts/deploy-managed.js             执行部署
//   node scripts/deploy-managed.js --dry-run   仅打印计划
//
// 环境变量：
//   ENV_FILE        环境变量文件路径，默认 skill 根目录下的 .env
//   PROJECT_DIR     托管工程目录，默认 skill 根目录下的 managed-agent
//   REALTIME_CRON   实时部署的定时表达式，默认 0 8-22 * * *
//   DAILY_CRON      日报部署的定时表达式，默认 30 8 * * *
//   MONITOR_CRON    巡检部署的定时表达式，默认 30 9 * * *
//   REALTIME_NAME / DAILY_NAME / MONITOR_NAME   部署名称，且用于匹配已有部署
//
// 匹配规则：按名称匹配。若已有部署使用了不同名称，须通过上述名称变量指定，
// 否则将新建部署而不会更新已有部署。
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const PROJECT_DIR = path.join(ROOT, process.env.PROJECT_DIR || "managed-agent");
const DRY_RUN = process.argv.includes("--dry-run");

const ENV_FILE = process.env.ENV_FILE ? path.resolve(ROOT, process.env.ENV_FILE) : path.join(ROOT, ".env");
const env = {};
if (fs.existsSync(ENV_FILE)) {
  for (const line of fs.readFileSync(ENV_FILE, "utf8").split(/\r?\n/)) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m) env[m[1]] = m[2];
  }
}

const KEY = env.DASHSCOPE_API_KEY || process.env.DASHSCOPE_API_KEY || "";
const BASE = (env.AGENTSTUDIO_BASE_URL || process.env.AGENTSTUDIO_BASE_URL || "").replace(/\/$/, "");

const DEPLOYMENTS = [
  { name: process.env.REALTIME_NAME || "aihot-实时速递", message: "跑一次实时速递并汇报结果", cron: process.env.REALTIME_CRON || "0 8-22 * * *" },
  { name: process.env.DAILY_NAME || "aihot-每日精选", message: "跑一次每日精选并汇报结果", cron: process.env.DAILY_CRON || "30 8 * * *" },
  { name: process.env.MONITOR_NAME || "aihot-部署巡检", message: "跑一次部署巡检并汇报结果", cron: process.env.MONITOR_CRON || "30 9 * * *" },
];
const TIMEZONE = process.env.SCHEDULE_TIMEZONE || "Asia/Shanghai";

const HEADERS = { Authorization: "Bearer " + KEY, "content-type": "application/json" };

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

/** 上传文件并等待状态为 available */
async function uploadFile(filePath, filename, mimeType) {
  const form = new FormData();
  form.append("file", new Blob([fs.readFileSync(filePath)], { type: mimeType }), filename);
  const res = await fetch(BASE + "/files", {
    method: "POST",
    headers: { Authorization: "Bearer " + KEY },
    body: form,
  });
  const json = JSON.parse(await res.text());
  if (!json.id) throw new Error(`文件上传失败：${JSON.stringify(json).slice(0, 200)}`);
  // 上传接口返回的 id 位于顶层，无 data 包装
  let status = json.status;
  for (let i = 0; i < 20 && status !== "available"; i++) {
    await new Promise((r) => setTimeout(r, 4000));
    const detail = await api("GET", "/files/" + json.id);
    status = detail.status;
  }
  if (status !== "available") throw new Error(`文件 ${filename} 审核未通过，当前状态 ${status}`);
  console.log(`[deploy] 已上传 ${filename} → ${json.id}`);
  return json.id;
}

/** 定位 Agent：优先读取工程状态文件，其次按名称查询 */
async function resolveAgent() {
  const stateFile = path.join(PROJECT_DIR, ".openagentpack", "build", "agents.state.json");
  if (fs.existsSync(stateFile)) {
    const m = fs.readFileSync(stateFile, "utf8").match(/agent_[A-Za-z0-9]+/);
    if (m) return m[0];
  }
  const tpl = JSON.parse(fs.readFileSync(path.join(ROOT, "templates", "agent.json"), "utf8"));
  const res = await api("GET", "/agents");
  const list = Array.isArray(res.data) ? res.data : [];
  const hit = list.find((a) => a.name === tpl.name);
  if (!hit) {
    throw new Error("未找到 Agent。请先执行 bl managed-agent apply --file .openagentpack/build/agents.yaml --yes");
  }
  return hit.id;
}

async function listDeployments() {
  const res = await api("GET", "/deployments");
  return Array.isArray(res.data) ? res.data : [];
}

(async () => {
  const fatal = [];
  if (!KEY) fatal.push("缺少 DASHSCOPE_API_KEY");
  if (!BASE) fatal.push("缺少 AGENTSTUDIO_BASE_URL");
  if (!fs.existsSync(path.join(ROOT, "dist", "aihot-bundle.js"))) fatal.push("缺少 dist/aihot-bundle.js，请先执行 node scripts/build-bundle.js");
  const secretsPath = path.join(PROJECT_DIR, "agents", "aihot", "files", "aihot-secrets", "secrets.json");
  if (!fs.existsSync(secretsPath)) fatal.push(`缺少 ${path.relative(ROOT, secretsPath)}，请先执行 node scripts/init-managed-project.js`);
  if (fatal.length) {
    console.error("[deploy] 前置条件不满足：");
    fatal.forEach((f) => console.error("  -", f));
    process.exit(2);
  }

  console.log("[deploy] 目标地址:", BASE);
  console.log("[deploy] 工程目录:", path.relative(ROOT, PROJECT_DIR));

  if (DRY_RUN) {
    console.log("[deploy] dry-run，计划如下：");
    console.log("  上传 dist/aihot-bundle.js 与 secrets.json");
    console.log("  定位 Agent 后执行以下部署：");
    DEPLOYMENTS.forEach((d) => console.log(`    ${d.name}  cron ${d.cron}  首条消息 ${d.message}`));
    return;
  }

  const agentId = await resolveAgent();
  const agent = await api("GET", "/agents/" + agentId);
  const version = agent.version;
  console.log(`[deploy] Agent ${agentId}，版本 v${version}`);

  const bundleId = await uploadFile(path.join(ROOT, "dist", "aihot-bundle.js"), "aihot-bundle.js", "application/javascript");
  const secretsId = await uploadFile(secretsPath, "secrets.json", "application/json");

  const resources = [
    { type: "file", file_id: bundleId, mount_path: "/uploads/aihot-bundle.js" },
    { type: "file", file_id: secretsId, mount_path: "/uploads/secrets.json" },
  ];

  const existing = await listDeployments();
  console.log("");

  for (const spec of DEPLOYMENTS) {
    const found = existing.find((d) => d.name === spec.name);
    // 修改部署时必须显式传入 agent 与版本，否则 Agent 版本会自动升级
    const payload = {
      agent: { id: agentId, version },
      resources,
      schedule: { type: "cron", expression: spec.cron, timezone: TIMEZONE },
    };
    let result;
    if (found) {
      result = await api("POST", "/deployments/" + found.id, payload);
      console.log(`[deploy] 更新 ${spec.name} → ${found.id} 状态 ${result.status} cron ${result.schedule && result.schedule.expression}`);
    } else {
      result = await api("POST", "/deployments", {
        ...payload,
        name: spec.name,
        initial_events: [
          { type: "message", role: "user", content: [{ type: "text", text: spec.message }] },
        ],
      });
      console.log(`[deploy] 创建 ${spec.name} → ${result.id} 状态 ${result.status} cron ${result.schedule && result.schedule.expression}`);
    }
    const next = result.schedule && result.schedule.next_run_at;
    if (next) console.log(`         下次运行 ${next}`);
  }

  console.log("");
  console.log("[deploy] 完成。验证方式：");
  console.log("  手动触发一轮，并检查会话事件中是否出现「已从挂载文件载入配置项」与「[bundle] 结果」");
})().catch((e) => {
  console.error("[deploy] 失败:", e && e.message ? e.message : e);
  process.exit(1);
});
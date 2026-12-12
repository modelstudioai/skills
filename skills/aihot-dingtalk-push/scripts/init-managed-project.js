// 从 templates 目录生成托管 Agent 工程
//
// 输入：templates/ 下的工程模板、dist/aihot-bundle.js、本地 .env
// 输出：managed-agent/ 目录，可直接用于 bl managed-agent project validate
//
// 生成过程中完成三项强制配置：
//   agent.json 的 tools 为对象形式，且不含 files 字段
//   environment.json 声明 networking 为 unrestricted
//   文件资源目录仅存放一个内容文件
//
// 用法：node scripts/init-managed-project.js [--dry-run]
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const TEMPLATE_DIR = path.join(ROOT, "templates");
const PROJECT_DIR = path.join(ROOT, process.env.PROJECT_DIR || "managed-agent");
const AGENT_KEY = process.env.AGENT_KEY || "aihot";
const SKILL_KEY = "aihot-push";
const DRY_RUN = process.argv.includes("--dry-run");

/** 读取环境变量文件，不覆盖已有环境变量。
 *  默认路径为 skill 根目录下的 .env，可通过 ENV_FILE 指定外部路径，避免密钥进入本目录。 */
function loadEnv() {
  const file = process.env.ENV_FILE
    ? path.resolve(ROOT, process.env.ENV_FILE)
    : path.join(ROOT, ".env");
  if (!fs.existsSync(file)) {
    console.warn("[init] 未找到环境变量文件:", file);
    return {};
  }
  const map = {};
  for (const line of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m) map[m[1]] = m[2];
  }
  console.log("[init] 环境变量文件:", path.relative(ROOT, file));
  return map;
}

/** 写入文件，dry-run 时仅打印 */
function write(relPath, content) {
  const target = path.join(PROJECT_DIR, relPath);
  if (DRY_RUN) {
    console.log("[dry-run] 将写入", relPath, `(${Buffer.byteLength(content)} 字节)`);
    return target;
  }
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, content, "utf8");
  return target;
}

function readTemplate(name) {
  const p = path.join(TEMPLATE_DIR, name);
  if (!fs.existsSync(p)) throw new Error(`缺少模板 ${name}，请确认 templates 目录完整`);
  return fs.readFileSync(p, "utf8");
}

function readJsonTemplate(name) {
  return JSON.parse(readTemplate(name));
}

const env = loadEnv();

// 沙箱内运行所需的配置项。取值来自 .env，缺失则不写入。
const SECRET_KEYS = [
  "DASHSCOPE_API_KEY",
  "DING_WEBHOOK_URL",
  "DING_SECRET",
  "QWEN_MODEL",
  "TOP_N",
  "EXTRA_PROMPT",
  "SOURCES",
  "RSS_URLS",
  "RSS_URLS_REALTIME",
  "FRESH_SOURCES",
  "RSS_FRESH_HOURS",
  "RSS_FRESH_HOURS_DAILY",
  "OSS_REGION",
  "AGENTSTUDIO_BASE_URL",
  "MONITOR_DEPLOYMENTS",
  "DINGTABLE_MCP_URL",
  "DINGTABLE_BASE_ID",
  "DINGTABLE_TABLE_ID",
];

const secrets = {};
for (const key of SECRET_KEYS) {
  if (env[key]) secrets[key] = env[key];
}
// 托管 Agent 环境强制使用的取值
secrets.STATE_BACKEND = "table";
if (env.DINGTABLE_MCP_URL) secrets.DINGTABLE_MCP_URL = env.DINGTABLE_MCP_URL;
if (env.DINGTABLE_BASE_ID) secrets.DINGTABLE_BASE_ID = env.DINGTABLE_BASE_ID;
if (env.DINGTABLE_TABLE_ID) secrets.DINGTABLE_TABLE_ID = env.DINGTABLE_TABLE_ID;
secrets.DING_DRY_RUN = env.DING_DRY_RUN || "false";

// 必需的配置项检查
const required = ["DASHSCOPE_API_KEY", "DING_WEBHOOK_URL", "DING_SECRET", "DINGTABLE_MCP_URL", "DINGTABLE_BASE_ID", "DINGTABLE_TABLE_ID"];
const missing = required.filter((k) => !secrets[k]);
if (missing.length) {
  console.error("[init] .env 缺少必需项:", missing.join(", "));
  console.error("[init] 修复后再执行。变量说明见 references/env-vars.md");
  process.exit(1);
}

// bundle 检查
const bundlePath = path.join(ROOT, "dist", "aihot-bundle.js");
if (!fs.existsSync(bundlePath)) {
  console.error("[init] 缺少 dist/aihot-bundle.js，请先执行 node scripts/build-bundle.js");
  process.exit(1);
}
const bundle = fs.readFileSync(bundlePath, "utf8");

console.log("[init] 目标目录:", path.relative(ROOT, PROJECT_DIR), DRY_RUN ? "（dry-run）" : "");
console.log("[init] 配置项:", Object.keys(secrets).length, "个");

// 工程根
write("project.json", readTemplate("project.json"));

// Agent 定义
write(`agents/${AGENT_KEY}/agent.json`, readTemplate("agent.json"));
write(`agents/${AGENT_KEY}/instructions.md`, readTemplate("instructions.md"));

// 运行环境
write(`agents/${AGENT_KEY}/environments/main/environment.json`, readTemplate("environment.json"));

// 文件资源一：程序
write(`agents/${AGENT_KEY}/files/aihot-bundle/file.json`, readTemplate("file-bundle.json"));
write(`agents/${AGENT_KEY}/files/aihot-bundle/aihot-bundle.js`, bundle);

// 文件资源二：配置与密钥
write(`agents/${AGENT_KEY}/files/aihot-secrets/file.json`, readTemplate("file-secrets.json"));
write(`agents/${AGENT_KEY}/files/aihot-secrets/secrets.json`, JSON.stringify(secrets, null, 2) + "\n");

// 技能
write(`agents/${AGENT_KEY}/skills/${SKILL_KEY}/skill.json`, readTemplate("managed-skill/skill.json"));
write(`agents/${AGENT_KEY}/skills/${SKILL_KEY}/SKILL.md`, readTemplate("managed-skill/SKILL.md"));

console.log("[init] 完成。后续步骤：");
console.log("  1. bl managed-agent project validate");
console.log("  2. bl managed-agent project build");
console.log("  3. node scripts/deploy-managed.js");
console.log("[init] 注意：secrets.json 包含密钥，请勿提交至代码仓库。");
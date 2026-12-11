#!/usr/bin/env node
/**
 * check_env.js — 前置环境检查与安装
 *
 *   node scripts/check_env.js            # 只检查，给出待办
 *   node scripts/check_env.js --install   # 自动安装缺失的 CLI / 百炼 skills
 *
 * 检查项：node / npm / mcporter / bailian-cli(bl) / 百炼 skills / 钉钉 MCP server / MCP schema 版本 / bl 鉴权 / pipeline.config.json
 */
const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

const DO_INSTALL = process.argv.includes("--install");
const argv = process.argv.slice(2);
const cfgArgIdx = argv.indexOf("--config");
const cfgPath = (cfgArgIdx >= 0 ? argv[cfgArgIdx + 1] : null) || process.env.PIPELINE_CONFIG || "pipeline.config.json";
process.env.PIPELINE_CONFIG = cfgPath;   // 让 lib.loadConfig 用同一份配置
const serverName = (() => {
  try { return (JSON.parse(fs.readFileSync(cfgPath, "utf8")).dingtalk || {}).server || "dingtalk-ai-table"; }
  catch { return "dingtalk-ai-table"; }
})();

const results = [];
const ok = (name, detail) => results.push({ ok: true, name, detail });
const warn = (name, detail, fix) => results.push({ ok: true, warn: true, name, detail, fix });
const bad = (name, detail, fix) => results.push({ ok: false, name, detail, fix });

function sh(cmd) { return execSync(cmd, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim(); }
function trySh(cmd) { try { return sh(cmd); } catch (e) { return null; } }

// 1) node / npm
const nodeMajor = Number(process.versions.node.split(".")[0]);
if (nodeMajor >= 18) ok("node", `v${process.versions.node}`);
else bad("node", `v${process.versions.node} 过低`, "升级到 Node.js >= 18.17.0（内置 fetch/FormData 需要 18+）");

const npmVer = trySh("npm --version");
if (npmVer) ok("npm", npmVer);
else bad("npm", "不可用", "安装 Node.js 后 npm 会一并提供（不要用 pnpm/yarn 装 bailian-cli）");

// 2) CLI
if (DO_INSTALL && (!npmVer)) { console.log("缺少 npm，无法自动安装 CLI"); }
if (DO_INSTALL) {
  const need = [];
  if (!trySh("mcporter --version")) need.push("mcporter");
  if (!trySh("bl --version")) need.push("bailian-cli");
  if (need.length) {
    console.log(`\n▶ 安装 CLI: npm install -g ${need.join(" ")}`);
    try { execSync(`npm install -g ${need.join(" ")}`, { stdio: "inherit" }); } catch { console.log("安装失败，请手动执行上面命令"); }
  }
}

const mcpVer = trySh("mcporter --version");
if (mcpVer) ok("mcporter", mcpVer);
else bad("mcporter", "未安装", "npm install -g mcporter");

const blVer = trySh("bl --version");
if (blVer) ok("bailian-cli", blVer);
else bad("bailian-cli", "未安装", "npm install -g bailian-cli  然后执行 bl skill init");

// 3) 百炼 skills
if (blVer) {
  const raw = trySh("bl skill list --output json");
  let skills = [];
  try { skills = JSON.parse(raw).skills || []; } catch { /* ignore */ }
  const needed = ["bailian-protocol", "bailian-managed-agent", "bailian-cli"];
  // 注意：bl skill list 的 status 有 installed / outdated / not-installed / untracked。
  //   outdated = “本地已装但 registry 有新版”，**不是缺失**，不能当 ❌。
  const byName = new Map(skills.map(s => [s.name, s]));
  const missing = needed.filter(n => !byName.has(n) || byName.get(n).status === "not-installed");
  const outdated = needed.filter(n => byName.has(n) && byName.get(n).status === "outdated");
  if (!skills.length) bad("百炼 skills", "无法读取（bl skill list 失败）", "bl skill init");
  else if (missing.length) {
    if (DO_INSTALL) { console.log("\n▶ 安装百炼 skills: bl skill init"); try { execSync("bl skill init", { stdio: "inherit" }); } catch {} }
    bad("百炼 skills", "缺失 " + missing.join(", "), "bl skill init（整包安装，含 bailian-protocol）");
  } else if (outdated.length) {
    warn("百炼 skills", `已安装但版本落后：${outdated.join(", ")}`,
      "bl skill update（刷新到 registry 最新；升级前先问用户）——不阻塞建 Agent");
  } else ok("百炼 skills", needed.join(", ") + " 已安装（建/测 Agent 的完整命令与安全规则见 skill bailian-managed-agent）");

  // 版本对齐（bl vs skill metadata）
  const proto = trySh("npm view bailian-cli version");
  const vnum = (x) => String(x || "").replace(/[^0-9.]/g, "");
  if (proto && blVer && vnum(proto) !== vnum(blVer)) {
    // 落后 ≠ 不可用：只要主版本一致就降为⚠️（升级属写入操作，必须先问用户）
    const major = (x) => vnum(x).split(".")[0];
    if (major(proto) === major(blVer)) {
      warn("CLI 版本", `已装 ${blVer}，npm 最新 ${proto}`,
        "bl update（可选；升级前先问用户）——不阻塞本流程");
    } else {
      bad("CLI 版本", `已装 ${blVer}，npm 最新 ${proto}（主版本不同）`, "bl update（升级 CLI 并刷新已装 skills，务必先问用户）");
    }
  } else if (proto) ok("CLI 版本", `${blVer}（最新）`);

  // 4) 鉴权
  const auth = trySh("bl auth status --output json");
  let authed = false;
  try { authed = JSON.parse(auth).authenticated === true; } catch {}
  if (authed) ok("百炼鉴权", "已配置 API Key / 控制台网关");
  else bad("百炼鉴权", "未登录", "bl auth login --api-key <key>（Token Plan 用这个）；或 bl auth login --console");
}

// 5) 钉钉 MCP server
if (mcpVer) {
  let raw = null;
  try { raw = require("./lib.js").mcporter(fs.existsSync(cfgPath) ? require("./lib.js").loadConfig(cfgPath) : null, ["list", "--json"]); }
  catch { raw = trySh("mcporter list --json"); }
  let servers = [];
  try { servers = JSON.parse(raw).servers || []; } catch {}
  const s = servers.find(x => x.name === serverName);
  if (!s) {
    bad(`钉钉 MCP(${serverName})`, "未在 mcporter 中注册",
      `到 https://mcp.dingtalk.com/#/detail?mcpId=9555&detailType=marketMcpDetail 点「获取 MCP Server 配置」复制 Streamable HTTP URL，然后：\n` +
      `      mcporter config add ${serverName} --url "<Streamable_HTTP_URL>"`);
  } else if (s.status !== "ok") {
    bad(`钉钉 MCP(${serverName})`, `状态 ${s.status}（离线/未授权）`, `检查网络与 URL 有效性；必要时重新获取 MCP 配置`);
  } else {
    const toolNames = (s.tools || []).map(t => t.name);
    const NEW = ["list_bases", "get_base", "get_tables", "get_fields", "query_records", "create_records", "update_records"];
    const LEGACY = ["get_root_node_of_my_document", "list_base_tables", "add_base_record", "search_base_record"];
    const missing = NEW.filter(n => !toolNames.includes(n));
    const legacy = LEGACY.filter(n => toolNames.includes(n));
    if (legacy.length && missing.length) {
      bad(`钉钉 MCP schema`, "是旧版 schema（缺新版工具）",
        `重新获取 MCP Server 地址并替换：mcporter config add ${serverName} --url "<新URL>" 后再执行 mcporter list ${serverName} --schema 确认出现 list_bases/query_records/create_records`);
    } else if (missing.length) {
      bad(`钉钉 MCP schema`, "缺少工具 " + missing.join(", "), "确认 MCP 地址为「钉钉 AI 表格」新版服务");
    } else {
      ok(`钉钉 MCP(${serverName})`, `${toolNames.length} 个工具，schema 为新版`);
    }
  }
}

// 6) 配置文件
if (fs.existsSync(cfgPath)) ok("配置文件", path.resolve(cfgPath));
else bad("配置文件", `缺少 ${cfgPath}`, "cp config.example.json pipeline.config.json 并按注释填写");

// 输出
console.log("\n=== 环境检查 ===");
for (const r of results) {
  console.log(`${r.ok ? (r.warn ? "⚠️" : "✅") : "❌"} ${r.name.padEnd(22)} ${r.detail}`);
  if ((!r.ok || r.warn) && r.fix) console.log(`   ↳ 处理：${r.fix}`);
}
const fails = results.filter(r => !r.ok).length;
const warns = results.filter(r => r.warn).length;
console.log(`\n结论：${results.length - fails}/${results.length} 通过` + (fails ? "（请先处理上述 ❌ 项）" : "，可以执行 pipeline") + (warns ? `；另有 ${warns} 项建议升级（不阻塞）` : ""));
process.exit(fails ? 1 : 0);
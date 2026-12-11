// 将 runtime 目录打包为单个 .js 文件
//
// 原因：托管 Agent 的 File 资源为单文件粒度，沙箱内需直接执行单个程序文件。
// 产物：dist/aihot-bundle.js，在沙箱内以 node aihot-bundle.js <模式> 执行。
//
// 用法：node scripts/build-bundle.js
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const SRC_DIR = path.join(ROOT, "runtime");
const OUT_DIR = path.join(ROOT, "dist");
const OUT_FILE = path.join(OUT_DIR, "aihot-bundle.js");

/** 递归收集 runtime 下的 js 文件，路径相对于 runtime 目录 */
function collect(dir, prefix, out) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const rel = (prefix ? prefix + "/" : "") + entry.name;
    if (entry.isDirectory()) collect(path.join(dir, entry.name), rel, out);
    else if (entry.name.endsWith(".js")) out.push(rel);
  }
}

const files = [];
collect(path.join(SRC_DIR, "src"), "src", files);
files.push("index.js");
files.sort();

const parts = [];
parts.push("#!/usr/bin/env node");
parts.push("// 单文件 bundle，由 scripts/build-bundle.js 生成，请勿手工修改。");
parts.push("// 执行方式：node aihot-bundle.js [realtime-push|daily-push|healthcheck]");
parts.push('"use strict";');
parts.push("const __mods = {};");
parts.push("const __cache = {};");
parts.push(`function __normalize(p) {
  const out = [];
  for (const seg of String(p).split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === "..") { out.pop(); continue; }
    out.push(seg);
  }
  return out.join("/");
}`);
parts.push(`function __resolve(spec, from) {
  // 内置模块与外部依赖交由真实的 require 处理；已打包模块优先命中
  const bare = !spec.startsWith(".") && !spec.startsWith("/");
  if (bare && !__mods[spec] && !__mods[spec + ".js"]) return require(spec);
  const base = from ? from.split("/").slice(0, -1).join("/") : "";
  let p = __normalize(base && !bare ? base + "/" + spec : spec);
  if (!__mods[p] && __mods[p + ".js"]) p = p + ".js";
  if (!__mods[p]) throw new Error("模块未打包: " + spec + " (from " + from + ")");
  return p;
}`);
parts.push(`function __req(spec, from) {
  const p = __resolve(spec, from);
  if (typeof p !== "string") return p;
  if (__cache[p]) return __cache[p].exports;
  const m = { exports: {} };
  __cache[p] = m;
  __mods[p](m, m.exports, (s) => __req(s, p));
  return m.exports;
}`);

for (const file of files) {
  const code = fs.readFileSync(path.join(SRC_DIR, file), "utf8");
  parts.push(`// ===== ${file} =====`);
  parts.push(`__mods[${JSON.stringify(file)}] = function (module, exports, require) {`);
  parts.push(code);
  parts.push(`};`);
}

parts.push(`const __entry = __req("index.js");`);
parts.push(`module.exports = __entry;`);
parts.push(`
// CLI 入口。沙箱内以此入口执行。
if (require.main === module) {
  const __fs = require("node:fs");

  // 配置与密钥从挂载文件读取，路径由 AIHOT_SECRETS 指定
  const secretsPath = process.env.AIHOT_SECRETS || "";
  if (secretsPath) {
    try {
      const j = JSON.parse(__fs.readFileSync(secretsPath, "utf8"));
      let loaded = 0;
      const skipped = [];
      for (const [k, v] of Object.entries(j)) {
        // 沙箱会将部分变量预定义为空字符串，因此空值也须覆盖
        const cur = process.env[k];
        if (cur === undefined || cur === "") {
          process.env[k] = String(v);
          loaded++;
        } else {
          skipped.push(k);
        }
      }
      console.log("[bundle] 已从挂载文件载入配置项:", loaded, skipped.length ? "（已存在非空值故跳过: " + skipped.join(",") + "）" : "");
    } catch (e) {
      console.error("[bundle] 配置文件读取失败:", e.message, "（路径 " + secretsPath + "）");
      process.exit(1);
    }
  } else {
    console.log("[bundle] 未设置 AIHOT_SECRETS，使用进程环境变量");
  }

  const mode = (process.argv[2] || "daily-push").trim();
  const extra = process.argv.slice(3);
  const event = extra.length ? extra.join(" ") : mode;
  const context = { credentials: {} };
  console.log("[bundle] 启动模式:", mode, "| 参数:", event);

  if (/healthcheck|巡检/i.test(mode)) {
    // 巡检模式：检查部署状态，仅在异常时发送告警
    const { loadConfig } = __req("src/config.js");
    const { runHealthcheck } = __req("src/healthcheck.js");
    Promise.resolve()
      .then(() => runHealthcheck(loadConfig(), { checkRuns: 5 }))
      .then((r) => {
        console.log(r.text || "");
        console.log("[bundle] 巡检结果:", JSON.stringify({ ok: r.ok, bad: r.bad, sent: r.sent, skipped: r.skipped }));
        process.exit(r.ok ? 0 : 1);
      })
      .catch((e) => {
        console.error("[bundle] 巡检异常:", e && e.stack ? e.stack : e);
        process.exit(1);
      });
  } else {
    Promise.resolve()
      .then(() => __entry.handler(event, context))
      .then((r) => {
        console.log("[bundle] 结果:", typeof r === "string" ? r : JSON.stringify(r));
        const body = r && typeof r === "object" && r.body ? r.body : null;
        let ok = true;
        if (body) {
          try { ok = JSON.parse(body).ok !== false; } catch { ok = true; }
        }
        process.exit(ok ? 0 : 1);
      })
      .catch((e) => {
        console.error("[bundle] 失败:", e && e.stack ? e.stack : e);
        process.exit(1);
      });
  }
}
`);

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.writeFileSync(OUT_FILE, parts.join("\n"), "utf8");

const size = fs.statSync(OUT_FILE).size;
console.log("[bundle] 输出:", path.relative(ROOT, OUT_FILE));
console.log(`[bundle] 模块数 ${files.length}，产物 ${(size / 1024).toFixed(1)} KB`);
console.log("[bundle] 沙箱执行方式: node aihot-bundle.js [realtime-push|daily-push|healthcheck]");
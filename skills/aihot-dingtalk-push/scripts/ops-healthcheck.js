// 部署巡检：检查托管 Agent 部署的运行状态，异常时发送钉钉告警
//
// 检查项：
//   部署状态是否为 active，暂停时输出暂停原因
//   是否存在定时表达式，next_run_at 是否已过期
//   最近若干轮运行是否存在失败
//
// 判定逻辑位于 runtime/src/healthcheck.js，与沙箱内 healthcheck 模式共用同一实现。
//
// 用法：
//   node scripts/ops-healthcheck.js            仅在异常时告警，退出码 1 表示存在异常
//   node scripts/ops-healthcheck.js --always   无论是否异常均发送，用于心跳
//   node scripts/ops-healthcheck.js --runs 10  检查最近 10 轮，默认 5
//   DING_DRY_RUN=true node scripts/ops-healthcheck.js --always   仅打印不发送
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const ENV_FILE = process.env.ENV_FILE ? path.resolve(ROOT, process.env.ENV_FILE) : path.join(ROOT, ".env");

if (fs.existsSync(ENV_FILE)) {
  for (const line of fs.readFileSync(ENV_FILE, "utf8").split(/\r?\n/)) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2];
  }
}

const { loadConfig } = require(path.join(ROOT, "runtime", "src", "config.js"));
const { runHealthcheck } = require(path.join(ROOT, "runtime", "src", "healthcheck.js"));

(async () => {
  const argv = process.argv.slice(2);
  const always = argv.includes("--always");
  const i = argv.indexOf("--runs");
  const checkRuns = i >= 0 ? parseInt(argv[i + 1], 10) || 5 : 5;

  const result = await runHealthcheck(loadConfig(), { always, checkRuns });

  console.log("[healthcheck] 检查时间", result.now || "-");
  if (result.skipped) {
    console.error(result.text);
    process.exit(2);
  }
  for (const d of result.results) {
    console.log(`\n${d.ok ? "正常" : "异常"}　${d.name}　${d.id}`);
    d.lines.forEach((l) => console.log("  " + l));
    d.problems.forEach((p) => console.log("  问题：" + p));
  }
  console.log(`\n[healthcheck] 告警发送状态: ${result.sent}${result.sent === "not-needed" ? "（运行正常，未发送）" : ""}`);
  process.exit(result.ok ? 0 : 1);
})().catch((e) => {
  console.error("[healthcheck] 执行异常:", e && e.stack ? e.stack : e);
  process.exit(2);
});
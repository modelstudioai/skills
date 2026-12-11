// 隐私检查：扫描本目录是否包含真实标识符或密钥
//
// 用途：本目录作为可分发内容，不得包含账号、工作空间、资源标识与密钥。
// 真实取值应仅存在于本机 .env 与托管工程目录。
//
// 用法：
//   node scripts/privacy-audit.js
//   node scripts/privacy-audit.js --known=<值1>,<值2>   比对指定的真实值
//
// 退出码：0 表示未发现真实值，1 表示存在命中，2 表示执行异常
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const SELF = "privacy-audit.js";

// 通用模式：百炼与钉钉的标识符、密钥
const PATTERNS = [
  { name: "百炼工作空间 id", re: /\bllm-[a-z0-9]{10,}\b/g },
  { name: "部署 id", re: /\bdepl_[A-Za-z0-9]{16,}\b/g },
  { name: "Agent id", re: /\bagent_[A-Za-z0-9]{16,}\b/g },
  { name: "文件 id", re: /\bfile_[A-Za-z0-9]{16,}\b/g },
  { name: "会话 id", re: /\bsesn_[A-Za-z0-9]{16,}\b/g },
  { name: "运行 id", re: /\bdrun_[A-Za-z0-9]{16,}\b/g },
  { name: "技能 id", re: /\bskill_[A-Za-z0-9]{16,}\b/g },
  { name: "模型 API 密钥", re: /\bsk-[A-Za-z0-9]{20,}\b/g },
  { name: "钉钉加签密钥", re: /\bSEC[A-Za-z0-9]{16,}\b/g },
  { name: "钉钉 access_token", re: /access_token=[A-Za-z0-9]{16,}/g },
  { name: "MCP 访问密钥", re: /\?key=[A-Za-z0-9]{16,}/g },
  { name: "疑似多维表 baseId", re: /\b[A-Za-z0-9]{30,34}\b/g },
  { name: "疑似硬编码默认值", re: /DEFAULT_(BASE|TABLE|FIELD)[A-Z_]*\s*=\s*"[^"]+"/g },
];

// 跳过目录与文件
const SKIP_DIRS = new Set([".git", "node_modules", ".openagentpack", "dist", "managed-agent"]);
const SKIP_EXT = new Set([".zip", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2"]);

function collect(dir, out) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (SKIP_DIRS.has(entry.name)) continue;
      collect(path.join(dir, entry.name), out);
    } else {
      if (SKIP_EXT.has(path.extname(entry.name).toLowerCase())) continue;
      out.push(path.join(dir, entry.name));
    }
  }
}

const knownIdx = process.argv.indexOf("--known");
const known = [];
if (knownIdx >= 0) {
  const raw = (process.argv[knownIdx + 1] || "").replace(/^--known=/, "");
  if (raw) known.push(...raw.split(",").map((s) => s.trim()).filter(Boolean));
}
// 同时支持 --known=值1,值2 形式
for (const arg of process.argv.slice(2)) {
  if (arg.startsWith("--known=") && arg.length > 8) {
    known.push(...arg.slice(8).split(",").map((s) => s.trim()).filter(Boolean));
  }
}

const files = [];
collect(ROOT, files);

const hits = [];
for (const file of files) {
  if (path.basename(file) === SELF) continue;
  let text;
  try {
    text = fs.readFileSync(file, "utf8");
  } catch {
    continue;
  }
  const lines = text.split(/\r?\n/);
  for (const { name, re } of PATTERNS) {
    re.lastIndex = 0;
    for (let i = 0; i < lines.length; i++) {
      const matches = lines[i].match(new RegExp(re.source, "g"));
      if (matches) {
        hits.push({ file: path.relative(ROOT, file), line: i + 1, name, sample: matches[0].slice(0, 24) });
      }
    }
  }
  for (const value of known) {
    if (!value) continue;
    for (let i = 0; i < lines.length; i++) {
      if (lines[i].includes(value)) {
        hits.push({ file: path.relative(ROOT, file), line: i + 1, name: "指定值", sample: value.slice(0, 24) });
      }
    }
  }
}

console.log("[audit] 扫描目录:", ROOT);
console.log("[audit] 文件数:", files.length, "| 模式数:", PATTERNS.length, "| 指定值:", known.length);

if (!hits.length) {
  console.log("[audit] 未发现真实标识符或密钥。");
  process.exit(0);
}

console.log(`[audit] 发现 ${hits.length} 处命中：`);
for (const h of hits) {
  console.log(`  ${h.file}:${h.line}  ${h.name}  ${h.sample}…`);
}
console.log("[audit] 处置：将真实值替换为占位符，或把文件移出本目录。");
process.exit(1);
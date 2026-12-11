#!/usr/bin/env node
/**
 * cleanup.js — 清理 agents.yaml 中"未落地"的声明
 *
 * 场景：创建失败重试会留下 `xxx-2` / `xxx-3` 这类待创建声明（CLI 会把 YAML 保留下来）。
 * 本脚本只保留 state 里已成功创建的 agent 及其引用的 skill 声明，其余删除。
 * 仅改本地 YAML，不动远端资源。
 *
 *   node scripts/cleanup.js [--file path/to/agents.yaml] [--state path/to/agents.state.json]
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };

let yamlPath = arg("--file");
let statePath = arg("--state");
if (!yamlPath) {
  try { const cfg = L.loadConfig(); yamlPath = path.join(cfg.projectDir, "agents.yaml"); statePath = statePath || path.join(cfg.projectDir, "agents.state.json"); }
  catch { yamlPath = "agents.yaml"; statePath = statePath || "agents.state.json"; }
}
if (!fs.existsSync(yamlPath)) { console.log(`未找到 ${yamlPath}，无需清理`); process.exit(0); }

const stateKeys = new Set();
if (fs.existsSync(statePath)) for (const r of (JSON.parse(fs.readFileSync(statePath, "utf8")).resources || [])) {
  if (r.address && r.address.type === "agent") stateKeys.add(r.address.name);
}

let lines = fs.readFileSync(yamlPath, "utf8").split(/\r?\n/);
const isTop = (l) => /^[A-Za-z_]+\s*:/.test(l);
const isBlockStart = (l) => /^ {4}\S.*:\s*$/.test(l);

function sectionBounds(name) {
  const start = lines.findIndex(l => new RegExp(`^${name}\\s*:`).test(l));
  if (start < 0) return null;
  let end = lines.length;
  for (let i = start + 1; i < lines.length; i++) if (isTop(lines[i])) { end = i; break; }
  return { start, end };
}
function parseSection(name) {
  const b = sectionBounds(name);
  if (!b) return null;
  const body = [];
  for (let i = b.start + 1; i < b.end; i++) body.push(lines[i]);
  const openerIdx = body.findIndex(l => l.trim() === "{");
  const closerIdx = body.map(l => l.trim() === "}").lastIndexOf(true);
  if (openerIdx < 0 || closerIdx < 0) return { bounds: b, empty: true };
  const blocks = [];
  let cur = null;
  for (let i = openerIdx + 1; i < closerIdx; i++) {
    if (isBlockStart(body[i])) { if (cur) blocks.push(cur); cur = { key: body[i].trim().replace(/:\s*$/, ""), lines: [body[i]] }; }
    else if (cur) cur.lines.push(body[i]);
  }
  if (cur) blocks.push(cur);
  return { bounds: b, opener: body[openerIdx], closer: body[closerIdx], blocks };
}
const stripComma = (blk) => { const l = [...blk.lines]; for (let i = l.length - 1; i >= 0; i--) { if (!l[i].trim()) continue; l[i] = l[i].replace(/,\s*$/, ""); break; } return l; };

const changed = [];
const ag = parseSection("agents");
let keptAgents = [];
if (ag && !ag.empty) {
  keptAgents = ag.blocks.filter(b => stateKeys.has(b.key));
  changed.push(...ag.blocks.filter(b => !stateKeys.has(b.key)).map(b => "agent." + b.key));
  const rebuilt = [ag.opener];
  keptAgents.forEach((b, i) => { const l = stripComma(b); if (i < keptAgents.length - 1) l[l.length - 1] += ","; rebuilt.push(...l); });
  rebuilt.push(ag.closer);
  lines.splice(ag.bounds.start + 1, ag.bounds.end - ag.bounds.start - 1, ...rebuilt);
}
const refText = keptAgents.map(b => b.lines.join("\n")).join("\n");
const sk = parseSection("skills");
if (sk && !sk.empty) {
  const keep = sk.blocks.filter(b => new RegExp(`(?<![\\w.-])${b.key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\w.-])`).test(refText));
  changed.push(...sk.blocks.filter(b => !keep.includes(b)).map(b => "skill." + b.key));
  const rebuilt = [sk.opener];
  keep.forEach((b, i) => { const l = stripComma(b); if (i < keep.length - 1) l[l.length - 1] += ","; rebuilt.push(...l); });
  rebuilt.push(sk.closer);
  lines.splice(sk.bounds.start + 1, sk.bounds.end - sk.bounds.start - 1, ...rebuilt);
}
fs.writeFileSync(yamlPath, lines.join("\n"));
console.log(changed.length ? `已清理待创建残留：${changed.join(", ")}` : "无待清理残留");
console.log(`保留 agents：${keptAgents.map(b => b.key).join(", ") || "(空)"}`);
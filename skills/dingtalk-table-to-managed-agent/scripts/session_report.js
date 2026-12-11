#!/usr/bin/env node
/**
 * session_report.js — 把"当时真实会话的结果"落成文档，并（可选）作为附件回填到上架表
 *
 *   node scripts/session_report.js build  [--only slug[,slug]] [--formats md,json]
 *   node scripts/session_report.js attach [--only slug[,slug]] [--field 效果演示] [--file <path>] [--commit]
 *
 * build   只读：从百炼 API 取会话与事件，生成 reports/<slug>.md 与 .json（不发任何远端写操作）
 * attach  上传报告/截图到 attachment 列（默认 dry-run，必须显式 --commit 才写表）
 *
 * 截图：脚本不做浏览器截图。若运行环境有截图能力（浏览器自动化工具），把图片存到本地后用
 *      `attach --file <png>` 上传即可；没有截图条件时用 md/json 报告替代。
 *
 * ⚠️ attach 会修改表格内容。按 SKILL.md 要求：先问用户「图片/附件类字段由 agent 生成还是用户自己上传」，
 *    得到明确答复后再执行 --commit。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const cmd = argv[0];
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const has = (k) => argv.includes(k);
const log = (...a) => console.log(...a);

const clamp = (s, n) => { s = String(s || ""); return s.length > n ? s.slice(0, n) + `\n…（已截断，共 ${s.length} 字）` : s; };

/** 取会话事件，整理成结构化报告 */
async function collect(cfg, slug, rec) {
  const s = await L.api(cfg, "GET", `/sessions/${rec.sessionId}`);
  const session = (s.json && s.json.id) ? s.json : null;
  const ev = await L.api(cfg, "GET", `/sessions/${rec.sessionId}/events?limit=200`);
  const events = (ev.json && ev.json.data) || [];
  const pick = (e) => ({
    type: e.type, role: e.role || null, at: e.created_at || null,
    text: e.content ? (e.content.map(c => c.text || (c.data ? JSON.stringify(c.data) : "")).join(" ").replace(/\s+/g, " ").slice(0, 1200)) : "",
    tool: e.type === "tool_call_output" || e.type === "tool_call" ? undefined : undefined
  });
  const toolCalls = events.filter(e => e.type === "tool_call");
  const usage = (session && session.usage) || rec.usage || { input_tokens: 0, output_tokens: 0 };
  const cost = ((usage.input_tokens * 12 + usage.output_tokens * 36) / 1e6).toFixed(2);
  return {
    slug, title: rec.title || slug, agentId: rec.agentId, sessionId: rec.sessionId,
    status: (session && session.status) || rec.status, stopReason: (session && session.stop_reason) || rec.stopReason,
    stats: (session && session.stats) || rec.stats, usage, cost,
    toolCallCount: toolCalls.length, skillTouched: /skills\//.test(JSON.stringify(events)),
    assistantText: events.filter(e => e.type === "message" && e.role === "assistant")
      .flatMap(e => (e.content || []).map(c => c.text || "")).join("\n").trim(),
    events: events.map(pick),
    generatedFrom: `${L.bailianBaseUrl(cfg)}/sessions/${rec.sessionId}`
  };
}

function toMarkdown(r) {
  const lines = [];
  lines.push(`# 效果演示：${r.title}`);
  lines.push("");
  lines.push(`> 本文件由真实测试会话的结果自动导出（不是设计稿/示意图）。`);
  lines.push("");
  lines.push("## 会话信息");
  lines.push("");
  lines.push("| 项 | 值 |");
  lines.push("|---|---|");
  lines.push(`| Agent | ${r.title} |`);
  lines.push(`| agent_id | \`${r.agentId}\` |`);
  lines.push(`| session_id | \`${r.sessionId}\` |`);
  lines.push(`| 状态 | ${r.status}${r.stopReason && r.stopReason.type ? " / " + r.stopReason.type : ""} |`);
  if (r.stats && r.stats.active_seconds) lines.push(`| 会话耗时 | ${Math.round(r.stats.active_seconds)} s |`);
  lines.push(`| token 用量 | 输入 ${r.usage.input_tokens} / 输出 ${r.usage.output_tokens} |`);
  lines.push(`| 成本（估） | ¥${r.cost} |`);
  lines.push(`| 工具调用次数 | ${r.toolCallCount} |`);
  lines.push(`| 是否读到 Skill 文件 | ${r.skillTouched ? "是（事件中出现 skills/ 路径）" : "未观察到"} |`);
  lines.push("");
  lines.push("## 实际输出（助手回复原文）");
  lines.push("");
  lines.push(clamp(r.assistantText, 6000) || "_(无文本输出)_");
  lines.push("");
  lines.push("## 工具调用轨迹（节选）");
  lines.push("");
  const tools = r.events.filter(e => e.type === "tool_call" || e.type === "tool_call_output").slice(0, 40);
  if (!tools.length) lines.push("_(无工具调用)_");
  for (const t of tools) lines.push(`- \`${t.type}\` ${clamp(t.text, 200).replace(/\n/g, " ")}`);
  lines.push("");
  lines.push("## 事件时间线（节选）");
  lines.push("");
  for (const e of r.events.slice(0, 60)) {
    lines.push(`- [${e.at || "-"}] **${e.type}**${e.role ? " (" + e.role + ")" : ""}${e.text ? "：" + clamp(e.text, 180).replace(/\n/g, " ") : ""}`);
  }
  lines.push("");
  lines.push("---");
  lines.push(`数据来源：${r.generatedFrom}`);
  return lines.join("\n");
}

async function cmdBuild(cfg) {
  const W = cfg.workDir;
  const st = L.readJson(path.join(W, "run_state.json"), {});
  const formats = (arg("--formats") || ((cfg.publish.effectDemo && cfg.publish.effectDemo.formats) || ["md"]).join(",")).split(",").map(s => s.trim());
  const only = arg("--only");
  let slugs = Object.keys(st).filter(s => st[s] && st[s].ok && st[s].sessionId);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); slugs = slugs.filter(s => set.has(s)); }
  if (!slugs.length) { log("没有可导出的会话（run_state.json 里没有成功记录）"); return; }
  const dir = path.join(W, "reports");
  fs.mkdirSync(dir, { recursive: true });
  const index = [];
  for (const slug of slugs) {
    try {
      const r = await collect(cfg, slug, st[slug]);
      const base = path.join(dir, slug);
      const files = [];
      if (formats.includes("md")) { fs.writeFileSync(base + ".md", toMarkdown(r)); files.push(base + ".md"); }
      if (formats.includes("json")) { fs.writeFileSync(base + ".json", JSON.stringify(r, null, 2)); files.push(base + ".json"); }
      index.push({ slug, title: r.title, sessionId: r.sessionId, status: r.status, cost: r.cost, toolCalls: r.toolCallCount, skillTouched: r.skillTouched, files });
      log(`  📄 ${slug.padEnd(34)} ${r.status}/${(r.stopReason || {}).type || "-"} tools=${r.toolCallCount} → ${files.map(f => path.basename(f)).join(", ")}`);
    } catch (e) {
      log(`  ❌ ${slug}: ${String(e.message || e).slice(0, 120)}`);
    }
  }
  L.writeJson(path.join(dir, "_index.json"), index);
  log(`\n共导出 ${index.length} 条 → ${dir}`);
  log(`下一步（须先询问用户）：node scripts/session_report.js attach --only <slug> --commit`);
}

/** 上传一个文件到 attachment 字段（prepare_attachment_upload → PUT → 写 fileToken） */
async function attachOne(cfg, ctx, ctxFieldId, recordId, file, mimeType, commit) {
  const buf = fs.readFileSync(file);
  const fileName = path.basename(file);
  const size = buf.length;
  if (!commit) { log(`    (dry-run) 将上传 ${fileName} (${size}B) → ${ctxFieldId} 于记录 ${recordId}`); return false; }
  const prep = L.dt.call(cfg, "prepare_attachment_upload", { baseId: ctx.baseId, fileName, size, mimeType });
  const data = (prep && prep.data) || prep;
  const { uploadUrl, fileToken } = data || {};
  if (!uploadUrl || !fileToken) throw new Error("prepare_attachment_upload 未返回 uploadUrl/fileToken：" + JSON.stringify(prep).slice(0, 200));
  // curl 的 @file 参数在 Windows 上必须用正斜杠路径，否则读不到文件
  const fileArg = path.resolve(file).split(path.sep).join("/");
  // 接口若返回 uploadHeaders 就用它（权威），否则按 mimeType 设置 Content-Type
  const headers = [];
  const uh = data.uploadHeaders;
  if (uh && typeof uh === "object" && Object.keys(uh).length) for (const [k, v] of Object.entries(uh)) headers.push("-H", `${k}: ${v}`);
  else headers.push("-H", `Content-Type: ${mimeType}`);
  // 注意：不可写 `-o /dev/null`——Windows 原生 curl 不识别该路径（Node 直接 spawn，不经 shell），
  // 会导致 curl 写文件失败并以非 0 退出。此处直接从 stdout 末尾取状态码。
  const out = String(L.run("curl", ["-sS", "-w", "%{http_code}", "-X", "PUT", uploadUrl,
    ...headers, "--data-binary", `@${fileArg}`]));
  const code = out.slice(-3);
  if (!/^2\d\d$/.test(code)) throw new Error(`PUT 上传失败 HTTP ${code}：${out.slice(0, 200)}`);
  L.dt.updateRecords(cfg, ctx.baseId, ctx.publishTableId, [{ recordId, cells: { [ctxFieldId]: [{ fileToken }] } }]);
  return true;
}

async function cmdAttach(cfg) {
  const W = cfg.workDir;
  const ctx = L.readJson(path.join(W, "context.json"));
  const written = L.readJson(path.join(W, "written.json"), {});
  const st = L.readJson(path.join(W, "run_state.json"), {});
  const commit = has("--commit");
  const only = arg("--only");
  const fieldName = arg("--field") || (cfg.publish.effectDemo && cfg.publish.effectDemo.field) || "效果演示";
  const explicitFile = arg("--file");

  // 定位 attachment 列：按名称模糊匹配（兼容「效果演示（图片/视频/ppt）」这类列名）
  const F = ctx.publishFields || {};
  let fid = (F.effectDemo && F.effectDemo.id) || null;
  if (!fid) {
    const all = (L.dt.getFields(cfg, ctx.baseId, ctx.publishTableId).data || {}).fields || [];
    const norm = (s) => String(s || "").toLowerCase().replace(/[\s（）()【】\[\]：:·_\-/]/g, "");
    const hit = all.find(f => norm(f.fieldName).includes(norm(fieldName))) || all.find(f => /效果演示|演示|demo/i.test(f.fieldName));
    fid = hit ? hit.fieldId : null;
    if (hit) log(`附件列：${hit.fieldName} (${hit.fieldId}, type=${hit.type})`);
  }
  if (!fid) throw new Error(`上架表里找不到附件列「${fieldName}」，可用 --field <列名> 指定`);
  const fieldType = (F.effectDemo && F.effectDemo.type) || ((L.dt.getFields(cfg, ctx.baseId, ctx.publishTableId).data || {}).fields || []).find(f => f.fieldId === fid)?.type;
  if (fieldType && fieldType !== "attachment") log(`⚠️ 目标列 type=${fieldType}（预期 attachment），请确认`);

  let slugs = Object.keys(st).filter(s => st[s] && st[s].ok);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); slugs = slugs.filter(s => set.has(s)); }
  if (!slugs.length) throw new Error("run_state.json 里没有可用记录");

  const mimeOf = (f) => /\.json$/i.test(f) ? "application/json" : /\.md$/i.test(f) ? "text/markdown"
    : /\.png$/i.test(f) ? "image/png" : /\.jpe?g$/i.test(f) ? "image/jpeg" : /\.mp4$/i.test(f) ? "video/mp4" : "application/octet-stream";

  let ok = 0, missing = 0;
  for (const slug of slugs) {
    const recordId = written[slug];
    if (!recordId) { log(`  ⏭ ${slug} 尚无对应表内行（请先执行 pipeline.js run 回填）`); missing++; continue; }
    // 仅上传配置声明的格式（publish.effectDemo.formats），避免将目录中遗留的旧文件一并上传
    const wantFormats = ((cfg.publish.effectDemo && cfg.publish.effectDemo.formats) || ["md"]).map(x => String(x).toLowerCase());
    const files = explicitFile ? [path.resolve(explicitFile)]
      : wantFormats.map(ext => path.join(W, "reports", `${slug}.${ext}`)).filter(f => fs.existsSync(f));
    if (!files.length) { log(`  ⏭ ${slug} 缺少报告文件（请先执行 session_report.js build）`); missing++; continue; }
    try {
      for (const f of files) {
        const done = await attachOne(cfg, ctx, fid, recordId, f, mimeOf(f), commit);
        if (done) log(`  ✅ ${slug} ← ${path.basename(f)}`);
      }
      ok++;
    } catch (e) {
      log(`  ❌ ${slug}: ${String(e.message || e).slice(0, 160)}`);
    }
  }
  log(`\n${commit ? "已上传" : "(dry-run) 待上传"} ${ok} 条，跳过 ${missing} 条`);
  if (!commit) log("确认无误后加 --commit 真正写表（写表前请已获得用户对「附件由谁提供」的确认）");
}

(async () => {
  const cfg = L.loadConfig();
  if (cmd === "build") await cmdBuild(cfg);
  else if (cmd === "attach") await cmdAttach(cfg);
  else {
    log("用法：\n  node scripts/session_report.js build  [--only slug] [--formats md,json]\n  node scripts/session_report.js attach [--only slug] [--field 效果演示] [--file <path>] [--commit]");
  }
})().catch(e => { console.error("\n❌ " + (e.message || e)); process.exit(1); });
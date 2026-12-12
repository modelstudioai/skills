#!/usr/bin/env node
/**
 * zh_text.js — 把上架表里的中文字段"去英文"（Quick Start / 快速开始ability_prompts）
 *
 *   node scripts/zh_text.js scan                      # 只读：列出含英文的行与英文片段
 *   node scripts/zh_text.js fix [--only slug1,slug2] [--commit] [--batch 3]
 *
 * 规则：这些列是给人看的上架文案，**不应出现英文**（专有名词也换成等义中文，
 *       如 SolidWorks→三维建模软件、HTML→网页、Nature→《自然》期刊、Results→结果部分）。
 * 实现：规则先做零风险替换；仍有英文的交给文本模型整段**等义中文重写**（保留 【场景N】【文本引导】 结构）；
 *       重写后再次校验，仍有英文则报错（不静默写入）。
 *
 * 也导出 ensureChinese()，供 pipeline.js 生成时就地保证纯中文。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const cmd = argv[0] || "scan";
const has = (f) => argv.includes(f);
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const log = (...a) => console.log(...a);

/** 文本里是否还有英文（允许 URL/路径这类不可避免的片段？不留：一并不允许） */
const URL_RE = /https?:\/\/\S+|(?:[a-z0-9-]+\.)+(?:com|cn|net|org|io|ai)(?:\/\S*)?/gi;
const EN_RE = /[A-Za-z]{2,}/;
const stripUrls = (s) => String(s || "").replace(URL_RE, " ");
const hasEnglish = (s) => EN_RE.test(stripUrls(s));
/** 英文片段清单（用于报告） */
const englishBits = (s) => [...new Set(stripUrls(s).match(/[A-Za-z][A-Za-z0-9+#._-]*/g) || [])];

/** 调文本模型做"等义中文"重写：输入 {key: text} → 输出 {key: text} */
function rewrite(cfg, jobs, model = "qwen3.8-max") {
  const sys = [
    "你是中文上架文案校对。用户给一个 JSON：{key: 文本}。",
    "任务：把每个值里的**所有英文**改成**等义中文**，其余内容一字不改。",
    "规则：",
    "1) 专有名词/软件/期刊/格式/协议一律换成中文通用译名或中文描述，不要保留英文原文：",
    "   例：SolidWorks→三维建模软件、AutoCAD→工程制图软件、ANSYS→有限元仿真软件、Simulink→系统仿真工具、",
    "   Visio→流程图软件、PubMed→生物医学文献数据库、Excel→电子表格、PPT/PPTX→演示文稿、",
    "   HTML/CSS/JS→网页样式与脚本、SVG→矢量图、PDF→便携文档格式、DOCX→文字文档、EPUB→电子书、",
    "   LaTeX→专业排版系统、Nature→《自然》期刊、Results→结果部分、Introduction→引言、Discussion→讨论、",
    "   Supplementary Information→补充材料、Logo→标志、API→接口、IP→知识产权、PID→比例积分微分、",
    "   IRAC→争议—规则—适用—结论框架、RCT→随机对照试验、IRB→伦理审查、SDTM→临床数据标准、",
    "   API_KEY→接口密钥、Token→令牌。",
    "2) 句子里成串的英文（如 “Conducting systematic literature review”）整句译成对应中文。",
    "3) URL/网址/链接：**原样保留，不要改写**（链接不算英文文案）；文件名里的英文改中文。",
    "4) 保留原结构：换行、【场景N】、【文本引导】、方括号占位符 [xxx]（占位符内的中文保留，英文换成中文）。",
    "5) 不要增删场景、不要改写中文部分、不要加解释。",
    "6) 只输出一个 JSON 对象，键与输入完全相同。"
  ].join("\n");
  return runChat(cfg, [
    { role: "system", content: sys },
    { role: "user", content: JSON.stringify(jobs, null, 1) }
  ], { model, temperature: 0, maxTokens: 8000, tmpName: "_zh_msgs.json" });
}

/** 通用一次问答：发 messages 给文本模型，返回解析后的 JSON（可复用给 rewrite / 拟写快速示例） */
function runChat(cfg, messages, opts = {}) {
  const tmp = path.join(cfg.workDir, opts.tmpName || "_chat_msgs.json");
  L.writeJson(tmp, messages);
  const out = L.run(process.execPath, [L.blEntry(), "text", "chat",
    "--messages-file", tmp, "--model", opts.model || "qwen3.8-max",
    "--temperature", String(opts.temperature == null ? 0 : opts.temperature),
    "--max-tokens", String(opts.maxTokens || 8000), "--output", "json"],
    { cwd: cfg.workDir, env: { ...process.env, NO_COLOR: "1" }, timeout: opts.timeout || 600000 });
  return extractJson(String(out));
}

/** 从模型输出里挤出 JSON（容忍代码围栏、前后说明、{text:"..."} 包装） */
function extractJson(text) {
  try {
    const j = JSON.parse(text);
    text = j.text || j.content || (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || j.output || text;
  } catch { /* 纯文本 */ }
  const fence = String(text).match(/```(?:json)?\s*([\s\S]*?)```/);
  const body = fence ? fence[1] : String(text);
  const a = body.indexOf("{"), b = body.lastIndexOf("}");
  if (a < 0 || b <= a) throw new Error("模型未返回 JSON：" + body.slice(0, 200));
  return JSON.parse(body.slice(a, b + 1));
}

/** ability_prompts 是 JSON：只把值改成中文，键名（icon/name/prompt）保持不动 */
const JSON_KEYS = ["icon", "name", "prompt"];
function parseAbility(v) {
  const raw = typeof v === "object" ? v : String(v || "");
  try { const arr = JSON.parse(typeof raw === "string" ? raw : JSON.stringify(raw)); return Array.isArray(arr) ? arr : null; }
  catch { return null; }
}
/** 从 JSON 数组里抽出"含英文的值" → payload；返回 {arr, payload} */
function jsonToPayload(arr, prefix) {
  const payload = {};
  arr.forEach((o, i) => { for (const k of JSON_KEYS) { const val = String((o && o[k]) || ""); if (hasEnglish(val)) payload[`${prefix}v${i}_${k}`] = val; } });
  return payload;
}
/** 把重写结果写回 JSON 副本 */
function payloadToJson(arr, payload, prefix) {
  const out = arr.map(o => ({ ...o }));
  for (const [key, val] of Object.entries(payload)) {
    const m = key.slice(prefix.length).match(/^v(\d+)_(\w+)$/);
    if (m) out[Number(m[1])][m[2]] = val;
  }
  return out;
}

/** 保证一段文本纯中文（无英文）；有英文则调模型重写并校验 */
async function ensureChinese(cfg, key, text, opts = {}) {
  if (!hasEnglish(text)) return text;
  const model = opts.model || "qwen3.8-max";
  const fixed = rewrite(cfg, { [key]: text }, model);
  const out = fixed[key];
  if (typeof out !== "string" || !out.trim()) throw new Error(`中文化失败（模型未返回 ${key}）`);
  if (hasEnglish(out)) throw new Error(`中文化后仍有英文：${englishBits(out).slice(0, 10).join(", ")}`);
  return out;
}

function rows(cfg, ctx) {
  return (L.dt.query(cfg, ctx.baseId, ctx.publishTableId, { limit: cfg.dingtalk.pageLimit }).data || {}).records || [];
}
const cellText = (v) => (v == null ? "" : (typeof v === "object" ? (v.text || v.markdown || JSON.stringify(v)) : String(v)));

// ---------- scan ----------
function cmdScan(cfg) {
  const ctx = L.readJson(path.join(cfg.workDir, "context.json"));
  const F = ctx.publishFields;
  const recs = rows(cfg, ctx);
  const list = [];
  for (const r of recs) {
    const c = r.cells || {};
    const title = String((c[F.title.id] && (c[F.title.id].text || c[F.title.id])) || "");
    for (const [key, f] of [["quickStart", F.quickStart], ["abilityPrompts", F.abilityPrompts]]) {
      if (!f) continue;
      let bits = [];
      if (key === "abilityPrompts") {
        const arr = parseAbility(c[f.id]);
        if (arr) bits = [...new Set(Object.values(jsonToPayload(arr, "")).flatMap(englishBits))];
      } else {
        const s0 = cellText(c[f.id]);
        bits = englishBits(s0);
      }
      if (bits.length) list.push({ recordId: r.recordId, title, key, field: f.name, bits });
    }
  }
  log(`含英文的单元格：${list.length} 个（${new Set(list.map(x => x.recordId)).size} 行）`);
  for (const x of list.slice(0, 20)) log(`  ${x.title}  [${x.field}]  ${x.bits.slice(0, 8).join(", ")}${x.bits.length > 8 ? ` …共${x.bits.length}种` : ""}`);
  if (list.length > 20) log(`  …另有 ${list.length - 20} 个`);
  if (!list.length) log("✔ 全部为纯中文");
  return list;
}

// ---------- fix ----------
async function cmdFix(cfg) {
  const ctx = L.readJson(path.join(cfg.workDir, "context.json"));
  const F = ctx.publishFields;
  const commit = has("--commit");
  const batchSize = Number(arg("--batch", 3)) || 3;
  const only = arg("--only");
  const onlySet = only ? new Set(only.split(",").map(s => s.trim())) : null;
  const recs = rows(cfg, ctx);
  const slugOf = {};
  for (const t of (L.readJson(path.join(cfg.workDir, "tasks.json")) || [])) slugOf[String(t.title || "").trim()] = t.slug;

  const jobs = [];   // {recordId,title,kind,fieldId,fieldName,text|arr}
  for (const r of recs) {
    const c = r.cells || {};
    const title = String((c[F.title.id] && (c[F.title.id].text || c[F.title.id])) || "");
    if (onlySet) { const sl = slugOf[title]; if (!sl || !onlySet.has(sl)) continue; }
    if (F.quickStart) {
      const s0 = cellText(c[F.quickStart.id]);
      if (hasEnglish(s0)) jobs.push({ recordId: r.recordId, title, kind: "text", fieldId: F.quickStart.id, fieldName: F.quickStart.name, text: s0 });
    }
    if (F.abilityPrompts) {
      const arr = parseAbility(c[F.abilityPrompts.id]);
      if (arr && Object.keys(jsonToPayload(arr, "")).length) jobs.push({ recordId: r.recordId, title, kind: "json", fieldId: F.abilityPrompts.id, fieldName: F.abilityPrompts.name, arr });
    }
  }
  log(`待中文化单元格：${jobs.length} 个${commit ? "" : "（dry-run）"}`);
  if (!jobs.length) { log("✔ 无需处理"); return; }
  if (!commit) {
    for (const j of jobs.slice(0, 12)) {
      const bits = j.kind === "text" ? englishBits(j.text) : Object.values(jsonToPayload(j.arr, "")).flatMap(englishBits);
      log(`  (dry-run) ${j.title} [${j.fieldName}] ${[...new Set(bits)].slice(0, 6).join(", ")}`);
    }
    if (jobs.length > 12) log(`  …另有 ${jobs.length - 12} 个`);
    return;
  }

  let done = 0; const failed = [];
  for (let i = 0; i < jobs.length; i += batchSize) {
    const chunk = jobs.slice(i, i + batchSize);
    // 组装 payload：文本列直接使用，JSON 列按值展开
    const payload = {};
    chunk.forEach((j, k) => {
      if (j.kind === "text") payload[`c${k}`] = j.text;
      else Object.assign(payload, jsonToPayload(j.arr, `c${k}__`));
    });
    let out = null;
    try { out = rewrite(cfg, payload); }
    catch (e) { failed.push(...chunk.map(j => j.title + ":" + String(e.message).slice(0, 60))); continue; }

    const byRec = {};
    chunk.forEach((j, k) => {
      if (j.kind === "text") {
        const v = out[`c${k}`];
        if (typeof v !== "string" || !v.trim()) return failed.push(j.title + "[Quick Start]:空返回");
        if (hasEnglish(v)) return failed.push(j.title + "[Quick Start]:仍含英文 " + englishBits(v).slice(0, 5).join(","));
        byRec[j.recordId] = byRec[j.recordId] || { recordId: j.recordId, cells: {} };
        byRec[j.recordId].cells[j.fieldId] = v; done++;
      } else {
        const sub = {}; let bad = null;
        for (const [key, val] of Object.entries(jsonToPayload(j.arr, `c${k}__`))) {
          const v = out[key];
          if (typeof v !== "string" || !v.trim()) { bad = "空返回"; break; }
          if (hasEnglish(v)) { bad = "仍含英文 " + englishBits(v).slice(0, 4).join(","); break; }
          sub[key] = v;
        }
        if (bad) return failed.push(j.title + "[ability_prompts]:" + bad);
        const rebuilt = payloadToJson(j.arr, sub, `c${k}__`);
        byRec[j.recordId] = byRec[j.recordId] || { recordId: j.recordId, cells: {} };
        byRec[j.recordId].cells[j.fieldId] = JSON.stringify(rebuilt, null, 2); done++;
      }
    });
    const updates = Object.values(byRec);
    if (updates.length) {
      try { L.dt.updateRecords(cfg, ctx.baseId, ctx.publishTableId, updates); log(`  ✅ 批次 ${Math.floor(i / batchSize) + 1}：写入 ${updates.length} 行`); }
      catch (e) { failed.push("写入失败:" + String(e.message).slice(0, 80)); }
    }
  }
  log("");
  log(`已中文化写入 ${done} 个单元格；失败 ${failed.length}`);
  for (const f of failed.slice(0, 10)) log("  ⚠️ " + f);
}

if (require.main === module) {
  (async () => {
    const cfg = L.loadConfig();
    if (cmd === "fix") await cmdFix(cfg);
    else cmdScan(cfg);
  })().catch(e => { console.error("\n❌ " + (e.message || e)); process.exit(1); });
}

module.exports = { ensureChinese, hasEnglish, englishBits, rewrite, runChat, extractJson, EN_RE };
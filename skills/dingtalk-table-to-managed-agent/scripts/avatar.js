#!/usr/bin/env node
/**
 * avatar.js — Agent 头像生成与回填（**默认开启**）
 *
 *   node scripts/avatar.js design --only <slug> [--force]   # ① 按 agent 能力写头像提示词（零生图成本）
 *   node scripts/avatar.js plan   --only <slug>             #    复核提示词
 *   node scripts/avatar.js gen    --only <slug> [--force]   # ② 出图（1:1 方图，单张 1~2 分钟）
 *   node scripts/avatar.js attach --only <slug> [--commit]  # ③ 回填「头像」列（先 dry-run）
 *   node scripts/avatar.js list                             #    状态一览
 *
 * 规则（见 references/carousel-prompt-guide.md）：
 *  - 形象**贴合该 Agent 能力**；若该条目轮播图已定角色，头像是同一个角色（沿用 theme.character）
 *  - **图内不要任何文字**（汉字/字母/数字/水印/logo 都不画）——前缀与 negative prompt 双重约束
 *  - 背景简洁（纯色/柔和渐变/圆形色块），缩小成小头像也清晰
 *
 * 列定位：默认按列名「头像」自动找；表里没有该列 / 不是 attachment 类型 → 跳过并提示（不报错）。
 * 可用 publish.avatar.column 指定其它列名。
 */
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");
const L = require("./lib.js");
const D = require("./design_prompts.js");

const argv = process.argv.slice(2);
const cmd = argv[0] || "list";
const has = (f) => argv.includes(f);
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const log = (...a) => console.log(...a);

const designPath = (cfg) => path.join(cfg.workDir, "avatar-design.json");
const statePath = (cfg) => path.join(cfg.workDir, "avatar.json");

function avatarCfg(cfg) {
  const a = (cfg.publish && cfg.publish.avatar) || {};
  return {
    enabled: a.enabled !== false,
    auto: a.auto !== false,
    mode: a.mode || "attachment",
    column: a.column || "",
    size: a.size || "1:1",
    model: a.model || "qwen-image-3.0",
    watermark: a.watermark === true,
    refImage: a.refImage || "",              // 人像参考图（URL 或本地路径）；留空=纯文本生成

    refMode: a.refMode || "prompt",          // prompt=只用提示词（推荐，参考图作风格标杆）；edit=作为 img2img 底图

    stylePreset: a.stylePreset || (cfg.publish.carousel || {}).stylePreset || "auto",
    styleByCategory: (cfg.publish.carousel || {}).styleByCategory || {},
    styleBySlug: a.styleBySlug || (cfg.publish.carousel || {}).styleBySlug || {},

    designModel: a.designModel || "",
    designTemperature: a.designTemperature || 0.9,
    parallel: a.parallel || 3,
    extraPrompt: a.extraPrompt || "",
    negativePrompt: a.negativePrompt || "文字, 汉字, 字母, 数字, 水印, logo, 标语, 乱码, 卡通, 3D渲染, 插画, 模糊, 低分辨率, 畸变手指, 多余肢体"
  };
}
function ensureEnabled(cfg, acfg, { dry }) {
  if (acfg.enabled) return;
  if (dry) return;
  throw new Error("头像生成已被关闭（publish.avatar.enabled=false）。要生成请改配置。");
}
function loadManifest(cfg) {
  const manifest = (L.readJson(path.join(cfg.workDir, "manifest.json")) || []).filter(m => !m.skip);
  if (!manifest.length) throw new Error("manifest.json 为空，请先 node scripts/prepare.js");
  return manifest;
}
function pick(cfg) {
  const manifest = loadManifest(cfg);
  const only = arg("--only");
  let list = manifest.filter(m => m.slug);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); list = list.filter(m => set.has(m.slug)); }
  if (!list.length) throw new Error("没有匹配的记录，检查 --only");
  return list;
}
/** 找「头像」列：优先 publish.avatar.column，其次 context 别名结果，最后按别名实时查表（context 过期时） */
function resolveAvatarCol(cfg, acfg, ctx) {
  const norm = (s) => String(s || "").toLowerCase().replace(/[\s（）()【】\[\]：:·_\-]/g, "");
  const liveByName = (names) => {
    const fields = ((L.dt.getFields(cfg, ctx.baseId, ctx.publishTableId).data || {}).fields) || [];
    const hit = fields.find(f => names.some(a => norm(f.fieldName) === norm(a)))
      || fields.find(f => names.some(a => norm(f.fieldName).includes(norm(a))));
    return hit ? { id: hit.fieldId, name: hit.fieldName, type: hit.type } : null;
  };
  const want = String(acfg.column || "").trim();
  if (want) return liveByName([want]);
  const alias = (ctx.publishFields || {}).avatar;
  if (alias) return alias;
  return liveByName(L.PUBLISH_FIELD_ALIASES.avatar || ["头像"]);
}

// ---------- design ----------
function cmdDesign(cfg) {
  const acfg = avatarCfg(cfg);
  const list = pick(cfg);
  const designs = L.readJson(designPath(cfg), {});
  const carouselDesigns = L.readJson(path.join(cfg.workDir, "carousel-design.json"), {});
  const force = has("--force");
  for (const m of list) {
    if (designs[m.slug] && !force) { log(`  ⏭ ${m.slug} 已有头像设计（--force 重做）`); continue; }
    const prior = carouselDesigns[m.slug] && carouselDesigns[m.slug].theme;
    log(`  🧠 ${m.slug}（${m.title}）写头像提示词…${prior ? "（沿用轮播图角色）" : ""}`);
    const d = D.designAvatar(cfg, m, acfg, prior);
    designs[m.slug] = d;
    L.writeJson(designPath(cfg), designs);
    log(`      角色：${d.theme.character.slice(0, 60)}`);
    log(`      提示词(${d.prompt.length}字)：${d.prompt.slice(0, 110)}…`);
  }
  log("");
  log(`头像设计已存 ${designPath(cfg)}`);
  log("出图：node scripts/avatar.js gen --only <slug>");
}

// ---------- plan ----------
function cmdPlan(cfg) {
  const acfg = avatarCfg(cfg);
  const list = pick(cfg);
  const designs = L.readJson(designPath(cfg), {});
  for (const m of list) {
    const d = designs[m.slug];
    log("");
    log(`### ${m.slug}（${m.title}）${d ? "" : "  [未 design]"}`);
    if (!d) { log("  ⚠️ 请先执行 design"); continue; }
    log(`  角色：${d.theme.character}`);
    log(`  配色：${d.theme.palette}`);
    log(`  背景：${d.theme.background}`);
    log(`  提示词(${d.prompt.length}字)：${d.prompt.replace(/\s+/g, " ").slice(0, 180)}…`);
  }
  log("");
  log(`模型 ${acfg.model}，尺寸 ${acfg.size}，去水印=${!acfg.watermark}`);
}

// ---------- gen ----------
async function cmdGen(cfg) {
  const acfg = avatarCfg(cfg);
  const list = pick(cfg);
  const dry = has("--dry-run");
  ensureEnabled(cfg, acfg, { dry });
  const designs = L.readJson(designPath(cfg), {});
  const state = L.readJson(statePath(cfg), {});
  const tasks = [];
  for (const m of list) {
    const d = designs[m.slug];
    if (!d) log(`  ⚠️ ${m.slug} 未 design，跳过（先 node scripts/avatar.js design --only ${m.slug}）`);
    if (!d) continue;
    const dir = path.join(cfg.workDir, "avatar", m.slug);
    fs.mkdirSync(dir, { recursive: true });
    const file = path.join(dir, "avatar.png");
    const prev = state[m.slug];
    if (prev && prev.file && fs.existsSync(prev.file) && !has("--force")) { log(`  ⏭ ${m.slug} 头像已存在，跳过（--force 重生成）`); continue; }
    if (dry) { log(`  (dry-run) ${m.slug} → ${file}（模型 ${acfg.model}，${acfg.size}）`); continue; }
    tasks.push({ m, prompt: d.prompt, file, dir, negative: acfg.negativePrompt });
  }
  if (!tasks.length) { log("\n没有需要生成的头像。"); return; }
  log(`\nℹ️ 本轮将生成 ${tasks.length} 张头像（模型 ${acfg.model}，按量计费，单张约 1~2 分钟）`);

  const isThrottle = (t) => /rate-?limit|429|Throttl|QPS|TPM|too many/i.test(String(t || ""));
  const spawnOnce = (t) => new Promise((resolve) => {
    const started = Date.now();
    // refImage + refMode=edit → 用参考图做 img2img 底图；否则纯文本生成
    const useRef = acfg.refImage && acfg.refMode === "edit";
    const args = ["image", useRef ? "edit" : "generate", ...(useRef ? ["--image", acfg.refImage] : []),
      "--prompt", t.prompt, "--negative-prompt", t.negative,
      "--size", acfg.size, "--n", "1", "--watermark", String(acfg.watermark),
      "--model", acfg.model, "--out-dir", t.dir, "--out-prefix", "avatar", "--output", "json"];
    const cp = spawn(process.execPath, [L.blEntry(), ...args], { cwd: cfg.workDir, env: { ...process.env, NO_COLOR: "1" } });
    let out = "", err = "";
    cp.stdout.on("data", (d) => out += d);
    cp.stderr.on("data", (d) => err += d);
    cp.on("close", (code) => {
      const secs = ((Date.now() - started) / 1000).toFixed(0);
      if (code !== 0) return resolve({ ok: false, t, secs, raw: err || out });
      let j = null;
      try { const x = String(out); j = JSON.parse(x.slice(x.indexOf("{"))); } catch { /* 非 JSON */ }
      const url = (j && j.urls && j.urls[0]) || null;
      const saved = (j && j.saved && j.saved.map(x => path.resolve(cfg.workDir, x))) || [t.file];
      resolve({ ok: true, t, secs, url, file: saved[0] });
    });
  });
  const runTask = async (t) => {
    const waits = [20000, 45000];
    for (let attempt = 0; ; attempt++) {
      const r = await spawnOnce(t);
      if (r.ok) { log(`  ✅ ${t.m.slug}「${t.m.title}」${r.secs}s`); return r; }
      if (isThrottle(r.raw) && attempt < waits.length) {
        log(`  ⏳ ${t.m.slug} 触发限流，${waits[attempt] / 1000}s 后重试（${attempt + 1}/${waits.length}）`);
        await new Promise((res) => setTimeout(res, waits[attempt]));
        continue;
      }
      log(`  ❌ ${t.m.slug} 失败(${r.secs}s)：${String(r.raw).slice(-160)}`);
      return { ok: false, t, raw: r.raw };
    }
  };
  // 头像为单张生成，按配置的并发上限执行（默认 3）
  const par = Math.max(1, Math.min(Number(arg("--parallel", acfg.parallel || 3)) || 1, 8));
  log(`  ⚡ 并行度 ${par}（共 ${tasks.length} 张）`);
  let ok = 0, fail = 0;
  for (let k = 0; k < tasks.length; k += par) {
    const batch = tasks.slice(k, k + par);
    const rs = await Promise.all(batch.map(runTask));
    for (const r of rs) {
      if (!r.ok) { fail++; continue; }
      state[r.t.m.slug] = { slug: r.t.m.slug, title: r.t.m.title, file: r.file, url: r.url, prompt: r.t.prompt, generatedAt: new Date().toISOString() };
      ok++;
      L.writeJson(statePath(cfg), state);
    }
  }
  if (fail) log(`  ⚠️ ${fail} 张失败（多为限流）：稍后重跑即可，已成功的不重出`);
  log("");
  log(`本次生成 ${ok} 张头像 → ${path.join(cfg.workDir, "avatar")}`);
  if (ok) log("下一步：node scripts/avatar.js attach --only <slug>   （先 dry-run，再 --commit）");
}

// ---------- attach ----------
function cmdAttach(cfg) {
  const acfg = avatarCfg(cfg);
  const ctx = L.readJson(path.join(cfg.workDir, "context.json"));
  const written = L.readJson(path.join(cfg.workDir, "written.json"), {});
  const state = L.readJson(statePath(cfg), {});
  const commit = has("--commit");
  if (commit) ensureEnabled(cfg, acfg, { dry: false });

  const col = resolveAvatarCol(cfg, acfg, ctx);
  if (!col) {
    log("⏭ 上架表里没有「头像」列（也不是 publish.avatar.column 指定的列）→ 跳过回填，不报错");
    log("   如需指定列名：pipeline.config.json → publish.avatar.column = \"<列名>\"");
    return;
  }
  if (col.type && col.type !== "attachment") {
    log(`⏭ 「${col.name}」列类型是 ${col.type}，不是 attachment → 不写（url 列需要稳定图床，生图只给 48h 临时 URL）`);
    return;
  }
  log(`目标列：「${col.name}」(${col.id}, ${col.type || "attachment"})`);

  const only = arg("--only");
  let slugs = Object.keys(state);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); slugs = slugs.filter(s => set.has(s)); }
  let ok = 0, missing = 0;
  for (const slug of slugs) {
    const rec = state[slug];
    const recordId = written[slug];
    if (!recordId) { log(`  ⏭ ${slug} 表内尚无对应行（请先执行 pipeline.js run）`); missing++; continue; }
    if (!rec.file || !fs.existsSync(rec.file)) { log(`  ⏭ ${slug} 头像文件缺失：${rec.file}`); missing++; continue; }
    if (!commit) { log(`    (dry-run) ${slug} ${path.basename(rec.file)} (${fs.statSync(rec.file).size}B) → ${col.name}`); continue; }
    const up = L.dt.uploadAttachment(cfg, ctx.baseId, rec.file, L.mimeOf(rec.file));
    L.dt.updateRecords(cfg, ctx.baseId, ctx.publishTableId, [{ recordId, cells: { [col.id]: [{ fileToken: up.fileToken }] } }]);
    log(`    ✅ ${slug} → ${col.name}`);
    ok++;
  }
  log("");
  log(`${commit ? "已回填" : "(dry-run) 待回填"} ${ok} 条，跳过 ${missing} 条`);
  if (!commit) log("确认后加 --commit 真正写表");
}

function cmdList(cfg) {
  const state = L.readJson(statePath(cfg), {});
  const designs = L.readJson(designPath(cfg), {});
  const written = L.readJson(path.join(cfg.workDir, "written.json"), {});
  const slugs = [...new Set([...Object.keys(designs), ...Object.keys(state)])];
  if (!slugs.length) { log("还没有任何头像（先 avatar.js design，再 gen）"); return; }
  for (const s of slugs) {
    const r = state[s];
    log(`  ${s.padEnd(30)} ${r && fs.existsSync(r.file) ? "✔ 已出图" : "✖ 未出图"}  ${designs[s] ? "[design]" : "[无设计]"}  表内行: ${written[s] || "(无)"}`);
  }
  log(`共 ${slugs.length} 个条目`);
}

(async () => {
  const cfg = L.loadConfig();
  if (cmd === "design") cmdDesign(cfg);
  else if (cmd === "plan") cmdPlan(cfg);
  else if (cmd === "gen") await cmdGen(cfg);
  else if (cmd === "attach") cmdAttach(cfg);
  else cmdList(cfg);
})().catch(e => { console.error("\n❌ " + (e.message || e)); process.exit(1); });
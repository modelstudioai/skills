#!/usr/bin/env node
/**
 * carousel.js — 介绍轮播图：按 agent 能力与场景**动态创作提示词** → 出图 → 回填附件列
 *
 *   node scripts/carousel.js design --only slug[,slug] [--force]   # 让文本模型为每个条目单独写提示词（零生图成本）
 *   node scripts/carousel.js plan   --only slug[,slug]             # 看当前会用到的提示词（design 优先，其次内置模板）
 *   node scripts/carousel.js gen    --only slug[,slug] [--slide N] [--force]
 *   node scripts/carousel.js attach --only slug[,slug] [--commit]
 *   node scripts/carousel.js list
 *
 * 为什么必须 design：单一模板复用会导致"每张图人物都拿平板、背景都是浅蓝米白"（2026-10-16 返工点）。
 * design 会按条目的能力/类目/用例，逐条逐张产出差异化方案（人物身份与道具、配色氛围、卡片形态都必须变），
 * 并把完整生图提示词写进 work/carousel-design.json；gen 优先使用它，仅在缺失时回退内置模板。
 *
 * 回填规则：默认只写 attachment 列（介绍轮播图N效果）+「轮播图N描述」；
 * 介绍轮播图N(url) 与「轮播图intros」需要稳定图床，生图只给 48h 临时 URL，故不回填。
 */
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");
const L = require("./lib.js");
const D = require("./design_prompts.js");

const argv = process.argv.slice(2);
const cmd = argv[0] || "list";
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const has = (k) => argv.includes(k);
const log = (...a) => console.log(...a);

// ===== 内置兜底模板（仅当没有 design 时使用；正式出图请先 design） =====
const DEFAULT_STYLE = "浅蓝到米白色柔和渐变背景，3D claymorphism（黏土质感）风格，柔和高光与圆角，画面干净留白。";
const DEFAULT_LEFT = "画面左侧：一位 3D 卡通风格的角色（表情生动、体态自然，道具与该能力相关；不要每张都拿平板或手机）；角色周围漂浮若干 3D 立体积木图标。";
const DEFAULT_RIGHT = (tag, scene) => `画面右侧：一个圆角信息卡片，展示「${tag}」的功能介绍与效果示意：${scene}，排版清爽。`;
const DEFAULT_TEXT = (tag, sub) => `文案：主标题为中文大字「${tag}」${sub ? `，其下一行副标题「${sub}」` : ""}。`;
const DEFAULT_TAIL = "卡片内优先用图形化元素与简短中文关键词表达，避免密集小字（小字容易乱码）；中文文字清晰可读、不要水印。";
const DEFAULT_NEGATIVE = "乱码文字, 模糊, 低分辨率, 水印, 畸变手指, 多余肢体, 杂乱排版, 英文乱码";

function carouselCfg(cfg) {
  const c = (cfg.publish && cfg.publish.carousel) || {};
  return {
    enabled: c.enabled !== false,
    mode: c.mode || "attachment",
    slides: c.slides || 3,
    size: c.size || "16:9",
    model: c.model || "qwen-image-3.0",
    watermark: c.watermark === true,
    consistency: c.consistency || "none",
    stylePreset: c.stylePreset || "auto",        // auto=按类型自动选
      styleByCategory: c.styleByCategory || {},   // 类型→风格 覆盖
      styleBySlug: c.styleBySlug || {},           // 单条目指定风格
    styleBlock: c.styleBlock || "",
    leftBlock: c.leftBlock || DEFAULT_LEFT,
    extraPrompt: c.extraPrompt || "",
    negativePrompt: c.negativePrompt || DEFAULT_NEGATIVE,
    tags: c.tags || {},
    scenes: c.scenes || {},
    subtitles: c.subtitles || {},
    chips: c.chips || {},
    designModel: c.designModel || "qwen3.8-max",
    designTemperature: c.designTemperature || 0.95,
    parallel: Number(c.parallel || 3),          // 并行出图数：每次 bl 调 1 张，同时跑 N 个进程
  };
}

function tagsFor(m, ccfg) {
  const n = ccfg.slides;
  const configured = ccfg.tags[m.slug];
  if (Array.isArray(configured) && configured.length) return configured.slice(0, n);
  const fromCases = (m.cases || []).map(s => String(s).replace(/[。.；;].*$/, "").slice(0, 10)).filter(s => /[\u4e00-\u9fa5]/.test(s));
  if (fromCases.length >= n) return fromCases.slice(0, n);
  const fromDesc = String(m.desc || m.title).split(/[，,、。;；]/).map(s => s.trim()).filter(s => s.length >= 2).map(s => s.slice(0, 10));
  const out = [...fromCases, ...fromDesc];
  while (out.length < n) out.push(m.title);
  return out.slice(0, n);
}
function sceneFor(tag, m, ccfg, idx) {
  const arr = ccfg.scenes[m.slug];
  if (Array.isArray(arr) && arr[idx]) return arr[idx];
  return `与该能力相关的真实工作产物示意（${tag}）`;
}
function subtitleFor(m, ccfg) {
  const cfgSub = (ccfg.subtitles || {})[m.slug];
  if (cfgSub) return cfgSub;
  const d = String(m.desc || "").replace(/\s+/g, "");
  if (!d) return "";
  const cut = d.slice(0, 18);
  const boundary = Math.max(cut.lastIndexOf("，"), cut.lastIndexOf("、"), cut.lastIndexOf("。"));
  return boundary >= 6 ? cut.slice(0, boundary) : cut;
}
function chipsFor(m, ccfg, n = 3) {
  const cfgChips = (ccfg.chips || {})[m.slug];
  if (Array.isArray(cfgChips) && cfgChips.length) return cfgChips.filter(x => /[\u4e00-\u9fa5]/.test(String(x))).slice(0, n);
  return [];
}
function promptFor(m, tag, idx, ccfg) {
  return [
    `一张 16:9 横版产品介绍轮播图（Banner）。${ccfg.styleBlock}`,
    ccfg.leftBlock,
    DEFAULT_RIGHT(tag, sceneFor(tag, m, ccfg, idx)),
    DEFAULT_TEXT(tag, subtitleFor(m, ccfg)),
    DEFAULT_TAIL,
    ccfg.extraPrompt
  ].filter(Boolean).join("\n");
}
function editPromptFor(m, tag, idx, ccfg) {
  return `保持画面左侧的角色、漂浮元素、背景配色与整体风格完全不变；只把右侧卡片内部内容替换为「${tag}」的功能介绍与效果示意：${sceneFor(tag, m, ccfg, idx)}；卡片内主标题改为中文「${tag}」，不要添加其它文字或水印。`;
}
function seedOf(slug) {
  let h = 2166136261;
  for (const ch of String(slug)) { h ^= ch.codePointAt(0); h = Math.imul(h, 16777619); }
  return Math.abs(h) % 2147483647;
}

function loadManifest(cfg) {
  const manifest = (L.readJson(path.join(cfg.workDir, "manifest.json")) || []).filter(m => !m.skip);
  if (!manifest.length) throw new Error("manifest.json 为空，请先 node scripts/prepare.js");
  return manifest;
}
function pick(cfg, ccfg) {
  const manifest = loadManifest(cfg);
  const only = arg("--only");
  let list = manifest.filter(m => m.slug);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); list = list.filter(m => set.has(m.slug)); }
  if (!list.length) throw new Error("没有匹配的记录，检查 --only");
  return { list, ccfg: { ...ccfg, slides: Number(arg("--slides", ccfg.slides)) } };
}
const designPath = (cfg) => path.join(cfg.workDir, "carousel-design.json");

/**
 * 轮播图**默认生成**（publish.carousel.enabled 默认 true）。
 * 本函数只在"被显式关闭"时拦截，避免误跑；plan / --dry-run 永远放行。
 */
function ensureEnabled(cfg, ccfg, opts = {}) {
  if (opts && opts.dry) return;
  if (ccfg.enabled || has("--force-enabled")) return;
  throw new Error(`轮播图已被显式关闭（publish.carousel.enabled = false）。

默认应当开启；如需恢复：把 pipeline.config.json 里 publish.carousel.enabled 改回 true，
或本次临时加 --force-enabled。只想预览不写表：carousel.js plan / gen --dry-run。`);
}

// ---------- design ----------
/** 按规范格式打印设计方案：核心功能 / 整体风格设定 / 每张的简短描述+提示词+生成命令 */
function printDesign(slug, d, ccfg) {
  const slides = d.slides || [];
  log("");
  log("## 核心功能（" + (d.title || slug) + "）");
  const funcs = (d.functions && d.functions.length) ? d.functions : slides.map((s) => s.func || s.tag);
  funcs.forEach((f, i) => log((i + 1) + ". " + f));
  log("");
  log("## 介绍图方案");
  const th = d.theme || {};
  log("**整体风格设定**：" + (d.stylePreset ? "[" + d.stylePreset + "] " : "") + (th.style || "(未标注)"));
  log("- 统一配色：" + (d.palette || "(未标注)"));
  log("- 背景质感：" + (d.background || "(未标注)"));
  log("- 固定角色：" + (d.character || "(未标注)") + "（三张同一角色，动作/道具不同）");
  for (const sl of slides) {
    log("");
    log(sl.idx + ". **" + (sl.func || sl.tag) + "**");
    log("   - 标签：" + sl.tag + (sl.cardStyle ? "　卡片=" + sl.cardStyle : ""));
    if (sl.pose || sl.props) log("   - 动作/道具：" + [sl.pose, sl.props].filter(Boolean).join("；"));
    const body = sl.body || sl.prompt || "";
    log("   - 提示词（" + body.split(/\s+/).length + " 词）：" + body);
    const dir = path.join("work", "carousel", slug);
    log("   - 生成命令：node scripts/carousel.js gen --only " + slug + " --slide " + sl.idx);
    log("     底层等价：bl image generate --prompt \"<上面提示词>\" --size " + ccfg.size + " --model " + ccfg.model + " --watermark " + ccfg.watermark + " --out-dir " + dir + " --out-prefix slide" + sl.idx);
  }
}
function cmdDesign(cfg) {
  const ccfg = carouselCfg(cfg);
  const { list } = pick(cfg, ccfg);
  const designs = L.readJson(designPath(cfg), {});
  for (const m of list) {
    if (designs[m.slug] && !has("--force")) { log(`  ⏭ ${m.slug} 已有设计方案（--force 重做）`); continue; }
    const tags = tagsFor(m, ccfg);
    log(`  🧠 ${m.slug}（${m.title}）按能力定制 ${tags.length} 张提示词…`);
    const d = D.designOne(cfg, m, ccfg, tags);
    designs[m.slug] = { title: m.title, desc: m.desc, category: m.category, ...d, designedAt: new Date().toISOString() };
    L.writeJson(designPath(cfg), designs);
  }
  for (const m of list) {
    const d = designs[m.slug];
    if (d) printDesign(m.slug, d, ccfg);
  }
  const { dup, inconsistent, legacy, sameCardInEntry, badTags } = D.diversityReport(designs);
  // 条目内一致性（同一条目 N 张必须共用同一套风格/配色/角色）
  if (inconsistent.length) log(`⚠️ 条目内一致性异常：${inconsistent.join(", ")}（提示词未使用同一条目主题前缀）`);
  else log("✅ 条目内一致性通过（同一条目 N 张共用同一套风格 / 配色 / 背景 / 角色）");
  if (legacy.length) log(`ℹ️ 旧格式设计（无统一主题，建议以 design --force 重建）：${legacy.join(", ")}`);
  if (sameCardInEntry.length) log(`⚠️ 条目内卡片形态单一：${sameCardInEntry.join(" | ")}（建议逐张区分为不同形态）`);
  if (badTags.length) log(`⚠️ 标签含英文/数字（易乱码）：${badTags.slice(0, 6).join("；")}`);
  log("");
  if (dup.length) {
    log(`⚠️ 跨条目差异化自检：发现 ${dup.length} 组疑似雷同`);
    dup.slice(0, 8).forEach(x => log(`   ${x.a} ↔ ${x.b} ${x.sameCard ? "[卡片同]" : ""}${x.sameChar ? "[人物同]" : ""}${x.samePalette ? "[配色同]" : ""}`));
    log("   可 --force 重做，或在 config 里补充 tags/scenes/extraPrompt 约束");
  } else {
    log("✅ 跨条目差异化自检通过（未发现配色/人物/卡片形态重复）");
  }
  log("");
  log(`设计方案已存 ${designPath(cfg)}`);
  log("出图：node scripts/carousel.js gen --only <slug> --slide 1   （单张约 1~2 分钟）");
}

// ---------- plan ----------
function cmdPlan(cfg) {
  const ccfg = carouselCfg(cfg);
  const { list } = pick(cfg, ccfg);
  const designs = L.readJson(designPath(cfg), {});
  for (const m of list) {
    log("");
    log(`### ${m.slug}（${m.title}）${designs[m.slug] ? "  [已 design]" : "  [未 design → 用内置模板]"}`);
    const d = designs[m.slug];
    const n = ccfg.slides;
    for (let i = 0; i < n; i++) {
      const tag = (d && d.slides[i] && d.slides[i].tag) || tagsFor(m, ccfg)[i];
      const prompt = (d && d.slides[i] && d.slides[i].prompt) || promptFor(m, tag, i, ccfg);
      log(`  [${i + 1}] 「${tag}」`);
      log(`      ${prompt.replace(/\s+/g, " ").slice(0, 200)}…`);
    }
  }
  log("");
  log(`模型 ${ccfg.model}，尺寸 ${ccfg.size}，去水印=${!ccfg.watermark}，一致性=${ccfg.consistency}`);
}

// ---------- gen ----------
async function cmdGen(cfg) {
  const ccfg = carouselCfg(cfg);
  const { list } = pick(cfg, ccfg);
  const dry = has("--dry-run");
  ensureEnabled(cfg, ccfg, { dry });
  const onlySlide = arg("--slide") ? Number(arg("--slide")) : null;
  const designs = L.readJson(designPath(cfg), {});
  const statePath = path.join(cfg.workDir, "carousel.json");
  const state = L.readJson(statePath, {});
  let total = 0;
  const tasks = [];
  const willGen = list.reduce((a, m) => a + (ccfg.slides - ((state[m.slug] && state[m.slug].slides) || []).filter(x => x && fs.existsSync(x.file)).length), 0);
  if (!dry && willGen > 0) log(`ℹ️ 本轮将生成 ${willGen} 张（模型 ${ccfg.model}，按量计费，单张约 1~2 分钟）`);
  for (const m of list) {
    const dir = path.join(cfg.workDir, "carousel", m.slug);
    fs.mkdirSync(dir, { recursive: true });
    const tags = tagsFor(m, ccfg);
    state[m.slug] = state[m.slug] || { slug: m.slug, title: m.title, slides: [] };
    for (let i = 0; i < ccfg.slides; i++) {
      if (onlySlide && onlySlide !== i + 1) continue;
      const dsg = designs[m.slug] && designs[m.slug].slides && designs[m.slug].slides[i];
      const tag = (dsg && dsg.tag) || tags[i];
      const file = path.join(dir, `slide${i + 1}.png`);
      const prev = state[m.slug].slides[i];
      if (prev && prev.file && fs.existsSync(prev.file) && !has("--force")) { log(`  ⏭ ${m.slug} slide${i + 1} 已存在，跳过（--force 重生成）`); continue; }
      if (dry) { log(`  (dry-run) ${m.slug} slide${i + 1} tag=「${tag}」${dsg ? "  [design]" : "  [模板]"} → ${file}`); continue; }
      if (!dsg) log(`    ⚠️ ${m.slug} 未执行 design，回退内置模板（建议先执行 design）`);

      const base = (ccfg.consistency === "img2img" && i > 0 && state[m.slug].slides[0] && fs.existsSync(state[m.slug].slides[0].file))
        ? state[m.slug].slides[0].file : null;
      const prompt = dsg && dsg.prompt ? dsg.prompt : (base ? editPromptFor(m, tag, i, ccfg) : promptFor(m, tag, i, ccfg));
      tasks.push({ m, i, tag, prompt, file, dir, base, negative: (dsg && dsg.negativePrompt) || ccfg.negativePrompt });
    }
  }

  // ---------- 并行执行：每次 bl 只调 1 张，同时跑 parallel 个进程 ----------
  const par = Math.max(1, Math.min(Number(arg("--parallel", ccfg.parallel)) || 1, 8));
  if (tasks.length) log(`  ⚡ 并行度 ${par}（共 ${tasks.length} 张）`);
  const isThrottle = (txt) => /rate-?limit|429|Throttl|QPS|TPM|too many/i.test(String(txt || ""));
  const spawnOnce = (t) => new Promise((resolve) => {
    const started = Date.now();
    const args = ["image", t.base ? "edit" : "generate", ...(t.base ? ["--image", t.base] : []),
      "--prompt", t.prompt, "--negative-prompt", t.negative,
      "--size", ccfg.size, "--n", "1", "--watermark", String(ccfg.watermark),
      ...(ccfg.consistency === "seed" ? ["--seed", String(seedOf(t.m.slug))] : []),
      "--model", ccfg.model, "--out-dir", t.dir, "--out-prefix", `slide${t.i + 1}`, "--output", "json"];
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
      const saved = (j && j.saved && j.saved.map((x) => path.resolve(cfg.workDir, x))) || [t.file];
      resolve({ ok: true, t, secs, url, file: saved[0] });
    });
  });
  // 限流时自动退避重试（默认 2 次：等 20s / 45s）
  const runTask = async (t) => {
    const waits = [20000, 45000];
    for (let attempt = 0; ; attempt++) {
      const r = await spawnOnce(t);
      if (r.ok) { log(`  ✅ ${t.m.slug} slide${t.i + 1}「${t.tag}」${r.secs}s`); return r; }
      if (isThrottle(r.raw) && attempt < waits.length) {
        log(`  ⏳ ${t.m.slug} slide${t.i + 1} 触发限流，${waits[attempt] / 1000}s 后重试（${attempt + 1}/${waits.length}）`);
        await new Promise((res) => setTimeout(res, waits[attempt]));
        continue;
      }
      log(`  ❌ ${t.m.slug} slide${t.i + 1}「${t.tag}」失败(${r.secs}s)：${String(r.raw).slice(-160)}`);
      return { ok: false, t, raw: r.raw };
    }
  };
  let failCount = 0;
  for (let k = 0; k < tasks.length; k += par) {
    const batch = tasks.slice(k, k + par);
    log(`  ▶ 批次 ${Math.floor(k / par) + 1}/${Math.ceil(tasks.length / par)}：${batch.map((t) => `${t.m.slug}#${t.i + 1}`).join(", ")}`);
    const rs = await Promise.all(batch.map(runTask));
    for (const r of rs) {
      if (!r.ok) { failCount++; continue; }
      state[r.t.m.slug].slides[r.t.i] = { idx: r.t.i + 1, tag: r.t.tag, prompt: r.t.prompt, file: r.file, url: r.url, generatedAt: new Date().toISOString() };
      total++;
      L.writeJson(statePath, state);   // 每张落盘即记状态：中断可续跑
    }
  }
  if (failCount) log(`  ⚠️ ${failCount} 张失败：多为并发限流，可降低并行度（--parallel 2）或稍后重跑（已成功的不重出）`);
  log("");
  log(`本次生成 ${total} 张 → ${path.join(cfg.workDir, "carousel")}`);
  if (total) log("下一步：node scripts/carousel.js attach --only <slug>   （先 dry-run，再 --commit）");
}

// ---------- attach ----------
function cmdAttach(cfg) {
  const ccfg = carouselCfg(cfg);
  const ctx = L.readJson(path.join(cfg.workDir, "context.json"));
  const written = L.readJson(path.join(cfg.workDir, "written.json"), {});
  const state = L.readJson(path.join(cfg.workDir, "carousel.json"), {});
  const commit = has("--commit");
  if (commit) ensureEnabled(cfg, ccfg, { dry: false });
  const only = arg("--only");
  const F = ctx.publishFields || {};
  const cols = [
    { img: F.carouselImg1, desc: F.carouselDesc1 },
    { img: F.carouselImg2, desc: F.carouselDesc2 },
    { img: F.carouselImg3, desc: F.carouselDesc3 }
  ];
  if (!cols.some(c => c.img)) { log("⚠️ 上架表里没有「介绍轮播图N效果」附件列，无法回填"); return; }
  log(`目标列：${cols.map((c, i) => `介绍轮播图${i + 1}效果(${c.img ? c.img.id : "缺"})`).join(", ")}`);
  if (ccfg.mode !== "attachment") log(`⚠️ 配置 carousel.mode=${ccfg.mode}，本脚本只处理附件列`);

  let slugs = Object.keys(state);
  if (only) { const set = new Set(only.split(",").map(s => s.trim())); slugs = slugs.filter(s => set.has(s)); }
  let ok = 0, missing = 0;
  for (const slug of slugs) {
    const rec = state[slug];
    const recordId = written[slug];
    if (!recordId) { log(`  ⏭ ${slug} 表内尚无对应行（请先执行 pipeline.js run）`); missing++; continue; }
    const cells = {};
    for (const s of (rec.slides || [])) {
      const col = cols[s.idx - 1];
      if (!col || !col.img || !s.file || !fs.existsSync(s.file)) continue;
      if (!commit) { log(`    (dry-run) ${slug} slide${s.idx} 「${s.tag}」 ${path.basename(s.file)} (${fs.statSync(s.file).size}B) → ${col.img.name}`); continue; }
      const up = L.dt.uploadAttachment(cfg, ctx.baseId, s.file, L.mimeOf(s.file));
      cells[col.img.id] = [{ fileToken: up.fileToken }];
      if (col.desc) cells[col.desc.id] = s.tag;
      log(`    ✅ ${slug} slide${s.idx} 「${s.tag}」 → ${col.img.name}`);
    }
    if (commit && Object.keys(cells).length) {
      L.dt.updateRecords(cfg, ctx.baseId, ctx.publishTableId, [{ recordId, cells }]);
      ok++;
    }
  }
  log("");
  log(`${commit ? "已回填" : "(dry-run) 待回填"} ${ok} 条，跳过 ${missing} 条`);
  if (!commit) log("确认后加 --commit 真正写表（url 列与「轮播图intros」按决定留给用户补）");
}

function cmdList(cfg) {
  const state = L.readJson(path.join(cfg.workDir, "carousel.json"), {});
  const designs = L.readJson(designPath(cfg), {});
  const written = L.readJson(path.join(cfg.workDir, "written.json"), {});
  const slugs = Object.keys(state);
  if (!slugs.length) { log("还没有生成任何轮播图（先 design，再 gen --only <slug> --slide 1）"); return; }
  for (const s of slugs) {
    const r = state[s];
    const show = (r.slides || []).map(x => `${x.idx}:${x.tag}${fs.existsSync(x.file) ? "✔" : "✖"}`);
    log(`  ${s.padEnd(30)} ${show.join("  ")}  ${designs[s] ? "[design]" : "[模板]"}  表内行: ${written[s] || "(无)"}`);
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
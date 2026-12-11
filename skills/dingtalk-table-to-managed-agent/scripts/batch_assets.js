#!/usr/bin/env node
/**
 * batch_assets.js — 批量补齐「介绍轮播图 + 头像」（按上架表行序，一批 3~5 条）
 *
 *   node scripts/batch_assets.js [--chunk 5] [--limit N] [--from <slug>]
 *                               [--no-carousel] [--no-avatar] [--dry-run]
 *
 * 做什么：
 *   ① 读上架表，按行序找出「轮播图缺 / 头像缺」的行（并用标题对齐任务表的 slug + 表内 recordId）
 *   ② 每 chunk 条为一批：prepare →（轮播图 design/gen）→（头像 design/gen）→ attach --commit
 *   ③ 每题完成即写 work/batch-assets-progress.json；可中断续跑（已出图/已回填的不重做）
 *
 * 成本：qwen-image-3.0 约 ¥0.18/张；每条 = 3 张轮播图（缺才出）+ 1 张头像（缺才出）。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const has = (f) => argv.includes(f);
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const log = (...a) => console.log(...a);
const IMG_PRICE = 0.18;

function filled(v) { return Array.isArray(v) ? v.length > 0 : !!v; }

/** 上架表当前状态 → [{row, slug, title, recordId, needCarousel, needAvatar}]（按行序） */
function buildPlan(cfg) {
  const W = cfg.workDir;
  const ctx = L.readJson(path.join(W, "context.json"));
  const tasks = L.readJson(path.join(W, "tasks.json")) || [];
  const F = ctx.publishFields || {};
  const recs = (L.dt.query(cfg, ctx.baseId, ctx.publishTableId, { limit: cfg.dingtalk.pageLimit }).data || {}).records || [];
  const byTitle = new Map();
  for (const r of recs) {
    const t = String((r.cells[F.title.id] && (r.cells[F.title.id].text || r.cells[F.title.id])) || "").trim();
    if (t && !byTitle.has(t)) byTitle.set(t, r.recordId);
  }
  // 同步 slug → recordId 到 written.json（attach 要用）
  const written = L.readJson(path.join(W, "written.json"), {});
  let added = 0;
  for (const t of tasks) { const rid = byTitle.get(String(t.title || "").trim()); if (rid && !written[t.slug]) { written[t.slug] = rid; added++; } }
  if (added) L.writeJson(path.join(W, "written.json"), written);

  const slugOfTitle = new Map(tasks.map(t => [String(t.title || "").trim(), t.slug]));
  const avatarOn = ((cfg.publish || {}).avatar || {}).enabled !== false;
  const plan = [];
  recs.forEach((r, i) => {
    const c = r.cells || {};
    const title = String((c[F.title.id] && (c[F.title.id].text || c[F.title.id])) || "").trim();
    const slug = slugOfTitle.get(title);
    if (!slug) return;                                   // 非本任务表的行（示例行）跳过
    const hasCar = ["carouselImg1", "carouselImg2", "carouselImg3"].every(k => F[k] && filled(c[F[k].id]));
    const hasAv = !F.avatar || filled(c[F.avatar.id]);
    const needCarousel = has(cfgArgNoCarousel()) ? false : !hasCar;
    const needAvatar = (has(cfgArgNoAvatar()) || !avatarOn) ? false : !hasAv;
    if (needCarousel || needAvatar) plan.push({ row: i + 1, slug, title, recordId: r.recordId, needCarousel, needAvatar });
  });
  return plan;
}
const cfgArgNoCarousel = () => "--no-carousel";
const cfgArgNoAvatar = () => "--no-avatar";

function runScript(cfg, file, args) {
  L.run(process.execPath, [path.join(__dirname, file), ...args], { cwd: process.cwd(), stdio: "inherit" });
}

(async () => {
  const cfg = L.loadConfig();
  const W = cfg.workDir;
  const chunk = Math.max(1, Math.min(Number(arg("--chunk", 5)) || 5, 8));
  const dry = has("--dry-run");
  const progressPath = path.join(W, "batch-assets-progress.json");
  const prog = L.readJson(progressPath, { batches: [] });

  let plan = buildPlan(cfg);
  const from = arg("--from");
  if (from) { const i = plan.findIndex(x => x.slug === from); if (i > 0) plan = plan.slice(i); }
  const limit = Number(arg("--limit", 0)) || 0;
  if (limit) plan = plan.slice(0, limit);

  const nCar = plan.filter(p => p.needCarousel).length;
  const nAv = plan.filter(p => p.needAvatar).length;
  const imgs = nCar * 3 + nAv;
  log(`待补：${plan.length} 条（缺轮播图 ${nCar} 条 × 3 张 + 缺头像 ${nAv} 条 × 1 张 = ${imgs} 张 ≈ ¥${(imgs * IMG_PRICE).toFixed(2)}）`);
  log(`批次大小：${chunk} 条/批，共 ${Math.ceil(plan.length / chunk)} 批${dry ? "（dry-run）" : ""}`);
  if (!plan.length) { log("没有需要补的条目。"); return; }
  if (dry) { for (const p of plan) log(`  (dry-run) 行${String(p.row).padStart(3)} ${p.slug.padEnd(30)} 轮播图=${p.needCarousel ? "补" : "-"} 头像=${p.needAvatar ? "补" : "-"}`); return; }

  let doneCar = 0, doneAv = 0, failed = [];
  for (let b = 0; b * chunk < plan.length; b++) {
    const batch = plan.slice(b * chunk, (b + 1) * chunk);
    const slugs = batch.map(x => x.slug);
    const carSlugs = batch.filter(x => x.needCarousel).map(x => x.slug);
    const avSlugs = batch.filter(x => x.needAvatar).map(x => x.slug);
    log("");
    log(`════ 批次 ${b + 1}/${Math.ceil(plan.length / chunk)}（行 ${batch.map(x => x.row).join("/")}）：${slugs.join(", ")} ════`);
    log(`  预计本批：轮播图 ${carSlugs.length * 3} 张 + 头像 ${avSlugs.length} 张 ≈ ¥${((carSlugs.length * 3 + avSlugs.length) * IMG_PRICE).toFixed(2)}`);

    const step = (label, fn) => {
      try { fn(); return true; }
      catch (e) { log(`  ⚠️ ${label} 失败：${String(e.message || e).replace(/\s+/g, " ").slice(0, 180)}`); failed.push(`${label}:${slugs[0]}`); return false; }
    };

    step("prepare", () => runScript(cfg, "prepare.js", ["--only", slugs.join(",")]));
    if (carSlugs.length) {
      step("轮播图 design", () => runScript(cfg, "carousel.js", ["design", "--only", carSlugs.join(",")]));
      for (const s of carSlugs) step(`轮播图 gen ${s}`, () => runScript(cfg, "carousel.js", ["gen", "--only", s, "--parallel", "3"]));
      step("轮播图 attach", () => runScript(cfg, "carousel.js", ["attach", "--only", carSlugs.join(","), "--commit"]));
      doneCar += carSlugs.length;
    }
    if (avSlugs.length) {
      step("头像 design", () => runScript(cfg, "avatar.js", ["design", "--only", avSlugs.join(",")]));
      step("头像 gen", () => runScript(cfg, "avatar.js", ["gen", "--only", avSlugs.join(",")]));
      step("头像 attach", () => runScript(cfg, "avatar.js", ["attach", "--only", avSlugs.join(","), "--commit"]));
      doneAv += avSlugs.length;
    }
    prog.batches.push({ at: new Date().toISOString(), rows: batch.map(x => x.row), slugs, carSlugs, avSlugs });
    L.writeJson(progressPath, prog);
    log(`  ✔ 批次 ${b + 1} 结束（累计 轮播图 ${doneCar} 条 / 头像 ${doneAv} 条 / 预估已花 ¥${((doneCar * 3 + doneAv) * IMG_PRICE).toFixed(2)}）`);
  }

  log("");
  log(`═══ 全部完成：轮播图 ${doneCar} 条（${doneCar * 3} 张）+ 头像 ${doneAv} 条 = ${doneCar * 3 + doneAv} 张，预估成本 ¥${((doneCar * 3 + doneAv) * IMG_PRICE).toFixed(2)} ═══`);
  if (failed.length) log(`⚠️ 有 ${failed.length} 步失败（重跑本命令会自动续做）：${failed.slice(0, 12).join(", ")}`);
  const remain = buildPlan(cfg);
  log(remain.length ? `仍待补 ${remain.length} 条：${remain.slice(0, 8).map(x => `行${x.row} ${x.slug}`).join(", ")}${remain.length > 8 ? " …" : ""}` : "上架表已无缺失。");
})().catch(e => { console.error("\n❌ " + (e.message || e)); process.exit(1); });
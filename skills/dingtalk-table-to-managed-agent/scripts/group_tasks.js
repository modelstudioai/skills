#!/usr/bin/env node
/**
 * group_tasks.js — 把任务行归组成"Agent 任务"（**一个 Agent 可以挂多个 Skill**）
 *
 *   node scripts/group_tasks.js
 *
 * 为什么需要：任务表的一行不一定等于一个 Agent ——
 *   有时一行就写明了要多个 Skill，有时多行共同构成一个 Agent（如同一 Agent 的不同能力）。
 *
 * 归组优先级（从高到低）：
 *   1) 配置显式指定：publish/task 配置里的 task.groups = { "<Agent 名>": ["slug1","slug2"] }
 *   2) 任务表某列（task.groupField，如「Agent名」「分组」「合并Agent」）：同值归为一个 Agent
 *   3) task.groupByTitle = true：任务表「标题」相同的多行归为一个 Agent
 *   4) 都没有 → 一行 = 一个 Agent（向后兼容）
 *
 * 产出 work/agent-tasks.json：
 *   [{ key, name, title, desc, category, recordIds:[], slugs:[...], groupBy }]
 *
 * 说明：每个 slug 仍需是任务表里能定位到的一行（含 Skill 压缩包或已在远端存在的 skill）。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const log = (...a) => console.log(...a);

function slugify(s) {
  return String(s || "").toLowerCase().replace(/\s+/g, "-").replace(/[^\w\u4e00-\u9fa5-]/g, "").slice(0, 40) || "agent";
}

(async () => {
  const cfg = L.loadConfig();
  const W = cfg.workDir;
  const tasks = L.readJson(path.join(W, "tasks.json"));
  const bindings = L.readJson(path.join(W, "bindings.json"));
  const ctx = L.readJson(path.join(W, "context.json"));
  if (!tasks || !bindings || !ctx) throw new Error("缺少 tasks.json / bindings.json / context.json，请先 node scripts/discover.js");

  const taskCfg = cfg.task || {};
  const fieldName = taskCfg.groupField || "";
  // 归组列（可选）：按列名解析 fieldId
  let groupFieldId = null, groupFieldLabel = null;
  if (fieldName) {
    const fields = (L.dt.getFields(cfg, ctx.baseId, ctx.taskTableId).data || {}).fields || [];
    const norm = (s) => String(s || "").toLowerCase().replace(/[\s（）()【】\[\]：:·_\-]/g, "");
    const hit = fields.find(f => norm(f.fieldName) === norm(fieldName)) || fields.find(f => norm(f.fieldName).includes(norm(fieldName)));
    if (hit) { groupFieldId = hit.fieldId; groupFieldLabel = hit.fieldName; }
    else log(`⚠️ 任务表里没有列「${fieldName}」，该规则跳过`);
  }
  // 取归组列的原始值
  const groupValue = {};
  if (groupFieldId) {
    const recs = (L.dt.query(cfg, ctx.baseId, ctx.taskTableId, { limit: cfg.dingtalk.pageLimit }).data || {}).records || [];
    for (const r of recs) {
      const v = r.cells[groupFieldId];
      groupValue[r.recordId] = v == null ? "" : (typeof v === "object" ? (v.name || v.text || "") : String(v));
    }
  }

  const bySlug = {};
  for (const t of tasks) {
    const b = bindings[t.slug];
    if (!b) continue;
    bySlug[t.slug] = { t, b };
  }

  // ---- 规则 1：显式配置 groups ----
  const groups = [];
  const used = new Set();
  const explicit = taskCfg.groups || {};
  for (const [name, slugs] of Object.entries(explicit)) {
    const items = slugs.map(s => bySlug[s]).filter(Boolean);
    if (!items.length) { log(`⚠️ task.groups["${name}"] 里的 slug 在任务表里找不到，已跳过`); continue; }
    items.forEach(i => used.add(i.t.slug));
    groups.push({
      key: slugify(name), name,
      title: name,
      desc: items.map(i => i.t.desc).filter(Boolean).slice(0, 3).join("；").slice(0, 200),
      category: items.map(i => i.t.category).filter(Boolean)[0] || "",
      recordIds: items.map(i => i.t.recordId),
      slugs: items.map(i => i.t.slug),
      groupBy: "config"
    });
  }

  // ---- 规则 2：按某列归组 ----
  if (groupFieldId) {
    const buckets = new Map();
    for (const { t } of Object.values(bySlug)) {
      if (used.has(t.slug)) continue;
      const v = (groupValue[t.recordId] || "").trim();
      if (!v) continue;                       // 该列为空的仍按 1:1 处理
      if (!buckets.has(v)) buckets.set(v, []);
      buckets.get(v).push(t);
    }
    for (const [v, items] of buckets) {
      items.forEach(t => used.add(t.slug));
      groups.push({
        key: slugify(v), name: v, title: v,
        desc: items.map(t => t.desc).filter(Boolean).slice(0, 3).join("；").slice(0, 200),
        category: items.map(t => t.category).filter(Boolean)[0] || "",
        recordIds: items.map(t => t.recordId),
        slugs: items.map(t => t.slug),
        groupBy: `field:${groupFieldLabel}`
      });
    }
  }

  // ---- 规则 3：按标题归组 ----
  if (taskCfg.groupByTitle) {
    const buckets = new Map();
    for (const { t } of Object.values(bySlug)) {
      if (used.has(t.slug)) continue;
      const v = (t.title || "").trim();
      if (!v) continue;
      if (!buckets.has(v)) buckets.set(v, []);
      buckets.get(v).push(t);
    }
    for (const [v, items] of buckets) {
      items.forEach(t => used.add(t.slug));
      groups.push({
        key: slugify(v), name: v, title: v,
        desc: items.map(t => t.desc).filter(Boolean).slice(0, 3).join("；").slice(0, 200),
        category: items.map(t => t.category).filter(Boolean)[0] || "",
        recordIds: items.map(t => t.recordId),
        slugs: items.map(t => t.slug),
        groupBy: "title"
      });
    }
  }

  // ---- 规则 4：剩余的一行一个 Agent ----
  for (const { t } of Object.values(bySlug)) {
    if (used.has(t.slug)) continue;
    groups.push({
      key: t.slug, name: t.title || t.slug, title: t.title || t.slug,
      desc: t.desc, category: t.category,
      recordIds: [t.recordId], slugs: [t.slug], groupBy: "row"
    });
  }

  // key 去重（极端情况：不同规则产出的 key 撞车）
  const seen = new Map();
  for (const g of groups) {
    if (!seen.has(g.key)) { seen.set(g.key, g); continue; }
    let n = 2;
    while (seen.has(`${g.key}-${n}`)) n++;
    g.key = `${g.key}-${n}`;
    seen.set(g.key, g);
  }

  L.writeJson(path.join(W, "agent-tasks.json"), groups);
  const multi = groups.filter(g => g.slugs.length > 1);
  log(`归组完成：${groups.length} 个 Agent 任务（其中 ${multi.length} 个是"多 Skill 合成一个 Agent"）`);
  log(`  规则命中：config=${groups.filter(g => g.groupBy === "config").length}`
    + ` 列=${groups.filter(g => g.groupBy.startsWith("field")).length}`
    + ` 标题=${groups.filter(g => g.groupBy === "title").length}`
    + ` 单行=${groups.filter(g => g.groupBy === "row").length}`);
  if (multi.length) {
    log("  多 Skill 的 Agent：");
    for (const g of multi.slice(0, 10)) log(`    ${g.name}  ←  ${g.slugs.join(", ")}`);
    if (multi.length > 10) log(`    …另有 ${multi.length - 10} 个`);
  }
  log("\n下一步：node scripts/prepare.js   （会按这个分组生成 Agent 的 manifest）");
})();
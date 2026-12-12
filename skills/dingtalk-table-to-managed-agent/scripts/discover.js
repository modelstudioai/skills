#!/usr/bin/env node
/**
 * discover.js — 读钉钉表 + 远端 skill 清单，产出运行时上下文
 *
 *   node scripts/discover.js
 *
 * 输出（写入 workDir）：
 *   context.json          baseId / 两张表的 tableId / 任务表与上架表的字段映射
 *   tasks.json            规范化后的任务行（标题、英文名、描述、类目、附件URL 等）
 *   bindings.json         每条任务该"绑定官方 / 绑定已有自定义 / 需上传"的结论
 *   publish_template.json 从上架表已有行里提取的真实值模板（账号uid、workspace、资源包、选项等）
 *
 * 说明：钉钉附件是签名 URL（约 2 小时过期），所以每次跑 prepare 前都建议重跑本脚本。
 */
const path = require("path");
const L = require("./lib.js");

(async () => {
  const cfg = L.loadConfig();
  const W = cfg.workDir;
  const log = (...a) => console.log(...a);

  // 1) 定位 Base 与两张表
  const baseId = L.dt.resolveBaseId(cfg);
  const taskTableId = L.dt.resolveTableId(cfg, baseId, cfg.dingtalk.taskTable);
  const publishTableId = L.dt.resolveTableId(cfg, baseId, cfg.dingtalk.publishTable);
  log(`Base=${baseId}  任务表=${cfg.dingtalk.taskTable}(${taskTableId})  上架表=${cfg.dingtalk.publishTable}(${publishTableId})`);

  // 2) 字段映射
  const taskFields = L.resolveFields((L.dt.getFields(cfg, baseId, taskTableId).data || {}).fields || [], L.TASK_FIELD_ALIASES);
  const pubFields = L.resolveFields((L.dt.getFields(cfg, baseId, publishTableId).data || {}).fields || [], L.PUBLISH_FIELD_ALIASES);
  const missing = Object.entries(taskFields).filter(([, v]) => !v).map(([k]) => k);
  if (missing.length) log(`⚠️ 任务表缺少字段：${missing.join(", ")}（相关列不会回填）`);
  const missingPub = Object.entries(pubFields).filter(([, v]) => !v).map(([k]) => k);
  if (missingPub.length) log(`⚠️ 上架表缺少字段：${missingPub.join(", ")}（相关列不会回填，若你用的是自定义表属正常）`);
  for (const req of ["title", "agentId"]) if (!pubFields[req]) throw new Error(`上架表必须存在「${req === "title" ? "标题" : "template_id（agent_id）"}」字段才能回填`);

  // 3) 任务行
  const taskRecs = (L.dt.query(cfg, baseId, taskTableId, { limit: cfg.dingtalk.pageLimit }).data || {}).records || [];
  const cell = (r, key) => (taskFields[key] ? r.cells[taskFields[key].id] : undefined);
  const asName = (v) => (v && typeof v === "object" && v.name !== undefined ? v.name : v);
  const tasks = taskRecs.map(r => {
    const att = cell(r, "attach");
    const first = Array.isArray(att) ? att[0] : null;
    return {
      recordId: r.recordId,
      title: cell(r, "title") || "",
      slug: String(cell(r, "slug") || "").trim(),
      desc: String(cell(r, "desc") || "").replace(/\s+/g, " ").trim(),
      category: asName(cell(r, "category")) || "",
      license: asName(cell(r, "license")) || "",
      source: asName(cell(r, "source")) || "",
      link: (cell(r, "link") && cell(r, "link").link) || "",
      author: cell(r, "author") || "",
      attach: first ? { filename: first.filename, url: first.url } : null,
      verified: asName(cell(r, "verified")) || "",
      online: asName(cell(r, "online")) || ""
    };
  }).filter(t => t.title || t.slug || t.attach);
  L.writeJson(path.join(W, "tasks.json"), tasks);
  const empties = taskRecs.filter(r => !cell(r, "title") && !cell(r, "attach"));
  log(`任务行 ${tasks.length} 条${empties.length ? `（另有 ${empties.length} 条空行已跳过）` : ""}`);

  // 4) 远端 skill 清单 → 绑定决策
  log("拉取远端 skill 清单（official + customer）…");
  const { byIdName } = await L.listRemoteSkills(cfg);
  const bindings = {};
  let stat = { official: 0, custom: 0, upload: 0 };
  for (const t of tasks) {
    const cands = [...new Set([t.slug, t.slug.replace(/_/g, "-"), t.slug.replace(/-/g, "_")].filter(Boolean))];
    let mode = "upload", id = null, version = "1.0", remoteName = null, src = null;
    for (const c of cands) if (byIdName[c] && byIdName[c].official) {
      mode = "official"; id = byIdName[c].official.id; version = byIdName[c].official.latest_version || "1.0"; remoteName = byIdName[c].official.name; src = "official"; break;
    }
    if (mode === "upload") for (const c of cands) if (byIdName[c] && byIdName[c].customer) {
      mode = "custom"; id = byIdName[c].customer.id; version = byIdName[c].customer.latest_version || "1.0"; remoteName = byIdName[c].customer.name; src = "customer"; break;
    }
    // 未匹配到时，留待 prepare 阶段按 SKILL.md 内部名二次判定
    bindings[t.slug] = { slug: t.slug, recordId: t.recordId, title: t.title, desc: t.desc, category: t.category, mode, id, version, remoteName, src, needsInternalCheck: mode === "upload" };
    stat[mode]++;
  }
  L.writeJson(path.join(W, "bindings.json"), bindings);
  log(`绑定决策：官方 ${stat.official} / 已有自定义 ${stat.custom} / 待上传(需按内部名复核) ${stat.upload}`);

  // 5) 上架表模板值（真实值来源）
  const pubRecs = (L.dt.query(cfg, baseId, publishTableId, { limit: cfg.dingtalk.pageLimit }).data || {}).records || [];
  const pick = (key) => {
    for (const r of pubRecs) {
      const v = pubFields[key] ? r.cells[pubFields[key].id] : undefined;
      if (v) return v;
    }
    return null;
  };
  // 优先从"与本工作空间相同的行"取 devUrl，避免取到其他工作空间的 workspace 号
  const rowWs = (r) => (pubFields.workspace ? r.cells[pubFields.workspace.id] : null);
  const wsIdGuess = cfg.bailian.workspaceId || (typeof pick("workspace") === "string" ? pick("workspace") : "");
  const sameWsRows = wsIdGuess ? pubRecs.filter(r => rowWs(r) === wsIdGuess) : [];
  let devUrlSample = null;
  for (const r of (sameWsRows.length ? sameWsRows : pubRecs)) {
    const v = pubFields.devUrl ? r.cells[pubFields.devUrl.id] : null;
    if (v && v.link && /workspace=\d+/.test(v.link)) { devUrlSample = v; break; }
  }
  if (!devUrlSample) devUrlSample = pick("devUrl");
  const wsMatch = typeof devUrlSample === "object" && devUrlSample.link && devUrlSample.link.match(/workspace=(\d+)/);
  const tpl = {
    accountUid: cfg.publish.accountUid || (typeof pick("accountUid") === "string" ? pick("accountUid") : ""),
    workspaceId: wsIdGuess,
    consoleWorkspace: cfg.publish.consoleWorkspace || (wsMatch ? wsMatch[1] : ""),
    provider: cfg.publish.provider,
    creditPack: pick("creditPack"),
    paidPack: pick("paidPack"),
    options: {
      sourceType: (pubFields.sourceType && pubFields.sourceType.options || []).map(o => o.name),
      publishStatus: (pubFields.publishStatus && pubFields.publishStatus.options || []).map(o => o.name),
      modelSelect: (pubFields.modelSelect && pubFields.modelSelect.options || []).map(o => o.name),
      placement: (pubFields.placement && pubFields.placement.options || []).map(o => o.name),
      category: (pubFields.category && pubFields.category.options || []).map(o => o.name),
      toolAbilities: (pubFields.toolAbilities && pubFields.toolAbilities.options || []).map(o => o.name),
      builtinTools: (pubFields.builtinTools && pubFields.builtinTools.options || []).map(o => o.name)
    }
  };
  L.writeJson(path.join(W, "publish_template.json"), tpl);
  L.writeJson(path.join(W, "context.json"), { baseId, taskTableId, publishTableId, taskFields, publishFields: pubFields, baseUrl: L.bailianBaseUrl(cfg) });
  log(`模板值：accountUid=${tpl.accountUid || "(未取到，请填 publish.accountUid)"} workspace=${tpl.workspaceId || "(未取到)"} consoleWorkspace=${tpl.consoleWorkspace || "(未取到)"}`);
  log(`\n✔ 完成，产物在 ${W}`);
})();
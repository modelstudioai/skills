#!/usr/bin/env node
/**
 * pipeline.js — 主流程：建 Agent → 跑真实测试会话 → 回填上架表
 *
 * 建/测托管 Agent 的底层是 `bl managed-agent`（百炼托管 Agent IaC）。
 * 命令细节、参数含义与安全闸门（--yes/apply/删除先预览再确认）**详细请参考外部 skill `bailian-managed-agent`**
 * （安装 bl CLI 时经 `bl skill init` 一并安装）；本文件只管“按表格批量 + 幂等 + 回填”。
 *
 *   node scripts/pipeline.js run [--limit N] [--offset M] [--only a,b] [--fresh] [--dry-run] [--no-write]
 *   node scripts/pipeline.js recover     # 中断后：从百炼 API 捞回已完成会话的证据，避免重跑（省费用）
 *   node scripts/pipeline.js costs       # 用会话最终用量校正表内「成本测算（元）」
 *   node scripts/pipeline.js cleanup     # 清理 agents.yaml 中未落地的声明（失败重试残留）
 *   node scripts/pipeline.js status      # 查看进度
 *
 * 幂等性：已成功创建+测试过的 slug 记在 work/run_state.json，重跑会复用结果、不重复建 agent；
 *        已回填过的 slug 记在 work/written.json，不会重复写行。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");
const U = require("./upload_skill_api.js");

const argv = process.argv.slice(2);
const cmd = argv[0] || "status";
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const has = (k) => argv.includes(k);
const log = (...a) => console.log(...a);

const stateFile = (W) => path.join(W, "run_state.json");
const writtenFile = (W) => path.join(W, "written.json");

// ---------- 通用：从 state 里按"标题规范化"找回已建 agent ----------
function loadAgentIndex(cfg) {
  const st = L.readJson(path.join(cfg.projectDir, "agents.state.json"), { resources: [] });
  const byKey = {};
  for (const r of st.resources || []) if (r.address && r.address.type === "agent") byKey[r.address.name] = r.remote_id;
  return byKey;
}
const normKey = (s) => String(s).toLowerCase().replace(/\s+/g, "-");
function findAgent(byKey, title) {
  const hit = [title, normKey(title), ...Object.keys(byKey).filter(k => k === normKey(title) || k.startsWith(normKey(title) + "-"))].find(k => byKey[k]);
  return hit ? { key: hit, id: byKey[hit] } : null;
}

// ---------- 用例 → 快速开始示例 ----------
const BAD_LABEL = /^(典型任务|流程说明|质量检查|功能介绍|使用说明|能力演示|示例任务)$|典型任务|流程说明|质量检查/;
const caseLabel = (c) => {
  const seg = (String(c).split(/[，。；：、!？,.;:]/)[0] || String(c)).trim();
  return Array.from(seg).length > 12 ? Array.from(seg).slice(0, 12).join("") + "…" : seg;
};
/**
 * 示例提问 = 3~5 条**具体、可直接发送**的提问（含明确对象与诉求），场景互不重叠，不超出 Skill 能力边界。
 * ① Skill 自带用例 ≥3 条：直接引用原文作为 prompt。
 * ② 不足 3 条且 publish.quickExamples.auto：依能力描述**拟定**（禁用泛化分类式条目），已有用例一并保留。
 * ③ 拟定失败：仅使用已有用例，不编造，备注标注待补。
 */
function buildPrompts(m, cfg) {
  const qcfg = cfg.publish.quickExamples || {};
  const cases = (m.cases || []).map(c => String(c || "").replace(/\s+/g, " ").trim()).filter(c => c && !BAD_LABEL.test(c));
  const toPrompt = (c) => ({ icon: "", name: caseLabel(c), prompt: c });
  if (cases.length >= 3) {
    const use = cases.slice(0, 5);
    return { prompts: use.map(toPrompt), source: `取自 Skill 用例 ${use.length} 条`, realCases: use.length, needMore: false, drafted: 0 };
  }
  const want = Math.max(3, Math.min(5, Number(qcfg.count) || 4));
  let drafted = [];
  if (qcfg.auto !== false) drafted = draftQuestions(cfg, m, cases, want - cases.length).filter(c => !BAD_LABEL.test(c));
  const merged = [];
  for (const c of [...cases, ...drafted]) if (!merged.includes(c)) merged.push(c);
  const use = merged.slice(0, 5);
  const src = drafted.length
    ? `Skill 用例 ${cases.length} 条 + 依能力描述拟定 ${drafted.length} 条`
    : `仅 ${cases.length} 条用例（要求 3~5 条），未编造，需人工补齐`;
  return { prompts: use.map(toPrompt), source: src, realCases: cases.length, needMore: use.length < 3, drafted: drafted.length };
}

/** 依能力描述拟定 n 条示例提问（文本模型） */
function draftQuestions(cfg, m, known, n) {
  try {
    const Zh = require("./zh_text.js");
    const qcfg = cfg.publish.quickExamples || {};
    const sys = [
      "你是上架文案编辑。给定 Skill 的名称与能力描述，为该 Skill 拟定用户在真实场景下会提出的问题。",
      "规则：",
      "1) 每条为一个具体、可直接发送的中文提问，含明确对象与诉求（如“帮我…”“这份…你帮我…”“…怎么处理”）。",
      "2) 严格限定在该 Skill 的能力边界内：不夸大、不提及其不具备的能力；不确定的细节不写。",
      "3) 禁用泛化分类式表述：不得出现“典型任务”“流程说明”“质量检查”“功能介绍”等词。",
      "4) 各条场景互不重叠（不同输入物或不同诉求），不得同句式套用。",
      "5) 只输出 JSON：{\"items\":[{\"name\":\"≤12字短标签\",\"prompt\":\"问题原文\"}]}"
    ].join("\n");
    const out = Zh.runChat(cfg, [
      { role: "system", content: sys },
      { role: "user", content: JSON.stringify({ Skill名称: m.title, 能力描述: m.desc || "", 已有用例: known }) }
    ], { model: qcfg.model || "qwen3.8-max", temperature: 0.5, maxTokens: 1200, tmpName: "_qs_msgs.json" });
    const items = (out && out.items) || [];
    return items.map(it => String((it && (it.prompt || it.name)) || "").trim()).filter(Boolean).slice(0, Math.max(1, n));
  } catch (e) {
    log("    ⚠️ 示例提问拟定失败（" + String(e.message || e).slice(0, 80) + "），仅使用已有用例");
    return [];
  }
}
const sleep = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
const costOf = (u) => ((u.input_tokens * 12 + u.output_tokens * 36) / 1e6).toFixed(2);

// ---------- CLI 调用：建 agent / 跑会话 ----------
// ---------- skill 参数组装 ----------
const skillListOf = (m) => (m.skills && m.skills.length) ? m.skills : [{ slug: m.slug, mode: m.mode, skillId: m.skillId, skillDir: m.skillDir, remoteName: m.remoteName, internalName: m.internalName }];
const isOfficial = (sk) => sk.mode === "official";
const relDir = (cfg, sk) => path.relative(cfg.projectDir, sk.skillDir || path.join(cfg.workDir, "patched", sk.slug)).split(path.sep).join("/");
/** 一个 Agent 的 skill 是否混了官方与自定义（"upload" 视作自定义） */
function isMixed(m) {
  const list = skillListOf(m).filter(sk => sk.mode !== "skip");
  return new Set(list.map(sk => (isOfficial(sk) ? "official" : "custom"))).size > 1;
}
/**
 * 组装 agent create 的 skill 参数。
 * 约束（bailian-managed-agent）：--type 作用于**同一条命令里的所有 --skill**，
 * 所以混合类型不能只靠 --skill：官方用 --skill <id> --type official，自定义改用 --skill-dir
 * （--skill-dir 始终按 custom 声明，且 --type 不作用于它）。
 */
function skillArgs(cfg, list) {
  const args = [];
  const usable = list.filter(sk => sk.mode !== "skip");
  if (!usable.length) return args;
  const mixed = new Set(usable.map(sk => (isOfficial(sk) ? "official" : "custom"))).size > 1;
  if (!mixed) {
    for (const sk of usable) args.push("--skill", sk.skillId);
    if (usable.some(isOfficial)) args.push("--type", "official");
    return args;
  }
  for (const sk of usable.filter(isOfficial)) args.push("--skill", sk.skillId);
  if (usable.some(isOfficial)) args.push("--type", "official");
  for (const sk of usable.filter(sk => !isOfficial(sk))) args.push("--skill-dir", relDir(cfg, sk));
  return args;
}
/** 构造 agent create 的完整参数（argv 预览与真实执行共用同一份逻辑） */
function agentCreateArgs(cfg, m, tools, previewOnly = false) {
  const args = ["managed-agent", "agent", "create", "--name", m.title, "--model", cfg.bailian.model,
    "--description", m.desc || m.title, "--instructions", `./instructions/${m.slug}.md`];
  for (const a of skillArgs(cfg, skillListOf(m))) args.push(a);
  for (const t of tools) args.push("--tool", t);
  if (!previewOnly) args.push("--yes");     // 预览（scoped plan）时绝不带 --yes
  return args;
}
function createAgent(cfg, m, tools, previewOnly = false) {
  const args = agentCreateArgs(cfg, m, tools, previewOnly);
  let lastErr = null;
  for (let i = 0; i < 3; i++) {
    try {
      if (i) { log(`    ↻ 重试创建 (${i + 1}/3)`); sleep(10000); }
      return L.bl(cfg, args);
    } catch (e) { lastErr = e; }
  }
  throw lastErr;
}

async function runOne(cfg, m, envName, tools) {
  const rec = { slug: m.slug, title: m.title, mode: m.mode, skillId: m.skillId, skillVersion: m.skillVersion, remoteName: m.remoteName, internalName: m.internalName };
  // 1) agent（幂等）
  let byKey = loadAgentIndex(cfg);
  let found = findAgent(byKey, m.title);
  const beforeIds = new Set(Object.values(byKey));
  if (!found) {
    const skillList0 = skillListOf(m);
    rec.uploadedSkills = [];
    const mixedTypes = isMixed(m);       // 混合类型：自定义走 --skill-dir 由 CLI 上传
    if (mixedTypes) { log("    ℹ️ 检测到官方+自定义混合挂载：自定义 skill 由 CLI 经 --skill-dir 上传（--type 为全局参数）"); }
    for (const sk of skillList0) {
      if (mixedTypes) break;             // 跳过预上传：预上传过就会触发 create-only 冲突
      if (sk.mode !== "upload") continue;
      const up = await U.ensureSkill(cfg, path.join(cfg.workDir, "patched", sk.slug));
      sk.mode = "custom"; sk.skillId = up.id; sk.skillVersion = up.version; sk.remoteName = up.name;
      m.note = (m.note ? m.note + " " : "") + (up.adopted ? `技能 ${up.name} 已存在，复用（${up.id}）` : `技能 ${up.name} 经 API 直传创建（${up.id}）`);
      rec.uploadedSkills.push({ slug: sk.slug, id: up.id, name: up.name, adopted: up.adopted });
    }
    if (m.skills && m.skills.length) { m.mode = m.skills[0].mode; m.skillId = m.skills[0].skillId; m.skillVersion = m.skills[0].skillVersion; m.remoteName = m.skills[0].remoteName; }
    createAgent(cfg, m, tools);
    byKey = loadAgentIndex(cfg);
    const newKey = Object.keys(byKey).find(k => !beforeIds.has(byKey[k]));
    found = newKey ? { key: newKey, id: byKey[newKey] } : findAgent(byKey, m.title);
    if (!found) throw new Error("创建后未能在 state 中定位新 agent");
  }
  rec.agentKey = found.key; rec.agentId = found.id;
  // 读回远端真实绑定：skill id + **实际绑定版本**（≠ catalog 的 latest_version）
  try {
    const ga = L.getAgent(cfg, rec.agentId);
    rec.boundSkills = ga.skills;
    rec.agentVersion = ga.version;
  } catch { /* 读不到就退回本地推断 */ }

  // 2) 真实测试会话（保留 skill 场景的最短提示，控制成本）
  const tp = (m.cases && m.cases[0])
    ? `请用「${m.title}」完成这个任务，先读取该 Skill 的 SKILL.md 再执行：${m.cases[0]}`
    : `请用「${m.title}」完成一个典型任务：${m.desc || m.title}`;
    let runOut = null;
    try {
      // --output json 返回 { session_id, provider, agent, events }：直接读取 session_id，
      // 不必再用 /sessions?agent_id= 反查（那是竞态来源）
      runOut = L.bl(cfg, ["managed-agent", "session", "run", "--agent", found.key, "--environment", envName,
        "--prompt", tp, "--no-stream", "--output", "json"], { timeout: 900000 });
    } catch (e) {
      rec.runError = (String(e.stdout || "") + String(e.stderr || "")).replace(/\s+/g, " ").slice(-200);
    }
    try {
      const env0 = JSON.parse(runOut);
      if (env0 && env0.session_id) { rec.sessionId = env0.session_id; rec.sessionFromRun = true; }
      if (env0 && Array.isArray(env0.events)) rec.runEvents = env0.events;
    } catch { /* 非 JSON 输出：走下面的反查 */ }

  // 3) 从 API 读回会话证据
  let s = null, raw = null;
  if (rec.sessionId) {                                   // 已有 session_id 时直接读取（无需竞态重试）
    raw = await L.api(cfg, "GET", `/sessions/${rec.sessionId}`);
    s = (raw.json && (raw.json.data || raw.json)) || null;
  }
  for (let i = 0; i < 4 && !s; i++) {                     // 兜底：按 agent 反查最近会话
    if (i) await new Promise(r => setTimeout(r, 5000));
    raw = await L.api(cfg, "GET", `/sessions?agent_id=${rec.agentId}&limit=5`);
    s = (raw.json && raw.json.data || [])[0] || null;
  }
  if (!s) throw new Error("未找到测试会话：" + JSON.stringify(raw && raw.json).slice(0, 200));
  rec.sessionId = s.id; rec.status = s.status; rec.stopReason = s.stop_reason; rec.usage = s.usage || { input_tokens: 0, output_tokens: 0 }; rec.stats = s.stats;
  rec.cost = costOf(rec.usage);
  let evs = [];
  try {
    // 官方命令，--all 翻完所有页（REST 固定 limit=200 可能截断长会话）
    const ej = JSON.parse(L.bl(cfg, ["managed-agent", "session", "event", "list", "--session-id", s.id, "--all", "--output", "json"], { timeout: 180000 }));
    evs = ej.data || ej.events || [];
  } catch {
    const ev = await L.api(cfg, "GET", `/sessions/${s.id}/events?limit=200`);
    evs = (ev.json && ev.json.data) || [];
  }
  rec.toolCalls = evs.filter(e => e.type === "tool_call").length;
  rec.skillTouched = /skills\//.test(JSON.stringify(evs));
  rec.assistantText = evs.filter(e => e.type === "message" && e.role === "assistant")
    .flatMap(e => (e.content || []).map(c => c.text || "")).join(" ").replace(/\s+/g, " ").slice(0, 240);
  rec.sessionPass = rec.status === "idle" && (rec.stopReason || {}).type === "end_turn" && rec.usage.output_tokens > 0;
  rec.ok = true;
  return rec;
}

// ---------- 行构建（按用户表的字段名自动匹配） ----------
function buildCells(cfg, m, rec, ctx, tpl) {
  // instructions 文件：manifest 里带 instrFile 就用它；缺失/被移走时回退到
  // projectDir/instructions/<slug>.md，再不行给出可读占位文本（不抛难懂的 fs 错）
  const readInstr = () => {
    const cands = [m.instrFile, path.join(cfg.projectDir, "instructions", `${m.slug}.md`)].filter(Boolean);
    for (const f of cands) { try { if (fs.existsSync(f)) return fs.readFileSync(f, "utf8"); } catch { /* 下一个 */ } }
    return `（未找到 instructions 文件：${cands.join(" / ")}）`;
  };
  const F = ctx.publishFields, hasF = (k) => !!F[k];
  const devBase = "https://bailian.console.aliyun.com/cn-beijing/managed-agent/agents";
  const devUrl = `${devBase}/${rec.agentId}${tpl.consoleWorkspace ? `?workspace=${tpl.consoleWorkspace}&version=1` : "?version=1"}`;
  const { prompts, source, needMore, realCases, drafted } = buildPrompts(m, cfg);
  const measuredCost = rec.cost || costOf(rec.usage || { input_tokens: 0, output_tokens: 0 });  // 兜底：恢复/播种的数据可能没有 cost
  const skillList = (m.skills && m.skills.length) ? m.skills : [{ slug: m.slug, remoteName: m.remoteName, internalName: m.internalName, skillVersion: m.skillVersion }];
  // 关联Skill 写"实际绑定的版本"：远端 agent 记录的是最新 active 版本，
  // 可能 ≠ catalog 的 latest_version（实测：catalog 1.3/checking，实际绑 1.2）
  const boundFor = (sk) => {
    const bs = rec.boundSkills;
    if (!bs || !bs.length) return null;
    const wantType = isOfficial(sk) ? "official" : "custom";
    const sameType = skillList.filter(x => (isOfficial(x) ? "official" : "custom") === wantType);
    const sameBound = bs.filter(x => x.type === wantType);
    const idx = sameType.indexOf(sk);
    return idx >= 0 ? (sameBound[idx] || null) : null;
  };
  const skillLabels = skillList.map(sk => {
    const b = boundFor(sk);
    return `${sk.remoteName || sk.internalName || sk.slug}@${(b && b.version) || sk.skillVersion || "1.0"}`;
  });
  const notes = [
    `skill 来源（${skillList.length} 个）：` + skillList.map(sk => sk.mode === "official"
      ? `${sk.remoteName || sk.slug} = 官方平台技能(id=${sk.skillId} v=${sk.skillVersion})`
      : sk.mode === "custom"
        ? `${sk.remoteName || sk.slug} = 工作空间已有自定义技能(id=${sk.skillId} v=${sk.skillVersion})`
        : `${sk.internalName || sk.slug} = 新建自定义技能(由任务表压缩包上传 v=${sk.skillVersion || "1.0"})`).join("；"),
    `模型：${cfg.bailian.model}`,
    (rec.boundSkills && rec.boundSkills.length ? `挂载校验：远端已确认挂载 ${rec.boundSkills.length} 个 skill（版本 ${rec.boundSkills.map(b => b.version || "?").join("/")}，为最新 active 版本）` : null),
    `测试：session ${rec.sessionId}（status=${rec.status}, stop_reason=${(rec.stopReason || {}).type}${rec.stats ? ", " + Math.round(rec.stats.active_seconds) + "s" : ""}）` +
    (rec.skillTouched ? `，已触发 ${rec.toolCalls} 次工具调用并读取 skill 文件，运行正常` : `，会话正常结束但未观察到读取 skill 文件，建议人工复核`),
    `成本测算按该次测试会话 token 计（输入 12 元/百万、输出 36 元/百万）：(入力 ${rec.usage.input_tokens} × 12 + 出力 ${rec.usage.output_tokens} × 36) / 1e6 = ¥${measuredCost}，实际以账单为准`,
    `示例提问：${source}${needMore ? "（⚠️ 少于 3 条，需人工补齐）" : ""}，建议人工润色`,
    (cfg.publish.effectDemo.mode === "report" || cfg.publish.effectDemo.mode === "report+screenshot")
      ? `效果演示列：回填本次真实测试会话报告（${(cfg.publish.effectDemo.formats || ["md"]).join("/")}，由 session_report.js 导出并上传）`
      : cfg.publish.effectDemo.mode === "screenshot" ? "效果演示列：回填会话截图（需环境具备截图能力）"
        : cfg.publish.effectDemo.mode === "user" ? "效果演示列：按用户决定由用户提供" : "效果演示列：按用户决定不回填",
    "介绍轮播图效果列：由本流程按该 Agent 的能力生成并回填（design 动态提示词 → 出图 → 附件列），同时写入「轮播图N描述」",
    cfg.publish.imageFields === "user" ? "图片素材列（选中/半选中/未选中卡图、介绍轮播图 url 列、轮播图intros）本次未回填：按用户决定由用户自行上传"
      : cfg.publish.imageFields === "agent" ? "图片素材列（卡图、轮播图 url 列）：由 agent 生图后回填（未生成时视为待补）"
        : "图片素材列（卡图、轮播图 url 列）按用户决定不回填",
    (cfg.publish.avatar || {}).enabled !== false
      ? "头像列：按该 Agent 的能力生成 1 张方图并回填（图内不出现文字；表里没有该列则跳过）"
      : "头像列：按配置未生成（publish.avatar.enabled=false）",
    m.note ? `处理备注：${m.note.trim()}` : null
  ].filter(Boolean).join("\n");

  const category = (cfg.publish.genericCategoryMap || {})[m.slug] || (cfg.publish.categoryMap || {})[m.category] || "";
  // 文本字段统一转字符串（真实 agent 版本可能是数字 5）
  const pickText = (v) => (v === undefined || v === null || v === "" ? null : String(v));
  const pickOption = (list, want) => {
    if (want === undefined || want === null || want === "") return null;      // 空值不猜、不回落首项
    if (!list || !list.length) return want;
    if (list.includes(want)) return want;
    return list.find(x => String(x).includes(String(want).replace(/（.*/, ""))) || null;
  };

  const cells = {};
  const set = (k, v) => { if (hasF(k) && v !== undefined && v !== null && v !== "") cells[F[k].id] = v; };
  set("title", m.title);
  set("skills", skillLabels);
  set("version", pickText(String(rec.agentVersion || cfg.publish.version || "1.0")));
  set("sourceType", pickOption(tpl.options.sourceType, cfg.publish.sourceType));
  set("publishStatus", pickOption(tpl.options.publishStatus, cfg.publish.status));
  set("workspace", tpl.workspaceId);
  set("devUrl", { link: devUrl, text: devUrl });
  set("agentId", rec.agentId);
  set("accountUid", tpl.accountUid);
  set("provider", cfg.publish.provider);
  set("systemPrompt", { markdown: readInstr() });
  {
    // 「描述」列限长（publish.descMaxChars，0=不限）：超长自动精简
    const maxC = Number(cfg.publish.descMaxChars || 0);
    let d = String(m.desc || m.title || "").replace(/\s*\n+\s*/g, " ").trim();
    if (maxC > 0 && Array.from(d).length > maxC) {
      try {
        const Zh2 = require("./zh_text.js");
        const out = Zh2.rewrite(cfg, { d }, "把字段 d 精简到 " + maxC + " 个字符以内：保留“做什么+输出什么”，不新增能力、不写营销话术，单行、纯中文。只输出 JSON {d:\"...\"}");
        if (out && typeof out.d === "string" && Array.from(out.d).length <= maxC) { d = out.d.trim(); log("    ℹ️ 描述超长，已自动精简到 " + Array.from(d).length + " 字"); }
        else log("    ⚠️ 描述精简后仍超长，保留原文待人工处理");
      } catch (e) { log("    ⚠️ 描述精简失败：" + String(e.message || e).slice(0, 100)); }
    }
    set("description", d);
  }
  set("toolAbilities", ["Managed Agent", "Skill"]);
  set("modelSelect", pickOption(tpl.options.modelSelect, cfg.publish.modelLabel));
  set("builtinTools", tpl.options.builtinTools && tpl.options.builtinTools.length ? cfg.bailian.tools.filter(t => tpl.options.builtinTools.includes(t)) : cfg.bailian.tools);
  set("category", pickOption(tpl.options.category, category));
  set("placement", pickOption(tpl.options.placement, cfg.publish.placement));
  // Quick Start / 快速开始ability_prompts 必须**纯中文**（英文文案统一换成等义中文，链接保留）
  if (drafted) log(`    ℹ️ 示例提问：Skill 用例仅 ${realCases} 条，已依能力描述拟定 ${drafted} 条`);
  if (needMore) log(`    ⚠️ 示例提问仅 ${prompts.length} 条（要求 3~5 条），已按已有内容写入、未使用泛化分类；请人工补齐`);
  let promptsZh = prompts;
  let quickStartMd = prompts.map((p, i) => `【场景${i + 1}】：${p.name}　【文本引导】：${p.prompt}`).join("\n\n");
  {
    const Zh = require("./zh_text.js");
    const zhOn = !cfg.publish.zhText || cfg.publish.zhText.enabled !== false;
    const rawDirty = Zh.hasEnglish(quickStartMd) || prompts.some(p => Zh.hasEnglish(p.name) || Zh.hasEnglish(p.prompt));
    const dirty = zhOn && rawDirty;
    if (rawDirty && !zhOn) log("    ⚠️ Quick Start 含英文——违反规则「快速开始案例必须中文」：开启 publish.zhText.enabled=true 自动中文化，或手工改用等义中文（node scripts/zh_text.js scan/fix）");
    if (dirty) {
      try {
        const payload = { qs: quickStartMd };
        prompts.forEach((p, i) => { payload[`n${i}`] = p.name; payload[`p${i}`] = p.prompt; });
        const fixed = Zh.rewrite(cfg, payload, (cfg.publish.zhText && cfg.publish.zhText.model) || cfg.publish.carousel.designModel || "qwen3.8-max");
        quickStartMd = fixed.qs || quickStartMd;
        promptsZh = prompts.map((p, i) => ({ ...p, name: fixed[`n${i}`] || p.name, prompt: fixed[`p${i}`] || p.prompt }));
        log("    ℹ️ Quick Start 含英文，已自动中文化");
      } catch (e) {
        log("    ⚠️ Quick Start 中文化失败：" + String(e.message || e).slice(0, 120));
      }
      if (Zh.hasEnglish(quickStartMd)) log("    ⚠️ 中文化后仍含英文，建议人工复核（node scripts/zh_text.js scan）");
    }
  }
  if (promptsZh.length === 0) {
    // 无真实用例：不写空值（避免覆盖表内已有内容）；仅在备注中标注待补
    log("    ℹ️ 无真实用例，跳过 Quick Start / ability_prompts 两列（避免空值覆盖已有内容），已在备注标待补");
  } else {
    set("abilityPrompts", JSON.stringify(promptsZh, null, 2));
    set("quickStart", { markdown: quickStartMd });
  }
  if (tpl.creditPack) set("creditPack", typeof tpl.creditPack === "string" ? tpl.creditPack : JSON.stringify(tpl.creditPack, null, 2));
  if (tpl.paidPack) set("paidPack", typeof tpl.paidPack === "string" ? tpl.paidPack : JSON.stringify(tpl.paidPack));
  set("metadata", JSON.stringify({ version: cfg.publish.version, type: cfg.publish.sourceType, provider: cfg.publish.provider, contact_url: "", card_unactive_text: m.title, ability_prompts: prompts }, null, 2));
  set("notes", notes);
  set("cost", measuredCost);
  set("playground", { link: "https://agent.console.aliyun.com/playground?agent-playground_v=0.0.46", text: "https://agent.console.aliyun.com/playground?agent-playground_v=0.0.46" });
  return cells;
}

// ---------- 子命令 ----------
async function cmdRun(cfg) {
  const W = cfg.workDir;
  const manifest = (L.readJson(path.join(W, "manifest.json")) || []).filter(m => !m.skip);
  if (!manifest.length) throw new Error("manifest.json 为空，请先 node scripts/prepare.js");
  const ctx = L.readJson(path.join(W, "context.json"));
  const tpl = L.readJson(path.join(W, "publish_template.json"));
  const st = L.readJson(stateFile(W), {});
  const written = L.readJson(writtenFile(W), {});
  const dry = has("--dry-run"), noWrite = has("--no-write"), fresh = has("--fresh");
  // 闸门：仅「图片素材列（卡图 / 介绍轮播图 url 列 / 轮播图intros）」需要先问用户一次；
  // 「效果演示」与「介绍轮播图（附件列）」都是**默认自动**，不在询问范围内。
  if (!dry && !noWrite && !cfg.publish.imageFieldsAsked) {
    throw new Error(`回填前需先向用户确认一次「图片素材列（选中/半选中/未选中卡图 / 介绍轮播图 url 列 / 轮播图intros）由谁提供」，
然后在 pipeline.config.json 里写：
  publish.imageFieldsAsked = true     // 标记"已问过"
  publish.imageFields      = "user"   // 用户自己上传（默认；脚本跳过该列并在「上架备注」写待补）
                           = "agent"  // 由 agent 用 AI 生图生成后回填
                           = "skip"   // 明确不回填

以下两项**不需要问**，默认就会做：
  · 「效果演示」列 → 回填真实会话报告（md）
  · 「介绍轮播图1/2/3效果」附件列 → 按每个 Agent 的能力生成轮播图（关掉它：publish.carousel.enabled=false）
仅预览可用 --dry-run / --no-write。`);
  }

  const only = arg("--only");
  const cfgBatch = (cfg.run && cfg.run.batchSize) || 5;
  const limit = Number(arg("--limit", 0)) || (manifest.length > cfgBatch ? cfgBatch : 0);
  const offset = Number(arg("--offset", 0)) || 0;

  let list = manifest;
  if (only) { const s = new Set(only.split(",").map(x => x.trim())); list = list.filter(m => s.has(m.slug)); }
  if (offset) list = list.slice(offset);
  if (limit) list = list.slice(0, limit);

  let previewed = false;
  let envName = (L.readJson(path.join(W, "env.json"), {}) || {}).name || cfg.bailian.environment;
  if (!envName) { const e = await L.ensureEnvironment(cfg); envName = e.name; L.writeJson(path.join(W, "env.json"), { name: e.name, id: e.id }); }
  const tools = cfg.bailian.tools;
  const results = [];
  let failed = 0;

  for (const m of list) {
    if (dry) { log(`(dry-run) ${m.slug} → 绑定 ${skillListOf(m).map(sk => sk.mode + ":" + (sk.remoteName || sk.internalName || sk.slug)).join(" + ")} / 模型 ${cfg.bailian.model} / 环境 ${envName}`); continue; }
    if (!previewed && cfg.run.previewFirst !== false) {
      // 安全闸门对齐 bailian-managed-agent：正式创建前，先把 CLI 的 scoped plan 打给用户看
      //（不带 --yes → 只预览、不写 YAML、不创建任何远端资源）
      // 注意：自定义 skill 须先上传（upload 模式此时尚无 skill id），该情况跳过并说明。
      const needUpload = skillListOf(m).filter(sk => sk.mode === "upload");
      if (needUpload.length && !isMixed(m)) {
        log(`  ℹ️ 首个 Agent 含待上传的自定义 skill（${needUpload.map(sk => sk.slug).join(", ")}），跳过预览；上传后的真实命令可用 pipeline.js argv 核对`);
      } else {
        previewed = true;
        try {
          const pv = createAgent(cfg, m, tools, true);
          log("  ── 首个 Agent 的 scoped plan 预览（不含 --yes，未创建任何资源）──");
          for (const line of String(pv).split("\n").filter(Boolean).slice(0, 8)) log("    " + line.trim());
          log("  ─────────────────────────────────────────────");
        } catch (e) {
          log("  ⚠️ 预览失败（不阻塞）：" + (String(e.stdout || "") + String(e.message || "")).replace(/\s+/g, " ").slice(0, 200));
        }
      }
    }
    try {
      const rec = await runOne(cfg, m, envName, tools);
      st[m.slug] = rec;
      L.writeJson(stateFile(W), st);
      results.push(rec);
      log(`${rec.sessionPass ? "✅" : "⚠️"} ${m.slug.padEnd(32)} ${rec.agentId} sess=${rec.sessionId} tools=${rec.toolCalls} skill=${rec.skillTouched ? "Y" : "N"} ¥${rec.cost}`);
    } catch (e) {
      failed++;
      st[m.slug] = { slug: m.slug, ok: false, error: String(e.message || e).slice(0, 300) };
      L.writeJson(stateFile(W), st);
      log(`❌ ${m.slug.padEnd(32)} ${String(e.message || e).slice(0, 160)}`);
    }
  }

  // 回填
  const rows = [];
  for (const rec of results) {
    if (!rec || !rec.ok) continue;
    if (written[rec.slug]) { log(`   (已回填过，跳过写行) ${rec.slug}`); continue; }
    const m = manifest.find(x => x.slug === rec.slug);
    if (!m) continue;
    rows.push({ slug: rec.slug, cells: buildCells(cfg, m, rec, ctx, tpl) });
  }
  log(`\n可回填行数：${rows.length}`);
  if (!dry && !noWrite && rows.length) {
    const res = L.dt.createRecords(cfg, ctx.baseId, ctx.publishTableId, rows.map(r => ({ cells: r.cells })));
    rows.forEach((r, i) => written[r.slug] = res.newRecordIds[i]);
    L.writeJson(writtenFile(W), written);
    log(`回填完成：新增 ${res.newRecordIds.length} 行（分 ${res.chunks} 次写入）`);

    // 效果演示列：默认回填本次真实会话报告（导出 md/json → 作为附件上传）
    const demoMode = (cfg.publish.effectDemo && cfg.publish.effectDemo.mode) || "report";
    if (/report/.test(demoMode)) {
      const slugs = rows.map(r => r.slug);
      const R = path.join(__dirname, "session_report.js");
      try {
        L.run(process.execPath, [R, "build", "--only", slugs.join(","), "--formats", (cfg.publish.effectDemo.formats || ["md"]).join(",")], { cwd: process.cwd(), stdio: "inherit" });
        L.run(process.execPath, [R, "attach", "--only", slugs.join(","), "--commit"], { cwd: process.cwd(), stdio: "inherit" });
      } catch (e) {
        log("⚠️ 效果演示列回填失败（表内已回填其它字段，可稍后单独重跑 session_report.js）：" + String(e.message || e).slice(0, 200));
      }
    } else if (demoMode === "screenshot") {
      log('ℹ️ 效果演示列配置为截图：请截图后用 `node scripts/session_report.js attach --file <png> --commit` 上传');
    }

    // 介绍轮播图：默认生成（design 动态写提示词 → 出图 → 回填附件列）
    const car = cfg.publish.carousel || {};
    if (car.enabled !== false && car.auto !== false && !has("--no-carousel")) {
      const demoSlugs = rows.map(r => r.slug);
      const C = path.join(__dirname, "carousel.js");
      const slides = car.slides || 3;
      log("");
      const par = car.parallel || 3;
      log(`ℹ️ 介绍轮播图：共 ${demoSlugs.length} 条 × ${slides} 张；**每条内部的 ${slides} 张并行**出图（并行度 ${par}，模型 ${car.model || "qwen-image-3.0"}，按量计费，单张约 1~2 分钟，中断可续跑）`);

      try {
        L.run(process.execPath, [C, "design", "--only", demoSlugs.join(",")], { cwd: process.cwd(), stdio: "inherit" });
        for (const slug of demoSlugs) {   // 逐条处理：一条的 N 张并行出图
          L.run(process.execPath, [C, "gen", "--only", slug, "--parallel", String(par)], { cwd: process.cwd(), stdio: "inherit" });
        }
        L.run(process.execPath, [C, "attach", "--only", demoSlugs.join(","), "--commit"], { cwd: process.cwd(), stdio: "inherit" });
      } catch (e) {
        log("⚠️ 轮播图未全部完成（表内其它字段已回填）。续跑：node scripts/carousel.js gen --only <slug> --slide N 然后 attach --commit");
        log("   " + String(e.message || e).slice(0, 200));
      }
    } else if (car.enabled === false) {
      log("ℹ️ 介绍轮播图已按配置关闭（publish.carousel.enabled = false）");
    }

    // 头像：默认生成（1 张方图，形象贴合该 Agent，图内不要任何文字）
    const av = cfg.publish.avatar || {};
    if (av.enabled !== false && av.auto !== false && !has("--no-avatar")) {
      const slugs = rows.map(r => r.slug);
      const A = path.join(__dirname, "avatar.js");
      log("");
      log(`ℹ️ 头像：共 ${slugs.length} 条 × 1 张（模型 ${av.model || "qwen-image-3.0"}，${av.size || "1:1"}，图内不出文字，按量计费）`);
      try {
        L.run(process.execPath, [A, "design", "--only", slugs.join(",")], { cwd: process.cwd(), stdio: "inherit" });
        L.run(process.execPath, [A, "gen", "--only", slugs.join(",")], { cwd: process.cwd(), stdio: "inherit" });
        L.run(process.execPath, [A, "attach", "--only", slugs.join(","), "--commit"], { cwd: process.cwd(), stdio: "inherit" });
      } catch (e) {
        log("⚠️ 头像未全部完成（表内其它字段已回填）。续跑：node scripts/avatar.js gen --only <slug> 然后 attach --commit");
        log("   " + String(e.message || e).slice(0, 200));
      }
    } else if (av.enabled === false) {
      log("ℹ️ 头像已按配置关闭（publish.avatar.enabled = false）");
    }
  }
  if (failed) { try { L.run(process.execPath, [path.join(__dirname, "cleanup.js")], { cwd: process.cwd() }); } catch {} }
  const total = results.filter(Boolean).filter(r => r.ok).reduce((a, r) => a + Number(r.cost || 0), 0);
  log(`本轮成功 ${results.filter(r => r && r.ok).length}/${list.length}，本轮成本 ¥${total.toFixed(2)}，失败 ${failed}`);
}

async function cmdRecover(cfg) {
  const W = cfg.workDir;
  const manifest = (L.readJson(path.join(W, "manifest.json")) || []).filter(m => !m.skip);
  const st = L.readJson(stateFile(W), {});
  const byKey = loadAgentIndex(cfg);
  let n = 0;
  for (const m of manifest) {
    if (st[m.slug] && st[m.slug].sessionPass) continue;
    let agentId = (st[m.slug] && st[m.slug].agentId) || null;
    if (!agentId) { const f = findAgent(byKey, m.title); if (f) agentId = f.id; }
    if (!agentId) continue;
    const list = await L.api(cfg, "GET", `/sessions?agent_id=${agentId}&limit=5`);
    const s = ((list.json && list.json.data) || []).filter(x => x.usage && x.usage.output_tokens > 0)[0];
    if (!s) continue;
    const ev = await L.api(cfg, "GET", `/sessions/${s.id}/events?limit=200`);
    const evs = (ev.json && ev.json.data) || [];
    const rec = {
      slug: m.slug, title: m.title, ok: true, mode: m.mode, skillId: m.skillId, skillVersion: m.skillVersion,
      remoteName: m.remoteName, internalName: m.internalName, agentId, agentKey: "(recovered)", sessionId: s.id,
      status: s.status, stopReason: s.stop_reason, usage: s.usage, stats: s.stats,
      toolCalls: evs.filter(e => e.type === "tool_call").length, skillTouched: /skills\//.test(JSON.stringify(evs)),
      recovered: true
    };
    rec.cost = costOf(rec.usage);
    rec.sessionPass = rec.status === "idle" && (rec.stopReason || {}).type === "end_turn" && rec.usage.output_tokens > 0;
    st[m.slug] = rec; n++;
    log(`🩹 ${m.slug.padEnd(32)} ${agentId} sess=${s.id} ¥${rec.cost}`);
  }
  L.writeJson(stateFile(W), st);
  log(`恢复 ${n} 条（结果已并入 run_state.json，可继续 run 回填）`);
}

async function cmdCosts(cfg) {
  const W = cfg.workDir;
  const ctx = L.readJson(path.join(W, "context.json"));
  const st = L.readJson(stateFile(W), {});
  const written = L.readJson(writtenFile(W), {});
  const F = ctx.publishFields;
  const updates = [];
  let delta = 0;
  for (const [slug, rec] of Object.entries(st)) {
    if (!rec || !rec.agentId) continue;
    const list = await L.api(cfg, "GET", `/sessions?agent_id=${rec.agentId}&limit=5`);
    const s = ((list.json && list.json.data) || []).find(x => x.id === rec.sessionId) || ((list.json && list.json.data) || [])[0];
    if (!s || !s.usage) continue;
    const c = costOf(s.usage);
    rec.finalCost = c; rec.finalStatus = s.status; rec.finalStop = s.stop_reason;
    if (String(c) === String(rec.cost)) continue;
    delta += Number(c) - Number(rec.cost);
    rec.cost = c;
    if (written[slug] && F.cost) updates.push({ recordId: written[slug], cells: { [F.cost.id]: c } });
    log(`  ${slug}: → ¥${c} (${s.status}, in ${s.usage.input_tokens}, out ${s.usage.output_tokens})`);
  }
  L.writeJson(stateFile(W), st);
  if (updates.length) { const r = L.dt.updateRecords(cfg, ctx.baseId, ctx.publishTableId, updates); log(`校正 ${r.recordIds.length} 行`); }
  log(`成本差额 +¥${delta.toFixed(2)}`);
}

function cmdStatus(cfg) {
  const W = cfg.workDir;
  const manifest = (L.readJson(path.join(W, "manifest.json")) || []).filter(m => !m.skip);
  const st = L.readJson(stateFile(W), {});
  const written = L.readJson(writtenFile(W), {});
  const done = Object.values(st).filter(r => r && r.ok && r.sessionPass).length;
  const cost = Object.values(st).filter(r => r && r.cost).reduce((a, r) => a + Number(r.cost), 0);
  log(`manifest: ${manifest.length} 条 | 已建+已测: ${done} | 已回填: ${Object.keys(written).length} | 累计成本(状态文件) ¥${cost.toFixed(2)}`);
  const failed = Object.values(st).filter(r => r && r.ok === false);
  if (failed.length) log(`失败 ${failed.length} 条：` + failed.map(r => r.slug).join(", "));
  const rest = manifest.filter(m => !(st[m.slug] && st[m.slug].sessionPass));
  if (rest.length) log(`待处理 ${rest.length} 条：` + rest.slice(0, 20).map(m => m.slug).join(", ") + (rest.length > 20 ? " …" : ""));
}

/** cells: 预览将要写入上架表的单元格内容（不写任何东西，便于人工核对） */
/**
 * argv —— 只读：打印每条记录"将会执行"的 bl 命令（含 skill 参数、工具、instructions 路径）。
 * 用途：写表/建资源之前人工核对；也用于检查"混合类型"时 --skill / --skill-dir 的组装是否正确。
 */
function cmdArgv(cfg) {
  const W = cfg.workDir;
  const manifest = L.readJson(path.join(W, "manifest.json"), []) || [];
  const tools = cfg.bailian.tools || ["bash"];
  const only = arg("--only");
  const set = only ? new Set(String(only).split(",").map(x => x.trim())) : null;
  let n = 0;
  for (const m of manifest) {
    if (m.skip) continue;
    if (set && !(set.has(m.slug) || (m.skills || []).some(s => set.has(s.slug)))) continue;
    const list = skillListOf(m);
    const kinds = new Set(list.map(sk => (isOfficial(sk) ? "official" : "custom")));
    log(`### ${m.title}  (${list.length} 个 skill${kinds.size > 1 ? "，**混合类型**" : ""})`);
    log("  " + agentCreateArgs(cfg, m, tools, false).join(" "));
    log("");
    n++;
  }
  log(`共 ${n} 条。注意：--type 作用于同一命令内的所有 --skill；混合类型时自定义 skill 改用 --skill-dir。`);
}
function cmdCells(cfg) {
  const W = cfg.workDir;
  const manifest = (L.readJson(path.join(W, "manifest.json")) || []).filter(m => !m.skip);
  const ctx = L.readJson(path.join(W, "context.json"));
  const tpl = L.readJson(path.join(W, "publish_template.json"));
  const st = L.readJson(stateFile(W), {});
  const only = arg("--only");
  let list = manifest.filter(m => st[m.slug] && st[m.slug].ok);
  if (only) { const set = new Set(only.split(",").map(x => x.trim())); list = list.filter(m => set.has(m.slug)); }
  if (!list.length) { log("没有可预览的记录（run_state.json 里还没有成功结果）"); return; }
  const out = [];
  for (const m of list) out.push({ slug: m.slug, recordId: m.recordId, cells: buildCells(cfg, m, st[m.slug], ctx, tpl) });
  const nameOf = {}; for (const [k, v] of Object.entries(ctx.publishFields)) if (v) nameOf[v.id] = v.name;
  for (const o of out) {
    log(`
### ${o.slug}  (任务表记录 ${o.recordId})`);
    for (const [fid, val] of Object.entries(o.cells)) {
      const full = process.argv.includes("--full");
      const v = full ? (typeof val === "object" ? JSON.stringify(val) : String(val)) : (typeof val === "object" ? JSON.stringify(val).slice(0, 120) : String(val).slice(0, 120));
      log(`  ${(nameOf[fid] || fid).padEnd(34)} ${v}`);
    }
  }
  log(`
共 ${out.length} 条，字段数 ${Object.keys(out[0].cells).length}`);
}

(async () => {
  const cfg = L.loadConfig();
  if (cmd === "argv") cmdArgv(cfg);
  if (cmd === "cells") cmdCells(cfg);
  else if (cmd === "run") await cmdRun(cfg);
  else if (cmd === "recover") await cmdRecover(cfg);
  else if (cmd === "costs") await cmdCosts(cfg);
  else if (cmd === "cleanup") { L.run(process.execPath, [path.join(__dirname, "cleanup.js")], { cwd: process.cwd(), stdio: "inherit" }); }
  else cmdStatus(cfg);
})().catch(e => { console.error("\n❌ " + (e.message || e)); process.exit(1); });

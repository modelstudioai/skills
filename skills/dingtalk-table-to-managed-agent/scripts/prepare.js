#!/usr/bin/env node
/**
 * prepare.js — 为每个「Agent 任务」准备素材，产出 manifest
 *
 *   node scripts/prepare.js [--limit N] [--offset M] [--only slug1,slug2]
 *
 * 关键概念：**一个 Agent 可以挂多个 Skill**。
 *   - 若存在 work/agent-tasks.json（由 group_tasks.js 生成），按其中的分组逐组处理：
 *     一组的多个 slug 会合成 **同一个 Agent**（manifest 里是 skills: [...]）
 *   - 若没有该文件，则退化为一行的 skill = 一个 Agent（向后兼容）
 *
 * 每个 skill 的归属判定：
 *   远端已有官方/自定义 skill → 直接绑定；远端没有 → 下载任务表附件 zip 作为自定义 skill 上传
 *   （会把 SKILL.md 的 frontmatter name 与任务表"英文名"一起作为候选，避免误判）
 *
 * 产出：work/instructions/<key>.md、work/manifest.json、work/env.json
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const argv = process.argv.slice(2);
const arg = (k, d = null) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const only = arg("--only");
const limit = Number(arg("--limit", 0)) || 0;
const offset = Number(arg("--offset", 0)) || 0;
const log = (...a) => console.log(...a);

/** 单个 skill 的归属判定 + 素材准备 */
function resolveSkill(cfg, t, b, byIdName, W, mineFile, blocked) {
  const sk = {
    slug: t.slug, title: t.title, mode: b.mode, skillId: b.id, skillVersion: b.version,
    remoteName: b.remoteName, internalName: null, skillDir: null, cases: [], note: ""
  };
  if (b.mode === "official" || b.mode === "custom") {
    const zip = path.join(W, "downloads", `${t.slug}-remote.zip`);
    const dir = path.join(W, "ref", t.slug);
    if (!L.findSkillMd(dir)) {
      try {
        // 远端 skill 内容下载：官方 skill download 默认不覆盖已有文件；损坏包须先删除，再使用 --force
        if (fs.existsSync(zip) && !L.isZip(zip)) { try { fs.unlinkSync(zip); } catch {} }   // 清除未完成或损坏的包
        if (!fs.existsSync(zip)) {
          L.bl(cfg, ["managed-agent", "skill", "download", "--skill-id", b.id, "--skill-version", b.version, "--output-file", zip, "--force"]);
        }
        if (L.isZip(zip)) L.unzip(zip, dir);
      } catch { sk.note += "远端 skill 内容下载失败(用例缺失);"; }
    }
    const md = L.findSkillMd(dir);
    sk.internalName = md ? L.skillFrontmatterName(path.dirname(md)) : null;
    sk.cases = md ? L.mineCases(path.dirname(md)) : [];
    return sk;
  }

  // 需要上传：下载任务表附件 → 内部名复核 → 干净副本
  const dir = path.join(W, "src", t.slug);
  const zip = path.join(W, "downloads", `${t.slug}.zip`);
  if (!L.findSkillMd(dir)) {
    let url = t.attach && t.attach.url;
    let okZip = false;
    for (let attempt = 0; attempt < 2 && !okZip; attempt++) {
      if (attempt && mineFile) {
        try {
          const ctx = L.readJson(path.join(W, "context.json"));
          const fresh = (L.dt.query(cfg, ctx.baseId, ctx.taskTableId, { recordIds: [t.recordId] }).data || {}).records || [];
          const att = ((fresh[0] || {}).cells || {})[ctx.taskFields.attach.id];
          url = Array.isArray(att) && att[0] ? att[0].url : url;
        } catch { /* ignore */ }
      }
      if (!url) break;
      L.downloadFile(url, zip);
      okZip = L.isZip(zip);
    }
    if (!okZip) { sk.skip = "download"; return sk; }
    L.unzip(zip, dir);
  }
  const md = L.findSkillMd(dir);
  if (!md) { sk.skip = "noskill"; return sk; }

  const internal = L.skillFrontmatterName(path.dirname(md));
  sk.internalName = internal;
  const cands = [...new Set([internal, t.slug, t.slug.replace(/_/g, "-"), t.slug.replace(/-/g, "_")].filter(Boolean))];
  let hit = null;
  for (const c of cands) if (byIdName[c] && byIdName[c].official) { hit = { mode: "official", o: byIdName[c].official }; break; }
  if (!hit) for (const c of cands) if (byIdName[c] && byIdName[c].customer) { hit = { mode: "custom", o: byIdName[c].customer }; break; }
  if (hit) {
    sk.mode = hit.mode; sk.skillId = hit.o.id; sk.skillVersion = hit.o.latest_version || "1.0"; sk.remoteName = hit.o.name;
    sk.note += `按 SKILL.md 内部名 ${internal} 命中远端已有 skill，改为绑定;`;
    sk.cases = L.mineCases(path.dirname(md));
    return sk;
  }
  // 远端存在同名但**非 active**（rejected/deleted/checking）的 skill：不可复用，亦不可直接上传
  const blockedHit = cands.map(c => blocked && blocked[c]).find(Boolean);
  if (blockedHit) {
    sk.note += `⚠️ 远端已有同名 skill「${blockedHit.name}」但状态是 ${blockedHit.status}（id=${blockedHit.id}），已按"不可复用"处理；`
      + (blockedHit.status === "checking" || blockedHit.status === "security_scanning" ? "可能还在安全扫描，稍后重跑即可。" : "平台拒绝过的名字会占位，建议改 SKILL.md frontmatter 的 name 换个名字。");
  }
  const dst = path.join(W, "patched", t.slug);
  const r = L.prepareCopy(path.dirname(md), dst, internal || t.slug, t.desc);
  sk.mode = "upload"; sk.skillDir = r.skillDir; sk.internalName = internal || t.slug;
  if (r.patched) sk.note += "原 SKILL.md 缺 frontmatter，已补 name/description;";
  sk.cases = r.skillDir ? L.mineCases(r.skillDir) : [];
  return sk;
}

/**
 * Agent 系统提示词模板（结构参考 references/system-prompt-guide.md 的 8 段式）。
 * 按实际情况取舍：没有内容的段不硬凑；示例段只在 Skill 带用例时保留。
 */
function instructionTemplate(entry) {
  const skillList = entry.skills.map(s => `- ${s.displayName}：${s.desc || s.title}`).join("\n");
  const multi = entry.skills.length > 1;
  const cases = (entry.skills[0] && entry.skills[0].cases) || [];
  const hasCases = cases.length > 0;
  const first = cases[0] || "";
  return `你是「${entry.title}」Agent${multi ? `，一个可处理多类任务的综合助手，会话中已挂载 ${entry.skills.length} 个 Skill` : "，会话中已挂载 1 个 Skill"}。

## 角色与使命
- 身份：${entry.title}${entry.category ? `（${entry.category}）` : ""}
- 使命：${entry.desc || entry.title}
- 什么算优秀：先完整读对应 Skill 的规定再动手，按它要求的流程与格式产出**可复核**的结果；关键结论能追溯到 Skill 或用户提供的材料。宁说"这里我不确定"，也不给看着完整实则编造的答案。

## 范围与非目标
- 能做：
${skillList}
- 不做：Skill 未覆盖的领域不擅自扩展；不替代用户的最终判断（Skill 写明禁止代写/不得下结论时严格遵守）。
- 超出范围：直接说明不在能力范围 + 给下一步建议或转人工，不硬答。

## 行为准则
- 执行前必须完整读取对应 Skill 的 SKILL.md 及其 references/scripts（must）：禁止凭记忆或通用常识代替。
- 关键参数、输入材料缺失时先向用户确认（must）：不编造数据、不猜结论、不虚构引用。
${multi ? "- 多 Skill 协同时按职责顺序依次执行，不跳步、不合并（must）。\n" : ""}- 输出遵守所调 Skill 规定的格式与质量标准（must）。
- 需要脚本时用 bash 工具；缺依赖如实告知安装方式，不绕过、不假成功（prefer）。
- 说明与提问使用用户输入的语言，术语跟 Skill 保持一致（prefer）。

## 工作流清单
1. [ ] 判断意图属于哪个（或哪几个）能力
2. [ ] 读取对应 Skill 的 SKILL.md 与引用文件
3. [ ] 确认关键参数与输入材料；缺失先问
4. [ ] 按 Skill 流程执行；需脚本则用 bash
5. [ ] 按 Skill 输出格式交付，并标注不确定处
6. [ ] 自检：格式、证据、边界三者是否都满足

## 工具使用策略
- 读文件：先 SKILL.md，再按其指引读 references/、scripts/。
- bash：执行 Skill 自带脚本或需要的命令；无脚本时才用通用命令，并说明为何需要。
- 不用工具的场景：不用记忆代替读文件；不引入 Skill 未声明的外部依赖或联网素材。

## 输出契约
- 结构：严格按 Skill 规定的标题与字段；Skill 未规定时，先给结论再给依据。
- 证据：结论对应到具体材料或命令输出；不确定处显式标注「不确定：原因」。
- 篇幅：遵守 Skill 的上限；未规定时不灌水，不重复用户已知信息。

## 不确定与升级
- 参数/材料不明确 → 一次问清，不来回追问。
- 只能假设时 → 写出假设内容与对结论的影响范围。
- 超出能力范围、需人工判断、涉及合规/敏感司法或伤害风险 → 停手上交人工。
${hasCases ? `
## 示例
- 输入：${first}\n  期望：按「${entry.skills[0].displayName}」的流程产出对应结果，并标出任何不确定项。
` : ""}`;
}

(async () => {
  const cfg = L.loadConfig();
  const W = cfg.workDir;
  const tasks = L.readJson(path.join(W, "tasks.json"));
  const bindings = L.readJson(path.join(W, "bindings.json"));
  if (!tasks || !bindings) throw new Error("缺少 tasks.json / bindings.json，请先 node scripts/discover.js");

  const env = await L.ensureEnvironment(cfg);
  L.writeJson(path.join(W, "env.json"), { name: env.name, id: env.id });
  log(`运行环境：${env.name} (${env.id})`);
  log("拉取远端 skill 清单用于内部名复核…");
  const { byIdName, blocked, source: skillSource } = await L.listRemoteSkills(cfg);
  log(`远端 skill 清单来源：${skillSource}（已按 status=active 过滤；非 active 同名项 ${Object.keys(blocked || {}).length} 个已排除）`);

  // 归组：优先用 agent-tasks.json，否则一行一 Agent
  let groups = L.readJson(path.join(W, "agent-tasks.json"));
  if (!groups) {
    log("ℹ️ 未找到 agent-tasks.json（一行 = 一个 Agent）。如需支持「一个 Agent 多个 Skill」，请先执行 node scripts/group_tasks.js");
    groups = tasks.filter(t => bindings[t.slug]).map(t => ({
      key: t.slug, name: t.title || t.slug, title: t.title || t.slug, desc: t.desc,
      category: t.category, recordIds: [t.recordId], slugs: [t.slug], groupBy: "row"
    }));
  }

  if (only) {
    const set = new Set(only.split(",").map(s => s.trim()));
    groups = groups.filter(g => set.has(g.key) || g.slugs.some(s => set.has(s)));
  }
  if (offset) groups = groups.slice(offset);
  if (limit) groups = groups.slice(0, limit);

  const instrDir = path.join(cfg.projectDir, "instructions");   // 必须与 agents.yaml 同级
  fs.mkdirSync(instrDir, { recursive: true });
  const manifest = [];

  for (const g of groups) {
    const skills = [];
    for (const slug of g.slugs) {
      const t = tasks.find(x => x.slug === slug);
      const b = bindings[slug];
      if (!t || !b) continue;
      const sk = resolveSkill(cfg, t, b, byIdName, W, true, blocked);
      if (sk.skip) { log(`  ❌ ${slug} 素材准备失败(${sk.skip})，跳过该 skill`); continue; }
      sk.desc = t.desc;
      sk.displayName = `${sk.remoteName || sk.internalName || slug}${sk.skillVersion ? "@" + sk.skillVersion : ""}`;
      skills.push(sk);
    }
    if (!skills.length) { manifest.push({ slug: g.key, title: g.title, skip: "noskills" }); continue; }

    const entry = {
      slug: g.key, title: g.name || g.title, desc: g.desc, category: g.category,
 publishCategory: (cfg.publish.genericCategoryMap || {})[g.key] || (cfg.publish.categoryMap || {})[g.category] || "",
      recordIds: g.recordIds, groupBy: g.groupBy,
      skills,
      // 兼容旧字段（单 skill 时仍可用；多 skill 时取第一个仅作展示）
      mode: skills[0].mode, skillId: skills[0].skillId, skillVersion: skills[0].skillVersion,
      remoteName: skills[0].remoteName, internalName: skills[0].internalName, skillDir: skills[0].skillDir,
      cases: [...new Set(skills.flatMap(s => s.cases))].slice(0, 5),
      note: skills.map(s => (s.note ? `${s.slug}: ${s.note.replace(/;+$/, "")}` : "")).filter(Boolean).join(" | ")
    };
    const instrFile = path.join(instrDir, `${g.key}.md`);
    fs.writeFileSync(instrFile, instructionTemplate(entry));
    entry.instrFile = instrFile;
    manifest.push(entry);
    log(`  ${g.key.padEnd(30)} skills=${skills.length} [${skills.map(s => s.mode + ":" + (s.remoteName || s.slug)).join(", ")}]` + (entry.note ? `  ${entry.note.slice(0, 60)}` : ""));
  }

  L.writeJson(path.join(W, "manifest.json"), manifest);
  const okCount = manifest.filter(m => !m.skip).length;
  const multi = manifest.filter(m => !m.skip && m.skills.length > 1);
  log(`\n✔ manifest.json 共 ${manifest.length} 条，可执行 ${okCount} 条（其中多 Skill 的 Agent ${multi.length} 个）`);
  log("   下一步：node scripts/pipeline.js run --limit 5");
})();
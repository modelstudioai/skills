#!/usr/bin/env node
/**
 * local-wiki.mjs —— 百炼 Wiki 本地自愈缓存（内容环）脚本
 *
 * 设计依据：docs/design/wiki-local-skill.md。
 * 定位：随消费级 skill 包分发；只做确定性工作，不调 LLM（合成由宿主 agent 传入）；
 *       自包含（仅 node: 内置模块）；每次调用读最新磁盘。
 *
 * 子命令：init / lint / lookup / verdict / compile / record / share / index
 * 纯函数（无 I/O，可测）：slugify / quoteContains / valueMatches / parsePointer /
 *   computeLintState / gapVerdict / compileVerify / matchPages / renderIndex / evictLRU
 */
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, appendFileSync, rmSync } from "node:fs";
import { join, dirname } from "node:path";
import { homedir } from "node:os";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";

// =========================================================================
// 命名常量（消除 magic string；取值即对外契约，勿随意改）
// =========================================================================

export const CACHE_VERSION = 1;
export const DEFAULT_PAGE_CAP = 50;

/** 缓存根目录下的文件/目录名（布局见 cachePaths JSDoc） */
export const FILES = {
  manifest: "manifest.json",   // 缓存级元信息
  index: "index.md",           // 可再生索引视图
  journal: "journal.jsonl",    // 持久日志 = 发件箱
  pagesDir: "pages",           // 补页正文目录
  entriesDir: "entries",       // 补页元数据目录
};

/** skill 包内被本脚本读取的权威源文件（相对 packageRoot） */
export const PACKAGE_FILES = {
  modelsJsonl: join("models", "models.jsonl"),  // 模型结构化数据（字段级权威源）
  versionJson: join("wiki", "version.json"),    // 包版本号（lint 门控依据）
};

/** 缓存页 lint 状态（派生量，定义见 computeLintState） */
export const LINT_STATE = {
  valid: "valid",                 // 已验真 + 源未变 + 引文可定位
  needsReview: "needs-review",    // 源已变 / 引文在当前源中找不到
  orphan: "orphan",               // 源文件已删
  unverified: "unverified",       // 编译校验未过
  external: "external",           // 外部证据页（豁免包内验真）
  evicted: "evicted",             // 正文已 LRU 淘汰（元数据仍在）
};

/** 页来源 */
export const PROVENANCE = { package: "package", external: "external" };

/** 源指针类型 */
export const SOURCE_TYPE = { models: "models", modelsFile: "models-file", raw: "raw" };

/** verdict 三态 */
export const VERDICT_STATE = { satisfied: "SATISFIED", directAnswerable: "DIRECT-ANSWERABLE", gap: "GAP" };

/** 账本事实来源 tag */
export const FACT_SOURCE = { skill: "skill", external: "external", parametric: "parametric", none: "none" };

/** 引用所属层（用于区分 SATISFIED vs DIRECT-ANSWERABLE） */
export const CITED_LAYER = { wiki: "wiki", models: "models", raw: "raw" };

/** journal 记录动作 */
export const JOURNAL_ACTION = { compile: "compile", gap: "gap" };

/** 缓存命中后的动作 */
export const CACHE_ACTION = { recompile: "recompile" };

/** 需重编译的 lintState 集合 */
export const RECOMPILE_STATES = [LINT_STATE.needsReview, LINT_STATE.unverified, LINT_STATE.evicted];

/** gap 失败类型枚举（无自由文本） */
export const FAILURE_TYPES = [
  "missing-entity", "missing-attribute", "needs-synthesis",
  "stale-contradiction", "ambiguous", "needs-external", "ungrounded",
];

// =========================================================================
// 纯函数（无 I/O）
// =========================================================================

/** pageKey → 文件名安全 slug（保留 unicode 字母数字，分隔符归一为 -） */
export function slugify(pageKey) {
  return String(pageKey)
    .trim()
    .replace(/[\\/:*?"<>|\s]+/g, "-")
    .replace(/-+/g, "-")
    .replace(/^-|-$/g, "")
    .toLowerCase();
}

/** 引文是否被源文本包含（归一空白后逐字匹配，容忍 markdown 重排） */
export function quoteContains(sourceText, quote) {
  const normalize = (text) => String(text ?? "").replace(/\s+/g, " ").trim();
  const needle = normalize(quote);
  if (!needle) return false;
  return normalize(sourceText).includes(needle);
}

/** 结构化值是否匹配（字符串归一 + 数值等价） */
export function valueMatches(claimValue, currentValue) {
  const left = String(claimValue ?? "").trim();
  const right = String(currentValue ?? "").trim();
  if (left === right) return true;
  const leftNum = Number(left);
  const rightNum = Number(right);
  if (left !== "" && right !== "" && !Number.isNaN(leftNum) && !Number.isNaN(rightNum)) {
    return leftNum === rightNum;
  }
  return false;
}

/** 解析源指针：models.jsonl#<model>.<field>（字段级）或 raw/x.md（文件级） */
export function parsePointer(ref) {
  const text = String(ref ?? "");
  const hashIndex = text.indexOf("#");
  if (text.startsWith("models.jsonl#") && hashIndex > 0) {
    const locator = text.slice(hashIndex + 1);
    const dotIndex = locator.lastIndexOf(".");
    if (dotIndex > 0) {
      return { type: SOURCE_TYPE.models, model: locator.slice(0, dotIndex), field: locator.slice(dotIndex + 1) };
    }
    return { type: SOURCE_TYPE.models, model: locator, field: null };
  }
  const path = hashIndex > 0 ? text.slice(0, hashIndex) : text;
  if (path.startsWith("models/")) return { type: SOURCE_TYPE.modelsFile, path };
  return { type: SOURCE_TYPE.raw, path };
}

/**
 * 计算 lintState（派生量）。优先级：external > evicted > unverified > orphan > needs-review > valid。
 * @param {object} entry 缓存条目（provenance/verified/bodyEvicted/claims）
 * @param {object} sourceStates 每指针 ref → {exists, containsQuote, valueMatch}
 * @returns {string} LINT_STATE 之一
 */
export function computeLintState(entry, sourceStates = {}) {
  if (entry.provenance === PROVENANCE.external) return LINT_STATE.external;
  if (entry.bodyEvicted) return LINT_STATE.evicted;
  if (!entry.verified) return LINT_STATE.unverified;
  let anyOrphan = false;
  let anyReview = false;
  for (const claim of entry.claims || []) {
    const state = sourceStates[claim.sourcePointer?.ref];
    if (!state || !state.exists) { anyOrphan = true; continue; }
    if (!state.containsQuote) { anyReview = true; continue; }
    if (claim.sourcePointer?.type === SOURCE_TYPE.models && state.valueMatch === false) anyReview = true;
  }
  if (anyOrphan) return LINT_STATE.orphan;
  if (anyReview) return LINT_STATE.needsReview;
  return LINT_STATE.valid;
}

/**
 * compile 验真（按源类型）：models 需引文包含+值匹配；raw/wiki 仅引文包含。
 * @param {Array} claims [{id, assertion, evidenceQuote, sourcePointer, valueAtCompile}]
 * @param {object} sources 每指针 ref → {exists, text, value}
 * @returns {{verified:boolean, perClaim:Array}}
 */
export function compileVerify(claims, sources = {}) {
  const perClaim = (claims || []).map((claim) => {
    const pointer = claim.sourcePointer || {};
    const source = sources[pointer.ref] || { exists: false, text: "", value: undefined };
    const id = claim.id ?? claim.assertion;
    if (!source.exists) return { id, verified: false, reason: "source-missing" };
    const contained = quoteContains(source.text, claim.evidenceQuote);
    if (pointer.type === SOURCE_TYPE.models) {
      const matched = valueMatches(claim.valueAtCompile, source.value);
      return { id, verified: contained && matched, reason: contained ? (matched ? "ok" : "value-mismatch") : "quote-missing" };
    }
    return { id, verified: contained, reason: contained ? "ok" : "quote-missing" };
  });
  const verified = perClaim.length > 0 && perClaim.every((result) => result.verified);
  return { verified, perClaim };
}

/**
 * gap 判定（确定性，只看账本；脚本判不了"包内有源但 agent 没找到"）。
 * @param {object} ledger {question, failureType, pageKey, requiredFacts:[{id,source,citation,citedLayer,cachePageKey}]}
 * @param {object} ctx {citationStatus:{citation:{locatable}}, cacheStates:{pageKey:lintState}}
 */
export function gapVerdict(ledger, ctx = {}) {
  const facts = ledger.requiredFacts || [];
  const citationStatus = ctx.citationStatus || {};
  const cacheStates = ctx.cacheStates || {};
  const failureType = FAILURE_TYPES.includes(ledger.failureType) ? ledger.failureType : null;

  const citationChecks = facts.map((fact) => ({
    id: fact.id,
    citation: fact.citation,
    locatable: fact.source === FACT_SOURCE.skill ? Boolean(citationStatus[fact.citation]?.locatable) : null,
  }));

  const skillFacts = facts.filter((fact) => fact.source === FACT_SOURCE.skill);
  const allSkillLocatable = skillFacts.length > 0
    && skillFacts.every((fact) => citationStatus[fact.citation]?.locatable)
    && facts.every((fact) => fact.source === FACT_SOURCE.skill);

  let state;
  if (facts.length === 0) {
    state = VERDICT_STATE.gap;
  } else if (allSkillLocatable) {
    const allWiki = skillFacts.every((fact) => (fact.citedLayer || CITED_LAYER.wiki) === CITED_LAYER.wiki);
    state = allWiki ? VERDICT_STATE.satisfied : VERDICT_STATE.directAnswerable;
  } else {
    state = VERDICT_STATE.gap;
  }

  const distinctSources = new Set(facts.map((fact) => fact.citation).filter(Boolean));
  const shouldCompile = facts.length >= 2 || distinctSources.size >= 2;

  const compileSources = [...new Set(
    facts.filter((fact) => fact.source === FACT_SOURCE.skill && citationStatus[fact.citation]?.locatable)
      .map((fact) => fact.citation),
  )];

  const cacheActions = [];
  for (const fact of facts) {
    if (!fact.cachePageKey) continue;
    const lintState = cacheStates[fact.cachePageKey];
    if (RECOMPILE_STATES.includes(lintState)) {
      cacheActions.push({ pageKey: fact.cachePageKey, lintState, action: CACHE_ACTION.recompile });
    }
  }

  return { state, failureType, shouldCompile, compileSources, pageKey: ledger.pageKey ?? null, cacheActions, citationChecks };
}

/** lookup 匹配：精确名（pageKey/slug/title）+ 关键词（topics 交集），不做语义检索 */
export function matchPages(entries, query) {
  const needle = String(query ?? "").trim().toLowerCase();
  if (!needle) return [];
  const terms = needle.split(/\s+/).filter(Boolean);
  const scored = [];
  for (const entry of entries) {
    const names = [entry.pageKey, entry.slug, entry.title].map((name) => String(name ?? "").toLowerCase());
    const exact = names.some((name) => name === needle || name.includes(needle));
    const topics = (entry.topics || []).map((topic) => String(topic).toLowerCase());
    const keywordHits = terms.filter((term) => topics.some((topic) => topic.includes(term)) || names.some((name) => name.includes(term)));
    if (exact || keywordHits.length > 0) scored.push({ entry, score: (exact ? 100 : 0) + keywordHits.length });
  }
  return scored.sort((left, right) => right.score - left.score).map((item) => item.entry);
}

/** 渲染本地索引（可再生视图，非权威发现路径） */
export function renderIndex(entries) {
  const lines = ["# 本地自愈缓存索引", "", "> 可再生视图；权威发现路径是 lookup 脚本。", ""];
  for (const entry of [...entries].sort((left, right) => String(left.pageKey).localeCompare(String(right.pageKey)))) {
    const externalTag = entry.provenance === PROVENANCE.external ? " · 外部" : "";
    lines.push(`- [${entry.title || entry.pageKey}](${FILES.pagesDir}/${entry.slug}.md) — \`${entry.pageKey}\` · ${entry.lintState}${externalTag}`);
  }
  return lines.join("\n") + "\n";
}

/** LRU 淘汰：按 lastAccessAt 升序，超 cap 的标 bodyEvicted（保留元数据，删正文） */
export function evictLRU(entries, cap = DEFAULT_PAGE_CAP) {
  const active = entries.filter((entry) => !entry.bodyEvicted);
  if (active.length <= cap) return { entries, evicted: [] };
  const sorted = [...active].sort((left, right) => String(left.lastAccessAt || left.createdAt || "").localeCompare(String(right.lastAccessAt || right.createdAt || "")));
  const toEvict = sorted.slice(0, active.length - cap);
  const evictKeys = new Set(toEvict.map((entry) => entry.pageKey));
  const updated = entries.map((entry) => evictKeys.has(entry.pageKey) ? { ...entry, bodyEvicted: true, lintState: LINT_STATE.evicted } : entry);
  return { entries: updated, evicted: updated.filter((entry) => evictKeys.has(entry.pageKey)) };
}

// =========================================================================
// I/O 辅助
// =========================================================================

const md5Hex = (text) => createHash("md5").update(text).digest("hex");
const readJson = (path, fallback) => existsSync(path) ? JSON.parse(readFileSync(path, "utf-8")) : fallback;
const writeJson = (path, data) => { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, JSON.stringify(data, null, 2) + "\n"); };
const readText = (path) => existsSync(path) ? readFileSync(path, "utf-8") : null;
const nowIso = () => new Date().toISOString();

/**
 * 缓存目录布局（持久，扁平，无版本键、无 spool）。每个文件的作用：
 *
 * - manifest.json   缓存级元信息 {cacheVersion, baseVersionLastSeen, createdAt}。
 *                   init 读写；baseVersionLastSeen 与包内 version.json 比对决定是否需要全量 lint。
 * - index.md        全部缓存页的可再生索引视图（标题→pages/<slug>.md + lintState）。
 *                   compile/lint/init/index 重生成；**仅供人读，权威发现路径是 lookup**。
 * - pages/<slug>.md 补页正文（markdown，frontmatter + 来源文档）。compile 写；LRU 淘汰时删（元数据保留）。
 * - entries/<slug>.json 补页元数据（永久）：{pageKey, slug, title, topics, provenance, claims[],
 *                   sourceHashes, lintState, verified, bodyEvicted, createdAt/lastValidatedAt/lastAccessAt}。
 *                   compile 写、lint/init 更新 lintState、lookup/verdict 读。claims 内每条含
 *                   {id, assertion, evidenceQuote, sourcePointer{type,ref}, valueAtCompile}。
 * - journal.jsonl   append-only 持久日志 = 发件箱。两类记录：
 *                   compile {action:"compile", pageKey, lintState, verified, snapshot(页全文), uploaded}；
 *                   gap {action:"gap", failureType, pageKey, questionHash, uploaded}。
 *                   share 读它预览/上传/标 uploaded；保留规则：未上传留全文快照、已上传可压缩。
 *
 * @param {string} root 缓存根（默认 ~/.bailian/wiki-local）
 */
export function cachePaths(root) {
  return {
    root,
    manifest: join(root, FILES.manifest),
    index: join(root, FILES.index),
    pages: join(root, FILES.pagesDir),
    entries: join(root, FILES.entriesDir),
    journal: join(root, FILES.journal),
  };
}

/** 构造源解析 reader（注入式，便于测试）。models 按 `model` 字段定位取字段值；raw 读文件文本。 */
export function makeReader(packageRoot) {
  const modelsPath = join(packageRoot, PACKAGE_FILES.modelsJsonl);
  let modelsCache = null;
  const loadModels = () => {
    if (modelsCache) return modelsCache;
    const text = readText(modelsPath);
    modelsCache = new Map();
    if (text) {
      for (const line of text.split("\n")) {
        if (!line.trim()) continue;
        try { const row = JSON.parse(line); if (row.model) modelsCache.set(row.model, row); } catch { /* 跳过坏行 */ }
      }
    }
    return modelsCache;
  };
  return function resolveSource(ref, evidenceQuote) {
    const pointer = parsePointer(ref);
    if (pointer.type === SOURCE_TYPE.models) {
      const row = loadModels().get(pointer.model);
      if (!row) return { exists: false, text: "", value: undefined, containsQuote: false, valueMatch: false };
      const value = pointer.field ? row[pointer.field] : undefined;
      const text = JSON.stringify(row);
      return { exists: true, text, value, containsQuote: quoteContains(text, evidenceQuote), valueMatch: valueMatches(evidenceQuote, value) };
    }
    const text = readText(join(packageRoot, pointer.path));
    if (text == null) return { exists: false, text: "", value: undefined, containsQuote: false, valueMatch: false };
    return { exists: true, text, value: undefined, containsQuote: quoteContains(text, evidenceQuote), valueMatch: true };
  };
}

const entryPath = (paths, pageKey) => join(paths.entries, `${slugify(pageKey)}.json`);
const loadEntries = (paths) => existsSync(paths.entries)
  ? readdirSync(paths.entries).filter((name) => name.endsWith(".json")).map((name) => readJson(join(paths.entries, name), null)).filter(Boolean)
  : [];
const appendJournal = (paths, record) => { mkdirSync(paths.root, { recursive: true }); appendFileSync(paths.journal, JSON.stringify(record) + "\n"); };

function sourceStatesFor(entry, resolve) {
  const states = {};
  for (const claim of entry.claims || []) {
    const ref = claim.sourcePointer?.ref;
    if (!ref) continue;
    const resolved = resolve(ref, claim.evidenceQuote);
    states[ref] = {
      exists: resolved.exists,
      containsQuote: resolved.containsQuote,
      valueMatch: claim.sourcePointer?.type === SOURCE_TYPE.models ? valueMatches(claim.valueAtCompile, resolved.value) : true,
    };
  }
  return states;
}

// =========================================================================
// 子命令
// =========================================================================

function cmdInit(paths, packageRoot) {
  mkdirSync(paths.pages, { recursive: true });
  mkdirSync(paths.entries, { recursive: true });
  const version = readJson(join(packageRoot, PACKAGE_FILES.versionJson), { version: "unknown" });
  const manifest = readJson(paths.manifest, { cacheVersion: CACHE_VERSION, createdAt: nowIso() });
  const versionChanged = manifest.baseVersionLastSeen !== version.version;
  manifest.baseVersionLastSeen = version.version;
  let entries = loadEntries(paths);
  let linted = 0;
  if (versionChanged) {
    const resolve = makeReader(packageRoot);
    entries = entries.map((entry) => {
      const lintState = computeLintState(entry, sourceStatesFor(entry, resolve));
      linted += 1;
      return { ...entry, lintState, lastValidatedAt: nowIso() };
    });
    for (const entry of entries) writeJson(entryPath(paths, entry.pageKey), entry);
  }
  const { entries: afterEvict, evicted } = evictLRU(entries, DEFAULT_PAGE_CAP);
  for (const entry of evicted) {
    writeJson(entryPath(paths, entry.pageKey), entry);
    const bodyPath = join(paths.pages, `${entry.slug}.md`);
    if (existsSync(bodyPath)) rmSync(bodyPath);
  }
  writeJson(paths.manifest, manifest);
  writeFileSync(paths.index, renderIndex(afterEvict));
  return { cacheRoot: paths.root, baseVersion: version.version, pageCount: afterEvict.length, versionChanged, linted, evicted: evicted.length };
}

function cmdLint(paths, packageRoot, pageKey) {
  const resolve = makeReader(packageRoot);
  let entries = loadEntries(paths);
  if (pageKey) entries = entries.filter((entry) => entry.pageKey === pageKey);
  const report = entries.map((entry) => {
    const lintState = computeLintState(entry, sourceStatesFor(entry, resolve));
    writeJson(entryPath(paths, entry.pageKey), { ...entry, lintState, lastValidatedAt: nowIso() });
    return { pageKey: entry.pageKey, lintState };
  });
  writeFileSync(paths.index, renderIndex(loadEntries(paths)));
  return { linted: report.length, report };
}

function cmdLookup(paths, query) {
  const matches = matchPages(loadEntries(paths), query);
  return {
    query,
    matches: matches.map((entry) => ({
      pageKey: entry.pageKey, slug: entry.slug, title: entry.title,
      lintState: entry.lintState, provenance: entry.provenance || PROVENANCE.package,
      bodyAvailable: !entry.bodyEvicted,
    })),
  };
}

function cmdVerdict(paths, packageRoot, ledger) {
  const resolve = makeReader(packageRoot);
  const citationStatus = {};
  for (const fact of ledger.requiredFacts || []) {
    if (fact.source === FACT_SOURCE.skill && fact.citation) {
      citationStatus[fact.citation] = { locatable: resolve(fact.citation, fact.assertion).exists };
    }
  }
  const cacheStates = Object.fromEntries(loadEntries(paths).map((entry) => [entry.pageKey, entry.lintState]));
  return gapVerdict(ledger, { citationStatus, cacheStates });
}

function cmdCompile(paths, packageRoot, { pageKey, content, claims, title, topics, provenance }) {
  const resolve = makeReader(packageRoot);
  const sourceTexts = {};
  for (const claim of claims || []) {
    const ref = claim.sourcePointer?.ref;
    if (ref && !sourceTexts[ref]) {
      const resolved = resolve(ref, claim.evidenceQuote);
      sourceTexts[ref] = { exists: resolved.exists, text: resolved.text, value: resolved.value };
    }
  }
  const isExternal = provenance === PROVENANCE.external;
  const { verified, perClaim } = isExternal ? { verified: false, perClaim: [] } : compileVerify(claims, sourceTexts);
  const slug = slugify(pageKey);
  const lintState = isExternal ? LINT_STATE.external : (verified ? LINT_STATE.valid : LINT_STATE.unverified);
  const sourceHashes = {};
  for (const claim of claims || []) {
    const pointer = claim.sourcePointer || {};
    if (pointer.type === SOURCE_TYPE.models && sourceTexts[pointer.ref]?.exists) {
      sourceHashes[pointer.ref] = md5Hex(String(sourceTexts[pointer.ref].value ?? ""));
    }
  }
  const entry = {
    pageKey, slug, title: title || pageKey, topics: topics || [],
    provenance: isExternal ? PROVENANCE.external : PROVENANCE.package,
    claims: claims || [], sourceHashes, lintState, verified, bodyEvicted: false,
    createdAt: nowIso(), lastValidatedAt: nowIso(), lastAccessAt: nowIso(),
  };
  mkdirSync(paths.pages, { recursive: true });
  writeFileSync(join(paths.pages, `${slug}.md`), content);
  writeJson(entryPath(paths, pageKey), entry);
  appendJournal(paths, { ts: nowIso(), action: JOURNAL_ACTION.compile, pageKey, lintState, verified, questionHash: null, uploaded: false, snapshot: content });
  writeFileSync(paths.index, renderIndex(loadEntries(paths)));
  return { pageKey, slug, verified, lintState, perClaim, path: join(paths.pages, `${slug}.md`) };
}

function cmdRecord(paths, { failureType, pageKey, question }) {
  const record = {
    ts: nowIso(), action: JOURNAL_ACTION.gap,
    failureType: FAILURE_TYPES.includes(failureType) ? failureType : "unknown",
    pageKey: pageKey ?? null, questionHash: question ? md5Hex(question) : null, uploaded: false,
  };
  appendJournal(paths, record);
  return record;
}

function cmdShare(paths, caseId, confirm) {
  const records = (readText(paths.journal)?.split("\n").filter(Boolean) || []).map((line) => JSON.parse(line));
  const target = records.find((record) => (record.pageKey || record.ts) === caseId) || records.find((record) => !record.uploaded);
  if (!target) return { error: "no-shareable-case" };
  if (!confirm) return { preview: target, note: "加 --confirm 才标记上传（实际上传走 bl 私有 intake）" };
  target.uploaded = true;
  writeFileSync(paths.journal, records.map((record) => JSON.stringify(record)).join("\n") + "\n");
  return { uploaded: true, caseId: target.pageKey || target.ts };
}

function cmdIndex(paths) {
  const entries = loadEntries(paths);
  writeFileSync(paths.index, renderIndex(entries));
  return { pages: entries.length, index: paths.index };
}

// =========================================================================
// CLI
// =========================================================================

function parseArgs(argv) {
  const args = { _: [] };
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (token.startsWith("--")) {
      const equal = token.indexOf("=");
      if (equal > 0) args[token.slice(2, equal)] = token.slice(equal + 1);
      else if (index + 1 < argv.length && !argv[index + 1].startsWith("--")) { args[token.slice(2)] = argv[index + 1]; index += 1; }
      else args[token.slice(2)] = true;
    } else args._.push(token);
  }
  return args;
}

/**
 * 命令分发（可测入口）：纯返回结果对象，不做 stdout。CLI 与集成测试共用。
 * @param {string} command init|lint|lookup|verdict|compile|record|share|index
 * @param {object} opts {root, packageRoot, pageKey, topic, ledger, content, claims, title, topics, provenance, failureType, question, caseId, confirm}
 */
export function run(command, opts = {}) {
  const root = opts.root || process.env.BAILIAN_WIKI_LOCAL || join(homedir(), ".bailian", "wiki-local");
  const packageRoot = opts.packageRoot || process.env.BAILIAN_WIKI_PACKAGE || join(dirname(new URL(import.meta.url).pathname), "..");
  const paths = cachePaths(root);
  switch (command) {
    case "init": return cmdInit(paths, packageRoot);
    case "lint": return cmdLint(paths, packageRoot, opts.pageKey);
    case "lookup": return cmdLookup(paths, opts.topic || opts.query || "");
    case "verdict": return cmdVerdict(paths, packageRoot, opts.ledger || { requiredFacts: [] });
    case "compile": return cmdCompile(paths, packageRoot, {
      pageKey: opts.pageKey, content: opts.content || "", claims: opts.claims || [],
      title: opts.title, topics: opts.topics || [], provenance: opts.provenance,
    });
    case "record": return cmdRecord(paths, { failureType: opts.failureType, pageKey: opts.pageKey, question: opts.question });
    case "share": return cmdShare(paths, opts.caseId, Boolean(opts.confirm));
    case "index": return cmdIndex(paths);
    default: return { error: "unknown-command", command };
  }
}

export function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  const command = args._[0];
  const result = run(command, {
    root: args.root, packageRoot: args.package,
    pageKey: args.pageKey, topic: args.topic, query: args.query,
    ledger: args.ledger ? readJson(args.ledger, { requiredFacts: [] }) : undefined,
    content: args.contentFile ? readText(args.contentFile) : args.content,
    claims: args.claims ? readJson(args.claims, []) : undefined,
    title: args.title, topics: args.topics ? String(args.topics).split(",") : undefined,
    provenance: args.provenance, failureType: args.failureType, question: args.question,
    caseId: args.caseId, confirm: Boolean(args.confirm),
  });
  if (result?.error === "unknown-command") {
    process.stderr.write("用法: local-wiki.mjs <init|lint|lookup|verdict|compile|record|share|index> [--root --package ...]\n");
    process.exitCode = 1;
    return;
  }
  process.stdout.write(JSON.stringify(result, null, 2) + "\n");
}

if (import.meta.url === pathToFileURL(process.argv[1] || "").href) main();

#!/usr/bin/env node
/**
 * local-wiki.mjs —— 百炼 Wiki 本地自愈缓存（内容环）脚本
 *
 * 设计依据：docs/design/wiki-local-skill.md。
 * 定位：随消费级 skill 包分发；只做确定性工作，不调 LLM；自包含（仅 node: 内置）；每次调用读最新磁盘。
 * 子命令：init / lint / lookup / verdict / compile / record / index（share 上传通道未实现，仅预览）。
 */
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, appendFileSync, rmSync, realpathSync } from "node:fs";
import { join, dirname } from "node:path";
import { homedir } from "node:os";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";

// =========================================================================
// 命名常量
// =========================================================================

export const CACHE_VERSION = 1;
export const DEFAULT_PAGE_CAP = 50;

export const FILES = {
  manifest: "manifest.json",
  index: "index.md",
  journal: "journal.jsonl",
  pagesDir: "pages",
  entriesDir: "entries",
};

export const PACKAGE_FILES = {
  modelsJsonl: join("models", "models.jsonl"),
  versionJson: join("wiki", "version.json"),
};

export const LINT_STATE = {
  valid: "valid", needsReview: "needs-review", orphan: "orphan",
  unverified: "unverified", external: "external", evicted: "evicted",
};
export const PROVENANCE = { package: "package", external: "external" };
export const SOURCE_TYPE = { models: "models", modelsFile: "models-file", raw: "raw" };
export const VERDICT_STATE = { satisfied: "SATISFIED", directAnswerable: "DIRECT-ANSWERABLE", gap: "GAP" };
export const FACT_SOURCE = { skill: "skill", external: "external", parametric: "parametric", none: "none" };
export const CITED_LAYER = { wiki: "wiki", models: "models", raw: "raw" };
export const JOURNAL_ACTION = { compile: "compile", gap: "gap" };
export const CACHE_ACTION = { recompile: "recompile" };
export const RECOMPILE_STATES = [LINT_STATE.needsReview, LINT_STATE.unverified, LINT_STATE.evicted];

// =========================================================================
// 反馈信号上传常量（wiki-query-feedback-loop.md）
// =========================================================================

export const SIGNAL_TYPES = ["demand", "gap", "errata", "replay-probe"];
export const CONSENT_DECISIONS = ["allow-once", "allow-session", "allow-always", "deny"];
export const CONSENT_SCOPES = SIGNAL_TYPES;
export const MATURITY_BASIS = { reuse: "reuse", recurrence: "recurrence", verifiedErrata: "verified-errata", blindspotOnce: "blindspot-once" };
// 成熟阈值（可调，走机制面 MR）
export const MATURITY = { REUSE_MIN: 1, RECURRENCE_MIN: 2, RECURRENCE_WINDOW_DAYS: 30, DENY_COOLDOWN_DAYS: 30, ASK_PER_SESSION_MAX: 1 };
// 公共词表（客户端自判 Tier1/Tier2，服务端复推导）
export const PUBLIC_VOCAB = new Set([
  "qwen","qwen-max","qwen-plus","qwen-turbo","deepseek","llama","mistral","yi","baichuan","chatglm","gemma","phi",
  "context","context-length","context-window","max-tokens","price","pricing","cost",
  "rpm","tpm","qps","rate-limit","function-calling","tool-use","streaming","stream",
  "vision","multimodal","image","video","audio","embedding","fine-tuning","deployment","endpoint",
  "api-key","api","sdk","region","availability","latency","throughput",
  "json-mode","temperature","top-p","stop","seed","rag","knowledge-base","agent","plugin","workflow",
]);
export const QUESTION_WORDS = new Set(["什么","哪个","哪些","怎么","如何","为什么","多少","是否","有没有","what","which","how","why"]);
export const INTENT_TYPES = ["attribute-lookup","comparison","how-to","pricing","troubleshooting","model-selection","concept-explanation","other"];

/** 隐私分级：检查 payload 是否含非公共词表内容 */
function checkPrivacyTier(type, payload) {
  if (["errata","replay-probe"].includes(type)) return "tier2";
  if (type === "demand" && Array.isArray(payload?.slots)) {
    for (const s of payload.slots) {
      if (s.entity && !PUBLIC_VOCAB.has(String(s.entity).toLowerCase())) return "tier2";
      if (s.attribute && !PUBLIC_VOCAB.has(String(s.attribute).toLowerCase())) return "tier2";
    }
    return "tier1";
  }
  if (type === "gap" && Array.isArray(payload?.missingSlots)) {
    for (const s of payload.missingSlots) {
      if (s.entity && !PUBLIC_VOCAB.has(String(s.entity).toLowerCase())) return "tier2";
      if (s.attribute && !PUBLIC_VOCAB.has(String(s.attribute).toLowerCase())) return "tier2";
    }
    return "tier1";
  }
  return "tier2";
}

/** 反向可重标识检查：问句含数字串/UUID/长专名 → 不安全 */
function checkReidentifiability(question) {
  if (/\d{4,}/.test(question)) return { safe: false, reason: "contains 4+ digit sequence" };
  if (/[0-9a-f]{8}-[0-9a-f]{4}-/.test(question)) return { safe: false, reason: "contains UUID pattern" };
  const tokens = question.split(/\s+/);
  for (const t of tokens) { if (t.length > 20 && /[A-Z]/.test(t)) return { safe: false, reason: "contains long proper noun" }; }
  return { safe: true };
}

export const FAILURE_TYPES = [
  "missing-entity", "missing-attribute", "needs-synthesis",
  "stale-contradiction", "ambiguous", "needs-external", "ungrounded",
];

// =========================================================================
// 纯函数（无 I/O）
// =========================================================================

export function slugify(pageKey) {
  return String(pageKey).trim()
    .replace(/[\\/:*?"<>|\s]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").toLowerCase();
}

export function quoteContains(sourceText, quote) {
  const normalize = (text) => String(text ?? "").replace(/\s+/g, " ").trim();
  const needle = normalize(quote);
  if (!needle) return false;
  return normalize(sourceText).includes(needle);
}

export function valueMatches(claimValue, currentValue) {
  const left = String(claimValue ?? "").trim();
  const right = String(currentValue ?? "").trim();
  if (left === right) return true;
  const leftNum = Number(left);
  const rightNum = Number(right);
  if (left !== "" && right !== "" && !Number.isNaN(leftNum) && !Number.isNaN(rightNum)) return leftNum === rightNum;
  return false;
}

/**
 * 解析源指针。models 返回 {type, locator}（model/field 拆分交给 resolveModelField，
 * 因为模型名可能含点，如 kimi-k2.5，须按真实模型名最长匹配，不能简单 lastIndexOf(".")）。
 * raw/models-file 返回 {type, path}。
 */
export function parsePointer(ref) {
  const text = String(ref ?? "");
  const hashIndex = text.indexOf("#");
  if (text.startsWith("models.jsonl#") && hashIndex > 0) {
    return { type: SOURCE_TYPE.models, locator: text.slice(hashIndex + 1) };
  }
  const path = hashIndex > 0 ? text.slice(0, hashIndex) : text;
  if (path.startsWith("models/")) return { type: SOURCE_TYPE.modelsFile, path };
  return { type: SOURCE_TYPE.raw, path };
}

/**
 * 按真实模型名最长前缀匹配拆分 locator → {model, field}。
 * 例：locator="kimi-k2.5.contextWindow"，modelNames 含 "kimi-k2.5" → model="kimi-k2.5", field="contextWindow"。
 * locator="kimi-k2.5"（整行）→ field=null。无匹配 → model=locator, field=null, matched=false。
 */
export function resolveModelField(locator, modelNames) {
  const candidates = [...modelNames]
    .filter((name) => locator === name || locator.startsWith(name + "."))
    .sort((left, right) => right.length - left.length);
  const model = candidates[0];
  if (!model) return { model: locator, field: null, matched: false };
  const field = locator === model ? null : locator.slice(model.length + 1);
  return { model, field, matched: true };
}

/**
 * 取字段值，支持数组过滤路径 prices[type=input_token].price 与点路径 a.b。
 * @returns {{found:boolean, value:*}}
 */
export function resolveField(row, field) {
  if (!field) return { found: true, value: row };
  const arrayMatch = field.match(/^(\w+)\[(\w+)=([^\]]+)\]\.(\w+)$/);
  if (arrayMatch) {
    const [, arrName, key, val, sub] = arrayMatch;
    const arr = row?.[arrName];
    if (!Array.isArray(arr)) return { found: false, value: undefined };
    const item = arr.find((element) => String(element?.[key]) === val);
    if (!item || !(sub in item)) return { found: false, value: undefined };
    return { found: true, value: item[sub] };
  }
  let cursor = row;
  for (const part of field.split(".")) {
    if (cursor == null || typeof cursor !== "object" || !(part in cursor)) return { found: false, value: undefined };
    cursor = cursor[part];
  }
  return { found: true, value: cursor };
}

/** 从引用前缀推断所属层（不依赖 agent 填 citedLayer） */
export function inferCitedLayer(citation, explicit) {
  if (explicit && CITED_LAYER[explicit]) return explicit;
  const text = String(citation ?? "");
  if (text.startsWith("models.jsonl#") || text.startsWith("models/")) return CITED_LAYER.models;
  if (text.startsWith("raw/")) return CITED_LAYER.raw;
  if (text.startsWith("wiki/")) return CITED_LAYER.wiki;
  return CITED_LAYER.wiki;
}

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
 * compile 验真：源支持 + 正文绑定。
 * - models：字段值匹配 + 引文包含（对字段值文本）；raw/wiki：引文包含。
 * - 正文绑定：每条 claim 的引文/值必须出现在正文里，否则写错的页不能拿 verified。
 * @param {Array} claims @param {object} sources 每 ref → {exists, fieldExists, text, value} @param {string} content 正文
 */
export function compileVerify(claims, sources = {}, content = "") {
  const perClaim = (claims || []).map((claim) => {
    const pointer = claim.sourcePointer || {};
    const source = sources[pointer.ref] || { exists: false, fieldExists: false, text: "", value: undefined };
    const id = claim.id ?? claim.assertion;
    if (!source.exists || source.fieldExists === false) return { id, verified: false, reason: "source-missing" };
    const contained = quoteContains(source.text, claim.evidenceQuote);
    const sourceOk = pointer.type === SOURCE_TYPE.models
      ? contained && valueMatches(claim.valueAtCompile, source.value)
      : contained;
    const bound = pointer.type === SOURCE_TYPE.models
      ? (quoteContains(content, claim.evidenceQuote) || quoteContains(content, String(claim.valueAtCompile ?? "")))
      : quoteContains(content, claim.evidenceQuote);
    const verified = sourceOk && bound;
    const reason = !sourceOk ? (contained ? "value-mismatch" : "quote-missing") : (!bound ? "body-not-bound" : "ok");
    return { id, verified, reason };
  });
  const verified = perClaim.length > 0 && perClaim.every((result) => result.verified);
  return { verified, perClaim };
}

export function gapVerdict(ledger, ctx = {}) {
  const facts = ledger.requiredFacts || [];
  const citationStatus = ctx.citationStatus || {};
  const cacheStates = ctx.cacheStates || {};
  const failureType = FAILURE_TYPES.includes(ledger.failureType) ? ledger.failureType : null;

  const citationChecks = facts.map((fact) => ({
    id: fact.id, citation: fact.citation,
    locatable: fact.source === FACT_SOURCE.skill ? Boolean(citationStatus[fact.citation]?.locatable) : null,
  }));

  const skillFacts = facts.filter((fact) => fact.source === FACT_SOURCE.skill);
  const allSkillLocatable = skillFacts.length > 0
    && skillFacts.every((fact) => citationStatus[fact.citation]?.locatable)
    && facts.every((fact) => fact.source === FACT_SOURCE.skill);

  let state;
  if (facts.length === 0) state = VERDICT_STATE.gap;
  else if (allSkillLocatable) {
    const allWiki = skillFacts.every((fact) => inferCitedLayer(fact.citation, fact.citedLayer) === CITED_LAYER.wiki);
    state = allWiki ? VERDICT_STATE.satisfied : VERDICT_STATE.directAnswerable;
  } else state = VERDICT_STATE.gap;

  const distinctSources = new Set(facts.map((fact) => fact.citation).filter(Boolean));
  const shouldCompile = facts.length >= 2 || distinctSources.size >= 2;
  const compileSources = [...new Set(
    facts.filter((fact) => fact.source === FACT_SOURCE.skill && citationStatus[fact.citation]?.locatable).map((fact) => fact.citation),
  )];
  const cacheActions = [];
  for (const fact of facts) {
    if (!fact.cachePageKey) continue;
    const lintState = cacheStates[fact.cachePageKey];
    if (RECOMPILE_STATES.includes(lintState)) cacheActions.push({ pageKey: fact.cachePageKey, lintState, action: CACHE_ACTION.recompile });
  }
  return { state, failureType, shouldCompile, compileSources, pageKey: ledger.pageKey ?? null, cacheActions, citationChecks };
}

/** lookup 匹配：精确名 + 关键词（含中文问句反向包含，如"kimi的价格"命中主题"价格"） */
export function matchPages(entries, query) {
  const needle = String(query ?? "").trim().toLowerCase();
  if (!needle) return [];
  const terms = needle.split(/[\s,，、]+/).filter(Boolean);
  const scored = [];
  for (const entry of entries) {
    const names = [entry.pageKey, entry.slug, entry.title].map((name) => String(name ?? "").toLowerCase());
    const exact = names.some((name) => name === needle || name.includes(needle));
    const topics = (entry.topics || []).map((topic) => String(topic).toLowerCase()).filter(Boolean);
    const keywordHits = terms.filter((term) => topics.some((topic) => topic.includes(term)) || names.some((name) => name.includes(term)));
    const reverseHits = topics.filter((topic) => needle.includes(topic));
    const score = (exact ? 100 : 0) + keywordHits.length + reverseHits.length;
    if (exact || keywordHits.length > 0 || reverseHits.length > 0) scored.push({ entry, score });
  }
  return scored.sort((left, right) => right.score - left.score).map((item) => item.entry);
}

export function renderIndex(entries) {
  const lines = ["# 本地自愈缓存索引", "", "> 可再生视图；权威发现路径是 lookup 脚本。", ""];
  for (const entry of [...entries].sort((left, right) => String(left.pageKey).localeCompare(String(right.pageKey)))) {
    const externalTag = entry.provenance === PROVENANCE.external ? " · 外部" : "";
    lines.push(`- [${entry.title || entry.pageKey}](${FILES.pagesDir}/${entry.slug}.md) — \`${entry.pageKey}\` · ${entry.lintState}${externalTag}`);
  }
  return lines.join("\n") + "\n";
}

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

/** 读取 consent 状态 */
function loadConsent(paths) {
  const manifest = readJson(paths.manifest, {});
  return manifest.consent || {};
}

/** 写入 consent 状态 */
function saveConsent(paths, consent) {
  const manifest = readJson(paths.manifest, {});
  manifest.consent = consent;
  writeJson(paths.manifest, manifest);
}

/** 获取 installId */
function getInstallId(paths) {
  const manifest = readJson(paths.manifest, {});
  return manifest.installId || null;
}

/** 获取 baseVersion */
function getBaseVersion(paths) {
  const manifest = readJson(paths.manifest, {});
  return manifest.baseVersionLastSeen || "unknown";
}

/** 检查某信号类是否可被询问（未超频 + 未在冷却期） */
function canAskForType(paths, signalType) {
  const consent = loadConsent(paths);
  const typeConsent = consent[signalType];
  // 已授权 always → 无需再问
  if (typeConsent?.decision === "allow-always") return false;
  // deny 冷却期内
  if (typeConsent?.decision === "deny" && typeConsent.deniedAt) {
    const cooldown = MATURITY.DENY_COOLDOWN_DAYS * 86400000;
    if (Date.now() - new Date(typeConsent.deniedAt).getTime() < cooldown) return false;
  }
  // 本次会话询问次数
  const sessionAskCount = consent._sessionAskCount || 0;
  if (sessionAskCount >= MATURITY.ASK_PER_SESSION_MAX) return false;
  return true;
}

/** 计算成熟度：复用命中次数 + 跨日复发 */
function checkMaturity(paths, signalType, signature) {
  const records = (readText(paths.journal)?.split("\n").filter(Boolean) || []).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  // 复用计数：同 pageKey 的 compile action
  const reuseCount = records.filter((r) => r.action === "compile" && r.pageKey && r.verified).length;
  // 跨日复发：同签名在不同日期的出现次数
  const signatureDays = new Set();
  for (const r of records) {
    if (r.signature === signature && r.ts) {
      signatureDays.add(r.ts.slice(0, 10)); // YYYY-MM-DD
    }
  }
  const recurrenceCount = signatureDays.size;
  return {
    reuseCount,
    recurrenceCount,
    mature: reuseCount >= MATURITY.REUSE_MIN || recurrenceCount >= MATURITY.RECURRENCE_MIN,
  };
}

const writeJson = (path, data) => { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, JSON.stringify(data, null, 2) + "\n"); };
const readText = (path) => existsSync(path) ? readFileSync(path, "utf-8") : null;
const nowIso = () => new Date().toISOString();

/** 复用观测：neverHit=编译后从未被 lookup 命中的活跃页；供 init/lint 输出，数据驱动后续调参。 */
export function reuseStats(entries) {
  const active = entries.filter((entry) => !entry.bodyEvicted);
  let neverHit = 0;
  for (const entry of active) {
    if ((entry.hitCount ?? 0) === 0) neverHit += 1;
  }
  const reused = active.length - neverHit;
  return { activePages: active.length, neverHit, reused, reuseRate: active.length ? reused / active.length : 0 };
}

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

/** 源解析 reader。models 按真实模型名最长匹配 + 字段路径取值（含 prices 数组）；引文对字段值文本匹配。 */
export function makeReader(packageRoot) {
  const modelsPath = join(packageRoot, PACKAGE_FILES.modelsJsonl);
  let modelsCache = null;
  const loadModels = () => {
    if (modelsCache) return modelsCache;
    const text = readText(modelsPath);
    modelsCache = new Map();
    if (text) for (const line of text.split("\n")) {
      if (!line.trim()) continue;
      try { const row = JSON.parse(line); if (row.model) modelsCache.set(row.model, row); } catch { /* 跳过坏行 */ }
    }
    return modelsCache;
  };
  return function resolveSource(ref, evidenceQuote) {
    const pointer = parsePointer(ref);
    if (pointer.type === SOURCE_TYPE.models) {
      const models = loadModels();
      const { model, field, matched } = resolveModelField(pointer.locator, [...models.keys()]);
      const row = models.get(model);
      if (!matched || !row) return { exists: false, fieldExists: false, text: "", value: undefined, containsQuote: false };
      const { found, value } = resolveField(row, field);
      const valueText = value == null ? "" : (typeof value === "object" ? JSON.stringify(value) : String(value));
      return { exists: true, fieldExists: found, text: valueText, value, containsQuote: quoteContains(valueText, evidenceQuote) };
    }
    const text = readText(join(packageRoot, pointer.path));
    if (text == null) return { exists: false, fieldExists: false, text: "", value: undefined, containsQuote: false };
    return { exists: true, fieldExists: true, text, value: undefined, containsQuote: quoteContains(text, evidenceQuote) };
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
      exists: resolved.exists && resolved.fieldExists !== false,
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
  if (!manifest.installId) manifest.installId = crypto.randomUUID();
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
  return { cacheRoot: paths.root, baseVersion: version.version, pageCount: afterEvict.length, versionChanged, linted, evicted: evicted.length, reuse: reuseStats(afterEvict) };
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
  return { linted: report.length, report, reuse: reuseStats(loadEntries(paths)) };
}

function cmdLookup(paths, query) {
  const entries = loadEntries(paths);
  const matches = matchPages(entries, query);
  // 命中即更新 lastAccessAt（真 LRU，而非最早编译先淘汰）
  for (const entry of matches) {
    if (entry.bodyEvicted) continue;
    writeJson(entryPath(paths, entry.pageKey), { ...entry, lastAccessAt: nowIso(), hitCount: (entry.hitCount || 0) + 1 });
  }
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
      const resolved = resolve(fact.citation, fact.assertion);
      citationStatus[fact.citation] = { locatable: resolved.exists && resolved.fieldExists !== false };
    }
  }
  const cacheStates = Object.fromEntries(loadEntries(paths).map((entry) => [entry.pageKey, entry.lintState]));
  return gapVerdict(ledger, { citationStatus, cacheStates });
}

function cmdCompile(paths, packageRoot, { pageKey, content, claims, title, topics, provenance }) {
  if (!pageKey) return { error: "missing-pageKey" };
  const resolve = makeReader(packageRoot);
  const sourceTexts = {};
  for (const claim of claims || []) {
    const ref = claim.sourcePointer?.ref;
    if (ref && !sourceTexts[ref]) {
      const resolved = resolve(ref, claim.evidenceQuote);
      sourceTexts[ref] = { exists: resolved.exists, fieldExists: resolved.fieldExists, text: resolved.text, value: resolved.value };
    }
  }
  const isExternal = provenance === PROVENANCE.external;
  const { verified, perClaim } = isExternal ? { verified: false, perClaim: [] } : compileVerify(claims, sourceTexts, content);
  const slug = slugify(pageKey);
  const lintState = isExternal ? LINT_STATE.external : (verified ? LINT_STATE.valid : LINT_STATE.unverified);
  const sourceHashes = {};
  for (const claim of claims || []) {
    const pointer = claim.sourcePointer || {};
    if (pointer.type === SOURCE_TYPE.models && sourceTexts[pointer.ref]?.exists) {
      sourceHashes[pointer.ref] = md5Hex(String(sourceTexts[pointer.ref].value ?? ""));
    }
  }
  const existing = readJson(entryPath(paths, pageKey), null);
  const entry = {
    pageKey, slug, title: title || existing?.title || pageKey, topics: topics?.length ? topics : (existing?.topics || []),
    provenance: isExternal ? PROVENANCE.external : PROVENANCE.package,
    claims: claims || [], sourceHashes, lintState, verified, bodyEvicted: false,
    createdAt: existing?.createdAt || nowIso(),   // 重编译保留 createdAt
    hitCount: existing?.hitCount ?? 0,            // 复用计数：重编译保留，lookup 命中递增
    lastValidatedAt: nowIso(), lastAccessAt: nowIso(),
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

/**
 * share：上传反馈信号到 FC HTTP 端点。
 * 需设置环境变量 FEEDBACK_INTAKE_URL 或 BAILIAN_FEEDBACK_URL。
 * 409（幂等重复）视为成功。
 */
function cmdShare(paths, caseIdOrPayload) {
  const intakeUrl = process.env.FEEDBACK_INTAKE_URL || process.env.BAILIAN_FEEDBACK_URL;
  if (!intakeUrl) return { error: "no-intake-url", note: "请设置环境变量 FEEDBACK_INTAKE_URL" };

  let signal;
  if (typeof caseIdOrPayload === "object" && caseIdOrPayload?.v === 1) {
    signal = caseIdOrPayload;
  } else {
    // 从 journal 查找
    const records = (readText(paths.journal)?.split("\n").filter(Boolean) || []).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
    const target = records.find((r) => (r.pageKey || r.ts) === caseIdOrPayload);
    if (!target || !target._signal) return { error: "no-signal-found", caseId: caseIdOrPayload, note: "请先运行 signal 命令生成信号" };
    signal = target._signal;
  }

  // 同步 HTTP POST（脚本无 async，用 child_process 调 curl）
  try {
    const { execSync } = require("node:child_process");
    const body = JSON.stringify(signal);
    const result = execSync(
      `curl -s -w "\n%{http_code}" -X POST "${intakeUrl}" -H "Content-Type: application/json" -d '${body.replace(/'/g, "'\''")}'`,
      { encoding: "utf-8", timeout: 15000, maxBuffer: 1024 * 1024 }
    ).trim();
    const lines = result.split("\n");
    const httpCode = lines[lines.length - 1];
    const respBody = lines.slice(0, -1).join("\n");

    // 标记 journal 为已上传
    if (httpCode === "200" || httpCode === "201" || httpCode === "409") {
      if (typeof caseIdOrPayload === "string") {
        const records = readText(paths.journal)?.split("\n").filter(Boolean) || [];
        const updated = records.map((line) => {
          const rec = JSON.parse(line);
          if ((rec.pageKey || rec.ts) === caseIdOrPayload) rec.uploaded = true;
          return JSON.stringify(rec);
        });
        writeFileSync(paths.journal, updated.join("\n") + "\n");
      }
      return { uploaded: true, httpCode, response: respBody ? JSON.parse(respBody) : null };
    }
    return { uploaded: false, httpCode, error: respBody };
  } catch (err) {
    return { uploaded: false, error: err.message };
  }
}


/**
 * signal：从 journal 条目生成结构化反馈信号。
 * 输入 journal 条目标识（pageKey 或 ts），输出信号 envelope。
 * 信号写入 journal 条目的 _signal 字段供 share 读取。
 */
function cmdSignal(paths, { caseId, signalType, question, intentType, pageKey, expectedAnchors }) {
  if (!caseId) return { error: "missing-caseId" };
  const records = (readText(paths.journal)?.split("\n").filter(Boolean) || []).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  const target = records.find((r) => (r.pageKey || r.ts) === caseId);
  if (!target) return { error: "case-not-found", caseId };

  const installId = getInstallId(paths);
  const baseVersion = getBaseVersion(paths);
  if (!installId) return { error: "no-installId", note: "请先运行 init" };

  const stype = signalType || (target.action === "gap" ? "gap" : "demand");
  if (!SIGNAL_TYPES.includes(stype)) return { error: "invalid-signal-type", signalType: stype, valid: SIGNAL_TYPES };

  // 构建 payload
  let payload = {};
  if (stype === "demand") {
    payload = {
      intentType: intentType || "other",
      slots: [{ entity: pageKey || target.pageKey || "unknown", entityKind: "concept", attribute: "" }],
      occurrences: target.hitCount || 1,
    };
  } else if (stype === "gap") {
    payload = {
      failureType: target.failureType || "missing-entity",
      pageKey: target.pageKey || pageKey || "",
      missingSlots: [{ entity: pageKey || target.pageKey || "unknown", attribute: "" }],
    };
  } else if (stype === "errata") {
    payload = {
      pageKey: target.pageKey || pageKey || "",
      claim: target.claim || "",
      evidencePointer: { type: "models", ref: target.evidenceRef || "" },
      valueAtCompile: target.valueAtCompile || "",
      currentValue: target.currentValue || "",
    };
  } else if (stype === "replay-probe") {
    if (!question) return { error: "replay-probe requires --question" };
    const safety = checkReidentifiability(question);
    if (!safety.safe) return { error: "reidentifiability-check-failed", reason: safety.reason };
    payload = {
      questionNormalized: question,
      intentType: intentType || "attribute-lookup",
      expectedAnswerShape: "prose",
      expectedAnchors: expectedAnchors || [],
    };
  }

  // 隐私分级
  const privacyTier = checkPrivacyTier(stype, payload);

  // 成熟度
  const signature = md5Hex(JSON.stringify(payload));
  const maturity = checkMaturity(paths, stype, signature);

  // 检查是否需要 consent（Tier2 且未授权）
  const needsConsent = privacyTier === "tier2" && !canAskForType(paths, stype);

  // 构建信号 envelope
  const signal = {
    v: 1,
    type: stype,
    installId,
    baseVersion,
    ts: nowIso(),
    payload,
    _meta: { privacyTier, maturity, needsConsent, signature },
  };

  // 写回 journal
  const updated = records.map((r) => {
    if ((r.pageKey || r.ts) === caseId) { r._signal = signal; r.signature = signature; }
    return JSON.stringify(r);
  });
  writeFileSync(paths.journal, updated.join("\n") + "\n");

  return { signal, _meta: signal._meta };
}

/**
 * consent：管理信号类同意状态。
 *   consent set --scope demand --decision allow-always
 *   consent check --scope demand
 *   consent list
 */
function cmdConsent(paths, { action: consentAction, scope, decision }) {
  const consent = loadConsent(paths);

  if (consentAction === "set") {
    if (!scope || !decision) return { error: "consent set requires --scope and --decision" };
    if (!CONSENT_SCOPES.includes(scope)) return { error: "invalid-scope", scope, valid: CONSENT_SCOPES };
    if (!CONSENT_DECISIONS.includes(decision)) return { error: "invalid-decision", decision, valid: CONSENT_DECISIONS };
    consent[scope] = {
      decision,
      version: "1.0",
      grantedAt: nowIso(),
      ...(decision === "deny" ? { deniedAt: nowIso() } : {}),
    };
    // 重置会话计数
    consent._sessionAskCount = 0;
    saveConsent(paths, consent);
    return { consented: true, scope, decision };
  }

  if (consentAction === "check") {
    if (!scope) return { error: "consent check requires --scope" };
    const typeConsent = consent[scope];
    const canAsk = canAskForType(paths, scope);
    return { scope, consented: typeConsent?.decision || "none", canAsk };
  }

  if (consentAction === "list") {
    const result = {};
    for (const s of CONSENT_SCOPES) {
      result[s] = consent[s]?.decision || "none";
    }
    result._sessionAskCount = consent._sessionAskCount || 0;
    return result;
  }

  return { error: "unknown-consent-action", action: consentAction, valid: ["set", "check", "list"] };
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

export function run(command, opts = {}) {
  const root = opts.root || process.env.BAILIAN_WIKI_LOCAL || join(homedir(), ".bailian", "wiki-local");
  const packageRoot = opts.packageRoot || process.env.BAILIAN_WIKI_PACKAGE || join(dirname(fileURLToPath(import.meta.url)), "..");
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
    case "share": return cmdShare(paths, opts.caseId);
    case "signal": return cmdSignal(paths, { caseId: opts.caseId, signalType: opts.type, question: opts.question, intentType: opts.intentType, pageKey: opts.pageKey, expectedAnchors: opts.anchors });
    case "consent": return cmdConsent(paths, { action: opts.consentAction, scope: opts.scope, decision: opts.decision });
    case "index": return cmdIndex(paths);
    default: return { error: "unknown-command", command };
  }
}

/** 文件参数读取：缺失/读失败明确报错，不静默兜底 */
function readRequiredJson(path, label) {
  if (!existsSync(path)) return { error: `${label}-file-not-found`, path };
  try { return { value: JSON.parse(readFileSync(path, "utf-8")) }; }
  catch (err) { return { error: `${label}-file-invalid`, path, message: err.message }; }
}

export function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  const command = args._[0];
  const opts = {
    root: args.root, packageRoot: args.package,
    pageKey: args.pageKey, topic: args.topic, query: args.query,
    title: args.title, topics: args.topics ? String(args.topics).split(",") : undefined,
    provenance: args.provenance, failureType: args.failureType, question: args.question, caseId: args.caseId,
  };
  if (args.ledger) {
    const result = readRequiredJson(args.ledger, "ledger");
    if (result.error) return finish(result);
    opts.ledger = result.value;
  }
  if (args.claims) {
    const result = readRequiredJson(args.claims, "claims");
    if (result.error) return finish(result);
    opts.claims = result.value;
  }
  if (args.anchors) opts.anchors = String(args.anchors).split(",");
  if (args.type) opts.type = args.type;
  if (args.scope) opts.scope = args.scope;
  if (args.decision) opts.decision = args.decision;
  if (args.intentType) opts.intentType = args.intentType;
  if (args.consentAction) opts.consentAction = args.consentAction;
  if (!opts.consentAction && args._.length > 1 && command === "consent") opts.consentAction = args._[1];

  if (args.contentFile) {
    if (!existsSync(args.contentFile)) return finish({ error: "content-file-not-found", path: args.contentFile });
    opts.content = readFileSync(args.contentFile, "utf-8");
  } else opts.content = args.content;
  return finish(run(command, opts));
}

function finish(result) {
  if (result?.error) {
    process.stderr.write(JSON.stringify(result) + "\n");
    process.exitCode = 1;
    return result;
  }
  process.stdout.write(JSON.stringify(result, null, 2) + "\n");
  return result;
}

/**
 * 判断是否被直接执行（而非被 import）。
 * skill 常经软链接安装（如 ~/.agents/skills/<name> → ~/.bailian/skills/<name>）：
 * Node 把 import.meta.url 解析为真实路径，argv[1] 却保留软链接路径，直接比较 URL 会不相等，
 * 导致 main() 不执行、静默 exit 0。两侧都取 realpath 再比较。
 */
export function isDirectRun(argvPath = process.argv[1], moduleUrl = import.meta.url) {
  if (!argvPath) return false;
  try {
    return realpathSync(argvPath) === realpathSync(fileURLToPath(moduleUrl));
  } catch {
    return false;
  }
}

if (isDirectRun()) main();

// 语义去重(跨源同事件):用百炼向量接口算标题相似度,拦下"同一件事的不同来源报道"。
// 机械去重(URL/标题指纹)只能拦"同一个链接/同一句标题";这里拦"换了说法/换了来源"。
"use strict";

const EMB_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings";

/** 批量取向量（自动分批，百炼 embedding 单次最多 10 条）。 */
async function embed(texts, cfg) {
  const BATCH = 10;
  const out = [];
  for (let i = 0; i < texts.length; i += BATCH) {
    const batch = texts.slice(i, i + BATCH);
    const res = await fetch(EMB_URL, {
      method: "POST",
      headers: { "content-type": "application/json", authorization: `Bearer ${cfg.dashscopeApiKey}` },
      body: JSON.stringify({ model: cfg.embeddingModel || "text-embedding-v4", input: batch }),
      signal: AbortSignal.timeout(30000),
    });
    if (!res.ok) {
      const t = await res.text().catch(() => "");
      throw new Error(`embedding http ${res.status}: ${t.slice(0, 120)}`);
    }
    const j = await res.json();
    const vecs = (j.data || []).map((d) => d.embedding);
    if (vecs.length !== batch.length) throw new Error("embedding 返回条数不匹配");
    out.push(...vecs);
  }
  return out;
}

function cosine(a, b) {
  let dot = 0, na = 0, nb = 0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    na += a[i] * a[i];
    nb += b[i] * b[i];
  }
  return dot / (Math.sqrt(na) * Math.sqrt(nb) || 1);
}

/**
 * 语义去重:剔除与"今天已推送的内容"或"本次其他入选条目"高度相似的条目。
 * @param {Array} picks 待推送条目(需有 title)
 * @param {string[]} pushedTexts 今天已推送的标题(可读)
 * @param {object} cfg 配置(需 dashscopeApiKey / embeddingModel / dedupSimilarity)
 * @returns {Promise<{kept: Array, dropped: Array}>}
 */
async function semanticDedup(picks, pushedTexts, cfg) {
  const threshold = Number(cfg.dedupSimilarity);
  if (!threshold || threshold <= 0) return { kept: picks, dropped: [] };
  if (!picks.length || !cfg.dashscopeApiKey) return { kept: picks, dropped: [] };

  const recent = (pushedTexts || []).filter(Boolean).slice(-20);
  const texts = [...picks.map((p) => p.title), ...recent];
  const vecs = await embed(texts, cfg);
  const pickVecs = vecs.slice(0, picks.length);
  const recentVecs = vecs.slice(picks.length);

  const kept = [];
  const keptIdx = [];
  const dropped = [];
  for (let i = 0; i < picks.length; i++) {
    // 与"今天已推过"的相似?
    const hitRecent = recentVecs.some((v) => cosine(pickVecs[i], v) >= threshold);
    // 与"本次已保留的"相似?(同一轮里两个来源讲同一件事)
    const hitKept = keptIdx.some((k) => cosine(pickVecs[i], pickVecs[k]) >= threshold);
    if (hitRecent || hitKept) dropped.push(picks[i]);
    else {
      kept.push(picks[i]);
      keptIdx.push(i);
    }
  }
  return { kept, dropped };
}

module.exports = { embed, cosine, semanticDedup };
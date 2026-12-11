// 每日精选：从候选里挑 TOP N、写中文标题 + 一句结论式摘要 + 推荐理由，输出 JSON。
"use strict";

const { chatJson } = require("./llm.js");
const { urlFp } = require("./state.js");

/** 精选：raw -> {title, summary, url, source, reason}[]（按重要度排序，最多 topN）。
 * @param {object|null} past 跨天去重数据 { urls:Set<string>, titles:string[] }；为 null 时不启用
 * @param {object} opts { maxPick?:number 本次最多选几条（默认 cfg.topN）, refill?:boolean 是否为“补位轮” } */
async function curate(raw, cfg, past = null, opts = {}) {
  const maxPick = Math.max(1, Number(opts.maxPick) || cfg.topN);
  const refill = !!opts.refill;
  // 1) URL 指纹相同 = 同一篇（已归一化：去锚点/追踪参数/尾斜杠）：硬过滤
  let candidates = raw;
  if (past && past.urls && past.urls.size) {
    const before = candidates.length;
    candidates = candidates.filter((r) => !past.urls.has(urlFp(r.url)));
    if (candidates.length < before) console.log(`[curate] 跨天去重：排除 ${before - candidates.length} 条已推送过的链接`);
  }
  if (!candidates.length) throw new Error("候选在跨天去重后为空，隔天再试");
  candidates = candidates.slice(0, 80);

  const payloadText = candidates
    .map((r, i) => `${i + 1}. [${r.source}] ${r.title}\n   链接: ${r.url}\n   摘要: ${r.summary || "（无）"}`)
    .join("\n");

  const system = [
    refill
      ? `你是一位资深中文主编。上一轮已选出的条目之外还需要补位：从下面这批尚未使用过的候选里，再挑最多 ${maxPick} 条。`
      : `你是一位资深中文主编，从候选消息中挑出今天最值得读者关注的 TOP ${maxPick} 条。`,
    "要求：",
    "1. 领域只聚焦 AI：人工智能、大模型、Agent/智能体、AI 应用与产品、算力与芯片、AI 政策与监管、AI 投融资、AI 安全。",
    "2. 非 AI 的消息原则上不要选；只有当它会对 AI 行业产生直接影响（如重磅科技政策、影响大模型供应链的事件）时才可入选，且最多 1 条。",
    "3. 重要度优先，覆盖不同来源，同一事件只保留最重要的一条。",
    "4. 标题用简洁中文（20 字以内），英文标题翻译成中文，保留专有名词（公司、产品、人名）。",
    "5. 每条写一段简介（50~100 字）：先给结论、再补充关键细节，只陈述原文事实，不要编造原文没有的信息。",
    "6. 输出必须是 JSON 数组，结构：[{\"title\":\"中文标题\",\"summary\":\"一段简介(50~100字)\",\"url\":\"原文链接\",\"source\":\"来源名\",\"reason\":\"推荐理由(20字内)\"}]",
    "7. 只输出 JSON，不要任何解释文字、不要 markdown 代码块围栏。",
    refill ? "8. 这是补位轮：下方列出的事件今天已经选过或推送过，绝不要再选同一事件（即使来源不同、说法不同）；候选不够就少选，宁可只选 1 条也不要凑数。" : "",
  ].filter(Boolean).join("\n");

  const user = `今日候选（共 ${raw.length} 条，仅展示前 ${candidates.length} 条）：
${payloadText}

请按上述要求选出${refill ? `最多 ${maxPick} 条补位内容` : ` TOP ${maxPick} 条`}并输出 JSON 数组。${cfg.extraPrompt ? `额外要求：${cfg.extraPrompt}` : ""}`
    + (past && (past.texts || past.titles) && (past.texts || past.titles).length
      ? `\n\n以下事件在最近一次精选中已经推送过（标题），除非有重大新进展，否则不要重复选择同一事件：\n${(past.texts || past.titles).slice(0, 40).map((t) => `- ${t}`).join("\n")}`
      : "");

  const parsed = await chatJson(
    [
      { role: "system", content: system },
      { role: "user", content: user },
    ],
    cfg,
    { maxTokens: 8192, timeoutMs: cfg.llmTimeoutMs }
  );

  const items = Array.isArray(parsed) ? parsed : parsed && Array.isArray(parsed.items) ? parsed.items : [];
  const result = items
    .filter((i) => i && i.title)
    .slice(0, maxPick)
    .map((i) => ({
      title: String(i.title).trim(),
      summary: String(i.summary || "").trim(),
      url: String(i.url || "").trim(),
      source: String(i.source || "").trim() || "精选",
      reason: String(i.reason || "").trim(),
    }));

  console.log(`[curate] 精选完成：${result.length} 条（由 ${cfg.qwenModel} 生成）${refill ? "（补位轮）" : ""}`);
  return result;
}

module.exports = { curate };
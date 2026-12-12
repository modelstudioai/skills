// 用百炼 LLM 把文章全文翻译/改写为中文正文（供详情页展示）。
"use strict";

const { chat } = require("./llm.js");
const { truncate } = require("./textutil.js");

const TRANSLATE_SYSTEM = `你是资深科技编辑，负责把英文文章翻译成中文。要求：
1. 译文准确通顺，专业术语与专有名词（公司/产品/模型/人名）保留原文不译。
2. 保持段落结构，段与段之间用空行分隔。
3. 只输出译文正文，不要标题、不要任何解释、不要“以下是翻译”之类的开场白。
4. 原文若为中文则润色后直接输出。`;

/** 返回 { ok, zh }；失败时 ok=false，由上层用摘要兜底。 */
async function translateArticle(title, text, cfg) {
  const user = `文章标题：${title}\n\n原文：\n${truncate(text, cfg.fulltextMaxChars)}\n\n请翻译成中文并输出正文。`;
  try {
    const zh = await chat(
      [
        { role: "system", content: TRANSLATE_SYSTEM },
        { role: "user", content: user },
      ],
      cfg,
      { maxTokens: 6000, timeoutMs: 60000, temperature: 0.2 }
    );
    const cleaned = String(zh).trim();
    if (cleaned.length < 30) return { ok: false };
    return { ok: true, zh: cleaned };
  } catch (e) {
    console.warn(`[translate] 翻译失败（${title.slice(0, 20)}…）: ${e.message}`);
    return { ok: false };
  }
}

module.exports = { translateArticle };
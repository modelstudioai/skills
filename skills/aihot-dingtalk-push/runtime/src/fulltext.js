// 抓取文章正文。策略（按优先级）：
//   1) r.jina.ai 阅读器（把网页转成干净文本，无需 key）；
//   2) 直接抓 URL 做 HTML → 文本抽取；
//   3) GitHub 仓库 → 用 GitHub API 取 README。
// 搜索类链接（百度/必应/谷歌）没有独立正文，直接标记跳过。
// 全部失败时返回 { ok:false }，由上层用摘要兜底。
"use strict";

const { cleanText, stripHtml } = require("./textutil.js");

const SKIP_DOMAINS = /(^|\.)(baidu\.com|bing\.com|google\.com|google\.[a-z]+|sogou\.com|so\.com|toutiao|weibo\.com)(\/|$)/i;

async function fetchFulltext(url, cfg) {
  if (!url || SKIP_DOMAINS.test(url)) return { ok: false, reason: "search/aggregator" };

  // 1) GitHub 仓库：直接读 README（兼顾被墙场景与内容质量）
  const gh = url.match(/github\.com\/([^/\s?#]+)\/([^/\s?#]+)/i);
  if (gh) {
    const fromReadme = await githubReadme(gh[1], gh[2], cfg);
    if (fromReadme) return { ok: true, text: fromReadme };
  }

  // 2) r.jina.ai 阅读器
  try {
    const res = await fetch(`https://r.jina.ai/${url}`, {
      headers: { "user-agent": cfg.userAgent },
      signal: AbortSignal.timeout(20000),
    });
    if (res.ok) {
      const text = cleanText(await res.text());
      if (text.length > 200) return { ok: true, text: text.slice(0, cfg.fulltextMaxChars) };
    }
  } catch (e) {
    console.warn(`[fulltext] r.jina.ai 失败: ${e.message}`);
  }

  // 3) 直接抓 HTML 抽取正文
  try {
    const res = await fetch(url, {
      headers: { "user-agent": cfg.userAgent, accept: "text/html,application/xhtml+xml" },
      redirect: "follow",
      signal: AbortSignal.timeout(15000),
    });
    if (res.ok) {
      const ct = res.headers.get("content-type") || "";
      if (/text\/html|application\/xhtml/.test(ct)) {
        const html = await res.text();
        const text = cleanText(stripHtml(html));
        if (text.length > 200) return { ok: true, text: text.slice(0, cfg.fulltextMaxChars) };
      }
    }
  } catch (e) {
    console.warn(`[fulltext] 直抓 ${url} 失败: ${e.message}`);
  }

  return { ok: false, reason: "no fulltext available" };
}

async function githubReadme(owner, repo, cfg) {
  try {
    const headers = { accept: "application/vnd.github.raw+json", "user-agent": cfg.userAgent };
    if (cfg.githubToken) headers.authorization = `Bearer ${cfg.githubToken}`;
    const res = await fetch(`https://api.github.com/repos/${owner}/${repo}/readme`, {
      headers,
      signal: AbortSignal.timeout(15000),
    });
    if (!res.ok) return null;
    const md = await res.text();
    const text = cleanText(mdToText(md));
    return text.length > 100 ? text.slice(0, cfg.fulltextMaxChars) : null;
  } catch (e) {
    console.warn(`[fulltext] GitHub README 失败: ${e.message}`);
    return null;
  }
}

/** 极简 markdown → 文本（去掉链接语法、标题井号、加粗等），够用于喂 LLM 即可。 */
function mdToText(md) {
  return md
    .replace(/```[\s\S]*?```/g, (b) => b.replace(/```[a-z]*\n?/g, "").replace(/`/g, ""))
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, " ")
    .replace(/^\s{0,3}#{1,6}\s+/gm, "")
    .replace(/^\s*[-*+]\s+/gm, "· ")
    .replace(/^\s*>\s?/gm, "")
    .replace(/[*_~]/g, "")
    .replace(/\|/g, " ")
    .replace(/\n{3,}/g, "\n\n");
}

module.exports = { fetchFulltext };
// 公开热点源适配器。每个源独立 try/catch：某一个挂了不影响整体，日志里记录失败原因。
"use strict";

const { parseRss } = require("./rssparse.js");

// ---------- GitHub Trending（用搜索 API：最近 7 天创建的仓库按 star 排序）----------
async function fetchGitHub(cfg) {
  const since = new Date(Date.now() - cfg.githubDays * 86400000)
    .toISOString()
    .slice(0, 10);
  const q = `created:>${since} stars:>=${cfg.githubMinStars}`;
  const url = `https://api.github.com/search/repositories?q=${encodeURIComponent(q)}&sort=stars&order=desc&per_page=30`;
  const headers = {
    accept: "application/vnd.github+json",
    "user-agent": cfg.userAgent,
  };
  if (cfg.githubToken) headers.authorization = `Bearer ${cfg.githubToken}`;
  const res = await fetch(url, { headers, signal: AbortSignal.timeout(20000) });
  if (!res.ok) throw new Error(`GitHub API http ${res.status}: ${(await res.text()).slice(0, 200)}`);
  const data = await res.json();
  return (data.items || []).map((r) => ({
    title: r.full_name,
    url: r.html_url,
    summary:
      (r.description || "").slice(0, 100) ||
      `${r.stargazers_count} stars / ${r.forks_count} forks`,
    source: "GitHub",
  }));
}

// ---------- Hacker News（免费 firebase API）----------
async function fetchHackerNews(cfg) {
  const ids = await fetch("https://hacker-news.firebaseio.com/v0/topstories.json", {
    signal: AbortSignal.timeout(15000),
  }).then((r) => r.json());
  if (!Array.isArray(ids)) throw new Error("Hacker News topstories 返回异常");
  const items = await Promise.all(
    ids
      .slice(0, cfg.hnTop)
      .map((id) =>
        fetch(`https://hacker-news.firebaseio.com/v0/item/${id}.json`, {
          signal: AbortSignal.timeout(10000),
        })
          .then((r) => r.json())
          .catch(() => null)
      )
  );
  return items
    .filter((i) => i && i.type === "story" && i.title)
    .filter((i) => {
      // 防热榜老帖跨天重复：只保留 freshHours 小时内发布的帖子
      const fresh = cfg.hnFreshHours > 0 ? Date.now() / 1000 - i.time <= cfg.hnFreshHours * 3600 : true;
      return fresh;
    })
    .map((i) => ({
      title: i.title,
      url: i.url || `https://news.ycombinator.com/item?id=${i.id}`,
      summary: (i.text || "").replace(/<[^>]+>/g, "").slice(0, 100) || `${i.score || 0} 分 / ${i.descendants || 0} 评论`,
      source: "Hacker News",
    }));
}

// ---------- 知乎热榜（公开 JSON 接口；现在通常需要登录 cookie，填 ZHIHU_COOKIE 可启用）----------
async function fetchZhihu(cfg) {
  const url = `https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=${cfg.zhihuLimit}&desktop=true`;
  const headers = { "user-agent": cfg.userAgent, referer: "https://www.zhihu.com/hot" };
  if (cfg.zhihuCookie) headers.cookie = cfg.zhihuCookie;
  const res = await fetch(url, { headers, signal: AbortSignal.timeout(15000) });
  if (!res.ok) throw new Error(`知乎热榜 http ${res.status}`);
  const data = await res.json();
  return (data.data || [])
    .map((x) => {
      const t = x.target || {};
      const title = t.title || (t.question && t.question.title) || "";
      const url = t.url || (t.id ? `https://www.zhihu.com/question/${t.id}` : "");
      const excerpt = t.excerpt || (t.excerpt_area && t.excerpt_area.text) || "";
      return { title, url, summary: String(excerpt).slice(0, 100), source: "知乎热榜" };
    })
    .filter((x) => x.title && x.url);
}

// ---------- 百度热搜（top.baidu.com 公开 JSON，国内网络稳定）----------
async function fetchBaidu(cfg) {
  const url = "https://top.baidu.com/api/board?platform=wise&tab=realtime";
  const res = await fetch(url, {
    headers: { "user-agent": cfg.userAgent, referer: "https://top.baidu.com/board?tab=realtime" },
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) throw new Error(`百度热搜 http ${res.status}`);
  const data = await res.json();
  // 结构：data.cards[0].content[0].content[]，每项 { word, url, hotTag }
  const items = (data.data && data.data.cards && data.data.cards[0] && data.data.cards[0].content)
    ? data.data.cards[0].content
    : [];
  const list = (items[0] && Array.isArray(items[0].content)) ? items[0].content : items;
  return list
    .filter((x) => x && x.word)
    .slice(0, cfg.baiduLimit)
    .map((x) => ({
      title: String(x.word).trim(),
      url: x.url || `https://www.baidu.com/s?wd=${encodeURIComponent(x.word)}`,
      summary: x.hotTag ? `热度标签：${x.hotTag}` : "",
      source: "百度热搜",
    }));
}

// ---------- 36氪热榜（gateway.36kr.com，国内网络稳定）----------
async function fetch36kr(cfg) {
  const res = await fetch("https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot", {
    method: "POST",
    headers: { "content-type": "application/json", "user-agent": cfg.userAgent, referer: "https://36kr.com/" },
    body: JSON.stringify({ partner_id: "wap", param: { siteId: 1, platformId: 2 } }),
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) throw new Error(`36氪热榜 http ${res.status}`);
  const data = await res.json();
  const list = (data.data && data.data.hotRankList) || [];
  return list
    .map((x) => {
      const t = x.templateMaterial || {};
      const id = t.itemId || x.itemId;
      return {
        title: String(t.widgetTitle || "").trim(),
        url: id ? `https://36kr.com/p/${id}` : "",
        summary: `${t.statRead || 0} 阅读 / ${t.statPraise || 0} 赞`,
        source: "36氪",
      };
    })
    .filter((x) => x.title && x.url)
    .slice(0, cfg.krLimit);
}

// ---------- aihot（AIHOT 站点的精选 RSS，文章本身已聚簇+写稿，链接指向站内阅读页）----------
async function fetchAihot(cfg) {
  const base = (cfg.aiHotUrl || "https://aihot.news").replace(/\/$/, "");
  const feeds = [
    `${base}/feed.xml`, // 精选（站内阅读页链接）
    `${base}/feed/all.xml`, // 全部动态
  ];
  let xml = null;
  let lastErr = null;
  for (const feed of feeds) {
    try {
      const res = await fetch(feed, {
        headers: { "user-agent": cfg.userAgent, accept: "application/rss+xml, text/xml, */*" },
        signal: AbortSignal.timeout(20000),
      });
      if (!res.ok) throw new Error(`http ${res.status}`);
      const text = await res.text();
      if (text.includes("<item>")) { xml = text; break; }
      lastErr = new Error("返回内容不含 item（可能被 WAF/防护拦截）");
    } catch (e) {
      lastErr = e;
      console.warn(`[aihot] ${feed} 失败: ${e.message}`);
    }
  }
  if (!xml) throw lastErr || new Error("aihot RSS 全部不可达");

  const list = parseRss(xml, cfg.aiHotMax).map((r) => ({
    title: r.title,
    // 直接链到 AIHOT 站内阅读页（已含中文标题/摘要/全文翻译）
    url: r.url,
    summary: r.summary || "",
    source: "AIHOT",
    // 标记：正文不需要再抓/翻译，详情链接直接用原文（站内页）
    direct: true,
  }));
  if (!list.length) throw new Error("aihot RSS 解析出 0 条");
  console.log(`[aihot] 抓到 ${list.length} 条（${base}）`);
  return list;
}

// ---------- Hacker News 新帖流（newstories：按发布时间，不是热度）----------
// 这是“接近实时”的关键源：新发的帖子立刻出现在这里，score 可能只有 1。
async function fetchHnNew(cfg) {
  const windowSec = (cfg.freshWindowMinutes || 120) * 60;
  const cut = Math.floor(Date.now() / 1000) - windowSec;
  const ids = await fetch("https://hacker-news.firebaseio.com/v0/newstories.json", {
    signal: AbortSignal.timeout(15000),
  }).then((r) => r.json());
  if (!Array.isArray(ids)) throw new Error("HN newstories 返回异常");
  const items = await Promise.all(
    ids
      .slice(0, 80)
      .map((id) =>
        fetch(`https://hacker-news.firebaseio.com/v0/item/${id}.json`, {
          signal: AbortSignal.timeout(10000),
        })
          .then((r) => r.json())
          .catch(() => null)
      )
  );
  return items
    .filter((i) => i && i.type === "story" && i.title && i.time >= cut) // 只看发布时间在窗口内
    .map((i) => ({
      title: i.title,
      url: i.url || `https://news.ycombinator.com/item?id=${i.id}`,
      summary: `HN 新帖（${i.score || 0} 分 / ${i.descendants || 0} 评论）`,
      source: "HN新帖",
    }));
}

// ---------- GitHub 新仓库/新发布事件流（events API，滤掉 push 等噪音）----------
async function fetchGhEvents(cfg) {
  const windowMs = (cfg.freshWindowMinutes || 120) * 60 * 1000;
  const cut = Date.now() - windowMs;
  const headers = { "user-agent": cfg.userAgent, accept: "application/vnd.github+json" };
  if (cfg.githubToken) headers.authorization = `Bearer ${cfg.githubToken}`;
  const res = await fetch("https://api.github.com/events?per_page=100", {
    headers,
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) throw new Error(`GitHub events http ${res.status}`);
  const arr = await res.json();
  if (!Array.isArray(arr)) throw new Error("GitHub events 返回异常");
  const out = [];
  for (const e of arr) {
    if (new Date(e.created_at).getTime() < cut) continue;
    const repo = e.repo && e.repo.name;
    // 新仓库创建：CreateEvent + ref_type=repository（过滤掉分支/标签创建）
    if (e.type === "CreateEvent" && e.payload && e.payload.ref_type === "repository" && repo) {
      out.push({
        title: `GitHub 新仓库：${repo}`,
        url: `https://github.com/${repo}`,
        summary: `刚刚创建了 ${repo}（${e.actor && e.actor.login ? `@${e.actor.login}` : ""}）`,
        source: "GitHub新仓库",
      });
    }
    // 新版本发布
    if (e.type === "ReleaseEvent" && e.payload && e.payload.release && repo) {
      const rel = e.payload.release;
      out.push({
        title: `${repo} 发布 ${rel.tag_name || "新版本"}`,
        url: rel.html_url || `https://github.com/${repo}/releases`,
        summary: (rel.name || rel.tag_name || "新版本发布").slice(0, 80),
        source: "GitHub发布",
      });
    }
  }
  return out;
}

// ---------- 通用 RSS 源（RSS_URLS 环境变量配置："名称|URL,名称2|URL2"）----------
// 周期轮询最新条目，条目链接 = 原文页面。名称缺省用域名。
async function fetchRss(cfg, opts = {}) {
  const list = cfg.rssSources || [];
  if (!list.length) return [];
  const results = await Promise.allSettled(
    list.map(async (s) => {
      const res = await fetch(s.url, {
        headers: { "user-agent": cfg.userAgent, accept: "application/rss+xml, application/atom+xml, text/xml, */*" },
        signal: AbortSignal.timeout(20000),
      });
      if (!res.ok) throw new Error(`http ${res.status}`);
      const text = await res.text();
      const items = parseRss(text, 50);
      if (!items.length) throw new Error("RSS 解析出 0 条（可能是网页而非 feed，或已被反爬拦截）");
      return items.map((r) => ({
        title: r.title,
        url: r.url,
        summary: r.summary || "",
        source: s.name,
        date: r.date || null,
      }));
    })
  );
  const out = [];
  results.forEach((r, i) => {
    if (r.status === "fulfilled") out.push(...r.value);
    else console.warn(`[rss] "${(list[i] || {}).url}" 抓取失败: ${r.reason && r.reason.message ? r.reason.message : r.reason}`);
  });
  console.log(`[rss] 抓到 ${out.length} 条（${list.length} 个源，成功 ${results.filter((x) => x.status === "fulfilled").length} 个）`);
  // 按调用方给的窗口过滤发布时间（取不到发布时间的条目保留，避免误杀）；不传/为 0 = 不过滤
  // 实时用 RSS_FRESH_HOURS（默认 24h），日报用 RSS_FRESH_HOURS_DAILY（默认 168h）
  const hours = Number(opts.freshHours);
  if (Number.isFinite(hours) && hours > 0) {
    const cut = Date.now() - hours * 3600 * 1000;
    const dated = out.filter((it) => it.date);
    const undated = out.length - dated.length;
    const fresh = out.filter((it) => !it.date || it.date >= cut);
    console.log(`[rss] 时效过滤（近 ${hours} 小时）：${out.length} → ${fresh.length} 条（有日期 ${dated.length} 条，其中过老 ${dated.length - (fresh.length - undated)} 条被过滤；无日期 ${undated} 条保留）`);
    return fresh;
  }
  return out;
}

// ---------- V2EX（公开 API）----------
async function fetchV2ex(cfg) {
  const res = await fetch("https://www.v2ex.com/api/topics/hot.json", {
    headers: { "user-agent": cfg.userAgent },
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) throw new Error(`V2EX http ${res.status}`);
  const data = await res.json();
  if (!Array.isArray(data)) throw new Error("V2EX 返回异常");
  return data
    .slice(0, cfg.v2exLimit)
    .map((t) => ({
      title: t.title || "",
      url: `https://www.v2ex.com/t/${t.id}`,
      summary: (t.content || "").replace(/\s+/g, " ").slice(0, 100),
      source: "V2EX",
    }))
    .filter((x) => x.title);
}

// 扩展新源：在 ADAPTERS 里加一个 async 函数即可，再在 SOURCES 环境变量里开启。
const ADAPTERS = {
  github: fetchGitHub,
  hackernews: fetchHackerNews,
  zhihu: fetchZhihu,
  baidu: fetchBaidu,
  "36kr": fetch36kr,
  aihot: fetchAihot,
  v2ex: fetchV2ex,
  // 实时新内容流（按发布时间识别“新”）：HN 新帖、GitHub 新仓库/发布
  hnnew: fetchHnNew,
  ghevents: fetchGhEvents,
  // 通用自定义 RSS（RSS_URLS 配置多个源）
  rss: fetchRss,
};

/** 并发抓取所有配置的源，去重后返回归一化条目 [{title,url,summary,source}]。 */
async function fetchSources(cfg, opts = {}) {
  const results = await Promise.allSettled(
    cfg.sources.map((name) => {
      const fn = ADAPTERS[name];
      if (!fn) {
        console.warn(`[sources] 未知源 "${name}"，已跳过（可用: ${Object.keys(ADAPTERS).join(", ")}）`);
        return Promise.resolve([]);
      }
      return fn(cfg, opts);
    })
  );
  const all = [];
  results.forEach((r, i) => {
    if (r.status === "fulfilled") all.push(...r.value);
    else console.error(`[sources] "${cfg.sources[i]}" 抓取失败:`, r.reason && r.reason.message ? r.reason.message : r.reason);
  });
  // 按 URL 去重
  const seen = new Set();
  const deduped = [];
  for (const it of all) {
    const key = it.url || it.title;
    if (!key || seen.has(key)) continue;
    seen.add(key);
    deduped.push(it);
  }
  const failed = results.filter((r) => r.status === "rejected").length;
  console.log(`[sources] 抓取完成：${deduped.length} 条（源 ${cfg.sources.length - failed}/${cfg.sources.length} 成功）`);
  return deduped;
}

module.exports = { fetchSources };
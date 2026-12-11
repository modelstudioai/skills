// 环境变量读取与默认值。所有配置都能在 FC 控制台 / s.yaml 里覆盖。
"use strict";

function parseList(raw) {
  return (raw || "")
    .split(",")
    .map((s) => s.trim().toLowerCase())
    .filter(Boolean);
}

/** "HH:MM" → 当天分钟数；空或非法 → null（表示关闭静默时段） */
function parseClock(s) {
  if (!s) return null;
  const m = String(s).trim().match(/^(\d{1,2}):(\d{2})$/);
  if (!m) return null;
  const h = Number(m[1]);
  const min = Number(m[2]);
  if (h > 23 || min > 59) return null;
  return h * 60 + min;
}

/** 通用 RSS 源："名称|URL,URL2,名称3|URL3" → [{url,name}]（名称可省略，缺省用域名+端口） */
function parseRssEnv(s) {
  if (!s) return [];
  return String(s)
    .split(",")
    .map((part) => {
      part = part.trim();
      if (!part) return null;
      const pieces = part.split("|").map((x) => (x || "").trim());
      let name, url;
      if (pieces.length >= 2) {
        [name, url] = pieces;
      } else {
        url = pieces[0]; // 没写名称，整段就是 URL
      }
      if (!url || !/^https?:\/\//i.test(url)) return null;
      let fallback = url;
      try {
        const u = new URL(url);
        fallback = u.hostname.replace(/^www\./, "") + (u.port ? `:${u.port}` : "");
      } catch {}
      return { url, name: name || fallback };
    })
    .filter(Boolean);
}

function loadConfig() {
  const env = process.env;
  const cfg = {
    // 钉钉
    dingWebhookUrl: env.DING_WEBHOOK_URL || "",
    dingSecret: env.DING_SECRET || "",
    // 百炼 LLM
    dashscopeApiKey: env.DASHSCOPE_API_KEY || "",
    qwenModel: env.QWEN_MODEL || "qwen3.7-flash",
    llmTimeoutMs: parseInt(env.LLM_TIMEOUT_MS || "120000", 10),
    // 精选
    topN: Math.min(Math.max(parseInt(env.TOP_N || "20", 10) || 20, 1), 20),
    extraPrompt: env.EXTRA_PROMPT || "",
    titlePrefix: env.TITLE_PREFIX || "每日精选",
    // 源
    sources: parseList(env.SOURCES || "github,hackernews,baidu,36kr,rss"),
    // 详情页 / OSS
    ossBucket: env.OSS_BUCKET || "",
    ossRegion: env.OSS_REGION || "cn-hangzhou",
    detailBaseUrl: (env.DETAIL_BASE_URL || "").replace(/\/$/, ""),
    // 本地调试：目录里有 {YYYY-MM-DD}.json 时详情页直接读目录（不依赖 OSS）
    detailDataDir: env.DETAIL_DATA_DIR || "",
    // 正文抓取/翻译（默认关闭；配好 OSS 详情页后再设 FULLTEXT_ENABLED=true 启用）
    fulltextEnabled: env.FULLTEXT_ENABLED === "true",
    // 启用时每天最多翻译条数
    maxFulltext: parseInt(env.MAX_FULLTEXT || "10", 10) || 10,
    fulltextMaxChars: parseInt(env.FULLTEXT_MAX_CHARS || "5000", 10) || 5000,
    // 实时速递（增量推送）
    realtimeTopN: parseInt(env.REALTIME_TOP_N || "3", 10) || 3,
    // 通用 RSS 源："名称|URL,名称2|URL2"（名称可省略，缺省用域名+端口）
    // 日报用 RSS_URLS；实时用 RSS_URLS_REALTIME（未配则回退到 RSS_URLS）
    rssSources: parseRssEnv(env.RSS_URLS),
    rssSourcesRealtime: parseRssEnv(env.RSS_URLS_REALTIME),
    // 实时专用内容流源（按发布时间识别“新”）；默认 HN 新帖流 + GitHub 新仓库/发布流
    realtimeFreshSources: parseList(env.FRESH_SOURCES || "hnnew,ghevents"),
    // 新内容流只看最近多少分钟内的消息（分钟）
    freshWindowMinutes: parseInt(env.FRESH_WINDOW_MINUTES || "120", 10) || 120,
    // 实时模式下 RSS 源单独的时效窗（小时）：RSS 更新节奏远比 HN/GitHub 慢，
    // 也用 120 分钟会把 RSS 全砍掉；0 = 不做时效过滤
    rssFreshHours: (() => {
      const v = parseFloat(env.RSS_FRESH_HOURS ?? "24");
      return Number.isFinite(v) && v >= 0 ? v : 24;
    })(),
    // 日报模式下 RSS 的时效窗（小时，默认 7 天）：与 GitHub 的 4 天同量级
    rssFreshHoursDaily: (() => {
      const v = parseFloat(env.RSS_FRESH_HOURS_DAILY ?? "168");
      return Number.isFinite(v) && v >= 0 ? v : 168;
    })(),
    // 0=不检查间隔（调试用）；生产建议 1~9 分钟
    realtimeMinIntervalMinutes: (() => {
      const v = parseInt(env.REALTIME_MIN_INTERVAL_MINUTES ?? "9", 10);
      return Number.isFinite(v) && v >= 0 ? v : 0.78;
    })(),
    // 当天实时推送条数上限（防刷屏）；0=不限
    realtimeDailyCap: parseInt(env.REALTIME_DAILY_CAP || "30", 10) || 0,
    // 深夜静默时段（北京时间 HH:MM，空/非法=关闭）：该时段内不推实时速递
    realtimeQuietStart: parseClock(env.REALTIME_QUIET_START),
    realtimeQuietEnd: parseClock(env.REALTIME_QUIET_END),
    realtimeTitlePrefix: env.REALTIME_TITLE_PREFIX || "🔥 实时速递",
    // 推送状态（实时去重）：OSS 优先；本地调试可指到本地 JSON 文件
    stateFile: env.STATE_FILE || "",
    // 状态后端：oss（默认）/ table（钉钉多维表台账，适合无常驻磁盘的运行环境）
    stateBackend: (env.STATE_BACKEND || "oss").toLowerCase(),
    // 钉钉多维表台账（stateBackend=table 时使用）
    dingtableMcpUrl: env.DINGTABLE_MCP_URL || env.DINGTALK_MCP_URL || "",
    dingtableBaseId: env.DINGTABLE_BASE_ID || "",
    dingtableTableId: env.DINGTABLE_TABLE_ID || "",
    // 巡检（scripts/ops-healthcheck.js 与 bundle 的 healthcheck 模式共用）
    agentstudioBaseUrl: env.AGENTSTUDIO_BASE_URL || "",
    monitorDeployments: env.MONITOR_DEPLOYMENTS || "",
    // 语义去重（跳源同事件）：向量模型 + 相似度阈值（0=关闭）
    embeddingModel: env.EMBEDDING_MODEL || "text-embedding-v4",
    dedupSimilarity: (() => {
      const v = parseFloat(env.DEDUP_SIMILARITY ?? "0.78");
      return Number.isFinite(v) && v >= 0 ? v : 0.82;
    })(),
    // GitHub
    githubMinStars: parseInt(env.GITHUB_MIN_STARS || "100", 10) || 100,
    // 新仓库窗口天数：越小内容越新、越不容易与昨天重复；太大会漏掉持续升温的项目
    githubDays: parseInt(env.GITHUB_DAYS || "4", 10) || 4,
    githubToken: env.GITHUB_TOKEN || "",
    // Hacker News
    hnTop: parseInt(env.HN_TOP || "40", 10) || 40,
    // HN 只取多少小时以内发布的帖子（防热榜老帖跨天重复；0=不过滤）
    hnFreshHours: parseInt(env.HN_FRESH_HOURS || "48", 10) || 0,
    // 知乎
    zhihuLimit: parseInt(env.ZHIHU_LIMIT || "30", 10) || 30,
    zhihuCookie: env.ZHIHU_COOKIE || "",
    // 百度热搜
    baiduLimit: parseInt(env.BAIDU_LIMIT || "30", 10) || 30,
    // 36氪
    krLimit: parseInt(env.KR_LIMIT || "20", 10) || 20,
    // V2EX
    v2exLimit: parseInt(env.V2EX_LIMIT || "20", 10) || 20,
    // aihot（AIHOT 站点精选 RSS）
    aiHotUrl: env.AIHOT_URL || "https://aihot.news",
    aiHotMax: parseInt(env.AIHOT_MAX || "40", 10) || 40,
    userAgent:
      env.USER_AGENT ||
      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 DailyHotBot/1.0",
    // 本地调试
    dryRun: env.DING_DRY_RUN === "true",
  };

  if (!cfg.dingWebhookUrl) {
    console.warn("[config] 未配置 DING_WEBHOOK_URL，将只在日志中打印消息（相当于 dry-run）");
  }
  if (!cfg.dashscopeApiKey) {
    console.warn("[config] 未配置 DASHSCOPE_API_KEY：不做 LLM 精选，直接按源内热度取前 N 条");
  }
  if (!cfg.sources.length) {
    console.warn("[config] SOURCES 为空，将退回到默认源 github,hackernews");
    cfg.sources = ["github", "hackernews"];
  }

  // 密钥合理性检查：从聊天打码预览复制的值会带 “…” 等非 ASCII 字符，
  // 会在运行时变成 “Cannot convert ... ByteString ... 8230” 这类难懂报错，这里提前暴露。
  const SECRET_FIELDS = [
    ["DASHSCOPE_API_KEY", cfg.dashscopeApiKey, /^sk-[A-Za-z0-9]{20,}$/],
    ["DING_SECRET", cfg.dingSecret, /^SEC[A-Za-z0-9]{20,}$/],
    ["DING_WEBHOOK_URL", cfg.dingWebhookUrl, /^https?:\/\/[\w.\-:?&=/]+access_token=[A-Za-z0-9]{20,}$/],
  ];
  for (const [name, value, pattern] of SECRET_FIELDS) {
    if (!value) continue;
    if (/[^\x00-\x7F]/.test(value)) {
      console.warn(`[config][安全] ${name} 包含非 ASCII 字符（可能是从聊天打码预览复制的，如 “…”），请用 fc-env.json 里的真实值！当前值长度 ${value.length}。`);
    } else if (value.startsWith("sk-") || value.startsWith("SEC") || value.includes("access_token=")) {
      // 只对明显是密钥的值校验格式，避免误报自定义值
      const looksBroken = value.length < 24 || (pattern && !pattern.test(value));
      if (looksBroken) console.warn(`[config][安全] ${name} 看起来不是有效格式（长度 ${value.length}），请检查是否截断/打码。`);
    }
  }

  return cfg;
}

module.exports = { loadConfig };
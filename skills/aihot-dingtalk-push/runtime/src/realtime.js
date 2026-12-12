// 实时速递：定时（默认每 10 分钟）增量抓取，有新消息就用 LLM 选 2~3 条速报并推钉钉。
// 去重靠推送状态（state/pushed.json，OSS 或本地 STATE_FILE）里的 URL/标题指纹；
// 未配置任何持久状态时自动跳过（避免每次轮询重复刷屏）。
"use strict";

const { loadConfig } = require("./config.js");
const { fetchSources } = require("./sources.js");
const { chatJson } = require("./llm.js");
const { buildMarkdown } = require("./markdown.js");
const { pushToDingTalk } = require("./dingpush.js");
const { credsOf } = require("./oss.js");
const { urlFp, titleFp, todayKey, loadPushedState, savePushedState } = require("./state.js");
const { semanticDedup } = require("./similar.js");

/** 速报式轻量精选：从“新增候选”里挑最重要的 N 条，简介更短。 */
async function curateFresh(fresh, cfg, pushedTexts = [], opts = {}) {
  const topN = Math.max(1, Number(opts.maxPick) || cfg.realtimeTopN);
  const refill = !!opts.refill;
  const candidates = fresh.slice(0, 60);
  const payloadText = candidates
    .map((r, i) => `${i + 1}. [${r.source}] ${r.title}\n   链接: ${r.url}\n   摘要: ${r.summary || "（无）"}`)
    .join("\n");
  const system = [
    refill
      ? `你是一位资讯值班编辑。上一轮选出的条目里，有一部分因“与今天已推送的事件重复”被剔除，现在需要你补位：从下面这批尚未覆盖的候选里，再选最多 ${topN} 条最重要的速报。`
      : `你是一位资讯值班编辑。以下是一批新出现的消息，请选出其中最重要、最值得用户现在就知道的 TOP ${topN} 条速报。`,
    "要求：",
    "1. 只聚焦 AI 领域：人工智能、大模型、Agent/智能体、AI 应用与产品、算力与芯片、AI 政策与监管、AI 投融资、AI 安全；非 AI 的消息原则上不要选。",
    "2. 宁可少选，不要凑数：确实没有重要消息时输出空数组 []。",
    "3. 必须输出候选编号 n（就是列表前面的序号），并原样复制该候选的链接 url；不要自己编造 url。",
    "4. 同一事件只保留最重要的一条；与“已推送过的内容”重复的事件不要再选。",
    "5. 标题用简洁中文（20 字以内），保留专有名词；每条写一句简介（20~45 字），先结论再关键细节，不编造。",
    "6. 输出必须是 JSON 数组：[{\"n\":3,\"title\":\"...\",\"summary\":\"...\",\"url\":\"...\",\"source\":\"...\",\"reason\":\"推荐理由(15字内)\"}]",
    "7. 只输出 JSON，不要任何其他文字。",
    refill ? "8. 这是补位轮：下方清单里的标题既包含“今天已推送的”、也包含“刚被去重剔除的”（那些事件今天已经覆盖过了）。再选时必须换不同的事件/不同公司/不同主题；候选不够就少选，宁可只选 1 条也不要凑数。" : "",
  ].filter(Boolean).join("\n");
  const exclude = pushedTexts.length
    ? `\n\n【以下事件今天已覆盖过，不要重复推送（即使来源不同、说法不同）】\n${pushedTexts.slice(-40).map((t) => "- " + t).join("\n")}`
    : "";
  const user = `新增消息（${fresh.length} 条）：\n${payloadText}${exclude}\n\n请输出${refill ? `最多 ${topN} 条补位速报` : ` TOP ${topN} 条速报`}的 JSON 数组。`;

  const parsed = await chatJson(
    [
      { role: "system", content: system },
      { role: "user", content: user },
    ],
    cfg,
    { maxTokens: 4096, timeoutMs: 90000, temperature: 0.3 }
  );
  const items = Array.isArray(parsed) ? parsed : parsed && Array.isArray(parsed.items) ? parsed.items : [];
  const picks = items
    .filter((i) => i && i.title)
    .slice(0, topN)
    .map((i) => {
      const n = Number(i.n);
      const cand = Number.isInteger(n) && n >= 1 && n <= candidates.length ? candidates[n - 1] : null;
      const llmUrl = String(i.url || "").trim();
      const llmTitle = String(i.title || "").trim();
      return {
        title: llmTitle,
        summary: String(i.summary || "").trim(),
        // 优先用“源候选”的链接(可靠，且与去重指纹一致)；否则用 LLM 给的合法链接
        url: (cand && cand.url) || (/^https?:\/\//i.test(llmUrl) ? llmUrl : ""),
        source: String(i.source || "").trim() || (cand ? cand.source : "速递"),
        reason: String(i.reason || "").trim(),
        // 去重指纹用两组：源候选的原始 URL/标题 + LLM 输出（后者能拦住“同一事件换了说法”）
        fpUrls: [cand && cand.url, llmUrl].filter(Boolean),
        fpTitles: [cand && cand.title, llmTitle].filter(Boolean),
      };
    })
    .filter((p) => /^https?:\/\//i.test(p.url)); // 无有效链接的丢弃（钉钉要求合法 URL）
  console.log(`[realtime] 速报精选：${picks.length} 条`);
  return picks;
}

/** 两重去重（抽成函数，供“首轮”与“补位轮”复用）：指纹硬过滤 safety-net + 向量语义去重。 */
async function filterDuplicates(picks, cfg, { seenUrls, seenTitles, pushedTexts }) {
  const keptFp = picks.filter((p) => {
    const urls = p.fpUrls && p.fpUrls.length ? p.fpUrls : [p.url];
    const titles = p.fpTitles && p.fpTitles.length ? p.fpTitles : [p.title];
    return !urls.some((u) => u && seenUrls.has(urlFp(u))) && !titles.some((t) => t && seenTitles.has(titleFp(t)));
  });
  const droppedFp = picks.length - keptFp.length;
  let kept = keptFp;
  let droppedSem = [];
  try {
    const r = await semanticDedup(keptFp, pushedTexts || [], cfg);
    kept = r.kept;
    droppedSem = r.dropped;
  } catch (e) {
    console.warn(`[realtime] 语义去重跳过（向量接口异常，不影响推送）: ${e.message}`);
  }
  return { kept, droppedFp, droppedSem };
}

/** 北京时间当前分钟数（FC 时区为 UTC，需手动 +8h）。 */
function beijingMinutes() {
  const now = new Date(Date.now() + 8 * 3600 * 1000);
  return now.getUTCHours() * 60 + now.getUTCMinutes();
}

/** 是否处于静默时段。start/end 为分钟数；null 或相等=关闭；start>end 表示跨午夜（如 23:00-08:00）。 */
function inQuietWindow(start, end, nowMin) {
  if (start == null || end == null || start === end) return false;
  return start < end ? nowMin >= start && nowMin < end : nowMin >= start || nowMin < end;
}

function clockText(min) {
  if (min == null) return "关闭";
  return `${String(Math.floor(min / 60)).padStart(2, "0")}:${String(min % 60).padStart(2, "0")}`;
}

/** 实时速递主流程。 */
async function runRealtime(context = {}) {
  const cfg = loadConfig();
  const started = Date.now();

  // 0. 深夜静默：先于一切（不抓源、不读状态），避免打扰
  const nowMin = beijingMinutes();
  if (inQuietWindow(cfg.realtimeQuietStart, cfg.realtimeQuietEnd, nowMin)) {
    console.log(`[realtime] 静默时段 ${clockText(cfg.realtimeQuietStart)}–${clockText(cfg.realtimeQuietEnd)}，跳过（北京时间 ${clockText(nowMin)}）`);
    return { ok: true, reason: "quiet-hours", quiet: `${clockText(cfg.realtimeQuietStart)}–${clockText(cfg.realtimeQuietEnd)}` };
  }

  const creds = credsOf(context.credentials);
  const hasState = !!(cfg.stateFile || (cfg.ossBucket && creds) || (cfg.stateBackend === "table" && cfg.dingtableMcpUrl));
  if (!hasState) {
    console.warn("[realtime] 未配置持久状态（OSS_BUCKET + RAM 角色 / 本地 STATE_FILE / 台账 STATE_BACKEND=table），无法跨次去重，实时推送已跳过。");
    return { ok: false, reason: "no-state" };
  }

  // 1. 抓源：实时专用源（hnnew/ghevents/…）；RSS 用实时专用列表（RSS_URLS_REALTIME，
  //    未配则回退到 RSS_URLS），与日报的 RSS 彻底分开。
  const cfg2 = {
    ...cfg,
    sources: cfg.realtimeFreshSources && cfg.realtimeFreshSources.length ? cfg.realtimeFreshSources : cfg.sources,
    rssSources: cfg.rssSourcesRealtime && cfg.rssSourcesRealtime.length ? cfg.rssSourcesRealtime : cfg.rssSources,
  };
  const raw = await fetchSources(cfg2, { freshHours: cfg.rssFreshHours });
  if (!raw.length) return { ok: true, reason: "no-candidates" };

  // 2. 读状态 + 增量过滤（OSS 连不上/角色未配 → 本轮跳过，避免重复推送刷屏）
  let state;
  try {
    state = await loadPushedState(cfg, context.credentials);
  } catch (e) {
    console.warn(`[realtime] 读取推送状态失败，本轮跳过: ${e.message}`);
    return { ok: false, reason: "state-unavailable", error: String(e.message).slice(0, 200) };
  }
  const day = todayKey();
  const today = state.days[day] || (state.days[day] = { urls: [], titles: [], lastRunAtMs: 0, pushed: 0 });
  // 实时配额只算“实时”通道（日报的行、以及历史遗留行不算进来）
  const pushedRealtime = today.byChannel && today.byChannel["实时"] != null ? today.byChannel["实时"] : today.pushed || 0;

  // 当天条数上限：防刷屏
  if (cfg.realtimeDailyCap > 0 && pushedRealtime >= cfg.realtimeDailyCap) {
    console.log(`[realtime] 今日实时已推 ${pushedRealtime} 条，达到上限 ${cfg.realtimeDailyCap}，停止今日实时推送`);
    return { ok: true, reason: "daily-cap", pushed: pushedRealtime };
  }

  // 防重入：距上次运行不足间隔则直接跳过（定时触发和手动测试可能重叠）
  const minInterval = cfg.realtimeMinIntervalMinutes * 60000;
  if (Date.now() - (today.lastRunAtMs || 0) < minInterval) {
    console.log(`[realtime] 距上次运行不足 ${cfg.realtimeMinIntervalMinutes} 分钟，跳过`);
    return { ok: true, reason: "interval" };
  }
  today.lastRunAtMs = Date.now();

  const seenUrls = new Set(today.urls || []);
  const seenTitles = new Set(today.titles || []);
  const fresh = raw.filter((r) => !seenUrls.has(urlFp(r.url)) && !seenTitles.has(titleFp(r.title)));
  console.log(`[realtime] 候选 ${raw.length} 条，新增 ${fresh.length} 条`);

  if (!fresh.length) {
    await savePushedState(cfg, context.credentials, state).catch((e) => console.warn(`[state] 保存失败: ${e.message}`));
    return { ok: true, fresh: 0, reason: "nothing-new" };
  }

  // 3. 精选（速报模式）
  let picks;
  if (cfg.dashscopeApiKey) {
    picks = await curateFresh(fresh, cfg, today.texts || []);
  } else {
    picks = fresh.slice(0, cfg.realtimeTopN).map((r) => ({ title: r.title, summary: r.summary, url: r.url, source: r.source, reason: "", fpUrls: [r.url], fpTitles: [r.title] }));
  }
  if (!picks.length) {
    console.log("[realtime] 速报精选为空（模型认为没有值得推送的），跳过");
    await savePushedState(cfg, context.credentials, state).catch((e) => console.warn(`[state] 保存失败: ${e.message}`));
    return { ok: true, picks: 0, reason: "nothing-worth"};
  }

  // 4. 两重去重：指纹硬过滤（safety-net）+ 向量语义去重
  const originalPicks = picks.slice();
  const first = await filterDuplicates(picks, cfg, { seenUrls, seenTitles, pushedTexts: today.texts || [] });
  if (first.droppedFp) console.log(`[realtime] safety-net 二次去重：拦下 ${first.droppedFp} 条已推送过的内容`);
  if (first.droppedSem.length) console.log(`[realtime] 语义去重：拦下 ${first.droppedSem.length} 条同事件的：${first.droppedSem.map((d) => d.title).join(" / ")}`);
  picks = first.kept;

  // 5. 补位：被去重拦掉后不足 N 条时，用“剩余候选”再问模型一轮（要求避开已覆盖事件）
  if (cfg.dashscopeApiKey && picks.length < cfg.realtimeTopN) {
    const need = cfg.realtimeTopN - picks.length;
    const usedFp = new Set();
    for (const p of originalPicks) {
      for (const u of (p.fpUrls && p.fpUrls.length ? p.fpUrls : [p.url])) if (u) usedFp.add(urlFp(u));
    }
    const unused = fresh.filter((c) => !usedFp.has(urlFp(c.url)));
    if (unused.length) {
      console.log(`[realtime] 补位：还差 ${need} 条，从剩余 ${unused.length} 条候选里再选一轮`);
      const excludeTitles = [...(today.texts || []), ...originalPicks.map((p) => p.title)];
      const more = await curateFresh(unused, cfg, excludeTitles, { maxPick: need, refill: true });
      if (more.length) {
        const second = await filterDuplicates(more, cfg, { seenUrls, seenTitles, pushedTexts: excludeTitles });
        if (second.droppedFp) console.log(`[realtime] 补位 safety-net：拦下 ${second.droppedFp} 条`);
        if (second.droppedSem.length) console.log(`[realtime] 补位语义去重：拦下 ${second.droppedSem.length} 条同事件的：${second.droppedSem.map((d) => d.title).join(" / ")}`);
        if (second.kept.length) {
          picks = picks.concat(second.kept);
          console.log(`[realtime] 补位后共 ${picks.length} 条`);
        } else {
          console.log("[realtime] 补位轮的候选也都被去重拦下，维持原有条数");
        }
      } else {
        console.log("[realtime] 补位轮未选出可推送的新事件（候选确实不够）");
      }
    }
  }

  if (!picks.length) {
    console.log("[realtime] 去重后无可推送内容，跳过");
    await savePushedState(cfg, context.credentials, state).catch((e) => console.warn(`[state] 保存失败: ${e.message}`));
    return { ok: true, picks: 0, reason: "all-duplicated"};
  }

  // 4. 组装 + 推送（链接 = 源链接，与日报模式一致：不翻译、不详情页）
  const { title, text } = buildMarkdown(
    picks.map((it) => ({ ...it, link: it.url, originalUrl: it.url })),
    { ...cfg, titlePrefix: cfg.realtimeTitlePrefix }
  );
  const sent = await pushToDingTalk(title, text, cfg);

  // 5. 推送成功后再记指纹与计数（失败则不记，下轮会重试）
  if (sent.status === "sent" || sent.status === "dry-run") {
    for (const p of picks) {
      // 指纹取两组：源候选原始 URL/标题 + LLM 输出（后者能拦住“同一事件换说法”）
      for (const u of (p.fpUrls && p.fpUrls.length ? p.fpUrls : [p.url])) if (u) today.urls.push(urlFp(u));
      for (const t of (p.fpTitles && p.fpTitles.length ? p.fpTitles : [p.title])) if (t) today.titles.push(titleFp(t));
      // 存一份可读标题，下一轮喂给模型做“语义去重”
      today.texts = today.texts || [];
      today.texts.push(p.title);
      // 台账行（stateBackend=table 时用）：指纹取“源候选”那组（下一轮候选带的就是它）
      today.rows = today.rows || [];
      const rowUrl = (p.fpUrls && p.fpUrls[0]) || p.url || "";
      const rowTitle = (p.fpTitles && p.fpTitles[0]) || p.title || "";
      if (rowUrl || rowTitle) {
        today.rows.push({
          title: p.title || "",
          urlFp: rowUrl ? urlFp(rowUrl) : "",
          titleFp: rowTitle ? titleFp(rowTitle) : "",
          source: p.source || "",
          channel: "实时",
          date: todayKey(),
          time: new Date().toISOString(),
        });
      }
    }
    today.pushed = (today.pushed || 0) + picks.length;
    today.byChannel = today.byChannel || {};
    today.byChannel["实时"] = (today.byChannel["实时"] || 0) + picks.length;
    await savePushedState(cfg, context.credentials, state).catch((e) => console.warn(`[state] 保存指纹失败（下轮可能重复推）: ${e.message}`));
  }

  return {
    ok: true,
    candidates: raw.length,
    fresh: fresh.length,
    picks: picks.length,
    sent: sent.status,
    tookMs: Date.now() - started,
  };
}

module.exports = { runRealtime };
// 主流程编排：抓源 → LLM 精选 → 正文抓取+AI翻译 → 上传 OSS(详情页数据)
//               → 组装 markdown（标题链到详情页）→ 推钉钉。
// 供 FC handler（定时触发）和本地调试脚本共用。
"use strict";

const { loadConfig } = require("./config.js");
const { fetchSources } = require("./sources.js");
const { curate } = require("./curate.js");
const { fetchFulltext } = require("./fulltext.js");
const { translateArticle } = require("./translate.js");
const { buildMarkdown } = require("./markdown.js");
const { pushToDingTalk } = require("./dingpush.js");
const { credsOf, ossPut } = require("./oss.js");

/** 东八区日期 YYYY-MM-DD（FC 环境时区为 UTC，不能直接用 new Date） */
function beijingDateStr() {
  return new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
}

/** 跨天去重：从 OSS 读最近一期已推送数据（daily/latest.json）+ 今日实时已推指纹（state/pushed.json）。没配 OSS 或读不到返回 null。 */
async function loadPastPush(cfg, context) {
  const { urlFp, titleFp, todayKey } = require("./state.js");
  // 台账（钉钉多维表）后端：跳天去重直接读台账（托管 Agent 沙箱里没有 OSS 凭证）
  if (cfg.stateBackend === "table" && cfg.dingtableMcpUrl) {
    try {
      const { DingTable } = require("./dingtable.js");
      const dt = new DingTable(cfg);
      const dates = [];
      const nowMs = Date.now() + 8 * 3600 * 1000;
      for (let i = 0; i < 7; i++) dates.push(new Date(nowMs - i * 86400000).toISOString().slice(0, 10));
      const rows = await dt.queryDays(dates);
      const urls = new Set();
      const titles = [];
      const texts = [];
      for (const r of rows) {
        if (r.urlFp) urls.add(r.urlFp);
        if (r.titleFp) titles.push(r.titleFp);
        if (r.title) texts.push(r.title);
      }
      console.log(`[dedup] 台账已载入 ${rows.length} 条历史指纹（近 7 天，含实时与日报）`);
      return { urls, titles, texts };
    } catch (e) {
      console.warn(`[dedup] 读台账失败（本次不启用跳天去重）: ${e.message}`);
      return null;
    }
  }
  const { credsOf, ossGet } = require("./oss.js");
  const creds = credsOf(context.credentials);
  if (!cfg.ossBucket || !creds) return null;
  try {
    const r = await ossGet(creds, cfg, "daily/latest.json");
    if (!r.ok) return null;
    const d = JSON.parse(r.text);
    if (!Array.isArray(d.items)) return null;
    // 统一存“指纹”（归一化 URL + 标题指纹），并保留可读标题供提示词使用
    const urls = new Set();
    const titles = [];
    const texts = [];
    for (const it of d.items) {
      if (it.url) urls.add(urlFp(it.url));
      if (it.title) {
        titles.push(titleFp(it.title));
        texts.push(String(it.title));
      }
    }
    // 合并“今天实时已推”的指纹，避免日报与实时重复
    try {
      const s = await ossGet(creds, cfg, "state/pushed.json");
      if (s.ok) {
        const st = JSON.parse(s.text);
        const today = st.days && st.days[todayKey()];
        if (today) {
          (today.urls || []).forEach((u) => urls.add(u));
          (today.titles || []).forEach((t) => titles.push(t));
          (today.texts || []).forEach((t) => texts.push(t));
        }
      }
    } catch (e) {
      console.warn(`[dedup] 合并实时指纹失败: ${e.message}`);
    }
    return { urls, titles, texts };
  } catch (e) {
    console.warn(`[dedup] 读取历史推送失败（不影响本次运行）: ${e.message}`);
    return null;
  }
}

/** 并发抓正文+翻译（限量 + 并发上限），失败条目用摘要兜底。
 * 默认不启用（FULLTEXT_ENABLED=false）：消息链接直接用源链接，不抓正文、不翻译，
 * 速度快且零额外 token 成本；配好 OSS 详情页后再开启即可显示全文译文。
 * AIHOT 源条目（direct）已自带中文标题/摘要/全文，恒跳过抓取与翻译。 */
async function enrichItems(items, cfg) {
  if (!cfg.fulltextEnabled) {
    console.log("[enrich] 全文翻译未启用（FULLTEXT_ENABLED=false），跳过正文抓取与翻译");
    return items.map((it) => (it.direct ? { ...it } : { ...it, noTextReason: "全文翻译未启用" }));
  }
  const max = Math.min(parseInt("" + cfg.maxFulltext, 10) || 10, items.length);
  const jobs = items.filter((it) => !it.direct).slice(0, max);
  const direct = items.filter((it) => it.direct);
  const CONCURRENCY = 4;
  const enriched = new Array(items.length);
  let cursor = 0;

  async function worker() {
    while (cursor < jobs.length) {
      const i = cursor++;
      const it = jobs[i];
      const out = { ...it };
      try {
        const ft = await fetchFulltext(it.url, cfg);
        if (ft.ok && ft.text) {
          const tr = await translateArticle(it.title, ft.text, cfg);
          if (tr.ok) out.zh = tr.zh;
          else out.noTextReason = "译文生成失败";
        } else {
          out.noTextReason = ft.reason || "原文未公开或不可达";
        }
      } catch (e) {
        console.warn(`[fulltext] ${it.title.slice(0, 20)}… 异常: ${e.message}`);
        out.noTextReason = "抓取异常";
      }
      enriched[jobs.indexOf(it)] = out;
    }
  }
  await Promise.all(Array.from({ length: Math.min(CONCURRENCY, jobs.length) }, worker));

  // 兜底：任何未填位置（direct 跳过 / 超限量 / 未启用全文）都放入条目本身，避免 undefined
  for (let i = 0; i < items.length; i++) {
    if (!enriched[i]) {
      enriched[i] = items[i].direct
        ? { ...items[i] }
        : { ...items[i], noTextReason: max <= 0 ? "未启用全文抓取" : "超出当日翻译配额" };
    }
  }
  console.log(`[enrich] 正文/翻译完成：${enriched.filter((it) => it.zh).length}/${enriched.length} 条有译文（含 ${direct.length} 条 AIHOT 直链）`);
  return enriched;
}

/** 日报链路的去重：指纹硬过滤（safety-net）+ 向量语义去重（与实时同一套判定）。 */
async function filterDailyDuplicates(items, cfg, past) {
  const { urlFp, titleFp } = require("./state.js");
  const { semanticDedup } = require("./similar.js");
  const keptFp = items.filter((it) => {
    if (past && past.urls && it.url && past.urls.has(urlFp(it.url))) return false;
    if (past && past.titles && it.title && past.titles.includes(titleFp(it.title))) return false;
    return true;
  });
  const droppedFp = items.length - keptFp.length;
  let kept = keptFp;
  let droppedSem = [];
  try {
    const r = await semanticDedup(keptFp, (past && past.texts) || [], cfg);
    kept = r.kept;
    droppedSem = r.dropped;
  } catch (e) {
    console.warn(`[dedup] 语义去重跳过（向量接口异常，不影响推送）: ${e.message}`);
  }
  return { kept, droppedFp, droppedSem };
}

async function run(overrides = {}, context = {}) {
  const cfg = Object.assign(loadConfig(), overrides);
  const started = Date.now();
  const stage = (step) => console.log(`[pipeline] ${step} 耗时 ${((Date.now() - started) / 1000).toFixed(1)}s`);

  // 1. 抓取公开热点源（并行，单个源失败自动降级）
  const raw = await fetchSources(cfg, { freshHours: cfg.rssFreshHoursDaily });
  if (!raw.length) throw new Error("没有任何内容源抓到数据，请检查 SOURCES 与网络");
  stage("抓源完成");

  // 2. 精选（带跨天去重：URL 硬过滤 + 已推送标题提示模型）
  const past = await loadPastPush(cfg, context);
  if (past) console.log(`[dedup] 已加载上一期 ${past.urls.size} 个链接 / ${past.titles.length} 个标题用于去重`);
  else console.log("[dedup] 无历史数据（未配 OSS 或暂无上一期），跨天去重未启用");
  let items = cfg.dashscopeApiKey ? await curate(raw, cfg, past) : raw.slice(0, cfg.topN).map((r) => ({ ...r, reason: "" }));
  stage("精选完成");
  if (!items.length) throw new Error("精选结果为空");

  // 2a. 两重去重：指纹硬过滤（safety-net）+ 向量语义去重
  const originalItems = items.slice();
  const firstDedup = await filterDailyDuplicates(items, cfg, past);
  if (firstDedup.droppedFp) console.log(`[dedup] safety-net 二次去重：拦下 ${firstDedup.droppedFp} 条已推送过的内容`);
  if (firstDedup.droppedSem.length) console.log(`[dedup] 语义去重：拦下 ${firstDedup.droppedSem.length} 条同事件的：${firstDedup.droppedSem.map((d) => d.title).join(" / ")}`);
  items = firstDedup.kept;

  // 2b. 补位：去重后不足 TOP_N 时，用“剩余候选”再问一轮（排除首轮全部候选 + 历史已推事件）
  if (cfg.dashscopeApiKey && items.length < cfg.topN) {
    const { urlFp, titleFp } = require("./state.js");
    const usedFp = new Set(originalItems.map((i) => urlFp(i.url)).filter(Boolean));
    const remaining = raw.filter((r) => !usedFp.has(urlFp(r.url)) && !(past && past.urls && past.urls.has(urlFp(r.url))));
    const need = cfg.topN - items.length;
    if (remaining.length) {
      console.log(`[pipeline] 补位：还差 ${need} 条，从剩余 ${remaining.length} 条候选里再选一轮`);
      // 把“已选条目”并入去重集合：curate 会自动做 URL 硬过滤，并把标题写进提示词排除清单
      const exclude = {
        urls: new Set([...((past && past.urls) || []), ...usedFp]),
        titles: [...((past && past.titles) || []), ...originalItems.map((i) => titleFp(i.title)).filter(Boolean)],
        texts: [...((past && past.texts) || []), ...originalItems.map((i) => i.title)],
      };
      try {
        const more = await curate(remaining, cfg, exclude, { maxPick: need, refill: true });
        if (more.length) {
          const secondDedup = await filterDailyDuplicates(more, cfg, exclude);
          if (secondDedup.droppedFp) console.log(`[pipeline] 补位 safety-net：拦下 ${secondDedup.droppedFp} 条`);
          if (secondDedup.droppedSem.length) console.log(`[pipeline] 补位语义去重：拦下 ${secondDedup.droppedSem.length} 条同事件的`);
          if (secondDedup.kept.length) {
            items = items.concat(secondDedup.kept);
            console.log(`[pipeline] 补位后共 ${items.length} 条`);
          } else {
            console.log("[pipeline] 补位轮的候选也都被去重拦下，维持原有条数");
          }
        } else {
          console.log("[pipeline] 补位轮未选出新事件（候选确实不够），维持原有条数");
        }
      } catch (e) {
        console.warn(`[pipeline] 补位失败（不影响已有精选）: ${e.message}`);
      }
    } else {
      console.log("[pipeline] 首轮不足配额，但已无剩余候选可补");
    }
    stage("补位完成");
  }

  // 3. 正文抓取 + AI 翻译（每条约 15~30s；限量并行）
  items = await enrichItems(items, cfg);
  stage("正文/翻译完成");

  // 4. 组装当日数据 → 上传 OSS（详情页数据源）。没配 OSS 或失败 → 链接退回原文。
  const day = beijingDateStr();
  const dayData = { date: day, generatedAt: new Date().toISOString(), items };
  let detailBase = (cfg.detailBaseUrl || "").replace(/\/$/, "");
  let ossOk = false;
  try {
    const creds = credsOf(context.credentials);
    if (cfg.ossBucket && creds) {
      const key = `daily/${day}/items.json`;
      await ossPut(creds, cfg, key, JSON.stringify(dayData));
      // 也给「今天」一个固定键，方便后续做“最新一期”入口
      await ossPut(creds, cfg, "daily/latest.json", JSON.stringify(dayData));
      ossOk = true;
      console.log(`[oss] 已上传 ${key} 与 daily/latest.json`);
    } else if (!cfg.ossBucket) {
      console.warn("[oss] 未配置 OSS_BUCKET：详情页未启用，消息链接将退回原文。");
    } else {
      console.warn("[oss] 无 OSS 凭证：请给函数绑定 RAM 角色。消息链接将退回原文。");
    }
  } catch (e) {
    console.warn(`[oss] 上传失败：${e.message}。消息链接将退回原文。`);
  }
  stage("OSS 上传完成");

  // 5. 消息里的链接：aihot 条目直接链站内页；其余优先详情页；无 OSS 时退回原文
  const forPush = items.map((it, i) => ({
    ...it,
    link: it.direct ? it.url : ossOk && detailBase ? `${detailBase}/d/${day}/${i}` : it.url,
    originalUrl: it.url,
    detailDay: day,
  }));

  // 6. 组装 + 推送
  const { title, text } = buildMarkdown(forPush, cfg);
  const sent = await pushToDingTalk(title, text, cfg);
  stage("推送完成");

  // 7. 台账记账（stateBackend=table 时）：日报/实时共用一张台账，保证跳天与跳通道去重
  if (cfg.stateBackend === "table" && cfg.dingtableMcpUrl && (sent.status === "sent" || sent.status === "dry-run")) {
    try {
      const { urlFp, titleFp, todayKey, loadPushedState, savePushedState } = require("./state.js");
      const st = await loadPushedState(cfg, context.credentials);
      const d = todayKey();
      const day = (st.days[d] = st.days[d] || { urls: [], titles: [], texts: [], rows: [], pushed: 0 });
      for (const it of items) {
        if (!it.url && !it.title) continue;
        day.rows.push({
          title: it.title || "",
          urlFp: it.url ? urlFp(it.url) : "",
          titleFp: it.title ? titleFp(it.title) : "",
          source: it.source || "",
          channel: "日报",
          date: d,
          time: new Date().toISOString(),
        });
      }
      await savePushedState(cfg, context.credentials, st);
      console.log(`[dedup] 已把日报 ${items.length} 条写入台账（供跳天/跳通道去重）`);
    } catch (e) {
      console.warn(`[dedup] 写台账失败（不影响推送）: ${e.message}`);
    }
  }

  // 8. 台账清理（stateBackend=table 时）：删掉 7 天前的行，避免无限增长与查询变慢
  if (cfg.stateBackend === "table" && cfg.dingtableMcpUrl) {
    try {
      const { DingTable } = require("./dingtable.js");
      const dt = new DingTable(cfg);
      const keepDays = 7;
      const cutoff = new Date(Date.now() + 8 * 3600 * 1000 - keepDays * 86400000).toISOString().slice(0, 10);
      const old = await dt.queryBefore(cutoff, 5);
      if (old.length) {
        const res = await dt.deleteRecords(old.map((r) => r.recordId));
        console.log(`[dedup] 台账清理：删除 ${res.deleted} 条（早于 ${cutoff}）`);
      } else {
        console.log(`[dedup] 台账无需清理（没有早于 ${cutoff} 的行）`);
      }
    } catch (e) {
      console.warn(`[dedup] 台账清理失败（不影响推送）: ${e.message}`);
    }
    stage("台账清理完成");
  }

  const summary = {
    ok: true,
    day,
    candidates: raw.length,
    selected: items.length,
    withZh: items.filter((i) => i.zh).length,
    detailPages: ossOk ? `https://fc/${day}` : "off（未配 OSS）",
    sent: sent.status,
    tookMs: Date.now() - started,
  };
  console.log("[pipeline] 完成:", JSON.stringify(summary));
  return summary;
}

module.exports = { run, beijingDateStr, enrichItems };
// Offline companion to the Managed Agent usage guide. Node.js 20+, no dependencies.
import { readFileSync, writeFileSync } from "node:fs";
import { parseArgs } from "node:util";

const help = `用法 / Usage
  node usage-report.mjs --dimension workspace --summary summary.json --trend trend.json --out usage.html
  node usage-report.mjs --dimension agent --agent-version 3 --trend page1.json --trend page2.json --out trend.html
  node usage-report.mjs --dimension session --summary session.json --out session.html

提供同一查询范围的汇总或完整趋势，可同时提供两者。已有文件不会被覆盖。
Supply a summary and/or all trend pages for the same scope. The output must be a new file.
--demo 标注模拟数据 / Mark as simulated data.`;
const hour = 3600000;
const colors = ["#087969", "#5e78d9", "#e9ae4f", "#37aaca", "#ac7cc4", "#85b7ac"];
const periods = { hour: "小时", day: "日", month: "月" };
const metrics = {
  total_tokens: "Token",
  model_call_count: "模型调用",
  tool_call_count: "工具调用",
};
const value = (row, key) => (Number.isFinite(row?.[key]?.value) ? row[key].value : null);
const number = (amount) => (amount == null ? "—" : amount.toLocaleString("en-US"));
const percent = (ratio) => (ratio == null ? "—" : (100 * ratio).toFixed(2) + "%");
const divide = (amount, total) => (amount != null && total > 0 ? amount / total : null);
const escape = (text) =>
  String(text ?? "—")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
const sortBy = (rows, key) =>
  [...rows].sort((left, right) => (value(right.usage, key) ?? -1) - (value(left.usage, key) ?? -1));

function readData(path) {
  const content = readFileSync(path, "utf8");
  try {
    const { data } = JSON.parse(content);
    if (data && typeof data === "object") return data;
  } catch {
    // Do not echo raw service responses in diagnostics.
  }
  throw Error("需要成功查询的 JSON 文件 / Expected a successful JSON response: " + path);
}

function timestamp(text) {
  if (
    typeof text !== "string" ||
    !/(Z|[+-]\d\d:\d\d)$/.test(text) ||
    !Number.isFinite(Date.parse(text))
  ) {
    throw Error("时间戳缺失或无效 / Missing or invalid timestamp");
  }
  return Date.parse(text);
}

// Work in the service's fixed UTC+8 calendar independently of the local machine.
const local = (time) => new Date(time + 8 * hour).toISOString().slice(0, 19).replace("T", " ");
function nextBucket(time, period) {
  if (period !== "month") return time + (period === "hour" ? 1 : 24) * hour;
  const date = new Date(time + 8 * hour);
  return date.setUTCMonth(date.getUTCMonth() + 1) - 8 * hour;
}

function buildSeries(pages, start, end) {
  const period = pages[0].granularity;
  const records = new Map();
  const cursors = new Set();
  for (const [index, page] of pages.entries()) {
    if (
      !Object.hasOwn(periods, period) ||
      page.granularity !== period ||
      !Array.isArray(page.points)
    ) {
      throw Error("趋势格式或粒度不一致 / Invalid trend format or granularity");
    }
    const cursor = page.next_page_token;
    const morePages = index < pages.length - 1;
    if (
      page.has_more !== morePages ||
      Boolean(cursor) !== page.has_more ||
      (cursor && cursors.has(cursor))
    ) {
      throw Error("请按顺序提供完整的趋势分页 / Supply all trend pages in order");
    }
    if (cursor) cursors.add(cursor);
    for (const point of page.points) {
      const time = timestamp(point.start_time);
      if (
        records.has(time) ||
        !point.usage?.total ||
        timestamp(point.end_time) !== nextBucket(time, period)
      ) {
        throw Error("时段重复或格式错误 / Duplicate or invalid bucket");
      }
      records.set(time, point.usage.total);
    }
  }
  const slots = [];
  for (let time = start; time < end; time = nextBucket(time, period)) {
    if (slots.length >= 10000 || nextBucket(time, period) > end)
      throw Error("时间范围过长或未对齐 / Excessive or unaligned range");
    const date = local(time);
    const label =
      period === "day"
        ? date.slice(5, 10).replace("-", "/")
        : period === "month"
          ? date.slice(0, 7)
          : date.slice(5, 16).replace("-", "/");
    slots.push({
      label,
      date: date.slice(0, period === "day" ? 10 : period === "month" ? 7 : 16),
      total: records.get(time),
    });
    records.delete(time);
  }
  if (records.size) throw Error("时段与查询范围不符 / Buckets outside the query range");
  return { slots, period };
}

function table(title, columns, rows) {
  return `<div class="scroll"><table aria-label="${title}"><thead><tr>${columns.map((column) => `<th scope="col">${column}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

function overview(total) {
  const count = (key) => number(value(total, key));
  const items = [
    [
      "总 Token",
      count("total_tokens"),
      `输入 ${count("input_tokens")}<span class="sep">/</span>输出 ${count("output_tokens")}`,
    ],
    [
      "缓存命中率",
      percent(value(total, "cache_hit_ratio")),
      `读取 ${count("cache_read_tokens")} Token`,
    ],
    ["模型调用", count("model_call_count"), `失败 ${count("model_failed_count")} 次`],
    ["工具调用", count("tool_call_count"), `失败 ${count("tool_failed_count")} 次`],
  ];
  return `<section class="overview" aria-label="用量概览">${items.map(([name, amount, hint]) => `<div><h2>${name}</h2><strong>${amount}</strong><small>${hint}</small></div>`).join("")}</section>`;
}

function shortNumber(amount) {
  if (amount >= 1e8) return (amount / 1e8).toFixed(2) + "亿";
  if (amount >= 1e4) return (amount / 1e4).toFixed(1) + "万";
  return number(amount);
}

function chart(slots, key, index) {
  const amounts = slots.map((slot) => value(slot.total, key));
  const peak = Math.max(-1, ...amounts.filter((amount) => amount != null));
  const peakIndex = amounts.indexOf(peak);
  const caption =
    peakIndex < 0
      ? "暂无可比较的数值"
      : `已记录的${key === "total_tokens" ? "用量" : metrics[key]}峰值为 <b>${number(peak)} ${key === "total_tokens" ? "Token" : "次"}</b>（${slots[peakIndex].label}${amounts.filter((amount) => amount === peak).length > 1 ? " 等并列" : ""}）`;
  const bars = slots
    .map(({ total, label }, position) => {
      const amount = amounts[position];
      const shown = amount == null ? (total ? "未知" : "无记录") : shortNumber(amount);
      const height = amount != null && peak > 0 ? (100 * amount) / peak : 0;
      return `<div class="bar-slot ${amount === peak ? "peak" : ""}" title="${label} · ${metrics[key]} · ${amount == null ? shown : number(amount)}">
      <div class="column"><span class="bar ${total ? "" : "missing"}" style="height:${height}%"><b>${shown}</b></span></div>
      <span class="tick">${label}</span></div>`;
    })
    .join("");
  return `<div class="chart" ${index ? "hidden" : ""}><p>${caption}</p><div class="scroll"><div class="bars">${bars}</div></div></div>`;
}

function trendPanel({ slots, period }) {
  const count = slots.filter((slot) => slot.total).length;
  const unit = { hour: "小时", day: "天", month: "个月" }[period];
  const keys = Object.keys(metrics).filter((key) =>
    slots.some((slot) => value(slot.total, key) != null),
  );
  if (!keys.length) keys.push("total_tokens");
  const controls = keys
    .map((key, index) => `<button type="button" aria-pressed="${!index}">${metrics[key]}</button>`)
    .join("");
  return `<section class="card trend">
    <div class="row"><h2>每${periods[period]}用量</h2>${keys.length > 1 ? `<div class="switch" role="group" aria-label="选择趋势指标">${controls}</div>` : ""}</div>
    ${keys.map((key, index) => chart(slots, key, index)).join("")}
    <small>共 ${slots.length} ${unit}，其中 ${count} ${unit}有记录。${count < slots.length ? "斜纹表示无记录，不计为零。" : ""}</small>
  </section>`;
}

function trendDetails({ slots, period }) {
  const rows = slots.map(({ date, total }) => [
    date,
    ...["total_tokens", "input_tokens", "output_tokens", "model_call_count", "tool_call_count"].map(
      (key) =>
        !total && key === "total_tokens"
          ? '<span class="muted">无记录</span>'
          : number(value(total, key)),
    ),
  ]);
  const title = "每" + periods[period] + "明细";
  const heading = { hour: "时段起点", day: "日期", month: "月份" }[period];
  return `<section class="card wide"><h2>${title}</h2>${table(title, [heading, "总 Token", "输入 Token", "输出 Token", "模型调用", "工具调用"], rows)}</section>`;
}

function sharePanel(models, tokens) {
  if (!tokens || models.some((model) => value(model.usage, "total_tokens") == null)) return "";
  const shares = models.map((model) => value(model.usage, "total_tokens") / tokens);
  if (Math.abs(shares.reduce((sum, part) => sum + part, 0) - 1) > 1e-8) return "";
  const items = models.slice(0, 5).map((model, index) => [model.model_name, shares[index]]);
  if (models.length > 5)
    items.push(["其余模型", shares.slice(5).reduce((sum, part) => sum + part, 0)]);
  let offset = 0;
  const arcs = items
    .map(([, share], index) => {
      const size = 100 * share;
      const arc = `<circle cx="60" cy="60" r="51" pathLength="100" stroke="${colors[index]}" stroke-dasharray="${size} ${100 - size}" stroke-dashoffset="-${offset}"/>`;
      offset += size;
      return arc;
    })
    .join("");
  return `<section class="card share"><h2>模型用量占比</h2><p>${shares[0] > 0 && shares[0] !== shares[1] ? `<b>${escape(models[0].model_name)}</b> 用量最高，共 ${number(value(models[0].usage, "total_tokens"))} Token。` : "按各模型的总 Token 计算"}</p>
    <div class="distribution"><div class="ring">
      <svg viewBox="0 0 120 120" fill="none" stroke-width="14" aria-hidden="true" style="transform:rotate(-90deg)">${arcs}</svg>
      <div><strong>${models.length}</strong>个模型</div></div>
      <ul>${items.map(([name, part], index) => `<li><i style="background:${colors[index]}"></i><span>${escape(name)}</span><b>${percent(part)}</b></li>`).join("")}</ul>
    </div></section>`;
}

function breakdown(models, tools, total) {
  const failed = (row) => {
    const amount = value(row, "failed_count");
    return amount > 0 ? `<b class="failed">${number(amount)}</b>` : number(amount);
  };
  const modelRows = models.map(({ model_name, usage }) => [
    escape(model_name),
    number(value(usage, "total_tokens")),
    percent(divide(value(usage, "total_tokens"), value(total, "total_tokens"))),
    number(value(usage, "input_tokens")),
    number(value(usage, "output_tokens")),
    number(value(usage, "call_count")),
    failed(usage),
  ]);
  const toolRows = tools.map(({ source, tool_name, usage }) => {
    const calls = value(usage, "call_count");
    const ratio = divide(calls, value(total, "tool_call_count"));
    const bar =
      ratio != null && ratio <= 1
        ? `<div class="meter"><i style="width:${ratio * 100}%"></i></div>`
        : "";
    return [
      escape(tool_name),
      escape(source),
      number(calls),
      bar + percent(ratio),
      failed(usage),
      percent(divide(value(usage, "failed_count"), calls)),
    ];
  });
  const [first, second] = sortBy(tools, "failed_count");
  const failures = value(first?.usage, "failed_count");
  const highest =
    failures > 0 &&
    failures > (value(second?.usage, "failed_count") ?? 0) &&
    tools.every((tool) => value(tool.usage, "failed_count") != null);
  const summary =
    tools.length > 1 && highest
      ? `<p><b>${escape(first.tool_name)}</b>（${escape(first.source)}）失败次数最多，共 ${number(failures)} 次。</p>`
      : "";
  return (
    (models.length
      ? `<section class="card wide"><h2>模型明细</h2>${table("模型明细", ["模型", "总 Token", "Token 占比", "输入 Token", "输出 Token", "调用次数", "失败次数"], modelRows)}</section>`
      : "") +
    (tools.length
      ? `<section class="card wide"><h2>工具明细</h2>${summary}${table("工具明细", ["工具", "来源", "调用次数", "调用占比", "失败次数", "失败率"], toolRows)}</section>`
      : "")
  );
}

const styles = `
:root{--ink:#182e37;--muted:#536a74;--line:#dfe8ea;--green:#087969;--paper:#fff;color:var(--ink);font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums;background:#f4f7f8}
*{box-sizing:border-box}
body,h1,h2,p,ul{margin:0}
main{max-width:1220px;margin:auto;padding:36px 36px 20px}
header,.row,.identity,.head-actions,.scope,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{margin-bottom:22px}
.identity{justify-content:flex-start}
.mark{width:44px;height:44px;display:grid;place-items:center;border-radius:13px;background:var(--green);color:white}
h1{font-size:25px;letter-spacing:-.5px;line-height:1.35}
h2{font-size:17px;line-height:1.5}
.scope{justify-content:flex-start;color:var(--muted);font-size:13px;margin-top:4px;gap:4px 10px;overflow-wrap:anywhere}
.scope span:first-child{color:var(--green);font-weight:600;white-space:pre-wrap}
button{display:inline-flex;align-items:center;gap:7px;background:white;color:inherit;border:1px solid var(--line);border-radius:8px;padding:9px 14px;cursor:pointer;font:inherit;font-size:13px}
button:hover{color:var(--green);border-color:#9cbdbb}
small,p,footer,.muted{color:var(--muted);font-size:13px}
.demo,.notice{color:#865218;background:#fff5dc;border-radius:10px;padding:8px 13px}
.demo{font-size:13px;font-weight:600}
.notice{font-size:13px;margin:0 0 16px}
.overview{display:grid;grid-template-columns:2fr 1.15fr 1fr 1fr;align-items:center;padding:26px 0 28px;margin-bottom:18px;border-radius:18px;background:linear-gradient(105deg,#073d3c,#125856);color:#fff}
.overview div{padding:0 24px;min-width:0}
.overview div+div{border-left:1px solid #ffffff35}
.overview h2{font-size:14px;color:#c7e1de;font-weight:500}
.overview strong{display:block;font-size:clamp(25px,2.6vw,34px);font-weight:600;letter-spacing:-.8px;line-height:1.25;margin:8px 0 6px;overflow-wrap:anywhere}
.overview div:first-child strong{font-size:clamp(34px,3.8vw,47px);color:#99f3d7;letter-spacing:-1.5px}
.overview small{font-size:13px;color:#d0e5e1;display:block}
.sep{color:#71afa5;margin:0 10px}
.grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:18px}
.card{background:#fff;min-width:0;border:1px solid var(--line);padding:22px 24px;border-radius:16px;box-shadow:0 2px 5px #1b585604}
.wide,.grid.single>*{grid-column:1/-1}
.card p{margin:8px 0 0;overflow-wrap:anywhere}
.card p b{color:var(--ink)}
.switch{display:flex;align-items:center;background:#eff4f4;padding:3px;border-radius:9px}
.switch button{font-size:12px;background:none;color:#526a73;padding:4px 10px;border:0;border-radius:6px}
.switch button[aria-pressed=true]{background:white;color:#07675a;font-weight:600;box-shadow:0 1px 4px #004e4224}
.scroll{overflow-x:auto}
.bars{display:flex;margin:40px 0 12px;position:relative}
.bars:before{content:"";position:absolute;inset:0 0 30px;border-bottom:1px solid #cedadc;background:repeating-linear-gradient(#e9eff0 0px,#e9eff0 1px,transparent 1px,transparent 25%)}
.bar-slot{flex:1 0 68px;text-align:center;position:relative;font-size:12px}
.column{height:145px;display:flex;justify-content:center;align-items:flex-end}
.bar{width:55%;max-width:54px;position:relative;background:#75c7b6;border-radius:6px 6px 0 0}
.peak .bar{background:var(--green)}
.bar b{position:absolute;bottom:calc(100% + 5px);left:50%;transform:translateX(-50%);white-space:nowrap;font-weight:550}
.peak b,.peak .tick{font-weight:700;color:var(--green)}
.bar-slot:hover .bar{filter:brightness(.87)}
.missing{min-height:9px;background:repeating-linear-gradient(-45deg,#d2dcdf 0px,#d2dcdf 2px,#f3f6f7 2px,#f3f6f7 5px);border-radius:2px}
.missing b{font-weight:400;color:var(--muted)}
.tick{display:block;height:30px;line-height:20px;padding-top:10px;color:var(--muted)}
.share{display:flex;flex-direction:column}
.distribution{display:flex;align-items:center;gap:24px;justify-content:space-evenly;flex:1;padding:20px 0 6px}
.ring{width:37%;max-width:156px;position:relative;flex:none}
.ring svg{display:block;width:100%}
.ring div{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:var(--muted);font-size:12px}
.ring strong{font-size:26px;line-height:1.2;color:var(--ink)}
ul{list-style:none;padding:0;flex:1;max-width:540px}
li{display:flex;gap:8px;align-items:center;padding:12px 0;font-size:13px}
li+li{border-top:1px solid #ecf0f2}
li i{flex:none;width:9px;height:9px;border-radius:50%}
li span{overflow-wrap:anywhere}
li b{margin-left:auto}
table{width:100%;border-collapse:collapse;margin:15px 0 0;white-space:nowrap;font-size:13px}
td,th{text-align:right;padding:11px 14px}
th{color:var(--muted);font-weight:500;background:#f4f7f8}
td{border-bottom:1px solid #edf1f2}
tbody tr:last-child td{border:0}
td:first-child,th:first-child{text-align:left;font-weight:550}
td:first-child{max-width:300px;overflow-wrap:anywhere;white-space:normal}
tbody tr:hover{background:#f2faf8}
.meter{display:inline-block;vertical-align:middle;width:110px;background:#edf3f3;overflow:hidden;margin-right:14px;border-radius:3px}
.meter i{height:6px;background:#46ab99;display:block}
.failed{color:#a54928}
footer{margin:20px 0 6px;font-size:12px}
@media(max-width:1100px){.overview div{padding:0 16px}.grid{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)}.distribution{gap:12px}.bar-slot{flex-basis:60px}main{padding:25px 20px}.card{padding:18px}}
@media(max-width:965px){.grid{grid-template-columns:minmax(0,1fr)}.overview{grid-template-columns:1.7fr 1.3fr 1fr 1fr}.overview small{font-size:12px}.overview div{padding:0 12px}.scope{font-size:12px}.meter{width:60px}}
@media(max-width:780px){.overview{grid-template-columns:1fr 1fr 1fr;gap:18px 0;padding:18px 4px}.overview div:first-child{grid-column:1/-1}.overview div:nth-child(2){border:none}.overview div:nth-child(2) small{display:none}.overview strong{font-size:21px}.overview h2{font-size:13px}.overview small{font-size:11px}.bar-slot{flex-basis:55px}.scope{display:block}.scope span{display:block}.mark{display:none}h1{font-size:21px}header{align-items:flex-start;position:relative;margin-bottom:16px}.head-actions button{font-size:0;gap:0;padding:8px;position:absolute;right:0;top:0}.demo{padding:3px 8px}.card{padding:16px}.switch button{padding:4px 7px}main{padding:20px 12px}.grid{gap:12px}.overview{margin-bottom:12px}.meter{display:none}td,th{padding:10px 8px}td:first-child{min-width:100px}.tick,.bar b{font-size:11px}}
@media(max-width:480px){.bar-slot{flex-basis:46px}.distribution{gap:16px}.ring{width:30%}.ring strong{font-size:22px}li{font-size:12px;gap:5px}.overview div{padding:0 9px}.overview strong{font-size:19px}.overview div:first-child strong{font-size:33px}.switch button{font-size:11px}.card p,small,.notice{font-size:12px}.tick{font-size:10px}.bar b{font-size:10px}}
@page{size:A4;margin:12mm}
@media print{*{print-color-adjust:exact;-webkit-print-color-adjust:exact}body,:root{background:#fff}main{padding:0}.head-actions button,.switch,.meter{display:none}.grid{display:block}.card{margin:10px 0;padding:10px 13px;box-shadow:none}.overview,.card,tr{break-inside:avoid}.wide{break-inside:auto}.wide h2{break-after:avoid}.scroll{overflow:visible}table{font-size:10px}td,th{padding:5px 6px}.column{height:95px}.bar-slot{flex-basis:42px}.ring{max-width:96px}.distribution{padding:5px 0}li{padding:4px}.overview{grid-template-columns:1.8fr 1.2fr 1fr 1fr;padding:16px 0}.overview div:first-child{grid-column:auto}.overview div:first-child strong{font-size:29px}.overview small{font-size:10px}.overview strong{font-size:20px}.long .bars{display:none}.long small{display:none}
  header{margin-bottom:12px}.overview{margin-bottom:10px;padding:12px 0}.notice{margin-bottom:8px;padding:6px 10px}
  .bars{margin:30px 0 4px}.column{height:82px}.distribution{justify-content:space-evenly}
  .card h2{font-size:15px}.card p{margin-top:4px}.wide table{margin-top:8px}.wide{padding:9px 12px}
  .wide:not(:has(tbody tr:nth-child(10))){break-inside:avoid}
  .ring{max-width:82px}.card:not(.wide){padding:8px 13px}.tick{padding-top:5px}.bar-slot{min-width:0}}
`;

function render({ dimension, summary, trend = [], demo, "agent-version": version }) {
  if (!["workspace", "agent", "session"].includes(dimension) || (!summary && !trend.length))
    throw Error(help);
  if (version !== undefined && (dimension !== "agent" || !version.trim()))
    throw Error("版本仅用于指定 Agent / Invalid Agent version");
  const session = dimension === "session";
  const data = summary ? readData(summary) : null;
  const pages = trend.map(readData);
  if (
    data &&
    (!data.usage?.total || !Array.isArray(data.usage.models) || !Array.isArray(data.usage.tools))
  )
    throw Error("汇总格式无效 / Invalid summary");
  if (session && (pages.length || data?.query_range))
    throw Error("会话只接受生命周期汇总 / Expected session lifetime summary");
  const sources = data ? [data, ...pages] : pages;
  const scope = session
    ? "单个会话"
    : dimension === "workspace"
      ? "工作空间"
      : "指定 Agent · " + (version ? "版本 " + escape(version) : "全部版本");
  let range = "生命周期累计";
  let series;
  let start, end;
  if (!session) {
    start = timestamp(sources[0].query_range?.start_time);
    end = timestamp(sources[0].query_range?.end_time);
    for (const { query_range: window } of sources) {
      if (
        start >= end ||
        timestamp(window?.start_time) !== start ||
        timestamp(window?.end_time) !== end
      )
        throw Error("实际统计范围不一致或无效 / Mismatched or invalid query range");
    }
    const dates = local(start).endsWith("00:00:00") && local(end).endsWith("00:00:00");
    const first = local(start).slice(0, 10);
    const last = local(end - 1).slice(0, 10);
    range = dates
      ? first + (first === last ? "" : " 至 " + last)
      : local(start) + " 至 " + local(end) + "（不含终点）";
    if (pages.length) series = buildSeries(pages, start, end);
  }
  const updates = [
    ...new Set(
      sources.map((source) =>
        source.data_updated_at == null ? null : timestamp(source.data_updated_at),
      ),
    ),
  ];
  const updated = updates.map((time) => (time == null ? "未知" : local(time))).join("、");
  const notices = [];
  if (updates.length > 1) notices.push("各份数据的更新时间不同，请留意统计差异。");
  if (
    !session &&
    updates.some((time) => time != null) &&
    Math.max(...updates.filter((time) => time != null)) < end
  )
    notices.push("数据更新时间早于统计区间终点，最近的用量可能尚未计入。");
  const total = data?.usage.total;
  const models = sortBy(data?.usage.models ?? [], "total_tokens");
  const tools = sortBy(data?.usage.tools ?? [], "call_count");
  if (
    data &&
    !models.length &&
    !tools.length &&
    !Object.keys(total).some((key) => value(total, key) != null)
  )
    notices.push("暂无用量汇总记录。");
  if (series) {
    const recorded = series.slots.filter((slot) => slot.total);
    const missing = series.slots.filter((slot) => !slot.total);
    if (missing.length)
      notices.push(
        missing.length <= 8
          ? missing.map((slot) => slot.label).join("、") + " 无记录。"
          : missing.length + " 个时段没有记录。",
      );
    const differences = Object.keys(metrics).filter((key) => {
      const amounts = recorded.map((slot) => value(slot.total, key));
      return (
        value(total, key) != null &&
        amounts.length &&
        amounts.every((amount) => amount != null) &&
        amounts.reduce((sum, amount) => sum + amount, 0) !== value(total, key)
      );
    });
    if (differences.length)
      notices.push(
        differences.map((key) => metrics[key]).join("、") +
          "的时段合计与汇总不同，概览使用汇总值。",
      );
  }
  const share = sharePanel(models, value(total, "total_tokens"));
  const title = (demo ? "【模拟数据】" : "") + "Managed Agent 用量报告";
  const info =
    data && (value(total, "turns") != null || value(total, "steps") != null)
      ? `交互 ${number(value(total, "turns"))} 轮 · 执行 ${number(value(total, "steps"))} 步`
      : "";
  return `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title} · ${scope} · ${range}</title>
<style>${styles}</style><noscript><style>button,.switch{display:none}</style></noscript></head>
<body><main>
<header>
  <div class="identity">
    <span class="mark" aria-hidden="true"><svg width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"><path d="M6 21V15M14 21V6"/><path stroke="#92edd0" d="M22 21V11"/></svg></span>
    <div><h1>Managed Agent 用量报告</h1><div class="scope"><span>${scope}</span><span>${range} · 北京时间（UTC+8）</span></div></div>
  </div>
  <div class="head-actions">${demo ? '<span class="demo">模拟数据</span>' : ""}
    <button type="button" id="print" aria-label="打印或存为 PDF"><svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM16 11.5h2"/></svg>打印 / 存为 PDF</button>
  </div>
</header>
${total ? overview(total) : ""}
<div class="row" style="margin:0 0 14px"><small>数据更新时间　${updated}</small><small>${info}</small></div>
${notices.length ? `<div class="notice">${notices.join(" ")}</div>` : ""}
<div class="grid ${series && share ? "" : "single"} ${series?.slots.length > 14 ? "long" : ""}">
  ${series ? trendPanel(series) : ""}
  ${share}
  ${series ? trendDetails(series) : ""}
  ${breakdown(models, tools, total)}
</div>
<footer><span>百炼 CLI · Managed Agent 用量统计</span><span>— 表示未知或无法计算。用量数据不代表实际费用。</span></footer>
</main>
<script>
document.getElementById("print").addEventListener("click",()=>window.print());
const controls = document.querySelectorAll(".switch button");
const charts = document.querySelectorAll(".chart");
controls.forEach((button,index)=>button.addEventListener("click",()=>{
  controls.forEach((control,position)=>{
    control.setAttribute("aria-pressed",String(position===index));
    charts[position].hidden = position!==index;
  });
}));
</script></body></html>`;
}

try {
  const { values } = parseArgs({
    options: {
      dimension: { type: "string" },
      "agent-version": { type: "string" },
      summary: { type: "string" },
      trend: { type: "string", multiple: true },
      out: { type: "string" },
      demo: { type: "boolean" },
      help: { type: "boolean", short: "h" },
    },
  });
  if (values.help) console.log(help);
  else {
    if (!values.out?.toLowerCase().endsWith(".html")) throw Error(help);
    const report = render(values);
    writeFileSync(values.out, report, { flag: "wx", mode: 0o600 });
    console.log("已生成报告 / Report saved: " + values.out);
  }
} catch (error) {
  console.error(
    error.code === "EEXIST"
      ? "输出文件已存在，请换一个文件名 / Output file already exists"
      : error.message,
  );
  process.exitCode = 1;
}

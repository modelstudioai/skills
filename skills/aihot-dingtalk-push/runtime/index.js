// 阿里云函数计算 FC 入口（处理器：index.handler）。
// 同一函数挂两个触发器：定时(每日推送) + HTTP(详情页)，根据事件形状分流。
"use strict";

const { run } = require("./src/pipeline.js");
const { runRealtime } = require("./src/realtime.js");
const { handleDetail } = require("./src/detail.js");

exports.handler = async function (event, context) {
  let e = event;
  if (typeof e === "string") {
    try {
      e = JSON.parse(e);
    } catch {
      // 保持字符串原样（定时触发器的 payload 就是普通字符串）
    }
  }

  try {
    // HTTP 触发器：事件带 httpMethod/headers/path
    if (e && typeof e === "object" && e.httpMethod) {
      return await handleDetail(e.path || "/", e.headers || {}, context.credentials || {});
    }
    // 定时/手动触发：按 payload 分流（realtime-push → 实时速递；其他 → 每日精选）
    const payload = typeof e === "string" ? e : e && typeof e === "object" && e.payload ? String(e.payload) : String(event || "");
    console.log("[fc] 触发 event:", String(event).slice(0, 120));
    if (/realtime/i.test(payload)) {
      const result = await runRealtime(context);
      return { statusCode: 200, body: JSON.stringify(result) };
    }
    const result = await run({}, context);
    return { statusCode: 200, body: JSON.stringify(result) };
  } catch (err) {
    console.error("[fc] 执行失败:", err && err.stack ? err.stack : err);
    throw err; // 让 FC 重试机制接管
  }
};
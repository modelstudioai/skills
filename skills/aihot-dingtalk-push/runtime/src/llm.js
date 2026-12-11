// 百炼（DashScope OpenAI 兼容接口）的统一调用封装。
// 自动关闭思考模式（enable_thinking:false）以控制响应延迟；json_object / enable_thinking
// 不被某个模型支持时逐级降级重试。
"use strict";

const DASHSCOPE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions";

function stripFences(content) {
  return String(content || "")
    .replace(/^```(?:json)?\s*/i, "")
    .replace(/\s*```$/i, "")
    .trim();
}

async function request(payload, cfg, timeoutMs) {
  const res = await fetch(DASHSCOPE_URL, {
    method: "POST",
    headers: { "content-type": "application/json", authorization: `Bearer ${cfg.dashscopeApiKey}` },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(timeoutMs || cfg.llmTimeoutMs || 120000),
  });
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`百炼接口 http ${res.status}: ${txt.slice(0, 300)}`);
  }
  const data = await res.json();
  const content = data && data.choices && data.choices[0] && data.choices[0].message ? data.choices[0].message.content : "";
  if (!content) throw new Error("百炼接口返回空内容");
  return stripFences(content);
}

/**
 * 通用对话。opts: { json:boolean, maxTokens, temperature, timeoutMs, model }
 * json=true 时解析并返回对象数组/对象。
 */
async function chat(messages, cfg, opts = {}) {
  const basePayload = {
    model: opts.model || cfg.qwenModel,
    messages,
    temperature: opts.temperature ?? 0.3,
    max_tokens: opts.maxTokens ?? 4096,
    enable_thinking: false,
  };
  const attempts = [
    opts.json ? { ...basePayload, response_format: { type: "json_object" } } : basePayload,
    basePayload,
    (() => { const p = { ...basePayload }; delete p.enable_thinking; return p; })(),
  ];
  let content = null;
  for (const attempt of attempts) {
    try {
      content = await request(attempt, cfg, opts.timeoutMs);
      break;
    } catch (err) {
      if (!/http 400/.test(String(err))) throw err;
      const what = attempt.response_format ? "json_object" : attempt.enable_thinking !== undefined ? "enable_thinking" : "参数";
      console.warn(`[llm] ${what} 不被模型支持（400），降级重试`);
    }
  }
  if (content === null) throw new Error("百炼接口多次 400，请检查 QWEN_MODEL 与参数兼容性");
  if (!opts.json) return content;

  let parsed;
  try {
    parsed = JSON.parse(content);
  } catch (e) {
    throw new Error(`LLM 输出不是有效 JSON: ${content.slice(0, 200)}`);
  }
  return parsed;
}

/** 输出 JSON 的对话。 */
async function chatJson(messages, cfg, opts = {}) {
  return chat(messages, cfg, { ...opts, json: true });
}

module.exports = { chat, chatJson };
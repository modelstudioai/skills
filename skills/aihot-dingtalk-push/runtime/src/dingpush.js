// 钉钉自定义机器人推送：HMAC-SHA256 加签 + markdown 消息。
"use strict";

const crypto = require("node:crypto");

/**
 * 加签：timestamp + "\n" + secret 做 HMAC-SHA256，base64 后 URL 编码，
 * 拼到 webhook 的 query 上。机器人安全设置选「加签」时必填 secret。
 */
function signedUrl(webhook, secret) {
  if (!secret) return webhook;
  const ts = Date.now();
  const stringToSign = `${ts}\n${secret}`;
  const sign = crypto.createHmac("sha256", secret).update(stringToSign).digest("base64");
  const sep = webhook.includes("?") ? "&" : "?";
  return `${webhook}${sep}timestamp=${ts}&sign=${encodeURIComponent(sign)}`;
}

async function pushToDingTalk(title, text, cfg) {
  if (!cfg.dingWebhookUrl || cfg.dryRun) {
    console.log(`[ding] dry-run/未配置 webhook，不发送。标题：${title}`);
    console.log(text);
    return { status: "dry-run", title, length: text.length };
  }

  const url = signedUrl(cfg.dingWebhookUrl, cfg.dingSecret);
  const payload = {
    msgtype: "markdown",
    markdown: { title: title.slice(0, 50), text },
    at: { isAtAll: false },
  };

  const res = await fetch(url, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(15000),
  });
  const body = await res.text();
  let errcode = -1;
  let errmsg = body.slice(0, 200);
  try {
    const j = JSON.parse(body);
    errcode = j.errcode;
    errmsg = j.errmsg || errmsg;
  } catch {
    // 非 JSON 响应
  }
  if (errcode !== 0) {
    throw new Error(`钉钉返回错误 ${errcode}：${errmsg}（http ${res.status}）`);
  }
  console.log(`[ding] 推送成功: ${title}`);
  return { status: "sent", title, length: text.length };
}

module.exports = { pushToDingTalk, signedUrl };
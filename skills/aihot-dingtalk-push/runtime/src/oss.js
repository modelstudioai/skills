// 极简 OSS 客户端（无 SDK，纯 fetch + 签名 v1）。
// 凭证来自 FC 环境注入的 RAM 角色 STS（context.credentials，推荐），
// 或环境变量 ACCESS_KEY_ID / ACCESS_KEY_SECRET（不推荐，仅备选）。
"use strict";

const crypto = require("node:crypto");

function canonicalResource(bucket, key) {
  return `/${bucket}/${key}`;
}

/** OSS 签名 v1：method + Content-MD5 + Content-Type + Date + CanonicalizedOSSHeaders + CanonicalizedResource */
function sign(method, contentType, date, stsToken, resource) {
  const ossHeaders = stsToken ? `x-oss-security-token:${stsToken}\n` : "";
  return `${method}\n\n${contentType || ""}\n${date}\n${ossHeaders}${resource}`;
}

function hmac(key, str) {
  return crypto.createHmac("sha1", key).update(str).digest("base64");
}

function credsOf(credentials) {
  // FC RAM 角色注入的 STS 凭证
  if (credentials && credentials.accessKeyId && credentials.accessKeySecret) {
    return {
      accessKeyId: credentials.accessKeyId,
      accessKeySecret: credentials.accessKeySecret,
      securityToken: credentials.securityToken || "",
    };
  }
  // 备选：环境变量里的长期 AccessKey
  if (process.env.ACCESS_KEY_ID && process.env.ACCESS_KEY_SECRET) {
    return {
      accessKeyId: process.env.ACCESS_KEY_ID,
      accessKeySecret: process.env.ACCESS_KEY_SECRET,
      securityToken: process.env.ACCESS_KEY_SECURITY_TOKEN || "",
    };
  }
  return null;
}

function host(cfg) {
  // 固定用经典域名 {bucket}.oss-{region}.aliyuncs.com：
  // 2020 年前创建的桶只有这个域名（新式 {bucket}.{region}.aliyuncs.com 会 NXDOMAIN）；
  // 新桶也兼容经典域名，所以这是最稳的选择。
  return `${cfg.ossBucket}.oss-${cfg.ossRegion}.aliyuncs.com`;
}

/** PUT 对象（JSON）。返回 true/false。 */
async function ossPut(creds, cfg, key, body, contentType = "application/json; charset=utf-8") {
  const h = host(cfg);
  const date = new Date().toUTCString();
  const headers = { "content-type": contentType, date };
  if (creds.securityToken) headers["x-oss-security-token"] = creds.securityToken;
  const stringToSign = sign("PUT", contentType, date, creds.securityToken, canonicalResource(cfg.ossBucket, key));
  headers.authorization = `OSS ${creds.accessKeyId}:${hmac(creds.accessKeySecret, stringToSign)}`;
  let res;
  try {
    res = await fetch(`https://${h}/${key}`, { method: "PUT", headers, body, signal: AbortSignal.timeout(30000) });
  } catch (e) {
    throw new Error(`OSS 网络失败: PUT https://${h}/${key} → ${e.message}（检查 OSS_BUCKET/OSS_REGION 是否与桶实际地域一致、函数是否允许访问公网）`);
  }
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`OSS PUT ${key} 失败 http ${res.status}: ${txt.slice(0, 200)}`);
  }
  return true;
}

/** GET 对象。返回 { ok, text, status }。 */
async function ossGet(creds, cfg, key) {
  const h = host(cfg);
  const date = new Date().toUTCString();
  const headers = { date };
  if (creds.securityToken) headers["x-oss-security-token"] = creds.securityToken;
  const stringToSign = sign("GET", "", date, creds.securityToken, canonicalResource(cfg.ossBucket, key));
  headers.authorization = `OSS ${creds.accessKeyId}:${hmac(creds.accessKeySecret, stringToSign)}`;
  let res;
  try {
    res = await fetch(`https://${h}/${key}`, { headers, signal: AbortSignal.timeout(20000) });
  } catch (e) {
    throw new Error(`OSS 网络失败: GET https://${h}/${key} → ${e.message}（检查 OSS_BUCKET/OSS_REGION 是否与桶实际地域一致、函数是否允许访问公网）`);
  }
  if (res.status === 404) return { ok: false, status: 404 };
  if (!res.ok) return { ok: false, status: res.status };
  return { ok: true, status: 200, text: await res.text() };
}

module.exports = { credsOf, ossPut, ossGet };
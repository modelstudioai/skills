#!/usr/bin/env node
/**
 * 百炼模型下线预警。
 *
 * 流程（每一步都是实时抓取，不内置任何下线清单）：
 *
 * 1. 抓百炼文档页 `model-depreciation`，在其中找出最新的「将下线」小节，
 *    解析出该小节指向的阿里云公告链接（`https://www.aliyun.com/notice/<id>`）。
 * 2. 用公告详情接口取该公告正文，解析「模型名称 / 推荐替换模型」表格与下线时间。
 * 3. 用 `bl monitor models` 拉账号最近实际调用的模型，与上表比对，命中即预警。
 *
 * 凭证只有一个来源：运行环境已把 access_token 写入 BAILIAN_CONFIG_DIR 下的 config.json。
 * 本脚本不登录、不换 token、不读 AK/SK，只把 BAILIAN_CONFIG_DIR 指过去，让所有 bl 子命令复用同一份登录态。
 *
 * 内置模块 only，Node 22.13+。
 *
 * 用法：
 *   node scripts/check_model_deprecation.mjs --days 7
 */
import { spawnSync } from "node:child_process"
import { accessSync, constants, readdirSync, readFileSync, statSync } from "node:fs"
import { homedir } from "node:os"
import { dirname, join } from "node:path"
import { pathToFileURL } from "node:url"

const TIMEOUT = 180

const DOC_URL = "https://docs.bailian.console.aliyun.com/zh/model-studio/model-depreciation"
const NOTICE_DETAIL_API = "https://t.aliyun.com/abs/bulletin/bulletinDetail"
const NOTICE_PAGE_PREFIX = "https://www.aliyun.com/notice/"

const USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 " +
  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

// bl 登录态只有一个来源：运行环境把 access_token 写在 BAILIAN_CONFIG_DIR 下的 config.json。
// 本脚本不登录、不换 token、不读 AK/SK，只把 BAILIAN_CONFIG_DIR 指过去让 bl 子命令复用同一份登录态。
// 应用内由 Service 注入 dataDir/bailian-config；脱离应用运行时默认读 ~/.bailian。
const DEFAULT_CONFIG_FILE = join(process.env.BAILIAN_CONFIG_DIR || join(homedir(), ".bailian"), "config.json")

class SkillError extends Error {}
class BlMissingError extends Error {}

let configFile = DEFAULT_CONFIG_FILE
let consoleRegion = null

function setConfigFile(path) {
  configFile = path ? expandHome(path) : DEFAULT_CONFIG_FILE
}

function setConsoleRegion(region) {
  consoleRegion = region || null
}

function expandHome(path) {
  if (path === "~") return homedir()
  if (path.startsWith("~/")) return join(homedir(), path.slice(2))
  return path
}

const isDict = (value) => value !== null && typeof value === "object" && !Array.isArray(value)

function typeName(value) {
  if (value === null || value === undefined) return "NoneType"
  if (Array.isArray(value)) return "list"
  if (isDict(value)) return "dict"
  if (typeof value === "string") return "str"
  if (typeof value === "number") return Number.isInteger(value) ? "int" : "float"
  return typeof value
}

function nowIso() {
  const date = new Date()
  const pad = (value, width = 2) => String(value).padStart(width, "0")
  const offset = -date.getTimezoneOffset()
  const sign = offset >= 0 ? "+" : "-"
  const abs = Math.abs(offset)
  const ms = date.getMilliseconds()
  const micros = ms > 0 ? `.${pad(ms, 3)}000` : ""
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}${micros}` +
    `${sign}${pad(Math.floor(abs / 60))}:${pad(abs % 60)}`
}

// ---------- HTTP 抓取 ----------

function isFile(path) {
  try { return statSync(path).isFile() } catch { return false }
}

function isExecutable(path) {
  try { accessSync(path, constants.X_OK); return true } catch { return false }
}

function which(name) {
  const exts = process.platform === "win32"
    ? (process.env.PATHEXT ?? ".EXE;.CMD;.BAT;.COM").split(";")
    : [""]
  for (const dir of (process.env.PATH ?? "").split(process.platform === "win32" ? ";" : ":")) {
    if (!dir) continue
    for (const ext of exts) {
      const candidate = join(dir, name + ext)
      if (isFile(candidate) && isExecutable(candidate)) return candidate
    }
  }
  return null
}

function httpGetCurl(url, headers, timeout) {
  const curl = which("curl")
  if (!curl) throw new SkillError("curl 不可用")
  const args = [curl, "-sSL", "--compressed", "--max-time", String(timeout)]
  for (const [key, value] of Object.entries(headers)) args.push("-H", `${key}: ${value}`)
  args.push(url)
  const done = spawnSync(args[0], args.slice(1), {
    encoding: "utf8",
    timeout: (timeout + 10) * 1000,
    maxBuffer: 64 * 1024 * 1024,
  })
  if (done.error) throw new SkillError(done.error.message)
  if (done.status !== 0) {
    throw new SkillError((done.stderr || "").trim().slice(0, 300) || `curl 退出码 ${done.status}`)
  }
  return done.stdout ?? ""
}

/** 先走 fetch；本机有 TLS 中间代理导致证书校验失败时，退回系统 curl。 */
async function httpGet(url, extraHeaders = null, timeout = 60) {
  const headers = {
    "User-Agent": USER_AGENT,
    Accept: "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    ...(extraHeaders ?? {}),
  }

  let reason
  try {
    const response = await fetch(url, { headers, signal: AbortSignal.timeout(timeout * 1000) })
    if (!response.ok) throw new SkillError(`请求 ${url} 返回 HTTP ${response.status}`)
    return await response.text()
  } catch (error) {
    if (error instanceof SkillError) throw error
    reason = error?.message ?? String(error)
  }

  // SSL 证书链问题（企业代理/自签证书）用 curl 兜底，curl 走系统信任链
  try {
    return httpGetCurl(url, headers, timeout)
  } catch (error) {
    throw new SkillError(`请求 ${url} 失败：${reason}（curl 兜底也失败：${error.message}）`)
  }
}

// ---------- 第一步：在文档页里找最新「将下线」公告链接 ----------

const HEADING_RE = /(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日\s*(将下线|已下线)/g
// 文档页里链接同时存在 HTML 属性与 RSC 转义两种写法，正斜杠可能被转义
const NOTICE_LINK_RE = /www\.aliyun\.com(?:\\\/|\/)notice(?:\\\/|\/)(\d+)/g

function dateKey(year, month, day) {
  return `${String(Number(year)).padStart(4, "0")}-${String(Number(month)).padStart(2, "0")}-${String(Number(day)).padStart(2, "0")}`
}

/**
 * 从文档页解析出所有「x年x月x日将下线/已下线」小节及其公告链接。
 *
 * Returns: [{date, status, noticeId, noticeUrl}]
 */
async function discoverDeprecationEntries(docUrl = DOC_URL) {
  const page = await httpGet(docUrl, { Accept: "text/html,application/xhtml+xml" }, 90)
  const headings = [...page.matchAll(HEADING_RE)]
  if (headings.length === 0) {
    throw new SkillError("文档页里没有找到任何「x年x月x日将下线/已下线」小节，页面结构可能已变更。")
  }

  const entries = new Map()
  for (let idx = 0; idx < headings.length; idx += 1) {
    const match = headings[idx]
    const matchEnd = match.index + match[0].length
    // 公告链接紧跟在小节标题之后，截到下一个标题为止，避免串到下一节的链接
    const chunkEnd = idx + 1 < headings.length ? headings[idx + 1].index : page.length
    const chunk = page.slice(matchEnd, Math.min(chunkEnd, matchEnd + 4000))
    const ids = [...chunk.matchAll(NOTICE_LINK_RE)].map((found) => found[1])
    if (ids.length === 0) continue
    const date = dateKey(match[1], match[2], match[3])
    const key = `${date}|${match[4]}|${ids[0]}`
    if (!entries.has(key)) {
      entries.set(key, {
        date,
        status: match[4],
        noticeId: ids[0],
        noticeUrl: `${NOTICE_PAGE_PREFIX}${ids[0]}`,
      })
    }
  }
  if (entries.size === 0) {
    throw new SkillError("文档页里找到了下线小节，但没有解析出对应的公告链接。")
  }
  return [...entries.values()].sort((a, b) => {
    if (a.date !== b.date) return a.date < b.date ? 1 : -1
    if (a.noticeId !== b.noticeId) return a.noticeId < b.noticeId ? 1 : -1
    return 0
  })
}

/** 优先取最新一条「将下线」；没有待下线公告时退回最新一条「已下线」。 */
function pickLatestEntry(entries) {
  const upcoming = entries.filter((entry) => entry.status === "将下线")
  return upcoming.length > 0 ? upcoming[0] : entries[0]
}

// ---------- 第二步：抓公告正文并解析下线清单 ----------

/** 取阿里云公告详情 JSON。接口只认 www.aliyun.com 的 Origin/Referer。 */
async function fetchNoticeDetail(noticeId) {
  const url = `${NOTICE_DETAIL_API}?id=${noticeId}&language=zh&website=cn`
  const text = await httpGet(url, {
    Accept: "application/json, text/plain, */*",
    Origin: "https://www.aliyun.com",
    Referer: `${NOTICE_PAGE_PREFIX}${noticeId}`,
  })
  let payload
  try {
    payload = JSON.parse(text)
  } catch {
    throw new SkillError(`公告详情接口返回的不是 JSON（公告 ${noticeId}）：${text.slice(0, 200)}`)
  }
  if (!payload.success) {
    throw new SkillError(`公告详情接口返回失败（公告 ${noticeId}）：${payload.message || text.slice(0, 200)}`)
  }
  const info = (payload.data || {}).info || {}
  if (!isDict(info) || Object.keys(info).length === 0) {
    throw new SkillError(`公告详情接口没有返回正文（公告 ${noticeId}）。`)
  }
  return info
}

const TAG_RE = /<[^>]+>/g
const NAMED_ENTITIES = {
  amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: "\u00a0",
  copy: "©", reg: "®", trade: "™", hellip: "…", mdash: "—", ndash: "–",
  ldquo: "“", rdquo: "”", lsquo: "‘", rsquo: "’", middot: "·", times: "×",
}

function htmlUnescape(text) {
  return text.replace(/&(#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);/g, (whole, entity) => {
    if (entity.startsWith("#x") || entity.startsWith("#X")) {
      const code = Number.parseInt(entity.slice(2), 16)
      return Number.isFinite(code) ? String.fromCodePoint(code) : whole
    }
    if (entity.startsWith("#")) {
      const code = Number.parseInt(entity.slice(1), 10)
      return Number.isFinite(code) ? String.fromCodePoint(code) : whole
    }
    return NAMED_ENTITIES[entity.toLowerCase()] ?? whole
  })
}

function stripTags(fragment) {
  const text = String(fragment ?? "").replace(TAG_RE, " ")
  return htmlUnescape(text).replace(/\s+/g, " ").trim()
}

const MODEL_NAME_RE = /^[A-Za-z][A-Za-z0-9._-]*$/

/**
 * 从公告正文里解析「模型名称 / 推荐替换模型」表格。
 *
 * Returns: {rows, warnings}
 */
function parseModelTable(contentHtml, contentText = "") {
  const warnings = []
  const rowsOut = []

  const trList = [...String(contentHtml ?? "").matchAll(/<tr[^>]*>(.*?)<\/tr>/gis)].map((found) => found[1])
  const grid = []
  for (const tr of trList) {
    const cells = [...tr.matchAll(/<t[dh][^>]*>(.*?)<\/t[dh]>/gis)].map((found) => stripTags(found[1]))
    if (cells.length > 0) grid.push(cells)
  }

  let headerIdx = null
  for (let i = 0; i < grid.length; i += 1) {
    if (grid[i].some((cell) => cell.includes("模型名称") || cell === "模型")) {
      headerIdx = i
      break
    }
  }

  let modelCol = null
  let replCol = null
  if (headerIdx !== null) {
    const header = grid[headerIdx]
    for (let i = 0; i < header.length; i += 1) {
      const cell = header[i]
      if (modelCol === null && cell.includes("模型名称")) modelCol = i
      if (replCol === null && (cell.includes("替换") || cell.includes("推荐模型"))) replCol = i
    }
    if (modelCol === null) modelCol = 0

    for (const cells of grid.slice(headerIdx + 1)) {
      if (modelCol >= cells.length) continue
      const model = cells[modelCol].trim()
      if (!MODEL_NAME_RE.test(model)) continue
      const replacement = replCol !== null && replCol < cells.length ? cells[replCol].trim() : ""
      rowsOut.push({ model, replacement })
    }
  }

  if (rowsOut.length > 0) return { rows: rowsOut, warnings }

  // 表格结构不认识时，退回纯文本里「关键词 + 型号」成对出现的写法
  const fallback = /([A-Za-z][A-Za-z0-9._-]{2,})\s*(?:替换为|替换成|建议使用|推荐替换模型[:：]?\s*)([A-Za-z][A-Za-z0-9._-]{2,})/g
  for (const match of String(contentText ?? "").matchAll(fallback)) {
    rowsOut.push({ model: match[1], replacement: match[2] })
  }

  if (rowsOut.length === 0) {
    warnings.push("公告正文里没有解析出下线模型表格，需人工阅读公告确认清单。")
  }
  return { rows: rowsOut, warnings }
}

/** 解析「影响时间 / 停止新购」两个关键时间点。 */
function parseOfflineTime(contentText) {
  const out = { offlineAt: "", eomAt: "" }
  const text = String(contentText ?? "")
  const impact = /影响时间\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*(\d{1,2})\s*[:：]\s*(\d{2})(?:\s*[:：]\s*(\d{2}))?)?/.exec(text)
  if (impact) {
    const hour = impact[4] || "00"
    const minute = impact[5] || "00"
    const second = impact[6] || "00"
    out.offlineAt = `${String(Number(impact[1])).padStart(4, "0")}-${String(Number(impact[2])).padStart(2, "0")}-${String(Number(impact[3])).padStart(2, "0")} ` +
      `${String(Number(hour)).padStart(2, "0")}:${String(Number(minute)).padStart(2, "0")}:${String(Number(second)).padStart(2, "0")}`
  }
  const eom = /(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日[^）)]{0,24}停止新购/.exec(text)
  if (eom) {
    out.eomAt = `${String(Number(eom[1])).padStart(4, "0")}-${String(Number(eom[2])).padStart(2, "0")}-${String(Number(eom[3])).padStart(2, "0")}`
  }
  return out
}

function buildDeprecation(noticeId, info, noticeUrl, entry) {
  const details = Array.isArray(info.detailList) ? info.detailList : []
  let chosen = null
  for (const item of details) {
    if (String(item?.language ?? "").toLowerCase().startsWith("zh")) {
      chosen = item
      break
    }
  }
  if (chosen === null && details.length > 0) chosen = details[0]
  chosen = chosen || {}

  const contentHtml = chosen.contentHtml || ""
  const contentText = chosen.content || stripTags(contentHtml)

  const { rows, warnings } = parseModelTable(contentHtml, contentText)
  const times = parseOfflineTime(contentText)
  if (!times.offlineAt && entry.date) {
    times.offlineAt = `${entry.date} 00:00:00`
    warnings.push("公告正文里没有解析到影响时间，暂用文档页小节标题的日期。")
  }

  for (const row of rows) row.offlineAt = times.offlineAt

  const title = info.title || chosen.title || ""

  return {
    noticeId,
    noticeUrl: noticeUrl || chosen.url || `${NOTICE_PAGE_PREFIX}${noticeId}`,
    noticeTitle: title,
    status: entry.status || "",
    offlineAt: times.offlineAt,
    eomAt: times.eomAt,
    models: rows,
    warnings,
  }
}

/** 离线模式：直接读一份公告详情接口返回的 JSON（调试/回归用）。 */
function loadNoticeFromJson(path) {
  let text
  try {
    text = readFileSync(path, "utf8")
  } catch (error) {
    if (error?.code === "ENOENT") throw new SkillError(`公告 JSON 不存在：${path}`)
    throw new SkillError(`公告 JSON 无法读取或解析（${path}）：${error?.message ?? error}`)
  }
  let payload
  try {
    payload = JSON.parse(text)
  } catch (error) {
    throw new SkillError(`公告 JSON 无法读取或解析（${path}）：${error?.message ?? error}`)
  }
  let info = payload
  if (isDict(payload) && "data" in payload) info = (payload.data || {}).info || {}
  if (!isDict(info) || Object.keys(info).length === 0) {
    throw new SkillError(`公告 JSON 里没有 data.info 结构：${path}`)
  }
  const entry = { status: "将下线", date: "", noticeId: String(info.id || "") }
  return buildDeprecation(String(info.id || ""), info, "", entry)
}

// ---------- bl CLI：拉账号实际调用的模型 ----------

/**
 * 返回可执行的 bl 命令前缀。
 *
 * 应用内 vendor 的 bailian.mjs 是 node 脚本、没有执行位，直接按可执行文件跑会失败，
 * 所以 .mjs 一律用 BAILIAN_NODE（或 PATH 里的 node）启动。
 */
function blCommand() {
  const raw = process.env.BAILIAN_BIN
  if (raw) {
    if (raw.endsWith(".mjs")) {
      const node = process.env.BAILIAN_NODE || which("node")
      if (node && isFile(raw)) return [node, raw]
    } else if (isExecutable(raw)) {
      return [raw]
    }
  }

  const home = homedir()
  const candidates = [which("bl"), "/opt/homebrew/bin/bl", "/usr/local/bin/bl", join(home, ".npm-global", "bin", "bl")]
  try {
    const nodeRoot = join(home, ".nvm", "versions", "node")
    const dirs = readdirSync(nodeRoot).sort().reverse()
    for (const dir of dirs) candidates.push(join(nodeRoot, dir, "bin", "bl"))
  } catch { /* 未安装 nvm */ }
  for (const path of candidates) {
    if (path && isExecutable(path)) return [path]
  }
  return null
}

/** 百炼 console 网关的瞬时限流：实测 180ms 即返回、随后同一命令可成功，值得重试。 */
const THROTTLE_RE = /BailianGateway\.FlowControl\.Throttled/
/** 限流重试的退避序列（毫秒，带 ±20% 抖动）：共重试 3 次。 */
const THROTTLE_BACKOFF_MS = [400, 900, 1800]

/** 同步睡眠：脚本主体是 spawnSync 的同步流程，退避不能用 await。 */
function sleepSync(ms) {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms)
}

/** 所有 bl 子命令只复用 config.json 里已有的登录态，不登录、不换 token。 */
function runBl(args, timeout) {
  const prefix = blCommand()
  if (!prefix) throw new BlMissingError("bl")
  const env = { ...process.env, HOME: process.env.HOME || homedir(), BAILIAN_CONFIG_DIR: dirname(configFile) }
  const cmd = [...prefix, ...consoleArgs(args)]
  for (let attempt = 0; ; attempt += 1) {
    const done = spawnSync(cmd[0], cmd.slice(1), {
      env,
      encoding: "utf8",
      timeout: timeout * 1000,
      maxBuffer: 64 * 1024 * 1024,
    })
    if (done.error?.code === "ETIMEDOUT") return [-1, "bl 命令执行超时"]
    if (done.error) throw new SkillError(`bl 启动失败：${done.error.message}`)
    const code = done.status ?? -1
    const text = `${done.stdout ?? ""}${done.stderr ?? ""}`
    // 只对网关限流重试：登录态失效、参数错误重试也不会变好，白白拖长巡检。
    if (code === 0 || attempt >= THROTTLE_BACKOFF_MS.length || !THROTTLE_RE.test(text)) return [code, text]
    sleepSync(Math.round(THROTTLE_BACKOFF_MS[attempt] * (0.8 + Math.random() * 0.4)))
  }
}

/** console 网关区域只对 monitor/log 系命令生效，auth 等命令不接受该 flag。 */
function consoleArgs(args) {
  if (consoleRegion && args.length > 0 && (args[0] === "monitor" || args[0] === "log")) {
    return [...args, "--console-region", consoleRegion]
  }
  return args
}

function parseBlJson(text) {
  if (!text) return null
  const objStart = text.indexOf("{")
  const arrStart = text.indexOf("[")
  const start = objStart >= 0 && arrStart >= 0 ? Math.min(objStart, arrStart) : Math.max(objStart, arrStart)
  if (start < 0) return null
  const lastChar = text[start] === "{" ? "}" : "]"
  try {
    return JSON.parse(text.slice(start))
  } catch { /* 末尾可能带日志，继续回溯 */ }
  for (let i = text.lastIndexOf(lastChar); i > start; i -= 1) {
    try {
      return JSON.parse(text.slice(start, i + 1))
    } catch {
      continue
    }
  }
  return null
}

// ---------- 凭证：只读 config.json 里的 access_token ----------

const CONFIG_HINT = () => "本脚本不登录、不读取 AK/SK，只复用已有的 bl 登录态：\n" +
  "  · 在 QwenWork 应用里运行：登录态由应用维护在 dataDir/bailian-config/config.json，点「设置」保存 AK/SK 或刷新首页即可续期；\n" +
  "  · 脱离应用运行：先执行 `bl auth login --open-api` 把 access_token 写入 ~/.bailian/config.json，\n" +
  `    或用 --config-file / BAILIAN_CONFIG_DIR 指向别的目录（当前读取 ${configFile}）。`

function loadBlConfig() {
  let data
  try {
    data = JSON.parse(readFileSync(configFile, "utf8"))
  } catch (error) {
    if (error?.code === "ENOENT") {
      throw new SkillError(`bl 配置文件不存在：${configFile}。\n${CONFIG_HINT()}`)
    }
    throw new SkillError(`bl 配置文件无法读取或不是合法 JSON（${configFile}）：${error?.message ?? error}`)
  }
  if (!isDict(data)) throw new SkillError(`bl 配置文件顶层不是对象：${configFile}`)
  const token = data.access_token
  if (typeof token !== "string" || !token.trim()) {
    throw new SkillError(`bl 配置文件中没有 access_token 字段（${configFile}），登录态缺失或未刷新。\n${CONFIG_HINT()}`)
  }
  return {
    console_region: data.console_region ?? null,
    console_site: data.console_site ?? null,
    workspace_id: data.workspace_id ?? null,
  }
}

function toInt(value) {
  if (typeof value === "number") return Number.isFinite(value) ? Math.trunc(value) : 0
  if (typeof value === "string" && value.trim()) {
    const parsed = Number(value)
    return Number.isFinite(parsed) ? Math.trunc(parsed) : 0
  }
  return 0
}

/**
 * 失败归因：风控拒绝、会话过期、配置缺失的处置方式完全不同，不能都写成「登录态」问题。
 * 风控拒绝必须走阿里云安全团队申诉，换令牌与重试都无效。
 */
function blFailureHeadline(message) {
  const text = String(message || "")
  if (/Please contact Alibaba Security Team|Deny:\s*\S/i.test(text)) return "百炼网关安全风控拒绝了本次访问"
  if (/Console session is not logged in or has expired|No console access token found/i.test(text)) {
    return "bl 控制台会话已过期"
  }
  if (/配置文件不存在|没有 access_token 字段|登录态缺失/.test(text)) {
    return "未能复用 bl 登录态，拉取账号调用模型失败"
  }
  return "拉取账号调用模型失败"
}
/** 按调用量降序拉取所有调用模型，用 --skip 翻页（nextToken 常为 null）。 */
function listAllModels(workspaceId, days, maxResults = 50) {
  const allModels = []
  const page = Math.max(1, Math.min(maxResults, 50))
  let skip = 0
  for (;;) {
    const args = [
      "monitor", "models",
      "--days", String(Math.max(1, days)),
      "--sort-by", "callCount",
      "--order", "DESC",
      "--max-results", String(page),
      "--skip", String(skip),
      "--output", "json",
    ]
    if (workspaceId) args.push("--workspace-id", workspaceId)
    const [code, text] = runBl(args, 60)
    if (code !== 0) {
      // 限流重试仍失败时给中文结论：原始英文错误里没有可操作的处置信息。
      const reason = THROTTLE_RE.test(text)
        ? `百炼 console 网关限流（FlowControl.Throttled），已重试 ${THROTTLE_BACKOFF_MS.length} 次仍失败，请稍后重试`
        : text.slice(0, 500)
      throw new SkillError(`bl monitor models 失败：${reason}`)
    }
    const data = parseBlJson(text) || {}
    const rows = data.list || data.items || data.models || data.data || data.rows || []
    if (!Array.isArray(rows)) throw new SkillError(`bl monitor models 返回格式异常：${typeName(rows)}`)
    if (rows.length === 0) break

    for (const row of rows) {
      if (!isDict(row)) continue
      let name = row.model || row.modelName || row.modelAndWorkspaceId || row.modelId
      if (!name) continue
      // modelAndWorkspaceId 可能带空间后缀，取第一段作为模型名
      name = String(name).split("|")[0].split("/")[0]
      allModels.push({
        model: name,
        callCount: toInt(row.callCount || row.calls || 0),
        callSuccessCount: toInt(row.callSuccessCount || row.successCount || 0),
        callFailedCount: toInt(row.callFailedCount || row.failedCount || 0),
        avgCallDuration: row.avgCallDuration ?? null,
        avgFirstTokenDuration: row.avgFirstTokenDuration ?? null,
        workspaceId: row.workspaceId ?? null,
      })
    }

    if (rows.length < page) break
    skip += page
  }

  return allModels
}

// ---------- 比对 ----------

function normalizeModel(name) {
  return String(name ?? "").trim().toLowerCase().replace(/-\d{4}-\d{2}-\d{2}$/, "")
}

/** 模型名 -> {replacement, offlineAt}，同时登记去掉快照日期后的基础名。 */
function buildDeprecatedIndex(notice) {
  const index = new Map()
  for (const row of notice.models || []) {
    const name = String(row?.model ?? "").trim()
    if (!name) continue
    const info = { replacement: row.replacement || "", offlineAt: row.offlineAt || notice.offlineAt || "" }
    if (!index.has(name.toLowerCase())) index.set(name.toLowerCase(), info)
    const base = normalizeModel(name)
    if (base && base !== name.toLowerCase() && !index.has(base)) index.set(base, info)
  }
  return index
}

/** 把公告解析结果统一成输出结构，成功与失败分支共用。 */
function noticeView(notice) {
  return {
    noticeId: notice.noticeId || "",
    url: notice.noticeUrl || "",
    title: notice.noticeTitle || "",
    status: notice.status || "",
    offlineAt: notice.offlineAt || "",
    eomAt: notice.eomAt || "",
    modelCount: (notice.models || []).length,
    models: notice.models || [],
  }
}

/** 距下线还有多少天；日期解析不了返回 null。 */
function daysUntil(offlineAt) {
  const matched = /^(\d{4})-(\d{2})-(\d{2})/.exec(offlineAt || "")
  if (!matched) return null
  const year = Number(matched[1])
  const month = Number(matched[2])
  const day = Number(matched[3])
  const target = new Date(year, month - 1, day)
  if (target.getFullYear() !== year || target.getMonth() !== month - 1 || target.getDate() !== day) return null
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return Math.round((target - today) / 86_400_000)
}

function priorityFor(daysLeft) {
  if (daysLeft === null) return "yellow"
  if (daysLeft <= 30) return "red"
  if (daysLeft <= 90) return "orange"
  return "yellow"
}

/**
 * 把命中的下线模型转成首页卡片同格式的建议（priority/title/problem/action/tags/saving/process/caution）。
 *
 * 规则完全由真实解析结果推导，不引入公告里没有的数字。
 */
function buildRecommendations(notice, hits, days = 7) {
  const recs = []
  const titleOfNotice = notice.noticeTitle || notice.noticeId || "官方下线公告"
  const eom = notice.eomAt || ""
  for (const hit of hits) {
    const model = hit.model || ""
    const offlineAt = hit.offlineAt || notice.offlineAt || ""
    const replacement = hit.replacement || ""
    const daysLeft = daysUntil(offlineAt)
    const calls = toInt(hit.callCount || 0)

    const target = replacement || "公告指定的新版本模型"
    let action
    if (replacement) {
      action = `把调用 ${model} 的代码、环境变量与 API Key 绑定改为 ${replacement}；` +
        `近 ${days} 天该模型共有 ${calls} 次调用，` +
        "先灰度小比例流量比对质量与成本，再全量切换。"
    } else {
      action = `公告未给出 ${model} 的推荐替换模型，需人工在百炼模型广场挑选同规格替代模型，` +
        "完成接口替换与压测后再下线原模型。"
    }

    const process = [
      `在代码仓库与配置中心检索 ${model}，确认调用方与所属业务空间`,
      `按公告把模型名改为 ${target}，同步核对温度、max_tokens、工具调用等参数兼容性`,
      "灰度小比例流量，对比输出质量、P99 延迟与失败率",
      "全量切换并回归验证，保留可回滚的旧配置",
    ]
    if (eom) process.splice(1, 0, `在 ${eom} 停止新购前完成资源包与配额盘点，避免迁移期无法采购`)

    let caution = "下线后模型将停止推理服务，仍在调用的应用会直接失败。"
    if (eom) caution += ` ${eom} 起关闭新购入口，已购预付费资源包可提工单按未使用部分退款。`

    recs.push({
      priority: priorityFor(daysLeft),
      title: `${model} 将于 ${offlineAt || "公告日期"} 下线，需迁移到 ${target}`,
      action,
      evidenceIds: [],
      tags: ["MaaS", "模型下线"],
      // 下线预警不涉及费用节省，留空避免在「费用优化」区展示成省钱建议
      saving: "",
      process,
      problem: `官方公告《${titleOfNotice}》已把 ${model} 列入下线清单，` +
        `近 ${days} 天该模型仍有 ${calls} 次调用。`,
      caution,
    })
  }
  return recs
}

function buildResult(models, notice, days) {
  const index = buildDeprecatedIndex(notice)
  const hits = []
  const warnings = [...(notice.warnings || [])]

  if (index.size === 0) warnings.push("下线清单为空，无法比对；请人工阅读公告确认。")

  const offlineCandidates = []
  for (const item of models) {
    const name = item.model || ""
    const key = name.trim().toLowerCase()
    let info = index.get(key)
    if (info === undefined) {
      const base = normalizeModel(name)
      info = base !== key ? index.get(base) : undefined
    }
    if (info === undefined) continue
    const offlineAt = info.offlineAt || ""
    if (offlineAt) offlineCandidates.push(offlineAt)
    hits.push({
      model: name,
      callCount: item.callCount ?? 0,
      callSuccessCount: item.callSuccessCount ?? 0,
      callFailedCount: item.callFailedCount ?? 0,
      offlineAt,
      replacement: info.replacement || "",
    })
  }

  hits.sort((a, b) => b.callCount - a.callCount)
  const offlineAtGlobal = offlineCandidates.length > 0
    ? offlineCandidates.reduce((min, value) => (value < min ? value : min))
    : (notice.offlineAt || "")

  let headline
  let summary
  if (hits.length > 0) {
    let names = hits.slice(0, 5).map((hit) => hit.model).join("、")
    if (hits.length > 5) names += ` 等 ${hits.length} 个模型`
    headline = `最近 ${days} 天命中 ${hits.length} 个已宣布下线的模型：${names}`
    summary = `经与最新官方下线公告《${notice.noticeTitle || notice.noticeId}》比对，` +
      `最近 ${days} 天内共发现 ${hits.length} 个正在调用的模型已列入下线清单，` +
      `统一下线时间为 ${offlineAtGlobal || "未知"}。建议尽快替换为推荐模型并完成业务验证。`
  } else {
    headline = `最近 ${days} 天调用的模型均未命中最新下线公告`
    summary = `经与最新官方下线公告《${notice.noticeTitle || notice.noticeId}》` +
      `（${(notice.models || []).length} 个下线模型，下线时间 ${notice.offlineAt || "未知"}）比对，` +
      `最近 ${days} 天内调用的模型均不在清单中。`
  }

  return {
    ok: true,
    state: "ready",
    headline,
    summary,
    notice: noticeView(notice),
    offlineAt: offlineAtGlobal,
    hits,
    recommendations: buildRecommendations(notice, hits, days),
    warnings,
    generatedAt: nowIso(),
  }
}

// ---------- 主流程 ----------

const USAGE = "用法：check_model_deprecation.mjs [--days 7] [--workspace-id <id>] [--config-file <path>] [--doc-url <url>] [--notice-url <url>] [--notice-json <path>]"

function parseArgs(argv) {
  const opts = { days: 7, workspaceId: null, configFile: null, docUrl: DOC_URL, noticeUrl: null, noticeJson: null }
  for (let i = 0; i < argv.length; i += 1) {
    let arg = argv[i]
    let value
    const eq = arg.indexOf("=")
    if (arg.startsWith("--") && eq > 2) {
      value = arg.slice(eq + 1)
      arg = arg.slice(0, eq)
    }
    const take = () => {
      if (value !== undefined) return value
      i += 1
      if (i >= argv.length) throw new SkillError(`${arg} 缺少参数值`)
      return argv[i]
    }
    switch (arg) {
      case "--days": {
        const raw = take()
        const parsed = Number(raw)
        if (!Number.isInteger(parsed)) throw new SkillError(`--days 需要整数：${raw}`)
        opts.days = parsed
        break
      }
      case "--workspace-id": opts.workspaceId = take(); break
      case "--config-file": opts.configFile = take(); break
      case "--doc-url": opts.docUrl = take(); break
      case "--notice-url": opts.noticeUrl = take(); break
      case "--notice-json": opts.noticeJson = take(); break
      case "-h":
      case "--help": throw new SkillError(USAGE)
      default: throw new SkillError(`未知参数：${arg}\n${USAGE}`)
    }
  }
  return opts
}

async function main() {
  let opts
  try {
    opts = parseArgs(process.argv.slice(2))
  } catch (error) {
    console.log(JSON.stringify({ ok: false, state: "error", headline: error.message, summary: "", notice: {}, offlineAt: "", hits: [], recommendations: [], warnings: [], generatedAt: nowIso() }, null, 2))
    return 1
  }

  setConfigFile(opts.configFile)

  const out = (payload, code = 0) => {
    console.log(JSON.stringify(payload, null, 2))
    return code
  }
  const errorOut = (headline, summary, state = "error", notice = null, warnings = null) => out({
    ok: false,
    state,
    headline,
    summary,
    notice: notice ? noticeView(notice) : {},
    offlineAt: (notice || {}).offlineAt || "",
    hits: [],
    recommendations: [],
    warnings: warnings || [],
    generatedAt: nowIso(),
  }, 1)

  // 1. 找到最新下线公告并解析清单
  let notice
  try {
    if (opts.noticeJson) {
      notice = loadNoticeFromJson(opts.noticeJson)
    } else {
      let entry
      let noticeUrl
      if (opts.noticeUrl) {
        const matched = /\/notice\/(\d+)/.exec(opts.noticeUrl)
        if (!matched) return errorOut("公告地址无法解析", `--notice-url 里没有 /notice/<id>：${opts.noticeUrl}`)
        entry = { status: "将下线", date: "", noticeId: matched[1] }
        noticeUrl = opts.noticeUrl
      } else {
        const entries = await discoverDeprecationEntries(opts.docUrl)
        entry = pickLatestEntry(entries)
        noticeUrl = entry.noticeUrl
      }
      notice = buildDeprecation(entry.noticeId, await fetchNoticeDetail(entry.noticeId), noticeUrl, entry)
    }
  } catch (error) {
    if (!(error instanceof SkillError)) throw error
    return errorOut("无法获取最新下线公告", error.message)
  }

  if (notice.status === "已下线") {
    if (!Array.isArray(notice.warnings)) notice.warnings = []
    notice.warnings.push("文档页当前没有「将下线」小节，已退回最新一条「已下线」公告。")
  }

  // 2. 复用已有 bl 登录态，拉账号实际调用模型
  let models = []
  try {
    const blConfig = loadBlConfig()
    setConsoleRegion(blConfig.console_region)
    models = listAllModels(opts.workspaceId, opts.days)
  } catch (error) {
    if (error instanceof BlMissingError) {
      return errorOut("未找到 bl CLI", "请先安装 bailian-cli（bl）并加入 PATH，或设置 BAILIAN_BIN。",
        "error", notice, notice.warnings)
    }
    if (error instanceof SkillError) {
      return errorOut(blFailureHeadline(error.message), error.message, "unconfigured",
        notice, notice.warnings)
    }
    throw error
  }

  if (models.length === 0) {
    if (!Array.isArray(notice.warnings)) notice.warnings = []
    notice.warnings.push(`最近 ${opts.days} 天没有任何模型调用记录，无需预警。`)
  }

  return out(buildResult(models, notice, opts.days))
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then((code) => process.exit(code), (error) => {
    console.error(error?.stack ?? String(error))
    process.exit(1)
  })
}

#!/usr/bin/env node
/**
 * 百炼稳定性首页研判：直接调用 bl CLI 取数，输出 StabilityInsightData 格式。标准库 only，Node 22.13+。
 *
 * 自包含脚本，不依赖宿主应用代码：
 *   node stability_insight.mjs [--config-file ~/.bailian/config.json] [--workspace-id <id>] [--days 1] [--fast]
 *
 * 凭证只读 bl 配置文件中的 access_token，不登录、不碰 AK/SK。
 * 全程只读：不修改云资源、不申请提额、不开关日志与告警；写操作只以命令形式写进建议里。
 */
import { spawn, spawnSync } from "node:child_process"
import { readFileSync, readdirSync, statSync, writeFileSync } from "node:fs"
import { homedir } from "node:os"
import { basename, dirname, join, resolve } from "node:path"
import { fileURLToPath, pathToFileURL } from "node:url"

const DEFAULT_DAYS = 1
const CONFIG_FILE = join(homedir(), ".bailian", "config.json")
const CONSOLE_TZ_OFFSET_MS = 8 * 3600 * 1000
const MAX_DRILL_MODELS = 4
const AUDIT_ROWS = 50
const AUDIT_MAX_HOURS = 168

// 文档链接均取自官方帮助中心（已核验可访问），失败时不影响研判结论。
const DOC_LINKS = {
  rateLimit: "https://help.aliyun.com/zh/model-studio/rate-limit",
  errorCode: "https://help.aliyun.com/zh/model-studio/error-code",
  freeQuota: "https://help.aliyun.com/zh/model-studio/new-free-quota",
  cache: "https://help.aliyun.com/zh/model-studio/context-cache",
  monitoring: "https://help.aliyun.com/zh/model-studio/model-telemetry",
  usageMonitor: "https://help.aliyun.com/zh/model-studio/model-monitoring",
  ptu: "https://help.aliyun.com/zh/model-studio/model-deployment-introduction",
  models: "https://help.aliyun.com/zh/model-studio/models",
  deprecation: "https://help.aliyun.com/zh/model-studio/model-depreciation",
  cmsIntegration: "https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor",
}

const doc = (title, key) => ({ title, url: DOC_LINKS[key] })

class SkillError extends Error { }
class UsageError extends Error { }
class HelpRequested extends Error { }

const isDict = (value) => value !== null && typeof value === "object" && !Array.isArray(value)

/** Python 的 `a or b`：把空 dict/list/''/0/False 也当成假值。 */
function pyOr(value, fallback) {
  if (value === null || value === undefined || value === false || value === 0 || value === "") return fallback
  if (Array.isArray(value) && value.length === 0) return fallback
  if (isDict(value) && Object.keys(value).length === 0) return fallback
  return value
}

function pyStr(value) {
  if (value === null || value === undefined) return "None"
  if (value === true) return "True"
  if (value === false) return "False"
  return String(value)
}

/** Python json.dumps(value, ensure_ascii=False)：保留 `, ` / `: ` 分隔，便于采样文本对齐。 */
function pyJsonDumps(value) {
  if (value === null || value === undefined) return "null"
  if (typeof value === "string") return JSON.stringify(value)
  if (typeof value === "number") {
    if (Number.isNaN(value)) return "NaN"
    if (value === Infinity) return "Infinity"
    if (value === -Infinity) return "-Infinity"
    return String(value)
  }
  if (typeof value === "boolean") return value ? "true" : "false"
  if (Array.isArray(value)) return "[" + value.map(pyJsonDumps).join(", ") + "]"
  if (isDict(value)) {
    return "{" + Object.entries(value).map(([k, v]) => JSON.stringify(k) + ": " + pyJsonDumps(v)).join(", ") + "}"
  }
  return JSON.stringify(String(value))
}

/** Python round()：二进制浮点上做 round-half-even。 */
function pyRound(value, digits = 0) {
  if (!Number.isFinite(value)) return value
  const factor = 10 ** digits
  const scaled = value * factor
  const lower = Math.floor(scaled)
  if (scaled - lower === 0.5) return (lower % 2 === 0 ? lower : lower + 1) / factor
  return Math.round(scaled) / factor
}

/** Python 的 f'{v:.{digits}f}'（含 -0 的符号）。 */
function fixed(value, digits = 0) {
  const rounded = pyRound(value, digits)
  const text = Math.abs(rounded).toFixed(digits)
  return rounded < 0 || Object.is(rounded, -0) ? `-${text}` : text
}

/** Python 的 f'{v:+.0f}'。 */
function fmtSigned(value, digits = 0) {
  const rounded = pyRound(value, digits)
  return (rounded < 0 ? "-" : "+") + Math.abs(rounded).toFixed(digits)
}

/** Python 里 round(x, 1) 结果为浮点，整数值要带 .0。 */
function pyFloatStr(value) {
  return Number.isInteger(value) ? `${value}.0` : String(value)
}

function pct(a, b) {
  if (a === null || a === undefined || !b) return null
  return (Number(a) / Number(b)) * 100
}

function num(value) {
  const n = Number(value ?? 0)
  return Number.isFinite(n) ? n : 0
}

function fmtNum(value) {
  if (value === null || value === undefined) return "—"
  return String(Math.trunc(Number(value))).replace(/\B(?=(\d{3})+(?!\d))/g, ",")
}

function fmtPct(value, digits = 1) {
  return value === null || value === undefined ? "—" : fixed(value, digits) + "%"
}

/** 平台会把无错误码返回成 None / "" / "null" / "None"，统一成「无错误码」。 */
function normCode(value) {
  if (value === null || value === undefined || ["", "null", "none"].includes(String(value).trim().toLowerCase())) {
    return "无错误码"
  }
  return String(value).trim()
}

function sumSeries(data, metric) {
  const series = isDict(data) ? pyOr(data.series, []) : []
  const out = new Map()
  for (const s of series) {
    if (!isDict(s)) continue
    if ((s.metric || s.metricName) !== metric) continue
    if ((s.agg || s.aggMethod) !== "sum") continue
    for (const p of pyOr(s.points, [])) {
      if (!isDict(p)) continue
      const v = p.value !== null && p.value !== undefined ? p.value : p.v
      if (v === null || v === undefined) continue
      const t = p.timestamp || p.t
      out.set(t, (out.get(t) || 0) + Number(v))
    }
  }
  return out
}

function rowsOf(payload) {
  if (Array.isArray(payload)) return payload.filter(isDict)
  if (isDict(payload)) {
    const data = isDict(payload.data) ? payload.data : payload
    if (Array.isArray(data.list)) return data.list.filter(isDict)
    if (Array.isArray(payload.list)) return payload.list.filter(isDict)
  }
  return []
}

function msLocal(ms) {
  const value = Number(ms)
  if (!Number.isFinite(value)) return "—"
  const date = new Date(value + CONSOLE_TZ_OFFSET_MS)
  if (Number.isNaN(date.getTime())) return "—"
  const pad = (n) => String(n).padStart(2, "0")
  return `${pad(date.getUTCMonth() + 1)}-${pad(date.getUTCDate())} ${pad(date.getUTCHours())}:${pad(date.getUTCMinutes())}`
}

function clip(text, limit = 160) {
  const normalized = String(text || "").replace(/\s+/g, " ").trim()
  return normalized.length <= limit ? normalized : normalized.slice(0, limit - 1) + "…"
}

/** 深挖是加分项：任一命令失败只降级为缺失项，不中断研判。 */
function safe(notes, label, fn) {
  try {
    return fn()
  } catch (error) {
    notes.push(`${label}：${clip(error?.message ?? error, 120)}`)
    return null
  }
}

/** Python Counter：插入序 + 按次数稳定降序。 */
class Counter {
  constructor() {
    this.items = new Map()
  }

  add(key, count = 1) {
    this.items.set(key, (this.items.get(key) || 0) + count)
  }

  get(key) {
    return this.items.get(key)
  }

  mostCommon(limit = null) {
    const entries = [...this.items.entries()].sort((a, b) => b[1] - a[1])
    return limit === null ? entries : entries.slice(0, limit)
  }
}

/** 逐字符找第一个能完整解码的 JSON 对象/数组，避免被 bl 的前缀日志干扰。 */
function rawDecodeAt(body, index) {
  let depth = 0
  let inString = false
  let escaped = false
  for (let i = index; i < body.length; i++) {
    const ch = body[i]
    if (inString) {
      if (escaped) escaped = false
      else if (ch === "\\") escaped = true
      else if (ch === '"') inString = false
      continue
    }
    if (ch === '"') inString = true
    else if (ch === "{" || ch === "[") depth++
    else if (ch === "}" || ch === "]") {
      depth--
      if (depth === 0) {
        try {
          return JSON.parse(body.slice(index, i + 1))
        } catch {
          return undefined
        }
      }
      if (depth < 0) return undefined
    }
  }
  return undefined
}

function parseFirstJson(text) {
  if (!text) return null
  const body = String(text).trim()
  try {
    return JSON.parse(body)
  } catch { /* 继续找内嵌 JSON */ }
  for (let index = 0; index < body.length; index++) {
    if (body[index] !== "{" && body[index] !== "[") continue
    const value = rawDecodeAt(body, index)
    if (value !== undefined) return value
  }
  return null
}

// ---------- bl CLI 定位与调用 ----------

function isFile(path) {
  try {
    return statSync(path).isFile()
  } catch {
    return false
  }
}

function which(name) {
  const exts = process.platform === "win32"
    ? (process.env.PATHEXT ?? ".EXE;.CMD;.BAT;.COM").split(";")
    : [""]
  const sep = process.platform === "win32" ? ";" : ":"
  for (const dir of (process.env.PATH ?? "").split(sep)) {
    if (!dir) continue
    for (const ext of exts) {
      const candidate = join(dir, name + ext)
      if (isFile(candidate)) return candidate
    }
  }
  return null
}

/** 打包后 bl 可能是 bailian.mjs，需要 node 启动；这里只收集路径，由调用方判断。 */
function globBlMjs() {
  const home = homedir()
  const out = []
  const nodeRoot = join(home, ".nvm", "versions", "node")
  try {
    for (const dir of readdirSync(nodeRoot).sort()) {
      const candidate = join(nodeRoot, dir, "bin", "bl")
      if (isFile(candidate)) out.push(candidate)
    }
  } catch { /* 未安装 nvm */ }
  // 随包 vendor-bl
  const vend = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "..", "vendor-bl")
  for (const base of [
    join(vend, "resources", "bl", "node_modules", "bailian-cli", "dist"),
    join(vend, "node_modules", "bailian-cli", "dist"),
  ]) {
    try {
      const candidate = join(base, "bailian.mjs")
      if (isFile(candidate)) out.push(candidate)
    } catch { /* 目录不存在 */ }
  }
  return out
}

/** 定位 bl 可执行文件；优先 BAILIAN_BIN，再 PATH，再常见路径。 */
function bailianBin() {
  const home = homedir()
  const cands = [
    process.env.BAILIAN_BIN,
    which("bl"),
    "/opt/homebrew/bin/bl",
    "/usr/local/bin/bl",
    join(home, ".npm-global", "bin", "bl"),
    ...globBlMjs().sort().reverse(),
  ]
  for (const candidate of cands) {
    if (candidate && isFile(candidate)) return candidate
  }
  throw new SkillError("未找到 bl CLI：请把 bl 加入 PATH 或用 BAILIAN_BIN 指定")
}

function loadBlConfig(configPath) {
  let text
  try {
    text = readFileSync(configPath, "utf8")
  } catch (error) {
    if (error?.code === "ENOENT") throw new SkillError(`bl 配置文件不存在：${configPath}`)
    throw new SkillError(`bl 配置文件无法读取或不是合法 JSON（${configPath}）：${error?.message ?? error}`)
  }
  let data
  try {
    data = JSON.parse(text)
  } catch (error) {
    throw new SkillError(`bl 配置文件无法读取或不是合法 JSON（${configPath}）：${error?.message ?? error}`)
  }
  if (!isDict(data)) throw new SkillError(`bl 配置文件顶层不是对象：${configPath}`)
  const token = data.access_token
  if (typeof token !== "string" || !token.trim()) {
    throw new SkillError(`bl 配置文件中没有 access_token：${configPath}`)
  }
  return {
    access_token: token,
    console_region: data.console_region ?? null,
    console_site: data.console_site ?? null,
    workspace_id: data.workspace_id ?? null,
  }
}

/** 百炼 console 网关的瞬时限流：实测 180ms 即返回、随后同一命令可成功，必须重试。 */
const THROTTLE_RE = /BailianGateway\.FlowControl\.Throttled/
/** 令牌失效签名（与 src/service/bl/auth.ts 的过期检测同源）。 */
const SESSION_EXPIRED_RE = /Console session is not logged in or has expired|No console access token found/i
/** 限流重试的退避序列（毫秒，带 ±20% 抖动）：共重试 3 次。 */
const THROTTLE_BACKOFF_MS = [400, 900, 1800]
/** 令牌过期只重试一次：续期由应用侧完成（本脚本按设计不登录），久等无益。 */
const SESSION_RETRY_DELAY_MS = 600

/** 同步睡眠：脚本主体是 spawnSync 的同步流程，退避不能用 await。 */
function sleepSync(ms) {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms)
}

function runBl(args, env, timeout) {
  const exe = bailianBin()
  // 若打包后是 .mjs，用 node 启动
  const cmd = exe.endsWith(".mjs")
    ? [process.env.BAILIAN_NODE || which("node") || "node", exe, ...args]
    : [exe, ...args]
  const name = args.slice(0, 2).join(" ")
  let throttles = 0
  let sessionRetried = false
  for (; ;) {
    const done = spawnSync(cmd[0], cmd.slice(1), {
      env,
      encoding: "utf8",
      timeout: timeout * 1000,
      maxBuffer: 64 * 1024 * 1024,
    })
    if (done.error?.code === "ETIMEDOUT") {
      throw new SkillError(`${name} 执行超时（${timeout}s）`)
    }
    if (done.error) {
      throw new SkillError(`${name} 启动失败：${done.error.message}`)
    }
    const code = done.status ?? -1
    const out = done.stdout ?? ""
    const err = done.stderr ?? ""
    if (code === 0) return [code, out, err]
    const text = `${err}${out}`
    // 只重试可自愈的两类错误：参数错误、AK 非法重跑也不会变好，白白拖长巡检。
    if (THROTTLE_RE.test(text) && throttles < THROTTLE_BACKOFF_MS.length) {
      sleepSync(Math.round(THROTTLE_BACKOFF_MS[throttles] * (0.8 + Math.random() * 0.4)))
      throttles += 1
      continue
    }
    if (SESSION_EXPIRED_RE.test(text) && !sessionRetried) {
      sessionRetried = true
      sleepSync(SESSION_RETRY_DELAY_MS)
      continue
    }
    return [code, out, err]
  }
}

/** 异步起一个 bl 子进程：并发取数时 spawnSync 会把并发压回串行。 */
function spawnBl(cmd, env, timeout) {
  return new Promise((settle) => {
    const child = spawn(cmd[0], cmd.slice(1), { env, stdio: ["ignore", "pipe", "pipe"] })
    let out = ""
    let err = ""
    let timedOut = false
    let settled = false
    const finish = (result) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      settle(result)
    }
    const timer = setTimeout(() => {
      timedOut = true
      child.kill("SIGKILL")
    }, timeout * 1000)
    child.stdout.setEncoding("utf8")
    child.stderr.setEncoding("utf8")
    child.stdout.on("data", (chunk) => { out += chunk })
    child.stderr.on("data", (chunk) => { err += chunk })
    child.on("error", (error) => finish({ code: -1, out, err, error, timedOut: false }))
    child.on("close", (code) => finish({ code: code ?? -1, out, err, error: null, timedOut }))
  })
}

const sleepAsync = (ms) => new Promise((done) => setTimeout(done, ms))

/** 与 runBl 同语义的异步版：限流与 token 过期同样退避重试。 */
async function runBlAsync(args, env, timeout) {
  const exe = bailianBin()
  const cmd = exe.endsWith(".mjs")
    ? [process.env.BAILIAN_NODE || which("node") || "node", exe, ...args]
    : [exe, ...args]
  const name = args.slice(0, 2).join(" ")
  let throttles = 0
  let sessionRetried = false
  for (; ;) {
    const done = await spawnBl(cmd, env, timeout)
    if (done.timedOut) throw new SkillError(`${name} 执行超时（${timeout}s）`)
    if (done.error) throw new SkillError(`${name} 启动失败：${done.error.message}`)
    if (done.code === 0) return [done.code, done.out, done.err]
    const text = `${done.err}${done.out}`
    if (THROTTLE_RE.test(text) && throttles < THROTTLE_BACKOFF_MS.length) {
      await sleepAsync(Math.round(THROTTLE_BACKOFF_MS[throttles] * (0.8 + Math.random() * 0.4)))
      throttles += 1
      continue
    }
    if (SESSION_EXPIRED_RE.test(text) && !sessionRetried) {
      sessionRetried = true
      await sleepAsync(SESSION_RETRY_DELAY_MS)
      continue
    }
    return [done.code, done.out, done.err]
  }
}

function blJsonOf(code, out, err, args, what) {
  if (code !== 0) {
    const tail = (err || out).trim().slice(-300)
    // 错误文本会进 analysis.deepDiveMissing 并可能被回报给客户：去掉 bl 前缀
    const name = (what || args[0]).replace(/^bl /, "")
    // 重试后仍限流：原始英文错误没有可操作信息，换成中文结论（重跑仍会失败，但至少能读）
    if (THROTTLE_RE.test(`${err}${out}`)) {
      throw new SkillError(`${name} 失败（exit ${code}）：百炼 console 网关限流（FlowControl.Throttled），已重试 ${THROTTLE_BACKOFF_MS.length} 次仍失败，请稍后重试`)
    }
    throw new SkillError(`${name} 失败（exit ${code}）：${tail}`)
  }
  const parsed = parseFirstJson(out)
  if (parsed === null) throw new SkillError(`${what || args[0]} 未返回合法 JSON：${out.trim().slice(0, 200)}`)
  return parsed
}

function blJson(args, env, timeout = 60, what = "") {
  const [code, out, err] = runBl(args, env, timeout)
  return blJsonOf(code, out, err, args, what)
}

/** 异步版 blJson：逐模型并发取数时用，spawnSync 会把并发压回串行。 */
async function blJsonAsync(args, env, timeout = 60, what = "") {
  const [code, out, err] = await runBlAsync(args, env, timeout)
  return blJsonOf(code, out, err, args, what)
}

// ---------- 取数客户端 ----------

class BlClient {
  constructor(config, configPath, workspaceId = null) {
    this.config = config
    this.workspaceId = workspaceId || config.workspace_id || null
    this.env = { ...process.env, BAILIAN_CONFIG_DIR: dirname(configPath) }
  }

  baseArgs() {
    const args = ["--output", "json"]
    if (this.workspaceId) args.push("--workspace-id", this.workspaceId)
    if (this.config.console_region) args.push("--console-region", this.config.console_region)
    if (this.config.console_site) args.push("--console-site", this.config.console_site)
    return args
  }

  /** 账号级命令（限额、免费额度、空间清单）不按空间切换身份。 */
  accountArgs() {
    const args = ["--output", "json"]
    if (this.config.console_region) args.push("--console-region", this.config.console_region)
    if (this.config.console_site) args.push("--console-site", this.config.console_site)
    return args
  }

  // 基础取数
  monitorOverview(days = 1) {
    return blJson(["monitor", "overview", ...this.baseArgs(), "--days", String(days)],
      this.env, 120, "bl monitor overview")
  }

  monitorErrors(days = 1, model = null) {
    const args = ["monitor", "errors", ...this.baseArgs(), "--days", String(days)]
    if (model) args.push("--model", model)
    return blJson(args, this.env, 120, "bl monitor errors")
  }

  monitorMetrics(metric, days = 1, step = 3600, model = null, agg = "sum") {
    const args = ["monitor", "metrics", "--metric", metric, ...this.baseArgs(),
      "--days", String(days), "--step", String(step), "--agg", agg]
    if (model) args.push("--model", model)
    return blJson(args, this.env, 180, "bl monitor metrics")
  }

  monitorModels(days = 1, maxResults = 50) {
    return blJson(["monitor", "models", ...this.baseArgs(), "--sort-by", "callCount",
      "--order", "DESC", "--max-results", String(maxResults), "--days", String(days)],
      this.env, 120, "bl monitor models")
  }

  // 深挖取数
  quotaCheck(period = 2) {
    return blJson(["quota", "check", "--period", String(period), ...this.accountArgs()],
      this.env, 90, "bl quota check")
  }

  quotaHistory() {
    return blJson(["quota", "history", ...this.accountArgs()], this.env, 90, "bl quota history")
  }

  alertRules() {
    return blJson(["alert", "list", ...this.baseArgs()], this.env, 90, "bl alert list")
  }

  alertEvents(maxResults = 20) {
    return blJson(["alert", "history", ...this.baseArgs(), "--max-results", String(maxResults)],
      this.env, 90, "bl alert history")
  }

  alertTemplates() {
    return blJson(["alert", "template", "list", ...this.baseArgs()], this.env, 90, "bl alert template list")
  }

  logStatus() {
    return blJson(["log", "status", ...this.baseArgs()], this.env, 90, "bl log status")
  }

  deliveryStatus() {
    return blJson(["monitor", "delivery", "status", ...this.baseArgs()], this.env, 90,
      "bl monitor delivery status")
  }

  freeTier() {
    return blJson(["usage", "free", ...this.accountArgs()], this.env, 90, "bl usage free")
  }

  tokenPlan() {
    return blJson(["usage", "token-plan", ...this.accountArgs()], this.env, 90, "bl usage token-plan")
  }

  workspaces() {
    return blJson(["workspace", "list", ...this.accountArgs()], this.env, 90, "bl workspace list")
  }

  auditList(model, hours, statusCode, maxResults = AUDIT_ROWS) {
    return blJson(["log", "audit", "list", ...this.baseArgs(), "--model", model,
      "--hours", String(hours), "--status-code", statusCode,
      "--max-results", String(maxResults)], this.env, 120, "bl log audit list")
  }

  /** 推理日志：命中时能直接拿到失败的请求体/返回体（未开启或模型不支持时只有错误码）。 */
  inferenceList(model, hours, statusCode, maxResults = 3) {
    return blJson(["log", "inference", "list", ...this.baseArgs(), "--model", model,
      "--hours", String(hours), "--status-code", statusCode,
      "--max-results", String(maxResults)], this.env, 120, "bl log inference list")
  }

  /** 按 requestId 回捞单次调用的请求体/返回体；只有该次调用 supportedInferenceLog=true 时才有正文。 */
  inferenceGet(requestId, model = null, hours = 24) {
    const args = ["log", "inference", "get", "--request-id", requestId,
      "--hours", String(Math.max(1, Math.trunc(hours))), ...this.baseArgs()]
    if (model) args.push("--model", model)
    return blJson(args, this.env, 120, "bl log inference get")
  }

  modelSearch(keyword, limit = 10) {
    return blJson(["model", "search", "--keyword", keyword, "--limit", String(limit),
      "--include-deprecated", "--output", "json"], this.env, 60, "bl model search")
  }

  metricsWindowArgs(metrics, agg, model, startMs, endMs, step) {
    const args = ["monitor", "metrics", "--metric", metrics, "--agg", agg,
      "--start-time", String(Math.trunc(startMs)), "--end-time", String(Math.trunc(endMs)),
      "--step", String(Math.trunc(step)), ...this.baseArgs()]
    if (model) args.push("--model", model)
    return args
  }

  metricsWindow(metrics, agg, model, startMs, endMs, step) {
    return blJson(this.metricsWindowArgs(metrics, agg, model, startMs, endMs, step),
      this.env, 180, "bl monitor metrics")
  }

  /** 并发取数专用：与 metricsWindow 同参同出参，但走异步子进程。 */
  metricsWindowAsync(metrics, agg, model, startMs, endMs, step) {
    return blJsonAsync(this.metricsWindowArgs(metrics, agg, model, startMs, endMs, step),
      this.env, 180, "bl monitor metrics")
  }

  errorsWindowArgs(startMs, endMs, model = null) {
    const args = ["monitor", "errors", ...this.baseArgs(),
      "--start-time", String(Math.trunc(startMs)), "--end-time", String(Math.trunc(endMs))]
    if (model) args.push("--model", model)
    return args
  }

  /** 指定窗口的错误码分布：行只有 httpStatusCode / errorCode / callCount，模型维度只能靠 --model 限定。 */
  errorsWindow(startMs, endMs, model = null) {
    return blJson(this.errorsWindowArgs(startMs, endMs, model), this.env, 120, "bl monitor errors")
  }

  errorsWindowAsync(startMs, endMs, model = null) {
    return blJsonAsync(this.errorsWindowArgs(startMs, endMs, model), this.env, 120, "bl monitor errors")
  }
}

// ---------- 深挖：把「下一步该查什么」先查完 ----------

function collectDeep(client, days, topModels, badModels, notes) {
  const deep = { notes, available: [], unavailable: notes }

  const grab = (key, label, fn) => {
    const value = safe(notes, label, fn)
    if (value === null) return null
    deep[key] = value
    deep.available.push(label)
    return value
  }

  // 告警覆盖度与日志投递开关属于配置建议，不是本次实际发生的故障，不再取数，
  // 避免拖长巡检耗时也避免把建议项堆进报告。
  const workspaces = grab("workspaces", "业务空间清单", () => client.workspaces())
  const quota = grab("quota", "实时限流余量", () => client.quotaCheck(5))
  grab("quotaHistory", "限流配额变更历史", () => client.quotaHistory())
  const free = grab("freeTier", "免费额度余额", () => client.freeTier())
  const tp = grab("tokenPlan", "Token Plan 用量", () => client.tokenPlan())

  // 账号级信息压缩成可直接引用的结论
  deep.workspaceNames = workspaces !== null
    ? Object.fromEntries(rowsOf(workspaces).filter((w) => w.workspaceId).map((w) => [pyStr(w.workspaceId), w.name]))
    : {}
  deep.quotaByModel = quota !== null
    ? Object.fromEntries(rowsOf(quota).filter((q) => q.model).map((q) => [pyStr(q.model), q]))
    : {}
  deep.freeTierRisk = free !== null
    ? rowsOf(free).filter((f) =>
      (f.remainingPercent !== null && f.remainingPercent !== undefined && Number(f.remainingPercent) <= 20)
      || (f.usagePercent !== null && f.usagePercent !== undefined && Number(f.usagePercent) >= 80)).slice(0, 6)
    : []
  deep.tokenPlanPercent = null
  if (isDict(tp) && tp.per1MonthPercentage !== null && tp.per1MonthPercentage !== undefined) {
    deep.tokenPlanPercent = Number(tp.per1MonthPercentage) * 100
  }

  // 选模型下钻：调用量大 + 失败率高 + 失败次数多
  const picked = []
  for (const row of [...topModels.slice(0, 3), ...badModels.slice(0, 3)]) {
    const name = pyStr(row.model || "")
    if (name && !picked.includes(name)) picked.push(name)
  }
  const byFailed = topModels
    .filter((m) => Math.trunc(num(m.callFailedCount)) > 0)
    .sort((a, b) => Math.trunc(num(b.callFailedCount)) - Math.trunc(num(a.callFailedCount)))
  for (const row of byFailed.slice(0, 2)) {
    const name = pyStr(row.model || "")
    if (name && !picked.includes(name)) picked.push(name)
  }

  const hours = Math.min(Math.max(Math.trunc(days) * 24, 1), AUDIT_MAX_HOURS)
  const drills = {}
  for (const model of picked.slice(0, MAX_DRILL_MODELS)) {
    drills[model] = drillModel(client, model, days, hours, notes)
  }
  deep.models = drills
  return deep
}

/** 单模型下钻：错误码构成 → 429 峰值时段 → 审计日志真实报错 → 目录/文档。 */
function drillModel(client, model, days, hours, notes) {
  const out = { model, errors: [], audit: {}, catalog: null }
  const errs = safe(notes, `${model} 错误码`, () => client.monitorErrors(days, model))
  const rows = rowsOf(errs)
  out.errors = rows
  const n429 = rows.filter((r) => r.httpStatusCode === 429).reduce((sum, r) => sum + Math.trunc(num(r.callCount)), 0)
  const n5xx = rows.filter((r) => Math.trunc(num(r.httpStatusCode)) >= 500)
    .reduce((sum, r) => sum + Math.trunc(num(r.callCount)), 0)
  const n4xx = rows.filter((r) => Math.trunc(num(r.httpStatusCode)) >= 400 && Math.trunc(num(r.httpStatusCode)) < 500)
    .reduce((sum, r) => sum + Math.trunc(num(r.callCount)), 0)

  // 429：定位到小时峰值，并把峰值换算成 RPM，便于与限额对比
  if (n429) {
    const series = safe(notes, `${model} 429 时序`, () => client.monitorMetrics(
      "model_call_429_count,model_call_count", days, 3600, model))
    if (isDict(series)) {
      const r429 = sumSeries(series, "model_call_429_count")
      const calls = sumSeries(series, "model_call_count")
      if (r429.size > 0) {
        let peakTs = null
        let peakValue = -Infinity
        for (const [ts, value] of r429) {
          if (value > peakValue) {
            peakTs = ts
            peakValue = value
          }
        }
        out.rate429 = {
          peakAt: msLocal(peakTs),
          peakCount: Math.trunc(peakValue),
          peakCalls: Math.trunc(num(calls.get(peakTs))),
          peakRatio: pct(peakValue, calls.get(peakTs)),
          peakRpm: pyRound(num(calls.get(peakTs)) / 60, 1),
          totalCalls: Math.trunc([...calls.values()].reduce((a, b) => a + b, 0)),
        }
      }
    }
  }

  // 模型目录先查：输入模态决定报错里的 URL 到底是文件地址还是调用地址
  const catalog = safe(notes, `${model} 模型目录`, () => client.modelSearch(model))
  if (isDict(catalog)) {
    const items = pyOr(catalog.items, []).filter(isDict)
    const exact = items.find((i) => i.model === model)
    if (exact) {
      out.catalog = {
        found: true,
        docUrl: exact.docUrl,
        capabilities: pyOr(exact.capabilities, []),
        modalities: exact.modalities,
      }
    } else {
      out.catalog = { found: false, nearby: items.slice(0, 3).map((i) => i.model) }
    }
  }
  const modalities = pyOr(out.catalog, {}).modalities
  const capabilities = pyOr(pyOr(out.catalog, {}).capabilities, [])

  // 审计日志：拿到真实报错文本、API Key、来源 IP、requestId
  const audit = {}
  if (n4xx) {
    const payload = safe(notes, `${model} 客户端错误审计日志`,
      () => client.auditList(model, hours, "CLIENT_ERROR"))
    const auditRows = rowsOf(payload)
    const merged = summarizeAudit(auditRows)
    if (merged) audit.client = merged
    // 429 和 400 同属 CLIENT_ERROR：单独切一份 429 的调用方，避免把 4xx 的来源算到限流头上
    if (n429) {
      const throttled = summarizeAudit(auditRows, 429)
      if (throttled) audit.throttle = throttled
    }
  }
  if (n5xx) {
    const payload = safe(notes, `${model} 服务端错误审计日志`,
      () => client.auditList(model, hours, "SERVER_ERROR"))
    const merged = summarizeAudit(rowsOf(payload))
    if (merged) audit.server = merged
  }
  out.audit = audit
  // 协议（WS / HTTP+ASYNC）决定 400 无错误码时该往哪里查
  out.protocols = [...new Set(Object.values(audit).flatMap((scope) =>
    pyOr(scope.messages, []).map((m) => m.protocol).filter(Boolean)))].sort()
  const protocol = out.protocols.length === 1 ? out.protocols[0] : ""

  // 失败请求采样：优先拿推理日志里的请求体/返回体，拿不到就只保留错误码与错误文本
  const samples = []
  for (const [status, hit] of [["CLIENT_ERROR", n4xx], ["SERVER_ERROR", n5xx]]) {
    if (!hit) continue
    const payload = safe(notes, `${model} ${status} 请求采样`,
      () => client.inferenceList(model, hours, status, 3))
    const got = sampleRows(rowsOf(payload), status, model, modalities, capabilities, protocol)
    samples.push(...hydrateSamples(client, got, model, hours, modalities, capabilities, protocol, notes))
  }
  // 429 的调用方只在审计日志里：贴到采样上，才能回答「哪个 Key/IP 在放量」
  if (n429) {
    const caller = callerText(pyOr(audit.throttle, {}))
    if (caller) {
      for (const sample of samples) {
        if (Math.trunc(num(sample.httpStatus)) === 429) sample.caller = caller
      }
    }
  }
  out.samples = samples
  return out
}

/** supportedInferenceLog=true 的采样再回捞一次正文；只有拿到请求体才能指到具体字段。 */
function hydrateSamples(client, samples, model, hours, modalities, capabilities, protocol, notes) {
  const out = []
  for (const sample of samples) {
    const rid = sample.requestId
    if (!sample.supportedInferenceLog || !rid) {
      out.push(sample)
      continue
    }
    const detail = safe(notes, `${model} 请求详情 ${String(rid).slice(0, 8)}`,
      () => client.inferenceGet(rid, model, hours))
    out.push(mergeDetail(sample, detail, model, modalities, capabilities, protocol))
  }
  return out
}

function mergeDetail(sample, detail, model, modalities, capabilities, protocol) {
  if (!isDict(detail)) return sample
  const origin = isDict(detail.originLog) ? detail.originLog : {}
  const requestRaw = rawText(detail.request || origin.request)
  const responseRaw = excerpt(detail.response || origin.response, 400)
  if (!requestRaw && !responseRaw) return sample
  const merged = { ...sample }
  merged.request = excerpt(requestRaw, 400)
  merged.response = responseRaw
  merged.contentAvailable = true
  Object.assign(merged, diagnoseParam(requestBody(requestRaw), merged.errorMessage || "",
    merged.errorCode || "", model, modalities, capabilities, protocol, merged.httpStatus))
  return merged
}

/** 审计行里的 HTTP 状态可能是数字，也可能是 originLog.status_code 字符串。 */
function auditStatus(row) {
  const origin = pyOr(row.originLog, {})
  const raw = row.httpStatusCode || origin.status_code
  const value = Math.trunc(Number(raw))
  return Number.isFinite(value) ? value : null
}

/** 审计日志只抽样：必须带上样本量与时间窗，不能当全量结论。 */
function summarizeAudit(rows, httpStatus = null) {
  let scoped = rows
  if (httpStatus !== null) scoped = rows.filter((r) => auditStatus(r) === httpStatus)
  if (scoped.length === 0) return null
  const messages = {}
  const keys = new Counter()
  const ips = new Counter()
  const codes = new Counter()
  let first = null
  let last = null
  for (const row of scoped) {
    const origin = pyOr(row.originLog, {})
    const code = normCode(origin.error_code || row.errorCode)
    const message = clip(origin.error_message || code, 200)
    if (!(message in messages)) {
      messages[message] = {
        message,
        code,
        count: 0,
        apiKey: origin.apikey_id || row.apikeyId,
        ip: origin.client_ip,
        requestId: row.modelRequestId || origin.request_id,
        protocol: protocolOf(origin.extras),
        lastAt: origin.start_time,
      }
    }
    const bucket = messages[message]
    bucket.count += 1
    keys.add(pyStr(origin.apikey_id || row.apikeyId || "未标注"))
    if (origin.client_ip) ips.add(pyStr(origin.client_ip))
    codes.add(code)
    const ts = row.startTime
    if (typeof ts === "number") {
      first = first === null ? ts : Math.min(first, ts)
      last = last === null ? ts : Math.max(last, ts)
    }
  }
  return {
    sampleSize: scoped.length,
    messages: Object.values(messages).sort((a, b) => b.count - a.count).slice(0, 5),
    apiKeys: keys.mostCommon(3).map(([id, count]) => ({ id, count })),
    clientIps: ips.mostCommon(3).map(([ip, count]) => ({ ip, count })),
    codes: codes.mostCommon(5).map(([code, count]) => ({ code, count })),
    firstAt: first ? msLocal(first) : null,
    lastAt: last ? msLocal(last) : null,
  }
}

function protocolOf(extras) {
  let data
  try {
    data = typeof extras === "string" ? JSON.parse(extras) : (extras || {})
  } catch {
    return null
  }
  if (!isDict(data)) return null
  const parts = [data.protocol, data.sub_protocol].filter(Boolean)
  return parts.join("/") || null
}

// ---------- 失败请求采样：把请求体/返回体翻译成业务能看懂的“错在哪、怎么改” ----------

// (错误文本匹配, 参数名匹配, 问题说明, 改法, 从报错推断的参数名——拿不到请求体时用)
const PARAM_RULES = [
  [/throttl|too many requests|rate limit exceeded|allocated quota exceeded|insufficient_quota/i,
    /(^|_)model$/,
    "请求频率或 Token 用量超出当前模型配额",
    "按峰值 RPM/TPM 评估并按需提额；客户端做指数退避与削峰，长期高水位再评估 PTU",
    "QPM / TPM（限流配额）"],
  [/duration/i, /duration/i,
    "请求里指定了自定义时长，但该模型不支持自定义时长",
    "去掉 duration（或 parameters.duration），按文档支持的时长档位取值，留空走默认",
    "duration"],
  [/input length|context length|maximum context|too long|exceed.*context/i,
    /messages|input|prompt|text/i,
    "输入内容超过模型上下文长度",
    "截断/分段/摘要后再调用，或改用上下文更长的模型",
    "messages / input"],
  [/max_tokens|max tokens/i,
    /max_tokens|max_output_tokens/i,
    "输出长度超过该模型允许的上限",
    "把 max_tokens 调到模型上限以内，或改用支持更长输出的模型",
    "max_tokens"],
  [/have no audio|no audio|audio.*(invalid|error|empty)/i,
    /audio|audio_url|audio_data/i,
    "音频参数缺失或音频不可用",
    "确认文件上传成功、地址可访问，采样率/声道/格式符合模型要求，必要时先转码",
    "audio / audio_url"],
  [/image.*(invalid|error|fail)|invalid.*image/i,
    /image|image_url|images/i,
    "图片参数不合法",
    "检查图片格式/大小/URL 可访问性，必要时先压缩或转码",
    "image / image_url"],
  [/model.*(not found|does not exist)|InvalidModel|ModelNotFound/i,
    /^model$/i,
    "模型名或调用地域不对",
    "核对模型名称与调用地域；已下线模型按公告迁移到推荐模型",
    "model"],
  [/api.?key|unauthorized|authentication/i,
    /api_key|apikey|authorization/i,
    "API Key 无效或不属于当前业务空间",
    "换用正确业务空间的 API Key，确认 Key 未被删除或禁用",
    "api_key / Authorization"],
]

const SENSITIVE_KEYS = /(api[_-]?key|authorization|token|secret|password)/i
const IMAGE_B64 = /data:image\/[a-z]+;base64,[A-Za-z0-9+/=]{40,}/gi
const LONG_B64 = /[A-Za-z0-9+/]{200,}={0,2}/g

// 这些报错能直接定性：不是“参数不合法”，别再泛泛地让业务方逐个核对参数
const NOT_ACTIVATED_RX = /not activated|please confirm that you have activated|产品.*未开通|模型.*未开通/i
const ASR_NO_WORDS_RX = /ASR_RESPONSE_HAVE_NO_WORDS/i
const NO_AUDIO_RX = /have no audio|no audio/i
const UNSUPPORTED_FORMAT_RX = /UNSUPPORTED_FORMAT|unsupported.?format/i
const ENDPOINT_URL_RX = /url error|check url|error[-_]url/i
const URL_RX = /url does not appear|wrong content-type of multimodal url|invalid url|invalid.*url/i
const URL_PARAM_RX = /(^|_)(image|video|audio|file)?_?url$|^url$/

function rawText(value) {
  if (value === null || value === undefined) return ""
  let text = typeof value === "string" ? value : pyJsonDumps(value)
  text = text.trim()
  return ["", "None", "null"].includes(text) ? "" : text
}

/** 采样只做摘要：压缩空白、隐去长编码与敏感字段，避免把整段业务数据带进报告。 */
function excerpt(value, limit = 400) {
  let text = rawText(value)
  if (!text) return ""
  text = text.replace(IMAGE_B64, "data:image/...;base64,<已省略>")
  text = text.replace(LONG_B64, "<长编码内容已省略>")
  text = text.replace(/\s+/g, " ").trim()
  return text.length <= limit ? text : text.slice(0, limit - 1) + "…"
}

function shortValue(value) {
  const text = isDict(value) || Array.isArray(value) ? pyJsonDumps(value) : rawText(value)
  return text.length <= 80 ? text : text.slice(0, 79) + "…"
}

/** 推理日志的 request 是字符串；真实调用体一般在 body 下，兼容直接平铺。 */
function requestBody(value) {
  const obj = isDict(value) ? value : parseFirstJson(rawText(value))
  if (!isDict(obj)) return {}
  const body = obj.body
  if (isDict(body)) return body
  return obj
}

function findParams(body, pattern) {
  const hits = []
  const walk = (node, path) => {
    if (isDict(node)) {
      for (const [key, value] of Object.entries(node)) {
        const here = path ? `${path}.${key}` : key
        if (pattern.test(key)) hits.push([here, shortValue(value)])
        walk(value, here)
      }
    } else if (Array.isArray(node)) {
      node.slice(0, 2).forEach((value, index) => walk(value, `${path}[${index}]`))
    }
  }
  walk(body, "")
  return hits.slice(0, 2)
}

/** 平台原文 `url error, please check url！` 指调用端点与模型类型不匹配，不是文件地址错。 */
function endpointDiagnosis(model, modalities) {
  const inputs = new Set((pyOr(pyOr(modalities, {}).input, [])).map((m) => String(m).toLowerCase()))
  const multi = [...inputs].some((m) => ["image", "video", "audio"].includes(m))
  if (multi) {
    const kind = [...inputs].filter((m) => ["image", "video", "audio"].includes(m)).sort().join("、") || "多模态"
    return {
      parameter: "base_url / 调用端点（模型类型与接口不匹配）",
      value: "",
      issue: `平台明确提示 url error：这是模型类型与调用端点不匹配，不是文件地址错；${model} 支持 ${kind} 输入，属多模态模型`,
      fix: "多模态模型不能用纯文本接口：DashScope SDK 改 MultiModalConversation.call()，HTTP 改 multimodal-generation 端点（OpenAI 兼容模式确认 base_url 带 /compatible-mode/v1 且 messages 用 content 数组）；同时升级 DashScope SDK",
    }
  }
  return {
    parameter: "base_url / 调用端点（模型类型与接口不匹配）",
    value: "",
    issue: "平台明确提示 url error：纯文本模型被用多模态接口调用，是调用端点错，不是文件地址错",
    fix: "纯文本模型改回 Generation.call() / text-generation 端点，或 OpenAI 兼容的 /compatible-mode/v1/chat/completions",
  }
}

/** 文件 URL 类报错：按模型输入模态锁定具体地址参数，不再给二选一的泛化提示。 */
function urlDiagnosis(body, model, modalities, capabilities) {
  const hits = body ? findParams(body, URL_PARAM_RX) : []
  if (hits.length) {
    const [path, value] = hits[0]
    return {
      parameter: path,
      value,
      issue: "传入的地址不可用（公网不可访问、签名过期或未做 URL 编码）",
      fix: `直接请求 ${path} 的当前值确认可访问；文件类地址改成公网可读、未过期的链接并做 URL 编码`,
    }
  }

  const inputs = new Set((pyOr(pyOr(modalities, {}).input, [])).map((m) => String(m).toLowerCase()))
  const caps = new Set((pyOr(capabilities, [])).map((c) => String(c).toLowerCase()))
  const realtime = [...caps].some((c) => c.includes("realtime")) || String(model).toLowerCase().includes("realtime")
  if (realtime) {
    return {
      parameter: "base_url（WebSocket 调用地址）",
      value: "",
      issue: "报错指向调用地址；该模型是 WebSocket 实时接口，失配的应是建连地址（域名/路径/model 参数）",
      fix: "按文档核对 WebSocket 地址：域名与地域一致、路径为实时接口路径、query 带上正确的 model；用官方示例代码对照建连 URL",
    }
  }

  const possible = []
  if (inputs.has("audio") || inputs.has("file")) possible.push(["audio_url / file_urls", "音频/文件地址"])
  if (inputs.has("video")) possible.push(["video_url", "视频地址"])
  if (inputs.has("image")) possible.push(["image_url", "图片地址"])
  if (possible.length === 1) {
    const [param, label] = possible[0]
    return {
      parameter: `${param}（${label}）`,
      value: "",
      issue: `报错指向 URL；该模型输入是${label}，出错的应是这个文件地址而不是调用地址`,
      fix: "确认公网可读、签名未过期、已做 URL 编码，格式与大小符合文档",
    }
  }
  if (possible.length) {
    const params = possible.map(([p]) => p).join(" / ")
    return {
      parameter: params,
      value: "",
      issue: `报错指向文件 URL；该模型同时支持 ${possible.map(([, l]) => l).join("、")}，这次没有请求正文，无法判断本次带的是哪个`,
      fix: "逐个确认公网可读、签名未过期、已做 URL 编码；开启推理日志后重跑可自动定位是哪一个",
    }
  }
  if (inputs.size > 0 && [...inputs].every((m) => m === "text")) {
    return {
      parameter: "base_url（调用地址）",
      value: "",
      issue: "报错指向调用地址；该模型只接收文本，没有文件 URL 参数",
      fix: "核对兼容模式是否带 /compatible-mode/v1、域名与地域是否正确",
    }
  }
  return {
    parameter: "请求体里的文件 URL 字段",
    value: "",
    issue: "报错指向文件 URL，但模型输入模态未知，需请求体才能定位到具体字段",
    fix: "按模型文档核对 image_url / video_url / audio_url / file_urls 中实际使用的地址；开启推理日志后重跑可自动定位",
  }
}

/**
 * 429 的定性：平台在配额/频率层就拦掉了，请求没进模型服务，不能按「参数不对」给建议。
 * 区分额度用尽与瞬时过载；两者都拿不到时报「无法区分」，不编造。
 */
function throttleDiagnosis(text) {
  const quota = /exhausted|insufficient_quota|allocated.?quota|quota.?exceed|额度|配额已用尽/i.test(text)
  const overload = /serviceoverloaded|overloaded|rate.?limit|limit_requests|aborted|超频|过载/i.test(text)
  if (quota && !overload) {
    return {
      parameter: "",
      value: "",
      issue: "HTTP 429：额度/TPM 已用尽（额度类限流），请求未进入模型服务",
      fix: "先用 quota check 核对 QPM/TPM 余量与近 5 分钟用量；按峰值上浮 30% 申请提额或切 PTU，同时保留指数退避",
    }
  }
  if (overload && !quota) {
    return {
      parameter: "",
      value: "",
      issue: "HTTP 429：瞬时过载/超频（服务端过载类限流），请求未进入模型服务",
      fix: "客户端改为指数退避+随机抖动（1s→2s→4s，最多 3 次）并给单实例并发设上限，再评估是否提额",
    }
  }
  return {
    parameter: "",
    value: "",
    issue: "HTTP 429：被限流拦截，平台未返回错误码，无法区分额度用尽与瞬时过载",
    fix: "先退避重试并压低并发峰值；再用 quota check 的 QPM/TPM 余量判断是额度触顶还是超频",
  }
}

/** 错误文本 → 先定性（未开通/音频/格式/URL…），再定位参数与当前值；没有请求体时不要写成平台一律不留正文。 */
function diagnoseParam(body, message, code, model = "", modalities = null, capabilities = null, protocol = "", httpStatus = null) {
  const text = `${message} ${code}`
  if (NOT_ACTIVATED_RX.test(text)) {
    return {
      parameter: "",
      value: "",
      issue: "不是参数错误：平台明确提示该模型未开通",
      fix: "到百炼控制台模型广场开通该模型（三方模型需单独开通）后重试，请求参数不用改",
    }
  }
  if (ASR_NO_WORDS_RX.test(text)) {
    return {
      parameter: "audio / file_urls",
      value: "",
      issue: "音频里没有可识别的语音（静音、噪音、采样率/声道不匹配或格式不支持）",
      fix: "先用播放器确认音频有人声；转成文档支持的格式与采样率（如 16kHz 单声道），静音片段先切掉再提交",
    }
  }
  if (NO_AUDIO_RX.test(text)) {
    return {
      parameter: "audio / audio_url / file_urls",
      value: "",
      issue: "请求里没有可用的音频：字段名不对、文件没上传成功，或异步任务没取到结果",
      fix: "按文档核对音频字段名与传参位置；确认文件地址可访问、异步任务完成后再取结果",
    }
  }
  if (UNSUPPORTED_FORMAT_RX.test(text)) {
    return {
      parameter: "audio / file_urls（音频格式）",
      value: "",
      issue: "音频/文件格式不在该模型支持范围内",
      fix: "按文档转成支持的格式与编码（常见为 pcm/wav/mp3、16kHz 单声道），转码后再提交",
    }
  }
  if (ENDPOINT_URL_RX.test(text)) return endpointDiagnosis(model, modalities)
  if (URL_RX.test(text)) return urlDiagnosis(body, model, modalities, capabilities)
  // 429 语义明确：不要落到下面「按错误码文档核对参数」的兜底上
  if (Math.trunc(num(httpStatus)) === 429) return throttleDiagnosis(text)
  for (const [pattern, paramRx, issue, fix, hint] of PARAM_RULES) {
    if (!pattern.test(text)) continue
    const hits = findParams(body, paramRx)
    if (hits.length) {
      const [path, value] = hits[0]
      return { parameter: path, value, issue, fix }
    }
    // 拿不到请求体时按报错文本推断参数名，仍比只给错误码更可操作
    return { parameter: hint, value: "", issue, fix }
  }
  if (body && Object.keys(body).length > 0) {
    const keys = Object.keys(body).filter((k) => !SENSITIVE_KEYS.test(String(k))).slice(0, 6)
    return {
      parameter: "",
      value: "",
      issue: "平台没有明确指出是哪个参数不合法",
      fix: `对照模型文档核对请求参数，本次请求带的顶层参数：${keys.join("、") || "—"}`,
    }
  }
  if (String(protocol).toUpperCase().startsWith("WS")) {
    return {
      parameter: "",
      value: "",
      issue: "平台只返回 400、没有错误码和报错文本（WebSocket 会话），平台侧无法再定位到具体字段",
      fix: "用官方示例建立 WebSocket 连接，抓建连响应头与首个 error 事件，重点核对 URL 里的 model 参数、Authorization 头，以及 session.update 的事件字段",
    }
  }
  return {
    parameter: "",
    value: "",
    issue: "未能定位到具体出错参数，只能结合错误码与错误文本判断",
    fix: "按错误码文档核对请求参数，必要时对照客户端侧日志排查",
  }
}

function sampleRows(rows, status, model = "", modalities = null, capabilities = null, protocol = "") {
  const out = []
  const seen = new Set()
  for (const row of rows) {
    const code = normCode(row.errorCode)
    const message = excerpt(row.errorMessage || "", 240)
    const key = `${code}|${message}`
    if (seen.has(key)) continue
    seen.add(key)
    const requestRaw = rawText(row.request)
    // 没有正文时不要拿错误文本冒充“返回体”，否则界面会把平台报错标成模型返回
    const responseRaw = excerpt(row.response, 400)
    const diag = diagnoseParam(requestBody(requestRaw), message, code, model, modalities, capabilities, protocol, row.httpStatusCode)
    out.push({
      requestId: row.modelRequestId,
      httpStatus: row.httpStatusCode,
      errorCode: code,
      errorMessage: message,
      supportedInferenceLog: Boolean(row.supportedInferenceLog),
      contentAvailable: Boolean(requestRaw || responseRaw),
      request: excerpt(requestRaw, 400),
      response: responseRaw,
      ...diag,
    })
    if (out.length >= 3) break
  }
  return out
}

/** 按错误码/自定义条件取失败采样；按 requestId 去重后最多 3 条。 */
function samplesFor(deep, options = {}) {
  const { code = null, match = null, models = null } = options
  const out = []
  const seen = new Set()
  for (const [model, drill] of Object.entries(pyOr(deep.models, {}))) {
    if (models !== null && !models.has(model)) continue
    for (const sample of pyOr(drill.samples, [])) {
      if (code !== null && String(sample.errorCode) !== code) continue
      if (match !== null && !match(sample)) continue
      const rid = pyStr(sample.requestId || "")
      if (rid && seen.has(rid)) continue
      seen.add(rid)
      out.push({ model, ...sample })
      if (out.length >= 3) return out
    }
  }
  return out
}

/** 采样信息量：有正文 > 有明确错误码 > 有报错文本 > 只剩状态码（空壳）。 */
function sampleSignal(sample) {
  if (sample.contentAvailable) return 3
  const code = String(sample.errorCode || "").trim()
  if (code && code !== "无错误码") return 2
  if (String(sample.errorMessage || "").trim()) return 1
  return 0
}

/**
 * 诊断卡片用采样：有信息量的优先展示，无错误码/无正文的同类样本只合并成一句说明，
 * 避免同一条建议下重复渲染多张空卡片。
 */
function diagnosticSamples(samples, limit = 2) {
  const list = [...samples]
  if (list.length <= 1) return list
  const best = Math.max(...list.map(sampleSignal))
  if (best === 0) {
    const [first, ...rest] = list
    const models = [...new Set(rest.map((s) => pyStr(s.model || "")).filter(Boolean))]
    const note = `同批另有 ${rest.length} 条同类采样${models.length ? `（${models.join("、")}）` : ""}同样没有错误码与请求正文，已合并`
    return [{ ...first, issue: first.issue ? `${first.issue}；${note}` : note }]
  }
  const kept = list.filter((sample) => sampleSignal(sample) > 0)
  const dropped = list.length - kept.length
  if (dropped > 0) {
    kept[0] = { ...kept[0], issue: `${kept[0].issue || ""}（同批另有 ${dropped} 条无错误码/无正文的同类采样未展开）` }
  }
  return kept.slice(0, limit)
}

/** 429/限流类采样：用于 429 建议，别把 400/5xx 的样本混进来。 */
function isThrottleSample(sample) {
  if (Math.trunc(num(sample.httpStatus)) === 429) return true
  return String(sample.errorCode || "").toLowerCase().includes("throttl")
}

function isServerErrorSample(sample) {
  return Math.trunc(num(sample.httpStatus)) >= 500
}

/** 一条采样 → 一句能读懂的排查线索（先定性，再给参数与平台原文）。 */
function sampleStep(sample) {
  let head = ""
  const at = sample.httpStatus ? `（${sample.httpStatus} ${sample.errorCode || "无错误码"}）` : ""
  const who = sample.model ? `${sample.model} ` : ""
  head = `${who}requestId ${sample.requestId || "—"}${at}`
  if (sample.issue) head += `；${sample.issue}`
  if (sample.parameter && sample.value) head += `，问题参数 ${sample.parameter} = ${sample.value}`
  else if (sample.parameter) head += `，问题在 ${sample.parameter}`
  if (sample.errorMessage) head += `\n     平台报错：${sample.errorMessage}`
  if (sample.request) head += `\n     请求：${sample.request}`
  if (sample.response) head += `\n     返回：${sample.response}`
  if (!sample.contentAvailable) head += "\n     （这次没有请求/返回正文，只能确认错误码与错误文本）"
  return head
}

// ---------- 研判 ----------

const CODE_FIXES = new Map([
  ["Arrearage", ["alert", "账户欠费，调用被拒", "立即充值并配置余额预警", "errorCode"]],
  ["isv.OUT_OF_SERVICE", ["alert", "服务已停用", "检查账户欠费或服务开通状态", "errorCode"]],
  ["AccessDenied", ["warning", "无权访问模型", "确认业务空间已授权该模型、API Key 归属空间正确；“未开通”的三方模型先完成开通", "errorCode"]],
  ["InvalidParameter", ["warning", "请求参数不合法", "按失败采样里的报错文本改参数；“未开通”的三方模型先去开通", "errorCode"]],
  ["DataInspectionFailed", ["warning", "内容安全拦截", "触发内容审核，业务侧做前置过滤", "errorCode"]],
  ["FaceDetectionSuspect", ["warning", "人脸/图片内容审核未通过", "检查图片中的人脸/敏感内容，业务侧做前置过滤或换合规素材", "errorCode"]],
  ["ASR_RESPONSE_HAVE_NO_WORDS", ["warning", "音频未识别出有效文字", "检查音频是否含有效语音、采样率/格式是否匹配模型要求，必要时先做静音切分", "errorCode"]],
  ["CLIENT_ERROR", ["warning", "客户端请求错误", "升级/核对 SDK 版本与请求格式，检查网络与超时配置", "errorCode"]],
  ["Throttling", ["warning", "限流/节流错误", "开启指数退避重试，必要时申请提升 QPM/TPM 配额", "rateLimit"]],
  ["Throttling.Aborted", ["warning", "请求被限流中断", "开启指数退避重试，降低并发峰值；持续出现则申请提升 QPM 配额", "rateLimit"]],
  ["limit_requests", ["warning", "请求频率超限", "开启指数退避重试+削峰填谷，必要时申请提升 QPM 配额", "rateLimit"]],
  ["Throttling.ResourceExhausted", ["warning", "资源额度耗尽", "申请提升 QPM/TPM 配额或切换 PTU 计费", "rateLimit"]],
  ["Throttling.ServiceOverloaded", ["warning", "服务端瞬时过载", "开启重试退避+削峰填谷，必要时提升 QPM 配额", "rateLimit"]],
  ["NotFound", ["warning", "模型/接口不存在", "核对模型名是否拼写正确、是否已下线或尚未开通", "deprecation"]],
  ["ModelNotFound", ["warning", "模型不存在", "核对模型名、region 与开通状态；已下线模型需迁移", "deprecation"]],
  ["InvalidModel", ["warning", "模型不可用", "核对模型名、region 与开通状态；已下线模型需迁移", "deprecation"]],
  ["ContextLengthExceeded", ["warning", "上下文长度超限", "缩短输入、启用上下文压缩或换长上下文模型", "cache"]],
  ["MaxTokensExceeded", ["warning", "输出 Token 超限", "调小 max_tokens 或换上下文窗口更大的模型", "models"]],
  ["Timeout", ["warning", "请求超时", "检查网络、增加超时阈值、做幂等重试", "errorCode"]],
  ["ReadTimeout", ["warning", "读取响应超时", "检查网络、增加超时阈值、做幂等重试", "errorCode"]],
  ["InternalError", ["warning", "平台内部错误", "做幂等重试；持续出现则切备选模型并联系阿里云", "errorCode"]],
  ["ServiceUnavailable", ["warning", "服务暂不可用", "做幂等重试；持续出现则切备选模型", "errorCode"]],
  ["AuthenticationFailed", ["warning", "认证失败", "核对 API Key、access_token 与空间归属", "errorCode"]],
  ["InvalidApiKey", ["warning", "API Key 无效", "核对 API Key 是否被删除、禁用或归属空间错误", "errorCode"]],
  ["UserCheckFailed", ["warning", "用户校验失败", "核对账号状态、AK/SK 与空间权限", "errorCode"]],
  ["InsufficientQuota", ["warning", "配额不足", "申请提升 QPM/TPM 配额或切换计费方式", "rateLimit"]],
  ["BadRequest", ["warning", "请求格式错误", "核对请求体、参数类型与必填字段", "errorCode"]],
])

// 审计日志里的真实报错文本 → 可直接落地的修法（比错误码更精确）
const MESSAGE_HINTS = [
  [/not activated|please confirm that you have activated/i, "该模型未开通：到百炼控制台模型广场开通后重试，请求参数不用改"],
  [/url error|check url|error[-_]url/i, "调用端点不匹配：`url error` 指模型类型与接口不一致（多模态模型要用 MultiModalConversation.call() / multimodal-generation 端点），不是文件地址错，同时升级 DashScope SDK"],
  [/url does not appear|wrong content-type of multimodal url|invalid url/i, "文件 URL 不合法：确认地址以 http(s):// 或 data: 开头、公网可访问、Content-Type 与文件格式一致"],
  [/have no audio|no audio/i, "请求里没有可识别的音频：检查文件是否上传成功、异步任务是否取到结果、字段是否传到了正确参数"],
  [/ASR_RESPONSE_HAVE_NO_WORDS/i, "音频里没识别出文字：确认音频含有效人声、采样率/声道/格式符合模型要求，必要时先做静音切分或转码"],
  [/UNSUPPORTED_FORMAT/i, "音频/文件格式不支持：按文档转成支持的格式与采样率后再提交"],
  [/input length|context length|maximum context/i, "输入长度超限：截断/分段，或换更长上下文模型"],
  [/max_tokens|max tokens/i, "输出长度超限：调小 max_tokens"],
  [/DataInspectionFailed/i, "输出内容被审核拦截：业务侧做输出过滤/改写提示词，不要只改输入"],
  [/model not found|does not exist/i, "模型名或地域不对：到百炼模型列表核对准确模型名与调用地域"],
  [/permission|denied|unauthorized/i, "权限问题：核对 API Key 是否属于当前业务空间，模型是否已授权"],
  [/rate limit|throttl/i, "触发限流：见 429 建议，先退避再评估提额"],
  [/invalid api.?key|api key/i, "API Key 无效：核对该 Key 是否被删除/禁用，或与 base_url 不匹配"],
]

function messageHint(message) {
  const text = String(message || "")
  for (const [pattern, hint] of MESSAGE_HINTS) {
    if (pattern.test(text)) return hint
  }
  return ""
}

function modelDrill(deep, model) {
  return pyOr(pyOr(deep.models, {})[model], {})
}

const CAUSE_META = {
  model_name: ["模型名/地域不对", "业务研发（调用方）"],
  not_activated: ["未开通", "业务研发（调用方）"],
  permission: ["权限/API Key 不对", "业务研发（调用方）"],
  arrearage: ["欠费/服务停用", "账号管理员/财务"],
  audio: ["音频内容或格式不合格", "业务研发（调用方）"],
  format: ["文件格式不支持", "业务研发（调用方）"],
  param: ["请求参数不符", "业务研发（调用方）"],
  throttle: ["限流/配额不足", "业务研发（调用方）+ 平台运维"],
  server: ["平台侧异常", "阿里云技术支持"],
  no_detail: ["平台无错误明细", "业务研发（调用方）"],
}

function modelMessages(drill) {
  const out = []
  for (const scope of Object.values(pyOr(drill.audit, {}))) {
    for (const msg of pyOr(scope.messages, [])) {
      const text = String(msg.message || "").trim()
      if (text && text !== "无错误码") out.push(text)
    }
  }
  return out
}

/** 只取该错误码对应的报错原文，避免把别的错误码的语义算到这条建议头上。 */
function messagesForCode(drill, code) {
  const out = []
  for (const scope of Object.values(pyOr(drill.audit, {}))) {
    for (const msg of pyOr(scope.messages, [])) {
      if (normCode(msg.code) !== code) continue
      const text = String(msg.message || "").trim()
      if (text && text !== "无错误码") out.push(text)
    }
  }
  return out
}

function firstMatch(rx, texts) {
  for (const text of texts) {
    if (rx.test(text)) return text
  }
  return ""
}

function codeBasis(codes, ...names) {
  const picked = names.length
    ? names.filter((c) => codes.get(c)).map((c) => [c, codes.get(c)])
    : codes.mostCommon(3)
  return picked.map(([c, n]) => `${c} ×${n}`).join("、")
}

/** 按错误码构成与平台报错原文给失败模型定性：未开通 / 参数不符 / 音频 / 无明细… */
function classifyCause(drill, focusCode = null) {
  // focus_code 用于「某个错误码」的专项建议：只看这个错误码的构成与报错原文，
  // 否则会把模型整体的高频原因（如限流）错挂到内容安全这类具体错误码上。
  const focus = focusCode !== null && focusCode !== undefined ? normCode(focusCode) : ""
  const catalog = pyOr(drill.catalog, {})
  const codes = new Counter()
  for (const row of pyOr(drill.errors, [])) {
    const code = normCode(row.errorCode)
    if (focus && code !== focus) continue
    codes.add(code, Math.trunc(num(row.callCount)))
  }
  const messages = focus ? messagesForCode(drill, focus) : modelMessages(drill)
  const blob = messages.join(" ")
  const protocols = pyOr(drill.protocols, []).filter(Boolean)
  const proto = protocols.length === 1 ? protocols[0] : ""
  const samples = pyOr(drill.samples, []).filter((s) => !focus || normCode(s.errorCode) === focus)

  const paramSample = samples.find((s) => s.parameter || s.issue)
  let paramBasis = ""
  if (paramSample) {
    const bits = paramSample.issue ? [String(paramSample.issue)] : []
    if (paramSample.parameter) {
      bits.push(`问题参数 ${paramSample.parameter}` + (paramSample.value ? `=${paramSample.value}` : ""))
    }
    paramBasis = bits.join("；")
  }

  // 主因按占比最大的错误码判断：个别格式错误不能盖过占多数的“无明细 400”
  const topCode = (codes.mostCommon(1)[0] || ["无错误码", 0])[0]

  const result = (kind, basis, action) => {
    const [label, owner] = CAUSE_META[kind]
    const gap = codes.get("无错误码") || 0
    if (gap && kind !== "no_detail") {
      basis += (basis ? "；" : "") + `另有 ${gap} 次 400 无错误码`
    }
    return { kind, label, owner, basis: clip(basis, 140), action }
  }

  if (catalog.found === false) {
    const near = pyOr(catalog.nearby, []).join("、")
    return result("model_name",
      "模型目录查不到该模型名" + (near ? `（最接近：${near}）` : ""),
      "核对模型名与调用地域；已下线的迁移到目录中的在售版本")
  }

  if (codes.get("Arrearage") || codes.get("isv.OUT_OF_SERVICE")) {
    return result("arrearage", codeBasis(codes, "Arrearage", "isv.OUT_OF_SERVICE"),
      "充值并配置余额预警，恢复后重试")
  }

  const msg = firstMatch(NOT_ACTIVATED_RX, messages)
  if (msg) {
    return result("not_activated",
      `平台原文 ${clip(msg, 64)}（${codeBasis(codes, "InvalidParameter") || "未标注错误码"}）`,
      "到控制台模型广场开通该模型后重试，请求参数不用改")
  }

  if (codes.get("AccessDenied") || codes.get("AuthenticationFailed")
    || codes.get("InvalidApiKey") || codes.get("UserCheckFailed")) {
    return result("permission",
      codeBasis(codes, "AccessDenied", "AuthenticationFailed", "InvalidApiKey", "UserCheckFailed"),
      "换用归属该业务空间且已授权的 API Key，并确认模型已授权")
  }

  if (topCode === "ASR_RESPONSE_HAVE_NO_WORDS" || (
    NO_AUDIO_RX.test(blob) && (topCode === "CLIENT_ERROR" || topCode === "ASR_RESPONSE_HAVE_NO_WORDS"))) {
    const basis = codeBasis(codes, "ASR_RESPONSE_HAVE_NO_WORDS", "CLIENT_ERROR")
    return result("audio", basis || "音频无可识别语音或未带音频",
      "确认音频有人声，转成文档要求的格式与采样率后重试")
  }

  if (topCode === "UNSUPPORTED_FORMAT") {
    return result("format", codeBasis(codes, "UNSUPPORTED_FORMAT"),
      "按文档转成支持的音频/文件格式后重试")
  }

  // 429/5xx 也要按 focus 过滤，否则某个内容安全错误码会被模型整体的限流高峰带偏
  const errRows = pyOr(drill.errors, []).filter((r) => !focus || normCode(r.errorCode) === focus)

  if (errRows.some((r) => Math.trunc(num(r.httpStatusCode)) === 429)) {
    return result("throttle", codeBasis(codes), "加指数退避并评估提额")
  }

  if (errRows.some((r) => Math.trunc(num(r.httpStatusCode)) >= 500)) {
    return result("server", codeBasis(codes),
      "加幂等重试，持续则切备用模型并带 requestId 提工单")
  }

  if (["InvalidModel", "ModelNotFound", "NotFound"].includes(topCode)) {
    return result("model_name", codeBasis(codes, "InvalidModel", "ModelNotFound", "NotFound"),
      "核对模型名与调用地域；已下线的迁移到在售版本")
  }

  if (["InvalidParameter", "BadRequest"].includes(topCode)) {
    const basis = codeBasis(codes, "InvalidParameter", "BadRequest")
    const detail = paramBasis || (messages.length ? `平台原文：${clip(messages[0], 80)}` : "平台未给出具体字段")
    return result("param", (basis ? basis + "；" : "") + detail,
      "按平台指出的字段改完后重放同一批请求验证")
  }

  if (focus && focus !== "无错误码" && focus !== "CLIENT_ERROR") {
    // 内容安全、任务失败等有明确语义的错误码：交给 CODE_FIXES 处理，不要套用“无明细”定性
    return { kind: "code", label: "", owner: "", basis: "", action: "" }
  }

  let action
  if (proto.toUpperCase().startsWith("WS")) {
    action = "用官方示例重连，抓建连响应头与首个 error；重点核对 URL 里的 model 参数与鉴权头"
  } else if (proto.toUpperCase().includes("ASYNC")) {
    action = "查异步任务创建参数与结果（taskUuid），确认音频/文件地址可访问、格式符合文档"
  } else {
    action = "按出错时段对齐客户端日志：查空请求体、连接被重置、SDK 超时与重试逻辑"
  }
  let basis = codeBasis(codes, "无错误码") || "平台只返回 400，无错误码"
  if (paramBasis) basis += `；${paramBasis}`
  return result("no_detail", basis, action)
}

/** 在该模型的审计抽样里找同一错误码的真实报错文本。 */
function auditMessageFor(drill, code) {
  for (const scopeName of ["client", "server"]) {
    const scope = pyOr(pyOr(drill.audit, {})[scopeName], {})
    for (const msg of pyOr(scope.messages, [])) {
      if (msg.code === code) return msg
    }
  }
  return null
}

/** 模型是否在售 + 该模型当前失败的真实定性（未开通 / 参数 / 音频 / 无明细…）。 */
function modelHint(drill, focusCode = null) {
  const catalog = pyOr(drill.catalog, {})
  const links = []
  if (catalog.docUrl) links.push({ title: `${drill.model} 调用文档`, url: catalog.docUrl })
  const cause = classifyCause(drill, focusCode)
  if (catalog.found === false) {
    return [`该模型名在百炼模型目录中不存在，${cause.basis}`, [...links, doc("模型下线机制说明", "deprecation")]]
  }
  if (!cause.label) return ["", links]
  return [`${cause.label}：${cause.basis}`, links]
}

/** 把审计抽样的来源 Key / 客户端 IP 说成“该找谁”，用于业务侧定位异常调用方。 */
function callerText(audit) {
  const parts = []
  const keys = pyOr(audit.apiKeys, [])
  const ips = pyOr(audit.clientIps, [])
  if (keys.length) {
    parts.push("API Key " + keys.slice(0, 2).map((k) => `${k.id}（${k.count} 次）`).join("、"))
  }
  if (ips.length) {
    parts.push("客户端 IP " + ips.slice(0, 2).map((i) => `${i.ip}（${i.count} 次）`).join("、"))
  }
  return parts.join("；")
}

function auditWindow(audit) {
  if (audit.firstAt && audit.lastAt) return `${audit.firstAt} ~ ${audit.lastAt}`
  return ""
}

/** 文档必须落在执行建议里，而不是单独一节。 */
function docStep(links) {
  const items = links.slice(0, 2).filter((l) => l.url).map((l) => `${l.title} ${l.url}`)
  return items.length ? "参考文档：" + items.join("；") : ""
}

const STEP_MAX_CHARS = 220

/** 一条建议压成单行；超长时在分句边界截断，避免整段铺陈堆在页面上。 */
function compactStep(text) {
  const line = String(text).split(/\s+/).filter(Boolean).join(" ")
  if (line.length <= STEP_MAX_CHARS) return line
  const head = line.slice(0, STEP_MAX_CHARS)
  const cut = Math.max(head.lastIndexOf("；"), head.lastIndexOf("。"), head.lastIndexOf("，"))
  return (cut >= 40 ? head.slice(0, cut) : head.slice(0, STEP_MAX_CHARS - 1)).replace(/[，；。]+$/, "") + "…"
}

/** 客户视角执行步骤：范围、调用方、具体问题、改法、验证、参考文档，一句一步。 */
function businessSteps(window, caller, findings, fixes, verify, links) {
  const steps = []
  if (window) steps.push(`排查范围：${window}`)
  if (caller) steps.push(`调用方：${caller}，找对应业务负责人确认是否仍在使用`)
  steps.push(...findings)
  steps.push(...fixes)
  if (verify) steps.push(verify)
  const result = steps.filter(Boolean).map(compactStep)
  // 文档链接不能截断，否则客户点不开；长度由 links[:2] 控制。
  const line = docStep(links)
  if (line) result.push(line)
  return result
}

function sameLink(a, b) {
  return a.title === b.title && a.url === b.url
}

function pushLinks(target, links) {
  for (const link of links) {
    if (!target.some((existing) => sameLink(existing, link))) target.push(link)
  }
}

// ---------- 风险巡检项取数：当期窗口 vs 基线窗口 ----------

/** 逐模型取数的模型上限：超过后按调用量取前 N 个，其余只参与全局结论。 */
const RISK_MAX_MODELS = 20
/** 当前窗口请求数低于该值只评估流量风险，规避小样本噪音（文档口径）。 */
const RISK_SMALL_TRAFFIC = 100
/** 延迟分位与缓存的粗筛门槛：平均耗时没到这根线就不拉分位数，省掉每模型 6 次调用。 */
const RISK_LATENCY_PROBE_MS = 800
const RISK_TTFT_PROBE_MS = 1500
/** 缓存命中率同比下降只在输入 Token 规模足够大时评估（文档口径：10 亿/天）。 */
const RISK_CACHE_INPUT_TOKENS = 1e9
const RISK_SUM_METRICS = [
  "model_call_count", "model_call_failed_count", "model_call_4xx_count",
  "model_call_5xx_count", "model_call_429_count",
  "model_call_data_inspection_failed_count", "model_usage",
].join(",")
const RISK_AVG_METRICS = [
  "model_call_duration", "model_first_token_duration",
  "model_generation_duration_per_token", "model_cache_hit_percent",
].join(",")
const RISK_P99_METRICS = "model_call_duration,model_first_token_duration"
/** 逐模型取数的并发上限：bl console 网关对突发调用会限流（已带退避重试），4 路是实测风险较低的水位。 */
const RISK_CONCURRENCY = 4

/** 指标小时桶缓存：历史窗口只拉一次，基线窗口在下一轮巡检时基本整段命中。 */
const METRIC_CACHE_VERSION = 1
const METRIC_CACHE_FILE = "stability-metrics-cache.json"
/** 保留 7 天：当轮当期/基线之外还能兜住隔天重跑。 */
const METRIC_CACHE_KEEP_MS = 7 * 86400000
let metricCache = null
let metricCachePath = null
let metricCacheDirty = false

function openMetricCache(dir) {
  metricCachePath = dir ? join(dir, METRIC_CACHE_FILE) : null
  metricCache = { version: METRIC_CACHE_VERSION, series: {} }
  if (!metricCachePath) return
  try {
    const raw = JSON.parse(readFileSync(metricCachePath, "utf8"))
    if (isDict(raw) && raw.version === METRIC_CACHE_VERSION && isDict(raw.series)) metricCache = raw
  } catch {
    // 首次运行或缓存文件损坏：从空缓存开始，不影响研判
  }
}

/** 只留最近 7 天的小时桶，避免缓存文件随巡检次数无限增长。 */
function pruneMetricCache() {
  const keepFrom = Date.now() - METRIC_CACHE_KEEP_MS
  for (const [key, entry] of Object.entries(metricCache.series)) {
    const points = {}
    for (const [ts, value] of Object.entries(isDict(entry) ? pyOr(entry.points, {}) : {})) {
      if (Number(ts) >= keepFrom) points[ts] = value
    }
    if (Object.keys(points).length) metricCache.series[key] = { labels: pyOr(entry.labels, {}), points }
    else delete metricCache.series[key]
  }
}

function flushMetricCache() {
  if (!metricCacheDirty || !metricCache || !metricCachePath) return
  pruneMetricCache()
  try {
    writeFileSync(metricCachePath, JSON.stringify(metricCache))
    metricCacheDirty = false
  } catch {
    // 缓存写失败只影响下次取数速度，不能影响本次研判
  }
}

const cacheId = (value) => (value === null || value === undefined || value === "" ? "-" : pyStr(value))

function metricCachePrefix(scope, metric, agg, model) {
  return `${[cacheId(scope), metric, agg, cacheId(model)].join("|")}|`
}

/** 缓存键：同一指标可能按 labels（如 usage_type）拆多条 series，必须带上 labels。 */
function metricCacheKey(scope, metric, agg, model, labels) {
  const labelKey = Object.keys(isDict(labels) ? labels : {}).sort()
    .map((key) => `${key}=${pyStr(labels[key])}`).join("&")
  return `${metricCachePrefix(scope, metric, agg, model)}${labelKey || "-"}`
}

function metricCacheKeys(scope, metric, agg, model) {
  const prefix = metricCachePrefix(scope, metric, agg, model)
  return Object.keys(metricCache.series).filter((key) => key.startsWith(prefix))
}

/** 窗口内的小时桶起点；调用方保证 start/end 已按 step 对齐。 */
function bucketTimes(startMs, endMs, stepMs) {
  const out = []
  for (let t = startMs; t < endMs; t += stepMs) out.push(t)
  return out
}

/** 把回源结果写进缓存：只固化已结算的桶，未结束的小时桶留给下次回源。 */
function storeMetricSeries(scope, agg, model, payload, settledBefore, stepMs) {
  for (const series of pyOr(isDict(payload) ? payload.series : [], [])) {
    if (!isDict(series)) continue
    const metric = pyStr(series.metric || series.metricName)
    if (!metric) continue
    const labels = isDict(series.labels) ? series.labels : {}
    const key = metricCacheKey(scope, metric, agg, model, labels)
    const entry = isDict(metricCache.series[key]) ? metricCache.series[key] : { labels, points: {} }
    entry.labels = labels
    entry.points = isDict(entry.points) ? entry.points : {}
    for (const point of pyOr(series.points, [])) {
      if (!isDict(point)) continue
      const value = point.value !== null && point.value !== undefined ? point.value : point.v
      if (value === null || value === undefined) continue
      const ts = Math.trunc(num(point.timestamp ?? point.t))
      if (!Number.isFinite(ts) || ts + stepMs > settledBefore) continue
      entry.points[String(ts)] = num(value)
    }
    metricCache.series[key] = entry
    metricCacheDirty = true
  }
}

/** 用缓存合成一个窗口的 payload，结构与 bl monitor metrics 的输出一致。 */
function composeCachedWindow(scope, metricList, agg, model, range, stepMs) {
  const buckets = bucketTimes(range.start, range.end, stepMs)
  const series = []
  for (const metric of metricList) {
    for (const key of metricCacheKeys(scope, metric, agg, model)) {
      const entry = metricCache.series[key]
      const points = []
      for (const t of buckets) {
        const value = pyOr(entry.points, {})[String(t)]
        if (value !== undefined) points.push({ timestamp: t, value })
      }
      if (points.length) series.push({ metricName: metric, aggMethod: agg, labels: pyOr(entry.labels, {}), points })
    }
  }
  return { series }
}

/**
 * 一次取多个窗口的时序指标：本地已结算的小时桶直接复用，只向后端补拉缺失区间。
 * 基线窗口（紧邻当前窗口的等长窗口）在下一轮巡检时基本整段命中，调用量从「每窗口一次」降到「每轮一次」。
 */
async function metricsWindowsCached(client, metrics, agg, model, ranges, step) {
  if (!metricCache) openMetricCache(null)
  const metricList = metrics.split(",").map((item) => item.trim()).filter(Boolean)
  const scope = client.workspaceId
  const stepMs = step * 1000
  // 当前小时桶还没结算，不能固化复用，否则半截数据会被当成终值
  const settledBefore = Math.floor(Date.now() / stepMs) * stepMs
  let missingFrom = null
  for (const metric of metricList) {
    const keys = metricCacheKeys(scope, metric, agg, model)
    for (const range of ranges) {
      for (const t of bucketTimes(range.start, range.end, stepMs)) {
        const cached = keys.some((key) => pyOr(metricCache.series[key].points, {})[String(t)] !== undefined)
        if (!cached || t + stepMs > settledBefore) {
          missingFrom = missingFrom === null ? t : Math.min(missingFrom, t)
        }
      }
    }
  }
  const endMs = Math.max(...ranges.map((range) => range.end))
  if (missingFrom !== null) {
    const payload = await client.metricsWindowAsync(metrics, agg, model, missingFrom, endMs, step)
    storeMetricSeries(scope, agg, model, payload, settledBefore, stepMs)
  }
  return ranges.map((range) => composeCachedWindow(scope, metricList, agg, model, range, stepMs))
}

/** 受限并发：按 max 个 worker 领任务，结果顺序与输入一致。 */
async function mapLimit(items, max, task) {
  const results = new Array(items.length)
  let next = 0
  const worker = async () => {
    for (; ;) {
      const index = next
      next += 1
      if (index >= items.length) return
      results[index] = await task(items[index], index)
    }
  }
  await Promise.all(Array.from({ length: Math.min(max, items.length) }, () => worker()))
  return results
}

/** 取某指标某聚合方式下的点；labels 过滤用于 model_usage 的 total/input/output 拆分。 */
function seriesPoints(data, metric, agg, labels = null) {
  const out = []
  const series = isDict(data) ? pyOr(data.series, []) : []
  for (const s of series) {
    if (!isDict(s)) continue
    if (pyStr(s.metric || s.metricName) !== metric) continue
    if (pyStr(s.agg || s.aggMethod) !== agg) continue
    if (labels) {
      const actual = pyOr(s.labels, {})
      if (!Object.entries(labels).every(([key, value]) => pyStr(actual[key]) === value)) continue
    }
    for (const p of pyOr(s.points, [])) {
      if (!isDict(p)) continue
      const v = p.value !== null && p.value !== undefined ? p.value : p.v
      if (v === null || v === undefined) continue
      out.push({ t: p.timestamp ?? p.t, v: num(v) })
    }
  }
  return out
}

function sumPoints(points) {
  return points.reduce((total, p) => total + p.v, 0)
}

function maxPoints(points) {
  if (!points.length) return null
  return points.reduce((peak, p) => (p.v > peak ? p.v : peak), points[0].v)
}

/** 延迟类 0 值代表该时段没有数据，直接平均会被大量 0 拉低，因此只对非 0 点取均值。 */
function meanNonZero(points) {
  const used = points.filter((p) => p.v > 0)
  if (!used.length) return null
  return sumPoints(used) / used.length
}

function meanPoints(points) {
  if (!points.length) return null
  return sumPoints(points) / points.length
}

/** model_usage 会按 usage_type 拆成 total/input/output 三条 series，优先用 total 避免重复累加。 */
function usageTotal(data) {
  const total = seriesPoints(data, "model_usage", "sum", { usage_type: "total_tokens" })
  if (total.length) return sumPoints(total)
  const input = seriesPoints(data, "model_usage", "sum", { usage_type: "input_tokens" })
  const output = seriesPoints(data, "model_usage", "sum", { usage_type: "output_tokens" })
  if (input.length || output.length) return sumPoints(input) + sumPoints(output)
  return null
}

/** 输入 Token 单独取一份：缓存命中率的口径是「输入 Token 规模」而不是总 Token。 */
function usageInput(data) {
  const points = seriesPoints(data, "model_usage", "sum", { usage_type: "input_tokens" })
  return points.length ? sumPoints(points) : null
}

function errorRowsOf(payload) {
  return rowsOf(payload).map((row) => ({
    http: row.httpStatusCode ?? null,
    code: normCode(row.errorCode),
    count: Math.trunc(num(row.callCount)),
  }))
}

/** 一个窗口内某模型的全部指标快照；缺失的指标留 null，判定时按「无数据不判」处理。 */
function snapshotOf(sumData, avgData, p50Data, p99Data, errorRows, step) {
  const calls = sumData ? sumPoints(seriesPoints(sumData, "model_call_count", "sum")) : null
  const failed = sumData ? sumPoints(seriesPoints(sumData, "model_call_failed_count", "sum")) : null
  const e4xx = sumData ? sumPoints(seriesPoints(sumData, "model_call_4xx_count", "sum")) : null
  const e5xx = sumData ? sumPoints(seriesPoints(sumData, "model_call_5xx_count", "sum")) : null
  const e429 = sumData ? sumPoints(seriesPoints(sumData, "model_call_429_count", "sum")) : null
  const blocked = sumData
    ? sumPoints(seriesPoints(sumData, "model_call_data_inspection_failed_count", "sum"))
    : null
  const tokens = sumData ? usageTotal(sumData) : null
  const inputTokens = sumData ? usageInput(sumData) : null
  const callPoints = sumData ? seriesPoints(sumData, "model_call_count", "sum") : []
  const usagePoints = sumData ? seriesPoints(sumData, "model_usage", "sum", { usage_type: "total_tokens" }) : []
  return {
    calls,
    failed,
    e4xx,
    e5xx,
    e429,
    blocked,
    tokens,
    inputTokens,
    // 峰值折算到每分钟：step 3600 时除以 60，得到 RPM/TPM 峰值
    peakCalls: maxPoints(callPoints),
    peakTokens: maxPoints(usagePoints),
    step: step || null,
    avgCall: avgData ? meanNonZero(seriesPoints(avgData, "model_call_duration", "avg")) : null,
    ttftAvg: avgData ? meanNonZero(seriesPoints(avgData, "model_first_token_duration", "avg")) : null,
    tpot: avgData ? meanNonZero(seriesPoints(avgData, "model_generation_duration_per_token", "avg")) : null,
    cacheHit: avgData ? meanPoints(seriesPoints(avgData, "model_cache_hit_percent", "avg")) : null,
    p50: p50Data ? meanNonZero(seriesPoints(p50Data, "model_call_duration", "p50")) : null,
    p99: p99Data ? meanNonZero(seriesPoints(p99Data, "model_call_duration", "p99")) : null,
    ttftP99: p99Data ? meanNonZero(seriesPoints(p99Data, "model_first_token_duration", "p99")) : null,
    errors: errorRows || [],
  }
}

/**
 * 逐模型拉当期与基线窗口的指标。
 * 基线 = 紧邻当前窗口的等长窗口（近 1 天对比前一天），文档里所有「同比/环比」都按它算。
 * 窗口对齐到整点小时桶，历史桶落本地缓存：基线在下一次巡检时直接复用，不再多次拉取。
 * 延迟分位、错误码分布按需懒加载：只有平均耗时过粗筛线、或当期确有失败的模型才额外取数。
 */
async function collectRiskMetrics(client, modelRows, days, notes) {
  const span = Math.max(1, Math.trunc(days)) * 86400000
  // 峰值必须按小时桶取：日桶会把日内峰值平均掉，RPM/TPM 余量就永远看不出告警
  const step = 3600
  const stepMs = step * 1000
  // 窗口对齐到整点：只有整点桶才能跨轮次复用，代价是边界最多前移不到 1 小时
  const alignedNow = Math.floor(Date.now() / stepMs) * stepMs
  const cur = { start: alignedNow - span, end: alignedNow }
  const base = { start: alignedNow - 2 * span, end: alignedNow - span }
  const ranked = modelRows
    .filter((row) => pyStr(row.model) && Math.trunc(num(row.callCount)) > 0)
    .sort((a, b) => Math.trunc(num(b.callCount)) - Math.trunc(num(a.callCount)))
  const picked = ranked.slice(0, RISK_MAX_MODELS)
  const skipped = ranked.slice(RISK_MAX_MODELS).map((row) => pyStr(row.model))
  let failures = 0
  const grab = async (fn) => {
    try {
      return await fn()
    } catch (error) {
      failures += 1
      return null
    }
  }
  // 当期与基线一次性取：缓存命中时 backend 只补缺口，两窗口不会各发一次请求
  const windowsOf = (metrics, agg, model) => metricsWindowsCached(client, metrics, agg, model, [cur, base], step)

  const collectOne = async (row) => {
    const model = pyStr(row.model)
    const sums = await grab(() => windowsOf(RISK_SUM_METRICS, "sum", model))
    const entry = {
      model,
      cur: snapshotOf(sums ? sums[0] : null, null, null, null, null, step),
      base: snapshotOf(sums ? sums[1] : null, null, null, null, null, step),
      latencyProbed: false,
      errorProbed: false,
    }
    const avgCall = num(row.avgCallDuration)
    const avgTtft = num(row.avgFirstTokenDuration)
    const bigTraffic = entry.cur.calls !== null && entry.cur.calls >= RISK_SMALL_TRAFFIC
    if (bigTraffic && (avgCall >= RISK_LATENCY_PROBE_MS || avgTtft >= RISK_TTFT_PROBE_MS)) {
      entry.latencyProbed = true
      const avgPair = await grab(() => windowsOf(RISK_AVG_METRICS, "avg", model))
      const p50Pair = await grab(() => windowsOf("model_call_duration", "p50", model))
      const p99Pair = await grab(() => windowsOf(RISK_P99_METRICS, "p99", model))
      entry.cur = snapshotOf(sums ? sums[0] : null, avgPair ? avgPair[0] : null,
        p50Pair ? p50Pair[0] : null, p99Pair ? p99Pair[0] : null, null, step)
      entry.base = snapshotOf(sums ? sums[1] : null, avgPair ? avgPair[1] : null,
        p50Pair ? p50Pair[1] : null, p99Pair ? p99Pair[1] : null, null, step)
    }
    if (entry.cur.failed !== null && entry.cur.failed > 0) {
      entry.errorProbed = true
      // 错误码是窗口级聚合，没有小时桶可复用，但当期与基线可以并发拉
      const pairs = await grab(() => Promise.all([
        client.errorsWindowAsync(cur.start, cur.end, model),
        client.errorsWindowAsync(base.start, base.end, model),
      ]))
      entry.cur.errors = errorRowsOf(pairs ? pairs[0] : null)
      entry.base.errors = errorRowsOf(pairs ? pairs[1] : null)
    }
    return entry
  }

  const entries = await mapLimit(picked, RISK_CONCURRENCY, collectOne)
  const models = {}
  for (const entry of entries) if (entry) models[entry.model] = entry
  if (failures > 0) notes.push(`风险指标取数：${failures} 次调用失败，相关判定已跳过`)
  if (skipped.length) notes.push(`风险指标取数：仅覆盖调用量前 ${RISK_MAX_MODELS} 个模型，未取数 ${skipped.length} 个`)
  return {
    window: { days: Math.max(1, Math.trunc(days)), step, cur, base },
    models,
    skipped,
  }
}

// ---------- 风险巡检项判定（对齐《风险巡检项定义》） ----------

/** 比率（百分数）：分子/分母任一缺失或分母为 0 时返回 null，判定按「无数据不判」处理。 */
function rateOf(part, total) {
  if (part === null || part === undefined || total === null || total === undefined || !total) return null
  return (Number(part) / Number(total)) * 100
}

/** 环比倍数：基线缺失或为 0 时返回 null（不把 0→N 当成激增，避免新建模型被误报）。 */
function ratioOf(cur, base) {
  if (cur === null || cur === undefined || base === null || base === undefined || !base) return null
  return Number(cur) / Number(base)
}

/** 峰值折算到每分钟：step 是秒，3600 时除以 60 得 RPM/TPM。 */
function perMinute(peak, step) {
  if (peak === null || peak === undefined || !step) return null
  return (peak / step) * 60
}

/**
 * 剩余额度百分比：TPM/RPM 峰值容量额度不足 N% 就是它小于 N。
 * `bl quota check` 对未设固定限额的模型（AutoTPM）返回 rpmLimit/tpmLimit = 0，
 * 此时余量无意义，返回 null 让规则不判定（文档口径：AutoTPM 豁免）。
 */
function bufferOf(peak, limit) {
  if (peak === null || peak === undefined || limit === null || limit === undefined || limit <= 0) return null
  return Math.max(0, 100 - (peak / limit) * 100)
}

/** 上升是否超过 threshold%：基线缺失时视为不成立。 */
function roseBy(cur, base, threshold) {
  if (cur === null || cur === undefined || base === null || base === undefined || base <= 0) return false
  return cur >= base * (1 + threshold / 100)
}

/** 错误码异动：基线不存在的新错误码，或存量错误码数量激增。 */
function errcodeChanges(m) {
  const baseMap = new Map()
  for (const row of m.baseErrors) baseMap.set(`${row.http}|${row.code}`, row.count)
  const changes = []
  for (const row of m.errors) {
    const base = baseMap.get(`${row.http}|${row.code}`) || 0
    const is5xx = row.http !== null && row.http !== undefined && Number(row.http) >= 500
    // 触发底数：普通错误码取 100 次与总请求量 0.1% 的较大值，5xx 类固定 50 次
    const floor = is5xx ? 50 : Math.max(100, (m.calls || 0) * 0.001)
    if (row.count < floor) continue
    if (base === 0) changes.push({ http: row.http, code: row.code, count: row.count, base, kind: "new" })
    else if (row.count >= base * 3) changes.push({ http: row.http, code: row.code, count: row.count, base, kind: "surge" })
  }
  return changes
}

/** 429 里属于「配额/额度用尽」的错误码：与限流（瞬时过载）分开。 */
function isQuotaExhausted(code) {
  return /Exhausted|quota|Allocated|Insufficient/i.test(pyStr(code))
}

/** 单模型判定上下文：把窗口快照 + 限额折算成规则直接可用的派生指标。 */
function modelContext(model, entry, quotaByModel, days) {
  const cur = entry.cur
  const base = entry.base
  const calls = cur.calls
  const failed = cur.failed
  const quota = pyOr(pyOr(quotaByModel, {})[model], {})
  const step = cur.step || null
  const rpmLimit = quota.rpmLimit === undefined || quota.rpmLimit === null ? null : num(quota.rpmLimit)
  const tpmLimit = quota.tpmLimit === undefined || quota.tpmLimit === null ? null : num(quota.tpmLimit)
  const rpmPeak = perMinute(cur.peakCalls, step)
  const tpmPeak = perMinute(cur.peakTokens, step)
  const ctx = {
    model,
    days,
    calls,
    failed,
    tokens: cur.tokens,
    inputTokens: cur.inputTokens,
    e4xx: cur.e4xx,
    e5xx: cur.e5xx,
    e429: cur.e429,
    blocked: cur.blocked,
    errors: cur.errors,
    baseErrors: base.errors,
    baseCalls: base.calls,
    baseTokens: base.tokens,
    baseInputTokens: base.inputTokens,
    baseE4xx: base.e4xx,
    baseR4xx: rateOf(base.e4xx, base.calls),
    r4xx: rateOf(cur.e4xx, calls),
    r5xx: rateOf(cur.e5xx, calls),
    r429: rateOf(cur.e429, calls),
    rBlock: rateOf(cur.blocked, calls),
    p50: cur.p50,
    p99: cur.p99,
    ttftAvg: cur.ttftAvg,
    ttftP99: cur.ttftP99,
    tpot: cur.tpot,
    cacheHit: cur.cacheHit,
    baseP50: base.p50,
    baseP99: base.p99,
    baseTtftAvg: base.ttftAvg,
    baseTtftP99: base.ttftP99,
    baseTpot: base.tpot,
    baseCacheHit: base.cacheHit,
    rpmLimit,
    tpmLimit,
    rpmPeak,
    tpmPeak,
    rpmBuffer: bufferOf(rpmPeak, rpmLimit),
    tpmBuffer: bufferOf(tpmPeak, tpmLimit),
    small: calls !== null && calls < RISK_SMALL_TRAFFIC,
  }
  ctx.sr = calls === null || failed === null ? null : ((calls - failed) / calls) * 100
  return ctx
}

/**
 * 文档定义的巡检项。等级：预警 → warning、严重 → alert（上层再映射成风险警告/重要警告）。
 * P90 两条规则未纳入：bl monitor metrics 的分位聚合只有 p50/p95/p99，没有 p90 数据源。
 * 标题里先写「实测现值」再写阈值，便于看板从标题提取指标值；模型名放在括号内，
 * 归一化合并时模型名会被保留，避免不同模型的同名规则被合成一条。
 */
const RISK_RULES = [
  // ---- 异常风险 ----
  {
    id: "sr95", family: "成功率", category: "异常风险", level: "warning",
    short: "成功率低于95%",
    hit: (m) => m.sr !== null && m.sr < 95,
    title: (m) => `单模型成功率 ${fmtPct(m.sr, 2)} 低于95%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天调用 ${fmtNum(m.calls)} 次、失败 ${fmtNum(m.failed)} 次，成功率 ${fmtPct(m.sr, 2)}，低于 95% 预警线。`,
    findings: (m) => [`成功率 ${fmtPct(m.sr, 2)}（${fmtNum(m.calls)} 次调用中失败 ${fmtNum(m.failed)} 次）`],
    fixes: () => ["按失败错误码分桶处置：参数类改请求、权限类补授权、额度类提额，不要把全部失败当成同一类"],
    verify: "验证：修复后成功率回到 95% 以上，并确认没有新的错误码冒出来。",
    links: ["errorCode", "usageMonitor"],
    action: "按错误码逐类修复后复核成功率是否回到 95% 以上。",
  },
  {
    id: "sr85", family: "成功率", category: "异常风险", level: "alert",
    short: "成功率低于85%",
    hit: (m) => m.sr !== null && m.sr < 85,
    title: (m) => `单模型成功率 ${fmtPct(m.sr, 2)} 低于85%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天调用 ${fmtNum(m.calls)} 次、失败 ${fmtNum(m.failed)} 次，成功率 ${fmtPct(m.sr, 2)}，已跌破 85% 严重线。`,
    findings: (m) => [`成功率 ${fmtPct(m.sr, 2)}（失败 ${fmtNum(m.failed)} 次）`,
    `4xx ${fmtNum(m.e4xx)} 次、5xx ${fmtNum(m.e5xx)} 次、429 ${fmtNum(m.e429)} 次`],
    fixes: () => ["先按错误码定性再动手：未开通去开通、参数错改字段、额度不足提额，平台侧异常带 requestId 提工单"],
    verify: "验证：修复后成功率回升到 95% 以上，再看 24 小时曲线是否稳定。",
    links: ["errorCode", "usageMonitor"],
    action: "按错误码定性逐类修复，必要时切备用模型兜住业务。",
  },
  {
    id: "e5xx02", family: "5xx", category: "异常风险", level: "warning",
    short: "5xx 错误率高于0.2%",
    hit: (m) => m.r5xx !== null && m.r5xx > 0.2,
    title: (m) => `单模型5xx错误率 ${fmtPct(m.r5xx, 2)} 高于0.2%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天平台侧 5xx 共 ${fmtNum(m.e5xx)} 次，占调用量 ${fmtPct(m.r5xx, 2)}，高于 0.2% 预警线。`,
    findings: (m) => [`5xx ${fmtNum(m.e5xx)} 次，占 ${fmtNum(m.calls)} 次调用的 ${fmtPct(m.r5xx, 2)}`],
    fixes: () => ["对 5xx 增加重试与降级；持续发生时提交工单并提供 request_id 与发生时间"],
    verify: "验证：处置后 5xx 占比回落到 0.2% 以下。",
    links: ["errorCode", "monitoring"],
    action: "对 5xx 增加重试与降级，持续发生则带 request_id 提工单。",
  },
  {
    id: "e5xx1", family: "5xx", category: "异常风险", level: "alert",
    short: "5xx 错误率高于1%",
    hit: (m) => m.r5xx !== null && m.r5xx > 1,
    title: (m) => `单模型5xx错误率 ${fmtPct(m.r5xx, 2)} 高于1%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天平台侧 5xx 共 ${fmtNum(m.e5xx)} 次，占调用量 ${fmtPct(m.r5xx, 2)}，高于 1% 严重线。`,
    findings: (m) => [`5xx ${fmtNum(m.e5xx)} 次，占 ${fmtPct(m.r5xx, 2)}`],
    fixes: () => ["立即对 5xx 增加重试与降级，并带 request_id 与发生时间提交工单优先跟进"],
    verify: "验证：5xx 占比回到 1% 以下，且业务侧兜底生效。",
    links: ["errorCode", "monitoring"],
    action: "带 request_id 与发生时间提工单，同时开启重试与降级兜底。",
  },
  {
    id: "e4xx15", family: "4xx", category: "异常风险", level: "warning",
    short: "4xx 错误率高于2%且环比恶化1.5倍",
    hit: (m) => m.r4xx !== null && m.r4xx > 2
      && (ratioOf(m.e4xx, m.baseE4xx) || 0) >= 1.5
      && (ratioOf(m.r4xx, m.baseR4xx) || 0) >= 1.5,
    title: (m) => `单模型4xx错误率 ${fmtPct(m.r4xx, 2)} 高于2%且环比恶化超1.5倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天客户侧 4xx 共 ${fmtNum(m.e4xx)} 次，占调用量 ${fmtPct(m.r4xx, 2)}；`
      + `错误率与错误次数均较基线（${fmtPct(m.baseR4xx, 2)}）恶化 1.5 倍以上。`,
    findings: (m) => [`4xx ${fmtNum(m.e4xx)} 次，占 ${fmtPct(m.r4xx, 2)}`,
    `上一周期 4xx 占比 ${fmtPct(m.baseR4xx, 2)}、${fmtNum(m.baseE4xx)} 次`],
    fixes: () => ["对照错误码文档核对请求参数、模型开通状态与权限，重点看本轮新出现的错误码"],
    verify: "验证：调整后 4xx 占比回到 2% 以下，且环比不再放大。",
    links: ["errorCode", "usageMonitor"],
    action: "按错误码逐条核对请求参数与开通状态，优先处理新增错误码。",
  },
  {
    id: "errcode3", family: "错误码异动", category: "异常风险", level: "warning",
    short: "新增错误码或存量错误码激增3倍",
    hit: (m) => errcodeChanges(m).length > 0,
    title: (m) => `单模型错误码异动 ${fmtNum(errcodeChanges(m)[0]?.count || 0)} 次（${m.model} 新增或激增3倍）`,
    problem: (m) => `近 ${m.days} 天出现基线不存在的新错误码，或存量错误码数量较基线激增 3 倍以上：`
      + `${errcodeChanges(m).slice(0, 3).map((c) => `${c.code}×${c.count}（基线 ${c.base}）`).join("、")}。`,
    findings: (m) => errcodeChanges(m).slice(0, 3).map((c) => c.kind === "new"
      ? `${c.code} 是本轮新出现的错误码，共 ${fmtNum(c.count)} 次`
      : `${c.code} 由基线 ${fmtNum(c.base)} 次激增到 ${fmtNum(c.count)} 次`),
    fixes: () => ["按错误码文档定位异动来源：本轮发版、配置变更或上游调用变化"],
    verify: "验证：异动错误码回到基线水平或彻底消失。",
    links: ["errorCode"],
    action: "按具体错误码定位异动来源并回滚或修正变更。",
  },
  {
    id: "errcode10", family: "错误码异动", category: "异常风险", level: "alert",
    short: "异动错误码占比超1%或5xx激增10倍",
    hit: (m) => errcodeChanges(m).some((c) => (m.calls ? c.count / m.calls > 0.01 : false)
      || (c.http !== null && c.http !== undefined && Number(c.http) >= 500 && c.base > 0 && c.count >= c.base * 10)),
    title: (m) => `单模型错误码异动 ${fmtNum(errcodeChanges(m)[0]?.count || 0)} 次（${m.model} 占比超1%或5xx激增10倍）`,
    problem: (m) => `近 ${m.days} 天异动错误码已占总请求 1% 以上，或 5xx 类错误码较基线激增 10 倍以上：`
      + `${errcodeChanges(m).slice(0, 3).map((c) => `${c.code}×${c.count}`).join("、")}。`,
    findings: (m) => errcodeChanges(m).slice(0, 3).map((c) => `${c.code} ${fmtNum(c.count)} 次（基线 ${fmtNum(c.base)} 次）`),
    fixes: () => ["按具体错误码处置；5xx 类错误码带 request_id 提交工单"],
    verify: "验证：异动错误码占比回落到 1% 以内。",
    links: ["errorCode", "monitoring"],
    action: "按具体错误码处置，5xx 类带 request_id 提工单。",
  },

  // ---- 容量风险 ----
  {
    id: "tpm20", family: "TPM", category: "容量风险", level: "warning",
    short: "TPM峰值容量额度不足20%",
    hit: (m) => m.tpmBuffer !== null && m.tpmBuffer < 20,
    title: (m) => `单模型TPM峰值余量 ${fmtPct(m.tpmBuffer, 1)} 低于20%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 TPM 峰值约 ${fmtNum(m.tpmPeak)}，限额 ${fmtNum(m.tpmLimit)}，剩余可用额度 ${fmtPct(m.tpmBuffer, 1)}。`,
    findings: (m) => [`TPM 峰值 ${fmtNum(m.tpmPeak)} / 限额 ${fmtNum(m.tpmLimit)}，余量 ${fmtPct(m.tpmBuffer, 1)}`],
    fixes: () => ["优化调用策略（合并请求、错峰、开启上下文缓存）或提升 TPM 限流额度"],
    verify: "验证：峰值时段的剩余额度回到 20% 以上。",
    links: ["rateLimit", "ptu"],
    action: "优化调用策略或申请提升 TPM 限流额度。",
  },
  {
    id: "tpm10", family: "TPM", category: "容量风险", level: "alert",
    short: "TPM峰值容量额度不足10%",
    hit: (m) => m.tpmBuffer !== null && m.tpmBuffer < 10,
    title: (m) => `单模型TPM峰值余量 ${fmtPct(m.tpmBuffer, 1)} 低于10%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 TPM 峰值约 ${fmtNum(m.tpmPeak)}，限额 ${fmtNum(m.tpmLimit)}，`
      + `剩余可用额度仅 ${fmtPct(m.tpmBuffer, 1)}，随时可能触发限流。`,
    findings: (m) => [`TPM 峰值 ${fmtNum(m.tpmPeak)} / 限额 ${fmtNum(m.tpmLimit)}，余量 ${fmtPct(m.tpmBuffer, 1)}`],
    fixes: () => ["立即提升 TPM 额度或改用 PTU 预留吞吐，同时在调用侧排队削峰"],
    verify: "验证：峰值时段不再出现 429，剩余额度保持在 10% 以上。",
    links: ["rateLimit", "ptu"],
    action: "立即提额或切 PTU，并在调用侧削峰。",
  },
  {
    id: "rpm20", family: "RPM", category: "容量风险", level: "warning",
    short: "RPM峰值容量额度不足20%",
    hit: (m) => m.rpmBuffer !== null && m.rpmBuffer < 20,
    title: (m) => `单模型RPM峰值余量 ${fmtPct(m.rpmBuffer, 1)} 低于20%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 RPM 峰值约 ${fmtNum(m.rpmPeak)}，限额 ${fmtNum(m.rpmLimit)}，剩余可用额度 ${fmtPct(m.rpmBuffer, 1)}。`,
    findings: (m) => [`RPM 峰值 ${fmtNum(m.rpmPeak)} / 限额 ${fmtNum(m.rpmLimit)}，余量 ${fmtPct(m.rpmBuffer, 1)}`],
    fixes: () => ["优化调用策略（错峰、限并发）或提升 RPM 限流额度"],
    verify: "验证：峰值时段的剩余额度回到 20% 以上。",
    links: ["rateLimit", "ptu"],
    action: "优化调用策略或申请提升 RPM 限流额度。",
  },
  {
    id: "rpm10", family: "RPM", category: "容量风险", level: "alert",
    short: "RPM峰值容量额度不足10%",
    hit: (m) => m.rpmBuffer !== null && m.rpmBuffer < 10,
    title: (m) => `单模型RPM峰值余量 ${fmtPct(m.rpmBuffer, 1)} 低于10%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 RPM 峰值约 ${fmtNum(m.rpmPeak)}，限额 ${fmtNum(m.rpmLimit)}，`
      + `剩余可用额度仅 ${fmtPct(m.rpmBuffer, 1)}，随时可能触发限流。`,
    findings: (m) => [`RPM 峰值 ${fmtNum(m.rpmPeak)} / 限额 ${fmtNum(m.rpmLimit)}，余量 ${fmtPct(m.rpmBuffer, 1)}`],
    fixes: () => ["立即提升 RPM 额度，并在调用侧限并发、加指数退避重试"],
    verify: "验证：峰值时段不再出现 429，剩余额度保持在 10% 以上。",
    links: ["rateLimit", "ptu"],
    action: "立即提额并限并发、加退避重试。",
  },
  {
    id: "throttle2", family: "限流率", category: "容量风险", level: "warning",
    short: "限流率高于2%",
    hit: (m) => m.r429 !== null && m.r429 > 2,
    title: (m) => `单模型限流率 ${fmtPct(m.r429, 2)} 高于2%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天实际被限流 ${fmtNum(m.e429)} 次，占调用量 ${fmtPct(m.r429, 2)}，高于 2% 预警线。`,
    findings: (m) => [`429 ${fmtNum(m.e429)} 次，占 ${fmtNum(m.calls)} 次调用的 ${fmtPct(m.r429, 2)}`],
    fixes: () => ["调用侧实现指数退避重试与削峰，必要时提升限流额度"],
    verify: "验证：限流率回落到 2% 以下。",
    links: ["rateLimit", "ptu"],
    action: "加退避重试与削峰，必要时提额。",
  },
  {
    id: "throttle5", family: "限流率", category: "容量风险", level: "alert",
    short: "限流率高于5%",
    hit: (m) => m.r429 !== null && m.r429 > 5,
    title: (m) => `单模型限流率 ${fmtPct(m.r429, 2)} 高于5%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天实际被限流 ${fmtNum(m.e429)} 次，占调用量 ${fmtPct(m.r429, 2)}，`
      + `已高于 5% 严重线，业务持续受损。`,
    findings: (m) => [`429 ${fmtNum(m.e429)} 次，占 ${fmtPct(m.r429, 2)}`],
    fixes: () => ["立即提升限流额度或降低调用峰值，同时在调用侧排队与退避"],
    verify: "验证：限流率回落到 2% 以下，业务成功率达到目标。",
    links: ["rateLimit", "ptu"],
    action: "立即提额或压低峰值，避免业务持续受损。",
  },
  {
    id: "quota100", family: "配额耗尽", category: "容量风险", level: "warning",
    short: "配额耗尽次数超100次",
    hit: (m) => quotaErrors(m).reduce((sum, e) => sum + e.count, 0) > 100
      && (m.r429 === null || m.r429 <= 2),
    title: (m) => `单模型配额耗尽 ${fmtNum(quotaErrors(m).reduce((sum, e) => sum + e.count, 0))} 次（${m.model}）`,
    problem: (m) => `近 ${m.days} 天因配额耗尽被拒绝的请求超过 100 次，且限流率未超过 2%，`
      + "属于额度用尽而非瞬时过载。",
    findings: (m) => [`配额类 429：${quotaErrors(m).slice(0, 3).map((e) => `${e.code}×${e.count}`).join("、")}`],
    fixes: () => ["确认账户配额余量与开通状态，并申请额度调整"],
    verify: "验证：配额恢复后不再出现配额类 429。",
    links: ["rateLimit", "freeQuota"],
    action: "确认配额余量并申请额度调整。",
  },

  // ---- 缓存命中 ----
  {
    id: "cache10", family: "缓存命中率", category: "缓存命中", level: "warning",
    short: "缓存命中率同比下降超10个百分点",
    hit: (m) => m.cacheHit !== null && m.baseCacheHit !== null
      && m.baseCacheHit - m.cacheHit > 10
      // 口径是「输入 Token ≥10 亿/天」，总 Token 不可用时才回退到总量
      && cacheInputScale(m) !== null && m.days > 0 && cacheInputScale(m) / m.days >= RISK_CACHE_INPUT_TOKENS,
    title: (m) => `单模型缓存命中率 ${fmtPct(m.cacheHit, 1)} 同比下降超10个百分点（${m.model}）`,
    problem: (m) => `近 ${m.days} 天缓存命中率 ${fmtPct(m.cacheHit, 1)}，上一周期 ${fmtPct(m.baseCacheHit, 1)}，`
      + "下降超过 10 个百分点。",
    findings: (m) => [`缓存命中率 ${fmtPct(m.cacheHit, 1)}，基线 ${fmtPct(m.baseCacheHit, 1)}`],
    fixes: () => ["检查 Prompt 前缀是否稳定复用，把固定系统提示与工具定义放在最前面"],
    verify: "验证：命中率回到基线水平，单位调用成本同步下降。",
    links: ["cache", "usageMonitor"],
    action: "稳定 Prompt 前缀复用，避免缓存失效推高成本。",
  },

  // ---- 延迟性能 ----
  {
    id: "p50s50", family: "P50", category: "延迟性能", level: "warning",
    short: "P50耗时>1秒且同比上升超50%",
    hit: (m) => m.p50 !== null && m.p50 > 1000 && roseBy(m.p50, m.baseP50, 50),
    title: (m) => `单模型端到端P50耗时 ${fixed(m.p50 / 1000, 2)}s 超1秒且较基线涨到1.5倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 P50 耗时 ${fixed(m.p50 / 1000, 2)}s，基线 ${fixed((m.baseP50 || 0) / 1000, 2)}s，上升超过 50%。`,
    findings: (m) => [`P50 ${fixed(m.p50 / 1000, 2)}s，基线 ${fixed((m.baseP50 || 0) / 1000, 2)}s`],
    fixes: () => ["确认输入输出长度与并发是否变化；非业务变更导致的持续劣化带 request_id 提工单"],
    verify: "验证：P50 回到 1 秒附近并稳定。",
    links: ["usageMonitor", "errorCode"],
    action: "核对输入长度与并发变化，非业务原因则提工单。",
  },
  {
    id: "p50s100", family: "P50", category: "延迟性能", level: "alert",
    short: "P50耗时>1秒且同比上升超100%",
    hit: (m) => m.p50 !== null && m.p50 > 1000 && roseBy(m.p50, m.baseP50, 100),
    title: (m) => `单模型端到端P50耗时 ${fixed(m.p50 / 1000, 2)}s 超1秒且较基线涨到2倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 P50 耗时 ${fixed(m.p50 / 1000, 2)}s，基线 ${fixed((m.baseP50 || 0) / 1000, 2)}s，翻倍以上。`,
    findings: (m) => [`P50 ${fixed(m.p50 / 1000, 2)}s，基线 ${fixed((m.baseP50 || 0) / 1000, 2)}s`],
    fixes: () => ["立即核对输入长度与并发变化，同时评估切备用模型或降级输出"],
    verify: "验证：P50 回到基线水平附近。",
    links: ["usageMonitor", "errorCode"],
    action: "核对输入与并发变化，评估切备用模型。",
  },
  {
    id: "p99s30", family: "P99", category: "延迟性能", level: "warning",
    short: "P99耗时>10秒且同比上升超30%",
    hit: (m) => m.p99 !== null && m.p99 > 10000 && roseBy(m.p99, m.baseP99, 30),
    title: (m) => `单模型端到端P99耗时 ${fixed(m.p99 / 1000, 2)}s 超10秒且较基线涨到1.3倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 P99 耗时 ${fixed(m.p99 / 1000, 2)}s，基线 ${fixed((m.baseP99 || 0) / 1000, 2)}s，上升超过 30%。`,
    findings: (m) => [`P99 ${fixed(m.p99 / 1000, 2)}s，基线 ${fixed((m.baseP99 || 0) / 1000, 2)}s`],
    fixes: () => ["关注长尾请求的输入长度与并发峰值；非业务变更导致的持续劣化带 request_id 提工单"],
    verify: "验证：P99 回落到 10 秒以内。",
    links: ["usageMonitor", "errorCode"],
    action: "排查长尾请求的输入长度与并发峰值。",
  },
  {
    id: "p99s100", family: "P99", category: "延迟性能", level: "alert",
    short: "P99耗时>10秒且同比上升超100%",
    hit: (m) => m.p99 !== null && m.p99 > 10000 && roseBy(m.p99, m.baseP99, 100),
    title: (m) => `单模型端到端P99耗时 ${fixed(m.p99 / 1000, 2)}s 超10秒且较基线涨到2倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 P99 耗时 ${fixed(m.p99 / 1000, 2)}s，基线 ${fixed((m.baseP99 || 0) / 1000, 2)}s，翻倍以上。`,
    findings: (m) => [`P99 ${fixed(m.p99 / 1000, 2)}s，基线 ${fixed((m.baseP99 || 0) / 1000, 2)}s`],
    fixes: () => ["立即排查长尾请求，必要时降低单请求输出长度或切更快的模型"],
    verify: "验证：P99 回到基线水平。",
    links: ["usageMonitor", "errorCode"],
    action: "排查长尾并考虑降输出长度或切模型。",
  },
  {
    id: "ttft30", family: "TTFT均值", category: "延迟性能", level: "warning",
    short: "TTFT均值>2秒且同比上升超30%",
    hit: (m) => m.ttftAvg !== null && m.ttftAvg > 2000 && roseBy(m.ttftAvg, m.baseTtftAvg, 30),
    title: (m) => `单模型TTFT均值 ${fixed(m.ttftAvg / 1000, 2)}s 超2秒且较基线涨到1.3倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天首 Token 耗时均值 ${fixed(m.ttftAvg / 1000, 2)}s，`
      + `基线 ${fixed((m.baseTtftAvg || 0) / 1000, 2)}s，上升超过 30%。`,
    findings: (m) => [`TTFT 均值 ${fixed(m.ttftAvg / 1000, 2)}s，基线 ${fixed((m.baseTtftAvg || 0) / 1000, 2)}s`],
    fixes: () => ["确认输入长度与调用并发是否上升；非业务变更导致的持续劣化带 request_id 提工单"],
    verify: "验证：首 Token 耗时回落到 2 秒以内。",
    links: ["usageMonitor"],
    action: "核对输入长度与并发，非业务原因则提工单。",
  },
  {
    id: "ttftp99_30", family: "TTFT-P99", category: "延迟性能", level: "warning",
    short: "TTFT-P99>5秒且同比上升超30%",
    hit: (m) => m.ttftP99 !== null && m.ttftP99 > 5000 && roseBy(m.ttftP99, m.baseTtftP99, 30),
    title: (m) => `单模型TTFT-P99 ${fixed(m.ttftP99 / 1000, 2)}s 超5秒且较基线涨到1.3倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天首 Token 耗时 P99 ${fixed(m.ttftP99 / 1000, 2)}s，`
      + `基线 ${fixed((m.baseTtftP99 || 0) / 1000, 2)}s，上升超过 30%。`,
    findings: (m) => [`TTFT-P99 ${fixed(m.ttftP99 / 1000, 2)}s，基线 ${fixed((m.baseTtftP99 || 0) / 1000, 2)}s`],
    fixes: () => ["确认输入长度与调用并发是否上升；必要时把长输入拆批或走缓存命中"],
    verify: "验证：TTFT-P99 回落到 5 秒以内。",
    links: ["usageMonitor", "cache"],
    action: "核对输入长度与并发，长输入拆批或走缓存。",
  },
  {
    id: "ttftp99_100", family: "TTFT-P99", category: "延迟性能", level: "alert",
    short: "TTFT-P99>5秒且同比上升超100%",
    hit: (m) => m.ttftP99 !== null && m.ttftP99 > 5000 && roseBy(m.ttftP99, m.baseTtftP99, 100),
    title: (m) => `单模型TTFT-P99 ${fixed(m.ttftP99 / 1000, 2)}s 超5秒且较基线涨到2倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天首 Token 耗时 P99 ${fixed(m.ttftP99 / 1000, 2)}s，`
      + `基线 ${fixed((m.baseTtftP99 || 0) / 1000, 2)}s，翻倍以上。`,
    findings: (m) => [`TTFT-P99 ${fixed(m.ttftP99 / 1000, 2)}s，基线 ${fixed((m.baseTtftP99 || 0) / 1000, 2)}s`],
    fixes: () => ["立即排查长尾首 Token 延迟，必要时切备用模型或降低并发"],
    verify: "验证：TTFT-P99 回到基线水平。",
    links: ["usageMonitor"],
    action: "排查长尾首 Token 延迟，必要时切备用模型。",
  },
  {
    id: "tpot30", family: "TPOT", category: "延迟性能", level: "warning",
    short: "TPOT>20毫秒且同比上升超30%",
    hit: (m) => m.tpot !== null && m.tpot > 20 && roseBy(m.tpot, m.baseTpot, 30),
    title: (m) => `单模型TPOT ${fixed(m.tpot, 1)}ms 超20毫秒且较基线涨到1.3倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天单 Token 输出耗时 ${fixed(m.tpot, 1)}ms，基线 ${fixed(m.baseTpot || 0, 1)}ms，上升超过 30%。`,
    findings: (m) => [`TPOT ${fixed(m.tpot, 1)}ms，基线 ${fixed(m.baseTpot || 0, 1)}ms`],
    fixes: () => ["确认输出长度与调用并发是否上升；非业务变更导致的持续劣化带 request_id 提工单"],
    verify: "验证：TPOT 回到 20 毫秒以内。",
    links: ["usageMonitor"],
    action: "核对输出长度与并发，非业务原因则提工单。",
  },
  {
    id: "tpot100", family: "TPOT", category: "延迟性能", level: "alert",
    short: "TPOT>20毫秒且同比上升超100%",
    hit: (m) => m.tpot !== null && m.tpot > 20 && roseBy(m.tpot, m.baseTpot, 100),
    title: (m) => `单模型TPOT ${fixed(m.tpot, 1)}ms 超20毫秒且较基线涨到2倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天单 Token 输出耗时 ${fixed(m.tpot, 1)}ms，基线 ${fixed(m.baseTpot || 0, 1)}ms，翻倍以上。`,
    findings: (m) => [`TPOT ${fixed(m.tpot, 1)}ms，基线 ${fixed(m.baseTpot || 0, 1)}ms`],
    fixes: () => ["立即排查输出侧性能劣化，必要时降低输出长度或切模型"],
    verify: "验证：TPOT 回到基线水平。",
    links: ["usageMonitor"],
    action: "排查输出侧劣化，必要时降输出长度或切模型。",
  },

  // ---- 安全合规 ----
  {
    id: "block05", family: "内容安全", category: "安全合规", level: "warning",
    short: "内容安全拦截率高于0.5%",
    hit: (m) => m.rBlock !== null && m.rBlock > 0.5,
    title: (m) => `单模型内容安全拦截率 ${fmtPct(m.rBlock, 2)} 高于0.5%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天内容安全拦截 ${fmtNum(m.blocked)} 次，占调用量 ${fmtPct(m.rBlock, 2)}，高于 0.5% 预警线。`,
    findings: (m) => [`内容安全拦截 ${fmtNum(m.blocked)} 次，占 ${fmtPct(m.rBlock, 2)}`],
    fixes: () => ["检查请求内容是否触发内容安全策略，并在业务侧增加输入前置校验"],
    verify: "验证：拦截率回落到 0.5% 以下。",
    links: ["errorCode"],
    action: "检查触发内容并增加输入前置校验。",
  },
  {
    id: "block2", family: "内容安全", category: "安全合规", level: "alert",
    short: "内容安全拦截率高于2%",
    hit: (m) => m.rBlock !== null && m.rBlock > 2,
    title: (m) => `单模型内容安全拦截率 ${fmtPct(m.rBlock, 2)} 高于2%（${m.model}）`,
    problem: (m) => `近 ${m.days} 天内容安全拦截 ${fmtNum(m.blocked)} 次，占调用量 ${fmtPct(m.rBlock, 2)}，高于 2% 严重线。`,
    findings: (m) => [`内容安全拦截 ${fmtNum(m.blocked)} 次，占 ${fmtPct(m.rBlock, 2)}`],
    fixes: () => ["立即排查是否存在滥用或异常流量，并加强调用侧前置内容校验"],
    verify: "验证：拦截率回落到 0.5% 以下。",
    links: ["errorCode"],
    action: "排查滥用或异常流量，加强前置内容校验。",
  },

  // ---- 流量风险 ----
  {
    id: "traffic18", family: "请求量", category: "流量风险", level: "warning",
    short: "请求量突增1.8倍或跌至0.5倍",
    hit: (m) => m.baseCalls !== null && m.baseCalls >= 1000
      && ((ratioOf(m.calls, m.baseCalls) ?? 0) >= 1.8
        || (ratioOf(m.calls, m.baseCalls) !== null && ratioOf(m.calls, m.baseCalls) <= 0.5)),
    title: (m) => `单模型请求量 ${fmtNum(m.calls)} 次，为基线${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)}倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天请求量 ${fmtNum(m.calls)} 次，基线 ${fmtNum(m.baseCalls)} 次，`
      + `为基线的 ${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)} 倍。`,
    findings: (m) => [`请求量 ${fmtNum(m.calls)} 次，基线 ${fmtNum(m.baseCalls)} 次`
      + `（${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)} 倍）`],
    fixes: () => ["确认是否为业务预期变更（活动、发版、切流）；非预期请排查上游调用方"],
    verify: "验证：请求量回到预期区间，且限流余量充足。",
    links: ["usageMonitor", "rateLimit"],
    action: "确认流量变化是否业务预期，非预期则排查上游调用方。",
  },
  {
    id: "traffic3", family: "请求量", category: "流量风险", level: "alert",
    short: "请求量突增3倍或跌至0.2倍",
    hit: (m) => m.baseCalls !== null && m.baseCalls >= 1000
      && ((ratioOf(m.calls, m.baseCalls) ?? 0) >= 3
        || (ratioOf(m.calls, m.baseCalls) !== null && ratioOf(m.calls, m.baseCalls) <= 0.2)),
    title: (m) => `单模型请求量 ${fmtNum(m.calls)} 次，为基线${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)}倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天请求量 ${fmtNum(m.calls)} 次，基线 ${fmtNum(m.baseCalls)} 次，`
      + `为基线的 ${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)} 倍，已超出正常波动范围。`,
    findings: (m) => [`请求量 ${fmtNum(m.calls)} 次，基线 ${fmtNum(m.baseCalls)} 次`
      + `（${fixed(ratioOf(m.calls, m.baseCalls) || 0, 2)} 倍）`],
    fixes: () => ["立即确认业务是否预期变更；非预期请排查上游调用方并关注限流余量"],
    verify: "验证：请求量回落到预期区间，限流与成功率未受影响。",
    links: ["usageMonitor", "rateLimit"],
    action: "立即确认流量变化来源，非预期则排查上游并关注限流余量。",
  },
  {
    id: "token2", family: "Token量", category: "流量风险", level: "warning",
    short: "Token量突增2倍或跌至0.5倍",
    hit: (m) => m.baseTokens !== null && m.baseTokens >= 1e9
      && ((ratioOf(m.tokens, m.baseTokens) ?? 0) >= 2
        || (ratioOf(m.tokens, m.baseTokens) !== null && ratioOf(m.tokens, m.baseTokens) <= 0.5)),
    title: (m) => `单模型Token消耗 ${fmtNum(m.tokens)} tokens 为基线${fixed(ratioOf(m.tokens, m.baseTokens) || 0, 2)}倍（${m.model}）`,
    problem: (m) => `近 ${m.days} 天 Token 消耗 ${fmtNum(m.tokens)}，基线 ${fmtNum(m.baseTokens)}，`
      + `为基线的 ${fixed(ratioOf(m.tokens, m.baseTokens) || 0, 2)} 倍。`,
    findings: (m) => [`Token 消耗 ${fmtNum(m.tokens)}，基线 ${fmtNum(m.baseTokens)}`
      + `（${fixed(ratioOf(m.tokens, m.baseTokens) || 0, 2)} 倍）`],
    fixes: () => ["确认 Prompt 长度或输出长度是否发生预期外变化，并关注 TPM 限流余量与成本"],
    verify: "验证：Token 消耗回到预期区间，限流余量充足。",
    links: ["usageMonitor", "rateLimit"],
    action: "核对 Prompt 与输出长度变化，关注 TPM 余量与成本。",
  },
]

/** 配额类 429：错误码语义是额度用尽，而不是瞬时超限。 */
function quotaErrors(m) {
  return m.errors.filter((e) => (e.http === 429 || e.http === "429") && isQuotaExhausted(e.code))
}

/** 缓存命中率的规模门槛用输入 Token；平台没拆出 input 时才回退到总 Token。 */
function cacheInputScale(m) {
  return m.inputTokens !== null && m.inputTokens !== undefined ? m.inputTokens : m.tokens
}

/**
 * 逐模型套规则：同模型同分类只保留最高等级一条，其余命中项降级成证据，
 * 避免一个模型同时命中预警/严重时铺出两行。alert 才生成待办，warning 只进建议。
 */
function evaluateRiskRules(risk, deep, quotaByModel, days, add) {
  if (!isDict(risk) || !isDict(risk.models)) return
  const order = { alert: 0, warning: 1, info: 2 }
  const buckets = new Map()
  for (const [model, entry] of Object.entries(risk.models)) {
    const m = modelContext(model, entry, quotaByModel, days)
    for (const rule of RISK_RULES) {
      // 小流量模型只评估流量风险，其余规则在小样本下没有统计意义
      if (m.small && rule.category !== "流量风险") continue
      if (!rule.hit(m)) continue
      const key = `${model}\u0000${rule.category}`
      const hits = buckets.get(key) || []
      hits.push({ rule, m })
      buckets.set(key, hits)
    }
  }
  for (const hits of buckets.values()) {
    hits.sort((a, b) => (order[a.rule.level] ?? 2) - (order[b.rule.level] ?? 2))
    const { rule, m } = hits[0]
    // 同一指标（family）只留最高一档：P99 严重 + P99 预警同时命中时，证据里不再重复列同一指标
    const seenFamily = new Set([rule.family])
    const extra = []
    for (const hit of hits.slice(1)) {
      if (seenFamily.has(hit.rule.family)) continue
      seenFamily.add(hit.rule.family)
      extra.push(hit.rule.short)
    }
    const findings = rule.findings(m).filter(Boolean)
    const evidence = [...findings]
    if (extra.length) evidence.push(`同类同时命中：${extra.join("、")}`)
    const links = rule.links.map((key) => doc(RULE_DOC_TITLES[key] || "错误码总览", key))
    const audit = pyOr(modelDrill(deep, m.model).audit, {})
    add(rule.level, rule.title(m), rule.problem(m), {
      tags: ["MaaS", rule.category],
      process: [`按《风险巡检项定义》逐模型核对 ${rule.category} 指标`, `命中 ${rule.short}`],
      action: rule.action,
      caution: "同一模型同分类只保留最严重的一条，其余命中项见证据。",
      links,
      evidence,
      steps: businessSteps(
        `近 ${m.days} 天，${m.model} 调用 ${fmtNum(m.calls)} 次`,
        callerText(pyOr(audit.client, {})),
        findings,
        rule.fixes(m),
        rule.verify,
        links,
      ),
      diagnostics: diagnosticSamples(samplesFor(deep, { models: new Set([m.model]) })),
      todo: rule.level === "alert" ? {
        priority: "P1",
        owner: "业务研发（调用方）",
        title: `${m.model}：${rule.short}`,
        action: rule.action,
        evidence: evidence.slice(0, 3).join("；"),
        links: links.slice(0, 2),
      } : undefined,
    })
  }
}

/** 规则用到的文档键 → 标题，避免在规则表里重复写标题。 */
const RULE_DOC_TITLES = {
  rateLimit: "限流与错误码处理",
  errorCode: "错误码总览",
  usageMonitor: "用量统计与性能监控",
  monitoring: "监控告警配置",
  ptu: "PTU 吞吐预留部署",
  cache: "上下文缓存",
  freeQuota: "免费额度说明",
}

/** 基于 bl 数据生成首页 StabilityInsightData 格式结论，并把深挖证据写进建议。 */
function analyze(overview, errors, metrics, models, days, deepArg = null) {
  const deep = deepArg || {}
  const notes = pyOr(deep.notes, [])
  const ov = isDict(overview) ? pyOr(overview.data, overview) : {}
  const total = Math.trunc(num(ov.callCount))
  const success = Math.trunc(num(ov.callSuccessCount))
  const failed = Math.trunc(num(ov.callFailedCount))
  const sr = ov.successRate !== null && ov.successRate !== undefined
    ? Number(ov.successRate)
    : (total ? (success / total) * 100 : null)

  const errs = rowsOf(errors)
  const byCode = new Map()
  for (const e of errs) {
    let code = e.errorCode
    // 平台有时会把错误码返回成字符串 "null" 或 "None"，统一归成"无错误码"，避免面板出现 null×N
    if (code === null || code === undefined || ["", "null", "None"].includes(String(code).trim())) {
      code = "无错误码"
    }
    code = String(code)
    const h = e.httpStatusCode ?? null
    const key = `${typeof h}:${String(h)}\u0000${code}`
    const item = byCode.get(key) || { h, code, count: 0 }
    item.count += Math.trunc(num(e.callCount))
    byCode.set(key, item)
  }
  const byCodeEntries = [...byCode.values()].sort((a, b) => b.count - a.count)
  const sumCounts = (predicate) => byCodeEntries.filter(predicate).reduce((sum, e) => sum + e.count, 0)
  const n429 = sumCounts((e) => e.h === 429)
  // 4xx/5xx 优先用 overview 的平台汇总口径（错误明细列表可能只返回 Top N，会少算）
  const n5xx = Math.trunc(num(ov.call5xxErrorCount)) || sumCounts((e) => e.h && e.h >= 500)
  const n4xx = Math.trunc(num(ov.call4xxErrorCount))
    || sumCounts((e) => e.h && e.h >= 400 && e.h < 500 && e.h !== 429)

  const recs = []
  const todos = []
  const wsMap = pyOr(deep.workspaceNames, {})
  const wsName = pyOr(wsMap[deep.scope || ""], deep.scope ?? null)

  const add = (level, title, problem, options = {}) => {
    const rec = {
      level,
      title,
      problem,
      tags: pyOr(options.tags, ["MaaS"]),
      process: pyOr(options.process, []),
      action: options.action ?? "",
      caution: options.caution ?? "",
      links: pyOr(options.links, []),
      evidence: pyOr(options.evidence, []),
      // 客户视角的排查步骤（编号执行建议）与失败请求采样，禁止出现内部取数命令
      actionSteps: pyOr(options.steps, []),
      diagnostics: pyOr(options.diagnostics, []),
    }
    recs.push(rec)
    if (options.todo) todos.push(options.todo)
  }

  // 1-6. 按《风险巡检项定义》逐模型判定：异常 / 容量 / 缓存 / 延迟 / 安全 / 流量
  evaluateRiskRules(deep.riskMetrics, deep, pyOr(deep.quotaByModel, {}), days, add)

  // 7. 免费额度与 Token Plan
  const freeRisk = pyOr(deep.freeTierRisk, [])
  if (freeRisk.length) {
    const items = freeRisk.slice(0, 4).map((f) =>
      `${f.model} 已用 ${f.usagePercent}%` + (f.expires ? `（${f.expires} 到期）` : ""))
    const autoStop = freeRisk.filter((f) => f.autoStop === false)
    add("warning", `${freeRisk.length} 个模型的免费额度即将用尽`,
      items.join("；") + "。额度耗尽后调用会直接失败。",
      {
        tags: ["MaaS", "风险提示"],
        process: ["确认这些模型是否仍在生产使用", "决定付费续用 / 切付费模型 / 摘除调用",
          autoStop.length ? "确认不用的在控制台开启自动停止" : "核对到期时间，提前决策"],
        action: "确认模型是否仍在生产使用，决定付费续用、切付费模型或摘除调用。",
        caution: "自动停止会中断调用，生产在用的模型不要开",
        links: [doc("免费额度说明", "freeQuota")],
        evidence: items,
        todo: {
          priority: "P1",
          owner: "业务负责人 + 采购/财务",
          title: `处理 ${freeRisk.length} 个免费额度将尽的模型`,
          action: "对生产在用的模型改付费或切同能力付费模型；确认不用的模型在控制台开启自动停止。",
          evidence: items.join("；"),
          links: [doc("免费额度说明", "freeQuota")],
        },
        steps: businessSteps(
          `免费额度到期/用尽时间见上（近 ${days} 天口径）`,
          "",
          ["这些模型里哪些还在生产使用？先让业务方逐个月确认，别等额度耗尽调用报错才发现"],
          ["生产在用的：提前改成付费或切同能力的付费模型，并做一次效果对比",
            "已经不用/只在测试环境用的：在控制台开启自动停止，避免额度耗尽后继续产生失败调用",
            "把额度到期时间记进业务排期，提前一周处理"],
          "验证：处理后在用量页确认额度消耗已按预期停止或转入付费。",
          [doc("免费额度说明", "freeQuota")]),
      })
  }
  if (deep.tokenPlanPercent !== null && deep.tokenPlanPercent !== undefined && deep.tokenPlanPercent >= 80) {
    const planLinks = [doc("用量统计与性能监控", "usageMonitor")]
    add("warning", `Token Plan 本月已用 ${fixed(deep.tokenPlanPercent, 0)}%`,
      "额度见底后超额部分会按量计费或调用失败，需提前决策。",
      {
        tags: ["MaaS", "风险提示"],
        process: ["核对余量", "评估是否升级套餐"],
        action: "核对剩余额度，按业务重要度决定是否续购或升级套餐。",
        caution: "按业务重要度决定是否续购",
        links: planLinks,
        evidence: [`本月已用 ${fixed(deep.tokenPlanPercent, 1)}%`],
        steps: businessSteps(
          `本月已用 ${fixed(deep.tokenPlanPercent, 1)}%`,
          "",
          ["按业务重要度排一下：哪些场景必须在高峰继续跑，哪些可以降档或挪到非高峰"],
          ["估算本月剩余天数的消耗，判断现有套餐是否够用",
            "不够就提前续购/升级套餐，避免月底被降级或超额计费",
            "同时评估用量结构，看是否有可以合并请求、开启缓存来省额度的空间"],
          "验证：续购或降档后确认本月消耗曲线回到安全区间。",
          planLinks),
      })
  }

  // 8. 多业务空间：只覆盖默认空间
  const wsCount = Object.keys(wsMap).length
  if (wsCount > 1) {
    const others = Object.entries(wsMap).filter(([k]) => k !== deep.scope).map(([, n]) => n)
    add("info", `本结论仅覆盖 ${wsName || "当前业务空间"}`,
      `账号下共 ${wsCount} 个业务空间，监控接口对非默认空间返回的是默认空间数据，${others.slice(0, 5).join("、")} 未纳入本次研判。`,
      {
        tags: ["MaaS"],
        process: ["对其他空间分别执行一次研判", "多空间统一看板需要开启监控投递后自建"],
        action: "对其余业务空间分别执行一次研判，再汇总结果。",
        caution: "本次只统计了当前业务空间，其余空间可能另有风险",
        links: [doc("用量统计与性能监控", "usageMonitor")],
        evidence: [`账号空间：${Object.values(wsMap).slice(0, 6).join("、")}`],
        steps: businessSteps(
          `本次只覆盖 ${wsName || "当前业务空间"}`,
          "",
          [`账号下还有 ${others.length} 个业务空间（${others.slice(0, 5).join("、")}）没有纳入本次统计，不代表它们没有风险`],
          ["按业务重要度给其余空间排队，逐个做一次同样的研判",
            "多空间想统一看趋势，需要先开监控投递，再把指标汇总到自建看板"],
          "验证：所有生产业务空间都有对应的研判结论后，再对外宣称“稳定性已巡检”。",
          [doc("用量统计与性能监控", "usageMonitor")]),
      })
  }

  if (recs.length === 0) {
    const okLinks = [doc("监控告警配置", "monitoring")]
    recs.push({
      level: "info",
      title: "当前未检测到高风险稳定性问题",
      problem: `近 ${days} 天调用 ${fmtNum(total)} 次，成功率 ${fmtPct(sr, 2)}，无明显限流或异常错误码。`,
      action: "保持现有调用配置，继续按周复核 429、5xx 与失败率趋势。",
      tags: ["MaaS"],
      links: okLinks,
      evidence: [],
      actionSteps: businessSteps(
        `近 ${days} 天，调用 ${fmtNum(total)} 次，成功率 ${fmtPct(sr, 2)}`,
        "",
        ["当前没有明显限流或异常错误码，属于正常运行区间"],
        ["保持现有调用配置；把 429、5xx、失败率纳入日常周报，重点看趋势拐点",
          "确认告警规则已覆盖核心模型，避免“没告警”被误解成“没问题”"],
        "验证：下周同一时间再跑一次比对趋势，波动超过 20% 时再深入排查。",
        okLinks),
      diagnostics: [],
      process: [],
      caution: "",
    })
  }

  const levelRank = { alert: 0, warning: 1, info: 2 }
  recs.sort((a, b) => (levelRank[a.level] ?? 2) - (levelRank[b.level] ?? 2))
  const priorityOrder = { P0: 0, P1: 1, P2: 2 }
  todos.sort((a, b) => (priorityOrder[a.priority] ?? 3) - (priorityOrder[b.priority] ?? 3))
  const headline = recs.length > 1 ? `发现 ${recs.length} 条稳定性优化建议` : recs[0].title
  const summary = `近 ${days} 天 ${fmtNum(total)} 次调用，成功率 ${fmtPct(sr, 2)}，`
    + `429 ${n429} 次，5xx ${n5xx} 次，4xx ${n4xx} 次。`
    + `${recs[0].title}。`
  return {
    ok: true,
    state: "ready",
    headline,
    summary,
    recommendations: recs,
    todos: todos.slice(0, 8),
    coverage: {
      workspaceId: deep.scope ?? null,
      workspaceName: wsName,
      workspaceCount: wsCount || null,
      onlyDefaultWorkspaceMonitored: wsCount > 1,
    },
    analysis: {
      quotaSampledModels: Object.keys(pyOr(deep.quotaByModel, {})).length,
      drilledModels: Object.keys(pyOr(deep.models, {})),
      deepDiveOk: pyOr(deep.available, []),
      deepDiveMissing: notes,
    },
    generatedAt: utcIsoNow(),
  }
}

/** Python datetime.now(timezone.utc).isoformat()：带微秒与 +00:00 偏移。 */
function utcIsoNow() {
  const now = new Date()
  const pad = (n, width = 2) => String(n).padStart(width, "0")
  return `${now.getUTCFullYear()}-${pad(now.getUTCMonth() + 1)}-${pad(now.getUTCDate())}`
    + `T${pad(now.getUTCHours())}:${pad(now.getUTCMinutes())}:${pad(now.getUTCSeconds())}`
    + `.${pad(now.getUTCMilliseconds(), 3)}000+00:00`
}

// ---------- CLI ----------

function expandHome(value) {
  if (value === "~") return homedir()
  if (value.startsWith("~/")) return join(homedir(), value.slice(2))
  return value
}

function progName() {
  return basename(process.argv[1] || "stability_insight.mjs")
}

function usage() {
  return `usage: ${progName()} [-h] [--config-file CONFIG_FILE] [--workspace-id WORKSPACE_ID]\n`
    + `                         [--days DAYS] [--fast] [--output {json}]`
}

function parseArgs(argv) {
  const out = { configFile: null, workspaceId: null, days: DEFAULT_DAYS, fast: false, output: "json" }
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i]
    const eq = arg.indexOf("=")
    const name = eq >= 0 ? arg.slice(0, eq) : arg
    const inline = eq >= 0 ? arg.slice(eq + 1) : null
    const takeValue = () => {
      if (inline !== null) return inline
      i += 1
      if (i >= argv.length) throw new UsageError(`argument ${name}: expected one argument`)
      return argv[i]
    }
    switch (name) {
      case "--config-file":
        out.configFile = takeValue()
        break
      case "--workspace-id":
        out.workspaceId = takeValue()
        break
      case "--days": {
        const raw = takeValue()
        if (!/^[+-]?\d+$/.test(raw)) throw new UsageError(`argument --days: invalid int value: '${raw}'`)
        out.days = Number.parseInt(raw, 10)
        break
      }
      case "--fast":
        out.fast = true
        break
      case "--output": {
        const raw = takeValue()
        if (raw !== "json") throw new UsageError(`argument --output: invalid choice: '${raw}' (choose from 'json')`)
        out.output = raw
        break
      }
      case "-h":
      case "--help":
        throw new HelpRequested()
      default:
        throw new UsageError(`unrecognized arguments: ${arg}`)
    }
  }
  return out
}

async function main(argv = process.argv.slice(2)) {
  let args
  try {
    args = parseArgs(argv)
  } catch (error) {
    if (error instanceof HelpRequested) {
      process.stdout.write(usage() + "\n")
      return 0
    }
    process.stderr.write(`${usage()}\n${progName()}: error: ${error?.message ?? error}\n`)
    return 2
  }

  const configPath = args.configFile ? resolve(expandHome(args.configFile)) : CONFIG_FILE
  let config
  try {
    config = loadBlConfig(configPath)
  } catch (error) {
    process.stdout.write(JSON.stringify({ ok: false, state: "unconfigured", headline: error?.message ?? String(error) }) + "\n")
    return 1
  }

  const client = new BlClient(config, configPath, args.workspaceId || null)
  // 指标小时桶缓存落在账号配置目录旁：同一账号反复巡检时基线只拉一次
  openMetricCache(dirname(configPath))
  let result
  try {
    const overview = client.monitorOverview(args.days)
    const errors = client.monitorErrors(args.days)
    // 时序指标：取与 overview 相同窗口，小时粒度
    const metrics = client.monitorMetrics(
      "model_call_count,model_call_failed_count,model_call_429_count", args.days, 3600)
    const models = client.monitorModels(args.days)

    const notes = []
    let deep = { notes, scope: client.workspaceId }
    if (!args.fast) {
      const modelRows = rowsOf(models)
      const top = [...modelRows].sort((a, b) => num(b.callCount) - num(a.callCount)).slice(0, 5)
      const bad = modelRows.filter((m) => Math.trunc(num(m.callCount)) >= 5
        && pct(m.callSuccessCount, m.callCount) !== null
        && pct(m.callSuccessCount, m.callCount) < 50)
      deep = collectDeep(client, args.days, top, bad, notes)
      deep.scope = client.workspaceId
      // 文档口径的巡检项要逐模型拉当期与基线窗口，复用 collectDeep 取到的 quotaByModel
      deep.riskMetrics = await collectRiskMetrics(client, rowsOf(models), args.days, notes)
    }
    result = analyze(overview, errors, metrics, models, args.days, deep)
  } catch (error) {
    result = { ok: false, state: "error", headline: error?.message ?? String(error) }
  } finally {
    // 取数成功与否都把已回源的小时桶落盘，下次巡检省掉这批调用
    flushMetricCache()
  }
  process.stdout.write(JSON.stringify(result, null, 2) + "\n")
  return result.ok ? 0 : 1
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then((code) => {
    process.exitCode = code
  }, (error) => {
    process.stderr.write(`${error?.stack ?? error}\n`)
    process.exitCode = 1
  })
}

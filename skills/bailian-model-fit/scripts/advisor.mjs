#!/usr/bin/env node
/**
 * 基于真实用量给出模型选型与档位诊断建议。标准库 only，Node 22.13+。
 *
 * 定位：模型选型与档位诊断（monitor models 的调用量/平均耗时是主口径，推理日志只补 token 结构
 * 与任务证据）。回答“当前档位是否匹配任务、调用是否过度集中、要不要按任务拆分或换档位”。
 * 金额、账单、余额、缓存/Batch/长上下文降本测算属于 bailian-cost-check；失败率/限流/错误码
 * 属于 bailian-api-health，本脚本都不做。
 * bl advisor recommend 只作为可选参考（--with-advisor），默认关闭；它的结论按模型目录生成，
 * 不评估真实流量，且必须通过模态合理性过滤后才输出。
 *
 * 可独立运行，不依赖任何宿主应用代码：
 *   node scripts/advisor.mjs [--hours 24] [--max-results 20] [--top-models 3] [--with-advisor]
 *
 * 凭证只有一个来源：运行环境已把 access_token 写入 ~/.bailian/config.json。
 * 本脚本不登录、不换 token、不扫描其它凭证文件，只把 BAILIAN_CONFIG_DIR 指向该文件所在目录，
 * 让所有 bl 子命令复用同一份登录态。--with-advisor 额外需要 DASHSCOPE_API_KEY 或 --api-key 登录，
 * 它由 bl 自己读取，本脚本不做探测。
 */
import { spawnSync } from "node:child_process"
import { accessSync, constants, readdirSync, readFileSync, statSync } from "node:fs"
import { homedir } from "node:os"
import { dirname, join, resolve } from "node:path"
import { pathToFileURL } from "node:url"

const DEFAULT_HOURS = 24
const DEFAULT_MAX_RESULTS = 20
const DEFAULT_TOP_MODELS = 3
const DEFAULT_TIMEOUT = 60

const MONITOR_DAYS = 7          // 定位 Top 模型时固定看近 7 天
const FETCH_EXTRA = 2           // 先多取几条，排除 embedding 后再保留目标数量

const CONFIG_FILE = join(homedir(), ".bailian", "config.json")

class SkillError extends Error {}

let configFile = CONFIG_FILE
let consoleRegion = null

function setConfigFile(path) {
  configFile = path ? resolve(expandHome(path)) : CONFIG_FILE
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

function pyRound(value, digits = 0) {
  if (!Number.isFinite(value)) return value
  const factor = 10 ** digits
  const scaled = value * factor
  const lower = Math.floor(scaled)
  if (scaled - lower === 0.5) return (lower % 2 === 0 ? lower : lower + 1) / factor
  return Math.round(scaled) / factor
}

function fixed(value, digits) {
  return pyRound(value, digits).toFixed(digits)
}

// ---------- 凭证：精确读 config.json ----------

function loadBlConfig() {
  let text
  try {
    text = readFileSync(configFile, "utf8")
  } catch (error) {
    if (error?.code === "ENOENT") {
      throw new SkillError(`bl 配置文件不存在：${configFile}。运行环境应把 access_token 写入该文件。`)
    }
    throw new SkillError(`bl 配置文件无法读取或不是合法 JSON（${configFile}）：${error?.message ?? error}`)
  }
  let data
  try {
    data = JSON.parse(text)
  } catch (error) {
    throw new SkillError(`bl 配置文件无法读取或不是合法 JSON（${configFile}）：${error?.message ?? error}`)
  }
  if (!isDict(data)) throw new SkillError(`bl 配置文件顶层不是对象：${configFile}`)
  const token = data.access_token
  if (typeof token !== "string" || !token.trim()) {
    throw new SkillError(`bl 配置文件中没有 access_token 字段：${configFile}`)
  }
  return {
    console_region: data.console_region ?? null,
    console_site: data.console_site ?? null,
    workspace_id: data.workspace_id ?? null,
  }
}

// ---------- bl CLI 调用 ----------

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

/** 按优先级列出 bl 入口候选：宿主注入 > PATH > 常见安装位置。 */
function candidateBins() {
  const home = homedir()
  const cands = [
    process.env.BAILIAN_BIN,
    which("bl"),
    "/opt/homebrew/bin/bl",
    "/usr/local/bin/bl",
    join(home, ".npm-global", "bin", "bl"),
  ]
  try {
    const nodeRoot = join(home, ".nvm", "versions", "node")
    const dirs = readdirSync(nodeRoot).sort().reverse()
    for (const dir of dirs) cands.push(join(nodeRoot, dir, "bin", "bl"))
  } catch { /* 未安装 nvm */ }
  return cands.filter(Boolean)
}

function bailianArgv() {
  for (const raw of candidateBins()) {
    if (!isFile(raw)) continue
    if (raw.endsWith(".mjs") || raw.endsWith(".js")) {
      const node = process.env.BAILIAN_NODE || which("node")
      if (node && isFile(node)) return [node, raw]
      continue
    }
    if (isExecutable(raw)) return [raw]
  }
  throw new SkillError(
    "未找到可运行的 bl CLI：已检查 BAILIAN_BIN、PATH、/opt/homebrew/bin、/usr/local/bin、" +
    "~/.npm-global/bin、~/.nvm/versions/node/*/bin；请安装 bl 或用 BAILIAN_BIN 指定入口",
  )
}

function runBl(args, timeout) {
  const env = { ...process.env, BAILIAN_CONFIG_DIR: dirname(configFile) }
  const cmd = [...bailianArgv(), ...args]
  const done = spawnSync(cmd[0], cmd.slice(1), {
    env,
    encoding: "utf8",
    timeout: timeout * 1000,
    maxBuffer: 64 * 1024 * 1024,
  })
  if (done.error?.code === "ETIMEDOUT") {
    throw new SkillError(`bl ${args.slice(0, 2).join(" ")} 执行超时（${timeout}s）`)
  }
  if (done.error) {
    throw new SkillError(`bl ${args.slice(0, 2).join(" ")} 启动失败：${done.error.message}`)
  }
  return [done.status ?? -1, done.stdout ?? "", done.stderr ?? ""]
}

/** console 网关区域只对 monitor/log 系命令生效，auth/advisor 不接受该 flag。 */
function consoleArgs(args) {
  if (consoleRegion && args.length > 0 && (args[0] === "monitor" || args[0] === "log")) {
    return [...args, "--console-region", consoleRegion]
  }
  return args
}

/** 执行一条输出 JSON 的 bl 命令：非 0 退出或非法 JSON 都当作错误抛出。 */
function blJson(args, timeout, what) {
  const [code, out, err] = runBl(consoleArgs(args), timeout)
  if (code !== 0) {
    throw new SkillError(`${what} 失败（exit ${code}）：${(err || out).trim().slice(-300)}`)
  }
  try {
    return JSON.parse(out)
  } catch {
    throw new SkillError(`${what} 的输出不是合法 JSON：${out.trim().slice(0, 200)}`)
  }
}

function field(obj, key, where) {
  if (!isDict(obj) || !(key in obj)) {
    const actual = isDict(obj)
      ? `[${Object.keys(obj).sort().map((name) => `'${name}'`).join(", ")}]`
      : obj === null ? "NoneType" : Array.isArray(obj) ? "list" : typeof obj
    throw new SkillError(`${where} 缺少字段 ${key}，实际字段：${actual}`)
  }
  return obj[key]
}

// ---------- Top 模型定位 ----------

/** 过滤 embedding 模型：名称里含 embedding 即判定为 embedding。 */
function isEmbeddingModel(name) {
  return name.toLowerCase().includes("embedding")
}

/** 已经是 flash / lite 档位的模型没有更轻的档位可选，耗时高属于性能问题而非选型问题。 */
function isLightTier(name) {
  const low = name.toLowerCase()
  return low.includes("flash") || low.includes("lite")
}

/** bl monitor models 返回 {period, totalCount, list[]}，服务端已按调用量降序。 */
function listTopModels(workspaceId, days, fetchN) {
  const args = ["monitor", "models", "--days", String(days), "--sort-by", "callCount", "--order", "DESC",
    "--max-results", String(fetchN), "--output", "json"]
  if (workspaceId) args.push("--workspace-id", workspaceId)
  const data = blJson(args, 60, "bl monitor models")
  const rows = field(data, "list", "bl monitor models")
  if (!Array.isArray(rows)) throw new SkillError(`bl monitor models 的 list 不是数组：${typeof rows}`)

  return rows.map((row) => {
    const where = "bl monitor models list[]"
    return {
      model: field(row, "model", where),
      workspaceId: field(row, "workspaceId", where),
      callCount: field(row, "callCount", where),
      avgCallDuration: field(row, "avgCallDuration", where),
      avgFirstTokenDuration: isDict(row) ? row.avgFirstTokenDuration ?? null : null,
    }
  })
}

/** 取近 7 天用量最高的 (top_n+2) 个模型，排除 embedding 后保留 top_n。 */
function selectTopModels(workspaceId, topN) {
  const fetchN = Math.max(topN + FETCH_EXTRA, 5)
  const candidates = listTopModels(workspaceId, MONITOR_DAYS, fetchN)
  const filtered = candidates.filter((m) => !isEmbeddingModel(m.model))
  filtered.sort((a, b) => b.callCount - a.callCount)
  if (filtered.length === 0) {
    throw new SkillError(`近 ${MONITOR_DAYS} 天没有非 embedding 模型调用记录。`)
  }
  return filtered.slice(0, topN)
}

// ---------- 推理日志采样 ----------

/** bl log status 的顶层字段 inferenceSwitch 表示推理日志投递开关。 */
function inferenceLogEnabled() {
  const data = blJson(["log", "status", "--output", "json"], 30, "bl log status")
  return field(data, "inferenceSwitch", "bl log status") === true
}

function listInferenceLogs(workspaceId, hours, maxResults, model) {
  const args = ["log", "inference", "list", "--hours", String(hours), "--max-results", String(maxResults),
    "--status-code", "SUCCESS", "--model", model, "--output", "json"]
  if (workspaceId) args.push("--workspace-id", workspaceId)
  const data = blJson(args, 60, "bl log inference list")
  const items = field(data, "list", "bl log inference list")
  if (!Array.isArray(items)) throw new SkillError(`bl log inference list 的 list 不是数组：${typeof items}`)
  return items
}

function getInferenceLog(requestId, workspaceId, hours) {
  const args = ["log", "inference", "get", "--request-id", requestId, "--hours", String(hours), "--output", "json"]
  if (workspaceId) args.push("--workspace-id", workspaceId)
  return blJson(args, 30, "bl log inference get")
}

function jsonField(detail, key, where) {
  const raw = field(detail, key, where)
  if (typeof raw !== "string") return raw
  try {
    return JSON.parse(raw)
  } catch {
    throw new SkillError(`${where} 的 ${key} 不是合法 JSON`)
  }
}

/** 把 message content（字符串或 parts 列表）转成文本；limit=null 表示不截断。 */
function contentText(content, limit) {
  if (typeof content === "string") {
    return limit === null ? content : content.slice(0, limit)
  }
  if (Array.isArray(content)) {
    const parts = content
      .filter((part) => isDict(part) && typeof part.text === "string")
      .map((part) => part.text)
    const text = parts.join(" ")
    return limit === null ? text : text.slice(0, limit)
  }
  return ""
}

function fullText(content) {
  return contentText(content, null)
}

/**
 * 按 bl log inference get 的固定结构提取选型所需字段。
 *
 * 结构：model / modelRequestId / callDuration / firstTokenDuration / httpStatusCode /
 * usage（JSON 字符串，含 input_tokens、output_tokens）/
 * request（JSON 字符串，body.messages[]）/ response（JSON 字符串，body.choices[]）。
 *
 * 原始提示词（prompt）取全文不截断，供逐条 advisor 测试使用。
 */
function summarizeSample(detail) {
  const where = "bl log inference get"
  const usage = jsonField(detail, "usage", where)

  let promptFull = ""
  let promptRole = null
  let promptTruncated = false
  if ("request" in detail) {
    const requestBody = field(jsonField(detail, "request", where), "body", `${where}.request`)
    const messages = field(requestBody, "messages", `${where}.request.body`)
    if (Array.isArray(messages) && messages.length > 0) {
      const lastMessage = messages[messages.length - 1]
      const last = field(lastMessage, "content", `${where}.request.body.messages[]`)
      promptRole = lastMessage.role ?? null
      promptFull = fullText(last)
    } else if (typeof messages === "string" && messages.trim()) {
      // 部分模型的日志里 messages 是网关截断后的序列化字符串（实测 1000 字符），拿不到全文和角色
      promptFull = messages
      promptTruncated = true
    }
  }

  let outputPreview = ""
  let finishReason = null
  let choices = []
  if ("response" in detail) {
    const responseBody = field(jsonField(detail, "response", where), "body", `${where}.response`)
    choices = field(responseBody, "choices", `${where}.response.body`)
  }
  if (Array.isArray(choices) && choices.length > 0) {
    const choice = choices[0]
    finishReason = choice.finish_reason ?? null
    const message = field(choice, "message", `${where}.response.body.choices[]`)
    outputPreview = contentText(message.content, 300)
    if (!outputPreview) {
      // 工具调用 / 纯推理回复没有 content，用同一条日志里的 reasoning_content 作预览
      outputPreview = contentText(message.reasoning_content, 300)
    }
  }

  return {
    model: field(detail, "model", where),
    status: field(detail, "httpStatusCode", where),
    latencyMs: field(detail, "callDuration", where),
    firstTokenMs: detail.firstTokenDuration ?? null,
    inputTokens: field(usage, "input_tokens", `${where}.usage`),
    outputTokens: field(usage, "output_tokens", `${where}.usage`),
    finishReason,
    prompt: promptFull,
    promptRole,
    promptTruncated,
    outputPreview,
  }
}

/** 采单个模型的日志详情。返回 {samples, warnings}；列表级失败直接抛错。 */
function sampleModel(workspaceId, hours, model, limit) {
  const items = listInferenceLogs(workspaceId, hours, limit, model)
  const samples = []
  const warnings = []
  for (const item of items) {
    const requestId = field(item, "modelRequestId", "bl log inference list list[]")
    try {
      samples.push(summarizeSample(getInferenceLog(String(requestId), workspaceId, hours)))
    } catch (error) {
      if (!(error instanceof SkillError)) throw error
      warnings.push(`${model} / ${requestId}：${error.message}`)
    }
  }
  if (samples.length === 0) {
    warnings.push(`${model}：近 ${hours} 小时没有可用的 SUCCESS 推理日志详情`)
  }
  return { samples, warnings }
}

/**
 * 定位近 7 天用量 Top N 模型（排除 embedding）→ 逐个模型采样。
 *
 * 推理日志只是补充证据：未开启或状态查询失败时跳过采样，仍用 monitor models 的调用量/平均耗时
 * 输出档位与调用集中度结论。Returns: {samples, warnings, models}
 */
function collectSamples(workspaceId, hours, maxResults, topModels) {
  const models = selectTopModels(workspaceId, topModels)
  if (models.length === 0) {
    throw new SkillError(`近 ${MONITOR_DAYS} 天没有非 embedding 模型调用记录。`)
  }

  let enabled
  try {
    enabled = inferenceLogEnabled()
  } catch (error) {
    if (!(error instanceof SkillError)) throw error
    return { samples: [], warnings: [`无法确认推理日志开关（${error.message}），已跳过日志采样；token 结构与任务证据不可用`], models }
  }
  if (!enabled) {
    return { samples: [], warnings: ["推理日志未开启，已跳过日志采样；token 结构与任务证据不可用"], models }
  }

  const perModel = Math.max(1, Math.floor(maxResults / models.length))
  const samples = []
  const warnings = []
  for (const info of models) {
    try {
      const got = sampleModel(workspaceId, hours, info.model, perModel)
      samples.push(...got.samples)
      warnings.push(...got.warnings)
    } catch (error) {
      if (!(error instanceof SkillError)) throw error
      warnings.push(`${info.model}：${error.message}`)
    }
  }
  return { samples, warnings, models }
}

// ---------- advisor 可选参考：调用、模态过滤 ----------

// 只讨论文本生成模型：命中这些片段的候选不作为替代建议输出
const NON_TEXT_MODEL_TOKENS = [
  "embedding", "rerank", "tts", "asr", "speech", "cosyvoice", "omni",
  "video", "t2v", "i2v", "r2v", "image", "wanx", "wan-", "/wan",
]

function isNonTextModel(name) {
  const low = name.toLowerCase()
  if (low.includes("qwen-mt") || low.includes("-mt-")) return true
  return NON_TEXT_MODEL_TOKENS.some((token) => low.includes(token))
}

/**
 * 用原始提示词直接跑 bl advisor recommend --message，不拼接任何额外文案。
 *
 * 取 Top 3 是为了在过滤掉模态不符的候选后仍有可用的替代项。
 */
function advisorRecommendForPrompt(prompt, timeout) {
  const args = ["advisor", "recommend", "--message", prompt, "--top", "3", "--output", "json"]
  const data = blJson(args, timeout, "bl advisor recommend")
  if (!isDict(data)) throw new SkillError(`bl advisor recommend 返回的不是对象：${Array.isArray(data) ? "list" : typeof data}`)
  if ("error" in data) {
    const error = data.error
    const messageText = isDict(error) ? field(error, "message", "bl advisor recommend error") : String(error)
    throw new SkillError(`bl advisor recommend 失败：${messageText}`)
  }
  return data
}

/**
 * 从 advisor 返回里挑第一个模态合理的候选。
 *
 * 返回 {model, rejected}；model 为 null 时 rejected 是拒绝原因。advisor 是模型目录推荐器，
 * 当它把输入判成视频/翻译/多模态任务时，推荐结果对文本模型降本没有参考价值。
 */
function advisorCandidate(advisor) {
  const intent = isDict(advisor.intent) ? advisor.intent : {}
  const outputs = intent.outputModality
  if (Array.isArray(outputs) && outputs.length > 0 && !outputs.includes("Text")) {
    return { model: null, rejected: `advisor 判定输出模态为 ${outputs.map((x) => String(x)).join("/")}，超出文本模型选型范围` }
  }

  const result = isDict(advisor.result) ? advisor.result : {}
  const recs = Array.isArray(result.recommendations) ? result.recommendations : []
  const rejectedModels = []
  for (const rec of recs) {
    if (!isDict(rec)) continue
    const model = rec.model
    if (typeof model !== "string" || !model) continue
    if (isNonTextModel(model)) {
      rejectedModels.push(model)
      continue
    }
    return { model, rejected: null }
  }
  if (rejectedModels.length > 0) {
    return { model: null, rejected: `候选均为非文本模型：${rejectedModels.join("、")}` }
  }
  return { model: null, rejected: "advisor 未返回可用候选" }
}

/** 对单条样本生成可选参考。只有 role=user 的完整输入才值得送进 advisor。 */
function advisorReferenceForSample(sample, timeout) {
  const prompt = String(sample.prompt ?? "").trim()
  const role = sample.promptRole
  const base = { promptRole: role ?? null, promptTruncated: sample.promptTruncated ?? false, candidateModel: null }
  if (!prompt) return { ...base, skippedReason: "原始输入为空" }
  if (sample.promptTruncated) {
    return { ...base, skippedReason: "日志中的 messages 为网关截断字符串，拿不到完整输入与角色" }
  }
  if (role !== "user") {
    return { ...base, skippedReason: `最后一条消息角色为 ${role || "未知"}，不是用户需求` }
  }
  let advisor
  try {
    advisor = advisorRecommendForPrompt(prompt, timeout)
  } catch (error) {
    return { ...base, advisorError: error instanceof SkillError ? error.message : String(error?.message ?? error) }
  }
  const { model, rejected } = advisorCandidate(advisor)
  const item = { ...base, candidateModel: model, advisor }
  if (rejected) item.rejectedReason = rejected
  return item
}

function avg(values) {
  const filtered = values.filter((value) => value !== null && value !== undefined)
  return filtered.length > 0 ? filtered.reduce((sum, value) => sum + value, 0) / filtered.length : 0.0
}

/**
 * 单个模型的选型规则诊断：只看档位是否偏重、调用是否过度集中。
 *
 * 金额、账单、余额、缓存/Batch/长上下文降本测算属于 bailian-cost-check；失败率/限流/错误码
 * 属于 bailian-api-health，本函数都不产出。
 * actionSteps 是面向客户的 1/2/3 分步执行建议：只讲业务侧去哪里看、找谁确认、改什么、怎么验证，
 * 不出现任何取数命令、CLI 参数、金额或节省测算。
 */
function ruleRecommendationsForModel(model, modelSamples, monitorRow, topCallTotal, modelCount) {
  const count = modelSamples.length
  const calls = monitorRow.callCount
  const recs = []

  let avgLatency = monitorRow.avgCallDuration
  let latencySource = ""
  if (typeof avgLatency === "number") {
    latencySource = `近 ${MONITOR_DAYS} 天全量调用的 callDuration 均值`
  } else if (modelSamples.length > 0) {
    avgLatency = avg(modelSamples.map((s) => s.latencyMs))
    latencySource = `${count} 条样本的 callDuration 均值`
  } else {
    avgLatency = null
  }

  if (typeof avgLatency === "number" && avgLatency > 2000 && !isLightTier(model)) {
    const firstToken = monitorRow.avgFirstTokenDuration
    let ttftStep
    if (typeof firstToken === "number" && avgLatency > 0) {
      ttftStep = `1、先看耗时构成：${model} 近 ${MONITOR_DAYS} 天平均耗时 ${fixed(avgLatency, 0)}ms，` +
        `首 token 平均 ${fixed(firstToken, 0)}ms（占 ${fixed(firstToken / avgLatency * 100, 0)}%）。` +
        "首 token 占比高说明卡在排队或输入侧预填充，总耗时才高说明输出太长或模型本身慢，先定位再判断档位。"
    } else {
      ttftStep = `1、先看耗时构成：${model} 平均耗时 ${fixed(avgLatency, 0)}ms，` +
        "拆开看首 token 时间与生成时间，判断是排队、输入侧预填充还是输出太长。"
    }
    recs.push({
      priority: "orange",
      title: `${model} 平均耗时 ${fixed(avgLatency, 0)}ms，当前档位可能偏重`,
      action: "用真实请求验证更轻档位能否满足质量要求，再灰度切换。",
      actionSteps: [
        ttftStep,
        "2、用真实请求做对比测试：从线上抽 20–50 条真实输入（脱敏后），在测试环境用同系列更轻的档位跑同一套提示词，记录 P95 延迟与答案质量（人工评分或业务指标），确认更轻档位是否够用。",
        "3、按任务分层验证：把简单任务和复杂任务分开跑，确认是否所有任务都需要当前档位；只为复杂任务保留重档位。",
        "4、灰度切换并验证：按 5%–10% 流量灰度到更轻档位，观察 P95 延迟、答案质量和业务指标（回答采纳率、人工返工率）一周，无退化再逐步放量，有退化立即回滚。",
      ],
      problem: `${latencySource}为 ${fixed(avgLatency, 0)}ms，说明当前档位可能重于任务实际需要，可评估同系列更轻的档位。`,
      caution: "切换前必须验证效果；更轻的档位在复杂指令、长文推理上可能退化。",
      tags: ["MaaS", "模型选型"],
      source: typeof monitorRow.avgCallDuration === "number" ? "monitor models" : "log inference 采样",
    })
  }

  if (modelCount >= 2 && Number.isInteger(calls) && topCallTotal > 0) {
    const callShare = calls / topCallTotal * 100
    if (callShare > 70) {
      recs.push({
        priority: "yellow",
        title: `${model} 占选中的 Top 模型调用量 ${fixed(callShare, 1)}%，建议按任务拆分模型`,
        action: "先按任务难度盘点流量，再把简单任务路由到更轻的档位。",
        actionSteps: [
          `1、先按任务类型盘点：把 ${model} 承载的请求拆成简单任务（分类、抽取、意图识别、摘要）和复杂任务（多步推理、长文生成），列出各自的调用量占比。`,
          "2、对简单任务做替换测试：抽 100–200 条真实样本，用同系列更轻的档位跑同一套提示词，比较准确率、P95 延迟和单次 token 用量。",
          "3、在应用层做路由：按任务类型把请求分别路由到更轻档位和强档位，先从占比最高的单一场景灰度 10% 流量。",
          "4、验证再扩量：观察分流后各模型调用量占比、准确率、P95 延迟和业务指标 1–2 周，确认质量不掉再扩大路由范围。",
        ],
        problem: `近 ${MONITOR_DAYS} 天该模型 ${calls} 次调用，占选中的 ${modelCount} 个模型合计 ${topCallTotal} 次中的 ${fixed(callShare, 1)}%。`,
        caution: "任务拆分需要业务场景标注，不能仅凭调用量判断。",
        tags: ["MaaS", "模型选型"],
        source: "monitor models",
      })
    }
  }

  return recs
}

function sampleAvg(group, key) {
  return group.length > 0 ? pyRound(avg(group.map((sample) => sample[key])), 1) : null
}

/**
 * 按模型维度聚合：monitor models 的调用量/平均耗时 + 可选的采样 token 结构 + 选型规则诊断。
 *
 * 遍历 Top 模型列表而不是采样结果：推理日志未开启时仍能输出档位与调用集中度结论。
 */
function analyzeByModel(samples, timeout, modelsByName, withAdvisor) {
  const byModel = new Map()
  for (const sample of samples) {
    if (!byModel.has(sample.model)) byModel.set(sample.model, [])
    byModel.get(sample.model).push(sample)
  }

  const total = samples.length
  const modelNames = [...modelsByName.keys()]
  const topCallTotal = [...modelsByName.values()].reduce((sum, m) => sum + (m.callCount || 0), 0)
  const results = []
  for (const model of modelNames) {
    const group = byModel.get(model) ?? []
    const monitorRow = modelsByName.get(model) || {}
    const calls = monitorRow.callCount

    let references = []
    if (withAdvisor) {
      references = group.map((sample) => advisorReferenceForSample(sample, timeout))
    }

    results.push({
      model,
      callCount: calls ?? null,
      callShareAmongTopPercent: Number.isInteger(calls) && topCallTotal ? pyRound(calls / topCallTotal * 100, 1) : null,
      monitorAvgCallDurationMs: monitorRow.avgCallDuration ?? null,
      monitorAvgFirstTokenDurationMs: monitorRow.avgFirstTokenDuration ?? null,
      sampleCount: group.length,
      sampleSharePercent: total ? pyRound(group.length / total * 100, 1) : null,
      avgLatencyMs: sampleAvg(group, "latencyMs"),
      avgFirstTokenMs: sampleAvg(group, "firstTokenMs"),
      avgInputTokens: sampleAvg(group, "inputTokens"),
      avgOutputTokens: sampleAvg(group, "outputTokens"),
      ruleRecommendations: ruleRecommendationsForModel(model, group, monitorRow, topCallTotal, modelNames.length),
      advisorReferences: references,
    })
  }
  return results
}

function analyze(workspaceId, hours, maxResults, topModels, timeout, withAdvisor) {
  let collected
  try {
    collected = collectSamples(workspaceId, hours, maxResults, topModels)
  } catch (error) {
    if (!(error instanceof SkillError)) throw error
    return { ok: false, state: "error", message: error.message }
  }
  const { samples, warnings, models } = collected

  const workspaceLabel = workspaceId ? `业务空间 ${workspaceId}` : "账号全部业务空间"
  const modelNames = models.map((m) => m.model)
  const result = {
    ok: true,
    state: "ready",
    topModels: models,
    samples,
    warnings,
    recommendationsByModel: [],
    generatedAt: new Date().toISOString().replace("Z", "+00:00"),
  }

  const modelsByName = new Map(models.map((m) => [m.model, m]))
  const recommendationsByModel = analyzeByModel(samples, timeout, modelsByName, withAdvisor)

  const advisorSummary = { requested: withAdvisor, attempted: 0, succeeded: 0, failed: 0, rejected: 0, skipped: 0 }
  if (withAdvisor) {
    for (const rec of recommendationsByModel) {
      for (const item of rec.advisorReferences) {
        if ("advisorError" in item) {
          advisorSummary.failed += 1
          warnings.push(`${rec.model}：bl advisor recommend 失败：${item.advisorError}`)
        } else if ("skippedReason" in item) {
          advisorSummary.skipped += 1
        } else {
          advisorSummary.attempted += 1
          if (item.candidateModel) advisorSummary.succeeded += 1
          else advisorSummary.rejected += 1
        }
      }
    }
  }

  const sampleNote = samples.length > 0
    ? `近 ${hours} 小时共采样 ${samples.length} 条 SUCCESS 日志`
    : "推理日志未采样，token 结构与任务证据留空"
  Object.assign(result, {
    headline: `已完成 ${modelNames.length} 个模型的选型诊断`,
    summary: `${workspaceLabel} 近 ${MONITOR_DAYS} 天按调用量取 Top ${modelNames.length} 非 embedding 模型` +
      `（${modelNames.join("、")}），${sampleNote}；` +
      "档位与调用集中度结论来自 monitor models 的真实调用量与平均耗时" +
      (withAdvisor ? "，advisor 参考已开启并通过模态过滤" : "；advisor 未启用（加 --with-advisor 可开启可选参考）") + "。",
    advisor: advisorSummary,
    recommendationsByModel,
  })
  return result
}

// ---------- CLI ----------

const USAGE = "用法：advisor.mjs [--config-file <path>] [--workspace-id <id>] [--hours <n>] [--max-results <n>] [--top-models <n>] [--timeout <s>] [--with-advisor]"

function parseArgs(argv) {
  const opts = {
    configFile: null,
    workspaceId: null,
    hours: DEFAULT_HOURS,
    maxResults: DEFAULT_MAX_RESULTS,
    topModels: DEFAULT_TOP_MODELS,
    timeout: DEFAULT_TIMEOUT,
    withAdvisor: false,
  }
  const intOf = (flag, raw) => {
    const value = Number(raw)
    if (!Number.isInteger(value)) throw new SkillError(`${flag} 需要整数：${raw}`)
    return value
  }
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
      case "--config-file": opts.configFile = take(); break
      case "--workspace-id": opts.workspaceId = take(); break
      case "--hours": opts.hours = intOf(arg, take()); break
      case "--max-results": opts.maxResults = intOf(arg, take()); break
      case "--top-models": opts.topModels = intOf(arg, take()); break
      case "--timeout": opts.timeout = intOf(arg, take()); break
      case "--with-advisor": opts.withAdvisor = true; break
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
    console.log(JSON.stringify({ ok: false, state: "error", message: error.message }))
    return 1
  }

  setConfigFile(opts.configFile)
  let cfg
  try {
    cfg = loadBlConfig()
  } catch (error) {
    console.log(JSON.stringify({ ok: false, state: "unconfigured", message: error.message }))
    return 1
  }
  setConsoleRegion(cfg.console_region)

  let result
  try {
    result = analyze(opts.workspaceId, opts.hours, opts.maxResults, opts.topModels, Math.max(30, opts.timeout), opts.withAdvisor)
  } catch (error) {
    result = { ok: false, state: "error", message: error instanceof SkillError ? error.message : String(error?.message ?? error) }
  }
  console.log(JSON.stringify(result, null, 2))
  return result.ok ? 0 : 1
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then((code) => process.exit(code), (error) => {
    console.error(error?.stack ?? String(error))
    process.exit(1)
  })
}

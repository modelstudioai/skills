/**
 * upload_skill_api.js — 通过 REST API 上传自定义 skill（模块）
 *
 * 为什么不直接用 `bl managed-agent agent create --skill-dir <dir>`：
 *   定向创建（scoped create）是 **create-only** 语义——远端同名资源已存在时，它按设计
 *   **拒绝复用**并报错：
 *     Create-only cannot adopt or reconcile existing skill "xxx" on provider 'bailian'.
 *     Choose a new name, or use a normal apply/import workflow to manage the existing resource.
 *   （可查 CLI 源码 @openagentpack/sdk 的 adoptOnConflict/createOnlyExistingResourceError；
 *     它**不是**"重复 POST /skills"的问题——SDK 的 createSkill 只 POST 一次 /skills。）
 * 本模块自己上传，好处是能按名字确定性地"已存在则复用"，并给出可操作的错因；
 * 需要"文档化的标准路径"时可用 `--skill-dir`（前提：该名字在远端不存在，否则会撞上面那条报错）。
 *
 * 状态机与官方 SDK 对齐（@openagentpack/sdk chunk-CHGDM6TX.js）：
 *   Files:  available=就绪；rejected/type_rejected=失败；其余 pending（超时 120s，1s×1.5→4s）
 *   Skill版本: active=就绪；rejected/deleted=失败；其余 pending（超时 360s，2s×2→8s）
 *   POST /skills 前必须等文件 available，否则会 500 SKILL_FILE_NOT_FOUND（SDK 会退避重试 1/2/4/8s）
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

// ---- 与 SDK 一致的扫描参数 ----
const FILE_TIMEOUT_MS = 120000, FILE_BACKOFF = { initial: 1000, factor: 1.5, max: 4000 };
const SKILL_TIMEOUT_MS = 360000, SKILL_BACKOFF = { initial: 2000, factor: 2, max: 8000 };
const POST_RETRY_DELAYS = [1000, 2000, 4000, 8000];
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const classifyFile = (st) => (st === "available" ? "ready" : (st === "rejected" || st === "type_rejected") ? "failed" : "pending");
const classifySkill = (st) => (st === "active" ? "ready" : (st === "rejected" || st === "deleted") ? "failed" : "pending");

function zipLib() {
  // 复用 bailian-cli 自带的 jszip；找不到则提示自行安装
  try { return require(path.join(L.npmRoot(), "bailian-cli", "node_modules", "jszip")); }
  catch { try { return require("jszip"); } catch { throw new Error("缺少 jszip：npm i jszip（或保证 bailian-cli 已全局安装）"); } }
}
function collect(dir, base, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === ".git") continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) collect(p, base, out);
    else out.push({ rel: path.relative(base, p).split(path.sep).join("/"), abs: p });
  }
  return out;
}
/** 按名字找自定义 skill（翻遍所有页）；只把 active 当作可复用 */
async function findByName(cfg, name) {
  let page = null;
  for (let i = 0; i < 15; i++) {
    const r = await L.api(cfg, "GET", `/skills?source=customer&limit=100${page ? `&page=${page}` : ""}`);
    const hit = ((r.json && r.json.data) || []).find(s => s.name === name);
    if (hit) return hit;
    page = r.json && r.json.next_page;
    if (!page) break;
  }
  return null;
}
/** 轮询文件到 available（rejected/type_rejected 立刻失败） */
async function waitFileAvailable(cfg, fileId) {
  const start = Date.now();
  let delay = FILE_BACKOFF.initial, last = "checking";
  for (;;) {
    const s = await L.api(cfg, "GET", `/files/${fileId}`);
    last = (s.json && s.json.status) || "checking";
    const phase = classifyFile(last);
    if (phase === "ready") return last;
    if (phase === "failed") throw new Error(`文件内容审核未通过（status=${last}），请检查该 skill 目录内容`);
    if (Date.now() - start >= FILE_TIMEOUT_MS) throw new Error(`文件 ${fileId} 在 ${FILE_TIMEOUT_MS / 1000}s 内未变为 available（最后状态 ${last}）`);
    await sleep(delay);
    delay = Math.min(delay * FILE_BACKOFF.factor, FILE_BACKOFF.max);
  }
}
/** POST /skills，遇 SKILL_FILE_NOT_FOUND 退避重试（与 SDK postSkillWithRetry 一致） */
async function postSkillWithRetry(cfg, body) {
  for (let attempt = 0; ; attempt++) {
    const res = await L.api(cfg, "POST", "/skills", body);
    if (res.status === 200) return res;
    const isFileNotReady = /SKILL_FILE_NOT_FOUND/.test(res.text || "");
    if (!isFileNotReady || attempt >= POST_RETRY_DELAYS.length) return res;
    await sleep(POST_RETRY_DELAYS[attempt]);
  }
}
/** 轮询 skill 版本到 active（terminal 立刻失败） */
async function waitSkillVersionActive(cfg, skillId, version, name) {
  const start = Date.now();
  let delay = SKILL_BACKOFF.initial, last = "security_scanning";
  for (;;) {
    const v = await L.api(cfg, "GET", `/skills/${skillId}/versions/${encodeURIComponent(version)}`);
    last = (v.json && v.json.status) || "security_scanning";
    const phase = classifySkill(last);
    if (phase === "ready") return last;
    if (phase === "failed") throw new Error(`skill ${name}@${version} 安全扫描终态失败（status=${last}）`);
    if (Date.now() - start >= SKILL_TIMEOUT_MS) {
      throw new Error(`skill ${name}@${version} 在 ${SKILL_TIMEOUT_MS / 1000}s 内未变为 active（最后状态 ${last}）；扫描可能稍后完成，可稍后重跑`);
    }
    await sleep(delay);
    delay = Math.min(delay * SKILL_BACKOFF.factor, SKILL_BACKOFF.max);
  }
}

/** 确保 skill 存在（上传或复用），返回 { id, name, version, adopted, status } */
async function ensureSkill(cfg, skillDir) {
  const root = path.dirname(L.findSkillMd(skillDir));
  const name = L.skillFrontmatterName(root) || path.basename(root);

  const existing = await findByName(cfg, name);
  if (existing) {
    if (existing.status !== "active") {
      // 绝不复用非 active 的同名 skill（rejected/deleted/checking）——否则后续绑定会异常失败
      throw new Error(`远端已有同名自定义 skill「${name}」但状态是 ${existing.status}（id=${existing.id}），不能复用。`
        + (existing.status === "checking" || existing.status === "security_scanning"
          ? "安全扫描可能还在进行，稍后重试即可。"
          : "请改 SKILL.md frontmatter 的 name 换个名字后重试，或到百炼控制台处理该 skill。"));
    }
    return { id: existing.id, name, version: existing.latest_version || "1.0", adopted: true, status: existing.status };
  }

  const JSZip = zipLib();
  const files = collect(root, root);
  const zip = new JSZip();
  for (const f of files) zip.file(f.rel, fs.readFileSync(f.abs));
  const buf = await zip.generateAsync({ type: "nodebuffer" });
  const fd = new FormData();
  fd.append("file", new Blob([buf]), `${name}.zip`);
  const up = await fetch(L.bailianBaseUrl(cfg) + "/files", {
    method: "POST", headers: { Authorization: `Bearer ${L.apiKey(cfg)}` }, body: fd
  });
  const upJson = await up.json();
  if (!upJson.id) throw new Error("文件上传失败：" + JSON.stringify(upJson).slice(0, 200));
  await waitFileAvailable(cfg, upJson.id);

  const res = await postSkillWithRetry(cfg, { file_id: upJson.id });
  if (res.status !== 200) {
    if (/相同SkillName|11300026|已存在/.test(res.text || "")) {
      const again = await findByName(cfg, name);
      if (again && again.status === "active") {
        return { id: again.id, name, version: again.latest_version || "1.0", adopted: true, status: again.status };
      }
      throw new Error(`远端已存在同名 skill「${name}」但状态是 ${again ? again.status : "未知"}，不能复用；请改名（SKILL.md frontmatter name）后重试`);
    }
    throw new Error(`POST /skills ${res.status}: ${(res.text || "").slice(0, 200)}`);
  }

  const id = res.json.id, version = res.json.latest_version || "1.0";
  const status = await waitSkillVersionActive(cfg, id, version, name);
  return { id, name, version, adopted: false, status };
}

module.exports = { ensureSkill, findByName, waitFileAvailable, waitSkillVersionActive, classifyFile, classifySkill };
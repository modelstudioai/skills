/**
 * lib.js — 公共库（配置驱动，跨平台）
 * 依赖：node >= 18（内置 fetch / FormData / Blob）
 *
 * 职责：
 *  - 解析 npm 全局安装的 mcporter / bailian-cli 入口（Windows 上避免 .cmd 转义问题）
 *  - 钉钉 AI 表格读写（字段按"名称→ID"动态解析，适配用户自己的表）
 *  - 百炼 Managed Agent 命令封装 + skill zip 处理
 */
const fs = require("fs");
const path = require("path");
const { execSync, execFileSync } = require("child_process");

// ---------- 配置 ----------
const DEFAULTS = {
  workDir: "./agent-pipeline-work",
  dingtalk: { server: "dingtalk-ai-table", baseId: "", baseName: "", taskTable: "任务表", publishTable: "上架表示例", pageLimit: 100 },
  bailian: { baseUrl: "", region: "cn-beijing", workspaceId: "", model: "performance", environment: "", tools: ["bash", "read", "write", "edit", "glob", "grep"] },
  // 每批处理多少条（轮播图耗时较长，默认 3~5 条）
  run: { batchSize: 5 },

  // 任务 → Agent 的映射规则（一个 Agent 可以挂多个 Skill）
  //   groups:        { "<Agent 名>": ["slug1","slug2", ...] }  —— 显式指定分组，优先级最高
  //   groupField:    任务表里的列名（如 "Agent名"/"分组"/"合并Agent"）；同值归为一个 Agent
  //   groupByTitle:  true 时，任务表「标题」相同的多行归为一个 Agent
  //   都没配 → 一行 = 一个 Agent（默认，向后兼容）
  task: { groups: {}, groupField: "", groupByTitle: false },

  publish: {
    consoleWorkspace: "", accountUidFrom: "example", accountUid: "", provider: "阿里云百炼",
    sourceType: "official", version: "1.0", status: "待上架", placement: "列表", modelLabel: "性能",
    // ① 图片"素材"列（选中/半选中/未选中卡图、介绍轮播图 **url 列**、轮播图intros）—— 必须先问用户再定：
    //    注意：介绍轮播图的【效果】附件列与【描述】列由 carousel 默认生成并回填（见 ③），不在本项范围内
    //          「头像」列由 avatar 默认生成并回填（见 ④），也不在本项范围内
    //    imageFieldsAsked=false 时 pipeline.js run 会拒绝回填（防止"没问就跳"）
    //    imageFields: "user" 用户自己上传（脚本跳过该列，并在「上架备注」写明待补）
    //                 "agent" 由 agent 用 AI 生图生成后回填
    //                 "skip"  明确不回填
    // ③「描述description」列有长度上限（上架平台限制，实测 50 字）：超过就自动精简
    //    descMaxChars: 0=不限制；>0 时生成阶段若超长会调文本模型精简到该字数以内
    descMaxChars: 50,
    // ④ 「Quick Start（快速开始案例）」/「快速开始ability_prompts」**必须中文**（硬性规则）：
    //    默认开启——回填前检测到英文就调文本模型做等义中文化（URL/链接原样保留）
    //    只在"确实有英文"时才调用（纯中文输入不消耗）；置 false 则只告警不翻译
    //    存量数据批量修：node scripts/zh_text.js scan / fix --commit
    zhText: { enabled: true, model: "qwen3.8-max" },
    // ⑤ 示例提问（Quick Start / 快速开始ability_prompts）：3~5 条具体、可直接发送的提问
    //    ① Skill 自带用例 ≥3 条 → 直接引用原文
    //    ② 不足 3 条且 auto=true → 依能力描述拟定（禁用泛化分类式条目）
    //    ③ auto=false 或拟定失败 → 仅使用已有用例，不编造，备注标注待补
    quickExamples: { auto: true, count: 4, model: "" },

    imageFieldsAsked: false,
    imageFields: "user",
    // ② 效果演示列（存真实会话结果，默认回填，不需要额外询问）：
    //    mode: "report" 真实会话报告（默认）| "report+screenshot" 报告+截图 | "screenshot" 截图 | "user" 用户提供 | "skip" 不回填
    //    formats: 报告格式（md / json）
    effectDemo: { mode: "report", formats: ["md"], field: "效果演示" },
    // ③ 介绍轮播图：**默认生成**（design 动态写提示词 → 出图 → 回填附件列）
    //    enabled: false 可显式关闭；auto: true 表示 pipeline 回填完自动接着做轮播图
    //    mode: "attachment" 只写「介绍轮播图N效果」附件列（url 列需稳定图床，生图只给 48h 临时 URL）
    //    tags: { "<slug>": ["标签1","标签2","标签3"] } 可手工指定每张图的标签；scenes 同理指定卡片内容
    carousel: {
      enabled: true, auto: true, mode: "attachment", slides: 3, parallel: 3, size: "16:9", model: "qwen-image-3.0",
      watermark: false,
      // 一致性：none（默认，每张独立生成——人物不必一样）| seed（固定随机种子）| img2img（第1张为底图只换右侧卡片）
      stylePreset: "auto",        // auto=按 agent 类型自动选（找不到合适的用 3d-clay）；也可写死某个预设名统一全表
      styleByCategory: {},       // 可选：覆盖/追加 类型→风格，如 { "法学": "glass-gradient" }
      styleBySlug: {},           // 可选：单个条目指定风格，如 { "discharge-summary-writer": "3d-clay" }       // 可选：覆盖/追加 类型→风格 映射，如 { "法学": "glass-gradient" }

      consistency: "none",
      // 提示词可覆盖项；留空即用内置的实测高质量模板（详见 references/carousel-prompt-guide.md）
      styleBlock: "", leftBlock: "", extraPrompt: "", negativePrompt: "",
      tags: {}, scenes: {}, subtitles: {}, chips: {}
    },
    // ④ 头像：**默认生成**（1 张方图，形象贴合该 Agent，**图内不要任何文字**）
    //    enabled=false 关闭；auto=true 表示 pipeline 回填完自动接着做
    //    column: 留空则按列名「头像」自动定位；表里没有该列就跳过并提示（不报错）
    //    只会写 attachment 类型列；url/text 列不写
    avatar: {
      enabled: true, auto: true, mode: "attachment", column: "", size: "1:1", model: "qwen-image-3.0", watermark: false,
      designModel: "", designTemperature: 0.9, extraPrompt: "",
      refImage: "",              // 人像参考图（URL/本地路径），留空=不用
      refMode: "prompt",          // prompt=参考图仅作风格标杆（推荐）| edit=当 img2img 底图
      negativePrompt: "文字, 汉字, 字母, 数字, 水印, logo, 标语, 乱码, 模糊, 低分辨率, 畸变手指, 多余肢体, 暗黑写实, 摄影感"
    },
    // 任务表「类目」→ 上架表「分类标签」（默认值来自实际项目；可在 pipeline.config.json 覆盖）
    categoryMap: {
      "计算机类": "代码开发", "电子信息类": "代码开发", "电气类": "代码开发", "机械类": "代码开发",
      "语言文学类": "内容创作", "新闻传播学类": "内容创作", "法学类": "办公效率", "工商管理类": "办公效率",
      "医学护理学类": "学术研究", "教育学类": "学术研究"
    },
    // 「通用」类目无法按类目一刀切，需要逐条判断：键 = 任务表英文名（slug），值 = 上架表「分类标签」
    // 这里只给一个占位示例，正式使用时按自己的条目补全（也可在 pipeline.config.json 里覆盖）
    genericCategoryMap: {
      "your-skill-slug": "学术研究"
    }
  }
};

function loadConfig(cfgPath) {
  const p = cfgPath || process.env.PIPELINE_CONFIG || "pipeline.config.json";
  if (!fs.existsSync(p)) {
    throw new Error(`未找到配置文件 ${p}。请复制 config.example.json 为 pipeline.config.json 并填写。`);
  }
  const raw = JSON.parse(fs.readFileSync(p, "utf8"));
  const cfg = {
    ...DEFAULTS, ...raw,
    dingtalk: { ...DEFAULTS.dingtalk, ...(raw.dingtalk || {}) },
    bailian: { ...DEFAULTS.bailian, ...(raw.bailian || {}) },
    publish: { ...DEFAULTS.publish, ...(raw.publish || {}), effectDemo: { ...DEFAULTS.publish.effectDemo, ...((raw.publish || {}).effectDemo || {}) }, carousel: { ...DEFAULTS.publish.carousel, ...((raw.publish || {}).carousel || {}) }, categoryMap: { ...DEFAULTS.publish.categoryMap, ...((raw.publish || {}).categoryMap || {}) }, genericCategoryMap: { ...DEFAULTS.publish.genericCategoryMap, ...((raw.publish || {}).genericCategoryMap || {}) } }
  };
  cfg.configPath = path.resolve(p);
  cfg.workDir = path.resolve(path.dirname(cfg.configPath), cfg.workDir);
  cfg.projectDir = path.resolve(path.dirname(cfg.configPath), raw.projectDir || path.join(cfg.workDir, "agents-project"));
  fs.mkdirSync(cfg.workDir, { recursive: true });
  fs.mkdirSync(cfg.projectDir, { recursive: true });
  return cfg;
}

// ---------- 可执行入口解析 ----------
let _npmRoot = null;
function npmRoot() {
  if (_npmRoot) return _npmRoot;
  _npmRoot = execSync("npm root -g", { encoding: "utf8" }).trim();
  return _npmRoot;
}
function binEntry(pkg, envVar) {
  if (envVar && process.env[envVar]) return process.env[envVar];
  const pkgJson = path.join(npmRoot(), pkg, "package.json");
  if (!fs.existsSync(pkgJson)) throw new Error(`未找到全局包 ${pkg}。请先安装：npm install -g ${pkg}`);
  const j = JSON.parse(fs.readFileSync(pkgJson, "utf8"));
  const rel = typeof j.bin === "string" ? j.bin : Object.values(j.bin || {})[0];
  const entry = path.join(npmRoot(), pkg, rel);
  if (!fs.existsSync(entry)) throw new Error(`${pkg} 入口不存在：${entry}`);
  return entry;
}
const mcporterEntry = () => binEntry("mcporter", "MCPORTER_ENTRY");
const blEntry = () => binEntry("bailian-cli", "BL_ENTRY");

function run(cmd, args, opts = {}) {
  return execFileSync(cmd, args, { encoding: "utf8", maxBuffer: 256 * 1024 * 1024, stdio: ["ignore", "pipe", "pipe"], ...opts });
}
/** 调用 mcporter（默认在"配置目录"执行，以便读取 ./config/mcporter.json） */
function mcporter(cfg, args, opts = {}) {
  // 显式指定 mcporter 配置（可选）：pipeline.config.json 里的 mcporterConfig
  const extra = [];
  let cwd = cfg ? path.dirname(cfg.configPath) : process.cwd();
  if (cfg && cfg.mcporterConfig) {
    const p = path.resolve(path.dirname(cfg.configPath), cfg.mcporterConfig);
    extra.push("--config", p);
    cwd = path.dirname(p);
  }
  return run(process.execPath, [mcporterEntry(), ...extra, ...args], { cwd, ...opts });
}
function mcporterJson(cfg, args) {
  const out = mcporter(cfg, args);
  try { return JSON.parse(out); } catch { throw new Error("mcporter 返回非 JSON：" + out.slice(0, 400)); }
}

// ---------- 百炼 CLI ----------
function bailianBaseUrl(cfg) {
  if (cfg.bailian.baseUrl) return cfg.bailian.baseUrl.replace(/\/+$/, "");
  if (cfg.bailian.workspaceId) return `https://${cfg.bailian.workspaceId}.${cfg.bailian.region}.maas.aliyuncs.com/api/v1/agentstudio`;
  throw new Error("请在配置里填写 bailian.baseUrl（工作空间专属端点）或 bailian.workspaceId");
}
/** 调用 bl；在 agents.yaml 所在目录执行 */
function bl(cfg, args, opts = {}) {
  const env = { ...process.env, BAILIAN_BASE_URL: bailianBaseUrl(cfg), NO_COLOR: "1" };
  return run(process.execPath, [blEntry(), ...args, "--base-url", bailianBaseUrl(cfg)], { cwd: cfg.projectDir, env, ...opts });
}
/** 不需要 --base-url / 鉴权的本地命令（init / validate / state rm 等） */
function blLocal(cfg, args, opts = {}) {
  return run(process.execPath, [blEntry(), ...args], { cwd: cfg.projectDir, ...opts });
}

// ---------- 钉钉 AI 表格 ----------
const dt = {
  call(cfg, tool, argsObj) {
    return mcporterJson(cfg, ["call", cfg.dingtalk.server, tool, "--args", JSON.stringify(argsObj)]);
  },
  listBases(cfg, limit = 20) { return this.call(cfg, "list_bases", { limit }); },
  getBase(cfg, baseId) { return this.call(cfg, "get_base", { baseId }); },
  getTables(cfg, baseId) { return this.call(cfg, "get_tables", { baseId }); },
  getFields(cfg, baseId, tableId) { return this.call(cfg, "get_fields", { baseId, tableId }); },
  query(cfg, baseId, tableId, { limit = 100, recordIds } = {}) {
    return this.call(cfg, "query_records", recordIds ? { baseId, tableId, recordIds } : { baseId, tableId, limit });
  },
  createRecords(cfg, baseId, tableId, records, maxBytes = 20000) {
    const chunks = [];
    let cur = [], bytes = 0;
    for (const r of records) {
      const b = Buffer.byteLength(JSON.stringify(r), "utf8");
      if (cur.length && bytes + b > maxBytes) { chunks.push(cur); cur = []; bytes = 0; }
      cur.push(r); bytes += b;
    }
    if (cur.length) chunks.push(cur);
    const ids = [];
    for (const c of chunks) {
      const j = this.call(cfg, "create_records", { baseId, tableId, records: c });
      if (j.status !== "success") throw new Error("create_records 失败：" + JSON.stringify(j).slice(0, 400));
      ids.push(...((j.data || {}).newRecordIds || []));
    }
    return { status: "success", newRecordIds: ids, chunks: chunks.length };
  },
  updateRecords(cfg, baseId, tableId, records, chunkSize = 40) {
    const ids = [];
    for (let i = 0; i < records.length; i += chunkSize) {
      const j = this.call(cfg, "update_records", { baseId, tableId, records: records.slice(i, i + chunkSize) });
      if (j.status !== "success") throw new Error("update_records 失败：" + JSON.stringify(j).slice(0, 400));
      ids.push(...((j.data || {}).recordIds || []));
    }
    return { status: "success", recordIds: ids };
  },
  /**
   * 按名称找 baseId（优先配置里的 baseId / baseName）
   * 注意：list_bases 的名字可能滞后于 get_base（平台缓存），所以名字没命中时会逐个用 get_base 复核
   */
  /**
   * 上传本地文件到 attachment 字段，返回 { fileToken }
   * 三步：prepare_attachment_upload → PUT uploadUrl（Content-Type 必须与 mimeType 一致）→ 调用方写 fileToken
   * 两个易错点已内置：Windows 路径必须转正斜杠；不能写 `-o /dev/null`（Windows 原生 curl 不认）
   */
  uploadAttachment(cfg, baseId, file, mimeType) {
    const abs = path.resolve(file);
    const size = fs.statSync(abs).size;
    const fileName = path.basename(abs);
    const prep = this.call(cfg, "prepare_attachment_upload", { baseId, fileName, size, mimeType });
    const d = (prep && prep.data) || prep || {};
    const { uploadUrl, fileToken } = d;
    if (!uploadUrl || !fileToken) throw new Error("prepare_attachment_upload 未返回 uploadUrl/fileToken：" + JSON.stringify(prep).slice(0, 200));
    const fileArg = abs.split(path.sep).join("/");
    const headers = [];
    const uh = d.uploadHeaders;
    if (uh && typeof uh === "object" && Object.keys(uh).length) for (const [k, v] of Object.entries(uh)) headers.push("-H", `${k}: ${v}`);
    else headers.push("-H", `Content-Type: ${mimeType}`);
    const out = String(run("curl", ["-sS", "-w", "%{http_code}", "-X", "PUT", uploadUrl, ...headers, "--data-binary", `@${fileArg}`]));
    const code = out.slice(-3);
    if (!/^2\d\d$/.test(code)) throw new Error(`PUT 上传失败 HTTP ${code}：${out.slice(0, 200)}`);
    return { fileToken, size, fileName, ext: path.extname(abs).toLowerCase() };
  },

  resolveBaseId(cfg) {
    if (cfg.dingtalk.baseId) return cfg.dingtalk.baseId;
    const j = this.listBases(cfg, 50);
    const bases = (j.data || {}).bases || [];
    if (!bases.length) throw new Error("该账号下没有可访问的 AI 表格，请检查钉钉 MCP 的访问权限");
    if (cfg.dingtalk.baseName) {
      const hit = bases.find(b => b.baseName === cfg.dingtalk.baseName);
      if (hit) return hit.baseId;
      for (const b of bases.slice(0, 10)) {           // 兜底：复核真实名字
        try {
          const fresh = (this.getBase(cfg, b.baseId).data || {}).baseName;
          if (fresh === cfg.dingtalk.baseName) return b.baseId;
        } catch { /* ignore */ }
      }
      throw new Error(`未找到名为「${cfg.dingtalk.baseName}」的 Base，可选：` + bases.map(b => b.baseName).join(" / ") +
        `
（提示：list_bases 的名字可能滞后，建议在配置里直接写 baseId）`);
    }
    return bases[0].baseId;
  },
  resolveTableId(cfg, baseId, tableName) {
    const j = this.getTables(cfg, baseId);
    const tables = ((j.data || {}).tables) || [];
    const hit = tables.find(t => t.tableName === tableName);
    if (!hit) throw new Error(`Base 中未找到表「${tableName}」，可选：` + tables.map(t => t.tableName).join(" / "));
    return hit.tableId;
  }
};

// ---------- 字段名 → 字段ID 解析 ----------
/**
 * aliases: { canonical: [别名...] }
 * 返回 { canonical: { id, name, type, options? } | null }
 */
function resolveFields(fields, aliases) {
  const norm = (s) => String(s || "").toLowerCase().replace(/[\s（）()【】\[\]：:·_\-]/g, "");
  const out = {};
  for (const [canon, list] of Object.entries(aliases)) {
    let hit = fields.find(f => list.some(a => norm(f.fieldName) === norm(a)))
      || fields.find(f => list.some(a => norm(f.fieldName).includes(norm(a))));
    out[canon] = hit ? { id: hit.fieldId, name: hit.fieldName, type: hit.type, options: (hit.config && hit.config.options) || null } : null;
  }
  return out;
}
const TASK_FIELD_ALIASES = {
  title: ["标题"], slug: ["英文名", "Skill英文名", "英文名/Skill名"], desc: ["描述信息", "描述"], category: ["类目"],
  license: ["开放协议", "协议"], source: ["来源"], link: ["原链接", "链接"], attach: ["Skill压缩包", "压缩包", "Skill附件", "附件"],
  verified: ["验证通过"], online: ["已上线"], author: ["作者"], risk: ["有无商用风险"]
};
const PUBLISH_FIELD_ALIASES = {
  title: ["标题"], skills: ["关联Skill"], version: ["版本"], sourceType: ["来源type"], publishStatus: ["上架状态"],
  workspace: ["项目空间"], devUrl: ["项目开发地址"], agentId: ["template_id（agent_id）", "template_id", "agent_id"],
  accountUid: ["管控账号uid"], provider: ["供应商provider"], systemPrompt: ["系统提示词"], description: ["描述description", "描述"],
  toolAbilities: ["关联工具能力"], modelSelect: ["模型选择"], builtinTools: ["内置工具"], category: ["分类标签"],
  placement: ["呈现位"], abilityPrompts: ["快速开始ability_prompts", "ability_prompts"], quickStart: ["Quick Start（快速开始案例）", "Quick Start"],
  creditPack: ["资源包credit_pack"], paidPack: ["付费资源包"], metadata: ["metadata"], notes: ["上架备注"],
  cost: ["成本测算（元）", "成本测算"], playground: ["Playground在线体验链接"], intros: ["轮播图intros"],
  carouselImg1: ["介绍轮播图1效果"], carouselImg2: ["介绍轮播图2效果"], carouselImg3: ["介绍轮播图3效果"],
  carouselDesc1: ["轮播图1描述"], carouselDesc2: ["轮播图2描述"], carouselDesc3: ["轮播图3描述"],
  avatar: ["头像", "Agent头像", "图标"]
};

// ---------- 文件 / SKILL.md 处理 ----------
function downloadFile(url, dest) {
  fs.rmSync(dest, { force: true });
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  run("curl", ["-sL", url, "-o", dest]);
  return dest;
}
function isZip(file) {
  if (!fs.existsSync(file)) return false;
  const b = fs.readFileSync(file).slice(0, 2).toString("latin1");
  return b === "PK";
}
function unzip(zip, dest) {
  fs.rmSync(dest, { recursive: true, force: true });
  fs.mkdirSync(dest, { recursive: true });
  run("unzip", ["-q", "-o", zip, "-d", dest]);
}
function findSkillMd(dir) {
  const hits = [];
  if (!dir || !fs.existsSync(dir)) return null;
  (function walk(d, depth) {
    if (depth > 4) return;
    let es = [];
    try { es = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of es) {
      if (e.isDirectory()) { if (e.name === ".git") continue; walk(path.join(d, e.name), depth + 1); }
      else if (/^skill\.md$/i.test(e.name)) hits.push(path.join(d, e.name));
    }
  })(dir, 0);
  return hits.sort((a, b) => a.split(path.sep).length - b.split(path.sep).length || a.length - b.length)[0] || null;
}
function skillFrontmatterName(skillDir) {
  const md = findSkillMd(skillDir);
  if (!md) return null;
  const raw = fs.readFileSync(md, "utf8").replace(/^\uFEFF/, "");
  const m = raw.match(/^---\s*[\r\n]+([\s\S]*?)[\r\n]+---/);
  const nm = m && m[1].match(/^\s*name:\s*(.+)$/m);
  return nm ? nm[1].trim().replace(/^["']|["']$/g, "") : null;
}
/** 复制 skill 目录（剔除 .git），缺 frontmatter 自动补 name/description */
function prepareCopy(srcDir, dstDir, name, desc) {
  (function cp(s, d) {
    fs.mkdirSync(d, { recursive: true });
    for (const e of fs.readdirSync(s, { withFileTypes: true })) {
      if (e.name === ".git") continue;
      const sp = path.join(s, e.name), dp = path.join(d, e.name);
      if (e.isDirectory()) cp(sp, dp); else if (e.isFile()) fs.copyFileSync(sp, dp);
    }
  })(srcDir, dstDir);
  const md = findSkillMd(dstDir);
  if (!md) return { skillDir: null, patched: false };
  const raw = fs.readFileSync(md, "utf8");
  if (!/^\uFEFF?---\s*\r?\n[\s\S]*?\r?\n---/.test(raw)) {
    const d = String(desc || "").replace(/\r?\n/g, " ").replace(/"/g, "'").slice(0, 500);
    fs.writeFileSync(md, `---\nname: ${name}\ndescription: ${d}\n---\n\n` + raw.replace(/^\uFEFF/, ""));
    return { skillDir: path.dirname(md), patched: true };
  }
  return { skillDir: path.dirname(md), patched: false };
}
/** 修改 skill 副本的 frontmatter name（技能名被占用时的改名重试） */
function renameSkill(skillDir, newName) {
  const md = findSkillMd(skillDir);
  if (!md) return false;
  const raw = fs.readFileSync(md, "utf8").replace(/^\uFEFF/, "");
  const lines = raw.split(/\r?\n/);
  let out;
  if (lines[0] && lines[0].trim() === "---") {
    let i = 1;
    for (; i < lines.length; i++) if (lines[i].trim() === "---") break;
    const head = lines.slice(1, i);
    const idx = head.findIndex(l => /^\s*name\s*:/.test(l));
    if (idx >= 0) head[idx] = `name: ${newName}`; else head.unshift(`name: ${newName}`);
    out = ["---", ...head, "---", ...lines.slice(i + 1)].join("\n");
  } else {
    out = `---\nname: ${newName}\n---\n\n` + raw;
  }
  fs.writeFileSync(md, out);
  return true;
}
/** 从 SKILL.md/README 抽取真实用例（用于"快速开始"字段） */
function mineCases(skillDir) {
  const out = [];
  for (const f of ["SKILL.md", "README.md", "README-zh.md", "README_EN.md"]) {
    const p = path.join(skillDir, f);
    if (!fs.existsSync(p)) continue;
    const txt = fs.readFileSync(p, "utf8").replace(/\r/g, "");
    for (const sec of txt.split(/\n(?=#{2,3} )/)) {
      const head = sec.split("\n")[0] || "";
      if (!/use when|when to use|use for|usage example|使用场景|适用场景|何时使用|功能|features|trigger|when you/i.test(head)) continue;
      for (const line of sec.split("\n")) {
        const m = line.match(/^\s*[-*]\s+(.{6,140})$/) || line.match(/^\s*\d+[.)]\s+(.{6,140})$/);
        if (!m) continue;
        const s = m[1].replace(/\*\*/g, "").replace(/`/g, "").replace(/\s+/g, " ").trim();
        if (/^(npm|pip|python|node|cd |git |npx|uv |deno|curl|bash |install)/i.test(s) || s.length < 8) continue;
        out.push(s);
      }
      if (out.length >= 8) break;
    }
    if (out.length >= 3) break;
  }
  return out.slice(0, 5);
}
function mimeOf(file) {
  const e = String(file).toLowerCase();
  if (/\.json$/.test(e)) return "application/json";
  if (/\.md$/.test(e)) return "text/markdown";
  if (/\.png$/.test(e)) return "image/png";
  if (/\.jpe?g$/.test(e)) return "image/jpeg";
  if (/\.webp$/.test(e)) return "image/webp";
  if (/\.mp4$/.test(e)) return "video/mp4";
  return "application/octet-stream";
}
function readJson(p, dflt = null) { return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : dflt; }
function writeJson(p, v) { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, JSON.stringify(v, null, 2)); }

// ---------- 百炼 API（REST 直连，用于远端 skill / 环境 / 会话查询） ----------
function apiKey(cfg) {
  if (process.env.DASHSCOPE_API_KEY) return process.env.DASHSCOPE_API_KEY;
  const p = path.join(process.env.USERPROFILE || process.env.HOME || "", ".bailian", "config.json");
  if (fs.existsSync(p)) {
    const j = JSON.parse(fs.readFileSync(p, "utf8"));
    if (j.api_key) return j.api_key;
  }
  throw new Error("未找到百炼 API Key。请先 `bl auth login --api-key <key>`，或设置环境变量 DASHSCOPE_API_KEY");
}
async function api(cfg, method, urlPath, body) {
  const res = await fetch(bailianBaseUrl(cfg) + urlPath, {
    method,
    headers: { Authorization: `Bearer ${apiKey(cfg)}`, ...(body ? { "Content-Type": "application/json" } : {}) },
    body: body ? JSON.stringify(body) : undefined
  });
  const txt = await res.text();
  let json = null;
  try { json = JSON.parse(txt); } catch { /* 非 JSON */ }
  return { status: res.status, json, text: txt };
}
/**
 * 拉取远端 skill 清单（官方/自定义）
 *   - 优先走官方 CLI：bl managed-agent skill list --source all --all --output json
 *     （走 bl 鉴权链，支持 --api-key / profile；自动跟随游标；返回 { source, skills: [...] }）
 *   - CLI 失败时回退 REST（source=official / customer，与 CLI 内部实现一致），自己翻页
 *   - **按 status 过滤**：只把 active 当"可绑定"；rejected/deleted 一律排除
 *     （曾有 rejected 的同名自定义 skill 被误判为可绑定）
 *   返回 { all, byIdName, blocked, source }；blocked 记录被排除的同名 skill 及原因
 */
async function listRemoteSkills(cfg) {
  const all = { official: [], customer: [] };
  const norm = (src) => (src === "official" ? "official" : "customer");
  let src = "cli";
  try {
    const j = JSON.parse(bl(cfg, ["managed-agent", "skill", "list", "--source", "all", "--all", "--output", "json"], { timeout: 180000 }));
    for (const s of j.skills || []) all[norm(s.source)].push(s);
    if (!all.official.length && !all.customer.length) throw new Error("CLI 返回空清单");
  } catch {
    src = "rest";
    all.official = []; all.customer = [];
    for (const source of ["official", "customer"]) {
      let page = null;
      for (let i = 0; i < 15; i++) {
        const r = await api(cfg, "GET", `/skills?source=${source}&limit=100${page ? `&page=${page}` : ""}`);
        all[source].push(...((r.json && r.json.data) || []));
        page = r.json && r.json.next_page;
        if (!page) break;
      }
    }
  }
  const usable = (x) => x.status === "active";
  const byIdName = {};
  for (const s of all.official.filter(usable)) {
    for (const k of [s.id, s.name]) {
      const cur = byIdName[k] || {};
      // 优先 id === 名称 的规范条目
      if (!cur.official || (s.id === k && cur.official.id !== k)) byIdName[k] = { ...cur, official: s };
    }
  }
  for (const s of all.customer.filter(usable)) for (const k of [s.name, s.id]) byIdName[k] = { ...(byIdName[k] || {}), customer: s };
  const blocked = {};
  for (const s of [...all.official, ...all.customer]) {
    if (s.status === "active") continue;
    for (const k of [s.name, s.id]) if (!blocked[k]) blocked[k] = { name: s.name, id: s.id, status: s.status, source: s.source };
  }
  return { all, byIdName, blocked, source: src };
}
/** 读单个 agent 的远端真实状态：version 与已绑 skill（含**实际绑定**的版本，≠ catalog 的 latest_version） */
function getAgent(cfg, agentId) {
  const g = JSON.parse(bl(cfg, ["managed-agent", "agent", "get", "--agent-id", agentId, "--output", "json"], { timeout: 90000 }));
  const a = g.data || g.agent || g;
  return {
    id: a.id, name: a.name, version: a.version,
    skills: (a.skills || []).map(x => ({ type: x.type === "official" ? "official" : "custom", skill_id: x.skill_id, version: x.version, name: x.name || null })),
    raw: a
  };
}
/** 选一个可用的运行环境，写入 agents.yaml 并同步到 state（避免 apply 时重复创建） */
async function ensureEnvironment(cfg) {
  // 环境可能上百个：REST 单页 limit=50 会遗漏（曾导致误取第一个）。
  // 官方 CLI 的 --all 会跟随游标，优先使用；失败再回退 REST 自行翻页。
  let envs = [];
  try {
    const j = JSON.parse(bl(cfg, ["managed-agent", "environment", "list", "--all", "--output", "json"], { timeout: 120000 }));
    envs = j.data || j.environments || [];
  } catch { /* 回退 REST */ }
  if (!envs.length) {
    let page = null;
    for (let i = 0; i < 20; i++) {
      const r = await api(cfg, "GET", `/environments?limit=100${page ? `&page=${page}` : ""}`);
      envs.push(...((r.json && r.json.data) || []));
      page = r.json && r.json.next_page;
      if (!page) break;
    }
  }
  if (!envs.length) throw new Error("工作空间没有可用环境。请先在百炼控制台创建运行环境，或使用 `bl managed-agent environment create`");
  const pick = (cfg.bailian.environment && envs.find(e => e.name === cfg.bailian.environment))
    || envs.find(e => e.name === "dev") || envs[0];
  const yamlPath = path.join(cfg.projectDir, "agents.yaml");
  if (!fs.existsSync(yamlPath)) {
    fs.writeFileSync(yamlPath, `version: "1"\n\nproviders:\n  bailian:\n    api_key: \${DASHSCOPE_API_KEY}\n    base_url: \${BAILIAN_BASE_URL}\n\ndefaults:\n  provider: bailian\n\nenvironments:\n  ${pick.name}:\n    environment_id: ${pick.id}\n    config:\n      type: cloud\n      networking:\n        type: unrestricted\n\nagents: {}\nskills: {}\n`);
  } else {
    let y = fs.readFileSync(yamlPath, "utf8");
    if (!new RegExp(`^\\s*${pick.name}\\s*:`, "m").test(y)) {
      y = y.replace(/^environments:\s*\{[^}]*\}\s*$/m, "environments:")
        .replace(/^environments:\s*$/m, `environments:\n  ${pick.name}:\n    environment_id: ${pick.id}\n    config:\n      type: cloud\n      networking:\n        type: unrestricted`);
      fs.writeFileSync(yamlPath, y);
    }
  }
  // 同步到 state（幂等）
  const st = readJson(path.join(cfg.projectDir, "agents.state.json"), { resources: [] });
  const tracked = (st.resources || []).some(x => x.address && x.address.type === "environment" && x.address.name === pick.name);
  if (!tracked) {
    try { bl(cfg, ["managed-agent", "state", "import", "--address", `bailian.environment.${pick.name}`, "--remote-id", pick.id]); } catch { /* 已存在则忽略 */ }
  }
  return { name: pick.name, id: pick.id, all: envs.map(e => `${e.name}(${e.id})`) };
}

module.exports = {
  DEFAULTS, loadConfig, npmRoot, mcporterEntry, blEntry, run, mcporter, mcporterJson,
  bailianBaseUrl, bl, blLocal, dt, resolveFields, TASK_FIELD_ALIASES, PUBLISH_FIELD_ALIASES,
  downloadFile, isZip, unzip, findSkillMd, skillFrontmatterName, prepareCopy, renameSkill, mineCases, readJson, writeJson, mimeOf,
  apiKey, api, listRemoteSkills, getAgent, ensureEnvironment
};
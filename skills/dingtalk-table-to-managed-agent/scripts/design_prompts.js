/**
 * design_prompts.js — 轮播图/头像提示词"设计师"
 *
 * 角色与流程（对齐《资深 AI 应用视觉策划师》规范）：
 *  ① 功能提炼：从 Agent 名称/描述/Skill 用例里提炼出 **3 个核心功能点**
 *  ② 提示词设计：每个功能一张图；**三张风格高度统一**；提示词用**英文**并包含风格词
 *  ③ 出图命令：由脚本执行（design/plan 会打印真实命令），强制 16:9
 *
 * 一致性实现：条目级 theme（style/palette/background/character）由代码拼成**统一前缀**贴到每张提示词前面，
 * 模型只写"该张独有"的画面；因此同条目 3 张开头逐字相同，风格/配色/角色不会跑偏。
 *
 * 图内文字：主标题 = 该张中文标签（纯中文，**不写中英混排**：实测「从PDF/DOI」会渲染成乱码 ΛΡDF/DOI）。
 */
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");

const DEFAULT_STYLE = "3D cartoon claymorphism (soft clay / Pixar-like), rounded, cute, soft volumetric lighting, clean and bright";

/**
 * 风格预设（publish.carousel.stylePreset 选择；也可用 styleBlock 完全自定义）
 *  3d-clay         默认：3D 卡通黏土（claymorphism）/ 皮克斯风，圆润可爱
 *  3d-render       3D 渲染：C4D / Octane 质感，光滑写实材质、影棚光、景深
 *  flat-illustration 扁平化插画：纯色块、无渐变、无 3D 光影、几何简化
 */
const STYLE_PRESETS = {
  "3d-clay": DEFAULT_STYLE,
  "3d-render": "high-end 3D render (Cinema 4D / Octane look): glossy realistic materials, accurate soft shadows, cinematic studio lighting, subtle ambient occlusion and depth of field, premium product-visual quality, clean uncluttered composition, stylized not photographic",
  "flat-illustration": "flat vector illustration: solid flat colors, absolutely no gradients, no 3D shading or bevel, simplified geometric shapes, clean crisp silhouettes, generous negative space, modern editorial look",
  "iso-diorama": "3D isometric miniature diorama: a cute tiny scene built on a rounded floating platform, 45-degree isometric camera, miniature clay-like props, soft global illumination, clean studio background, high-detail miniature scale",
  "toy-figurine": "designer vinyl toy / blind-box figurine style: glossy collectible figure with matte vinyl surfaces, seamless toy manufacturing look, acrylic display base, studio product lighting, shallow depth of field, cute exaggerated proportions",
  "glass-gradient": "modern glassmorphism: translucent frosted glass panels with soft blur, vivid blue-to-violet aurora gradient background with light blooms, subtle grain, thin light rims, floating 3D geometric accents, high-tech SaaS look, crisp and airy",
  "felt-craft": "handcrafted felt / wool craft style: needle-felted wool texture with visible fibers, stitched seams, soft rounded handmade shapes, warm cozy lighting, stop-motion craft aesthetic, tactile and friendly",
  "low-poly": "low-poly 3D style: faceted geometric surfaces, flat-shaded planes, crisp polygonal character and props, subtle gradient sky, clean minimalist tech aesthetic",
  "line-art-accent": "minimal line-art illustration: fine dark outlines on a light background, mostly white space, one accent color block, elegant editorial diagram look, geometric and precise, no shading or gradients",
  "paper-collage": "paper-cut collage: torn paper edges, layered cut-out shapes with soft drop shadows, halftone newspaper textures, bold flat color blocks, editorial collage poster look",
  "ink-guochao": "modern Chinese ink-wash (guochao) style: expressive brush strokes, rice-paper texture, generous negative space, subtle gold accents, contemporary oriental poster design",
  "anime-cel": "anime cel-shaded illustration: clean line art, flat cel shading with hard shadow edges, vivid saturated colors, expressive character, Japanese animation key-visual look",
  "pixel-8bit": "8-bit pixel art: crisp pixel clusters, limited palette, retro game sprite aesthetic, dithered shading, clean black outline"
};
/**
 * 类型 → 风格默认映射（关键词匹配；先按顺序命中就胜）。
 * 规则：**优先按 agent 类型选风格；找不到合适的就用 3d-clay**。
 * 可用 publish.carousel.styleByCategory 覆盖/追加，或把 stylePreset 写成具体预设名强制统一。
 */
const STYLE_BY_CATEGORY = [
  [["代码开发", "计算机", "电子信息", "电气", "机械", "工程", "仿真", "算法", "编程"], "low-poly"],
  [["学术研究", "法学", "法律", "论文", "文献", "文档", "条款", "校对"], "line-art-accent"],
  [["内容创作", "新闻传播", "媒体", "视频", "短剧", "文案", "图文"], "paper-collage"],
  [["创意设计", "设计", "海报", "视觉", "贴纸", "表情包"], "toy-figurine"],
  [["办公效率", "工商管理", "流程", "表格", "报表", "审批", "计划"], "iso-diorama"],
  [["数据", "金融", "分析", "云", "安全", "运维", "监控", "定价", "财务"], "glass-gradient"],
  [["语言文学", "文言", "诗词", "翻译", "国学", "古文", "润色"], "ink-guochao"],
  [["教育学", "教育", "培训", "课程", "教学", "刷题", "备考"], "felt-craft"],
  [["医学护理", "医疗", "护理", "健康", "临床", "病历"], "flat-illustration"]
];

/**
 * 强信号规则（标题/描述里的**具体领域词**）：优先级高于粗标签，避免“内容创作/办公效率”这类大类
 * 把明显适配的风格盖掉（实测：「文言文翻译器」曾被大类带去 paper-collage，而不是 ink-guochao）。
 */
const STRONG_SIGNALS = [
  [["文言", "古文", "国学", "典籍", "书法", "诗词", "丝帛", "水墨"], "ink-guochao"],
  [["海报", "贴纸", "表情包", "视觉设计", "品牌设计", "设计师", "插画", "封面设计"], "toy-figurine"],
  [["论文", "文献", "综述", "审稿", "查重", "校对", "学术润色", "润色", "案例摘要", "法条", "条款", "合同审查", "IRAC", "PubMed", "科学图表", "研究设计", "量规", "引用"], "line-art-accent"],
  [["仿真", "工程图", "电路", "逆变器", "电机", "有限元", "结构分析", "参数化设计", "建模", "PCB", "AutoCAD", "SolidWorks", "Simulink", "电气工程"], "low-poly"],
  [["金融数据", "经营分析", "数据看板", "定价策略", "竞品分析", "企业估值", "财务分析", "舆情分析", "估值"], "glass-gradient"],
  [["病历", "出院", "临床", "护理", "医学", "问诊", "处方", "影像"], "flat-illustration"],
  [["教案", "备课", "教学", "课程设计", "刷题", "备考", "知识点", "学习轮廓", "艺考"], "felt-craft"],
  [["周报", "审批", "排期", "项目计划", "会议纪要", "台账", "甘特"], "iso-diorama"]
];

/**
 * 标题里的具体领域词 → 风格（无命中返回 null）。
 * **只看标题**：描述里的词太容易蹭到（实测「英语学习助手」曾被描述带去水墨风）。
 */
function matchStrongSignal(m) {
  const text = String((m && m.title) || "");
  if (!text) return null;
  for (const [kws, key] of STRONG_SIGNALS) if (kws.some(k => text.includes(k)) && STYLE_PRESETS[key]) return key;
  return null;
}

/**
 * 选风格预设 key：stylePreset 写成具体预设名则强制统一；写 "auto"/留空则按类型选；命中不了则 3d-clay
 * **分级匹配（优先级从高到低）**：
 *   ⓪-1 按条目指定（styleBySlug[m.slug]，个别例外）
 *   ⓪ 标题/描述里的**具体领域词**（STRONG_SIGNALS，如「文言」「海报」「仿真」「病历」）
 *   ① 上架表分类标签（m.publishCategory，如「代码开发」「创意设计」）
 *   ② 任务表类目（m.category，如「计算机类」「医学护理学类」）
 *   ③ 标题/描述的通用关键词（STYLE_BY_CATEGORY）
 */
function matchPreset(text, table) {
  if (!text) return null;
  const t = String(text);
  for (const [kw, key] of Object.entries(table)) if (t === kw && STYLE_PRESETS[key]) return key;
  for (const [kw, key] of Object.entries(table)) if (t.includes(kw) && STYLE_PRESETS[key]) return key;
  for (const [kws, key] of STYLE_BY_CATEGORY) if (kws.some(k => t.includes(k))) return key;
  return null;
}
function pickStylePreset(ccfg, m) {
  const want = String((ccfg && ccfg.stylePreset) || "auto").trim();
  if (want && want !== "auto" && STYLE_PRESETS[want]) return want;   // 显式指定：全表统一
  if (!m) return "3d-clay";
  const table = (ccfg && ccfg.styleByCategory) || {};
  const bySlug = ((ccfg && ccfg.styleBySlug) || {})[m.slug];   // 按条目指定（例外项，优先级最高）

  if (bySlug && STYLE_PRESETS[bySlug]) return bySlug;

  const byStrong = matchStrongSignal(m);                              // ⓪ 具体领域词（最强）
  if (byStrong) return byStrong;
  const byLabel = matchPreset(m.publishCategory, table);              // ① 分类标签
  if (byLabel) return byLabel;
  const byCat = matchPreset(m.category, table);                       // ② 任务表类目
  if (byCat) return byCat;
  const byText = matchPreset([m.title, m.desc].filter(Boolean).join(" "), table);  // ③ 通用关键词
  if (byText) return byText;
  return "3d-clay";                                                   // 找不到合适的 → 默认风格
}

/** 取当前风格文本（styleBlock 完全自定义优先 → 否则按预设） */
function presetOf(ccfg, m) {
  if (ccfg && ccfg.styleBlock) return ccfg.styleBlock;
  return STYLE_PRESETS[pickStylePreset(ccfg, m)] || STYLE_PRESETS["3d-clay"];
}

const SYSTEM = `你是一名资深 AI 应用视觉策划师，为上架页设计 16:9 介绍图（Banner）。

# Workflow
1. **功能提炼**：从给定的应用信息（Agent 名称、能力描述、所挂 Skill 的能力用例）中，精准总结该应用的 **3 个核心功能点**。
2. **提示词设计**：为每个功能点设计**一张**图的提示词。
   - **风格统一**：三张必须是同一套艺术风格、同一套配色、同一个角色。
   - **标签**：每张一个简短的中文标签（≤8 字，**纯中文**：不要英文/数字/标点，混排容易渲染成乱码）。
   - **提示词语言**：**英文**（detailed English prompt，包含风格词）。
3. **出图**：脚本会调用命令行出图并强制 16:9（你只需给出提示词，不要自己编造命令）。

# Constraints
- 必须恰好 3 个功能点、3 张图；三张视觉风格必须高度一致（差异只体现在构图、角色动作、道具、右侧卡片形态与内容）。
- **每张的中文标签 ≤8 字且纯中文**（不要英文/数字；混排会渲染成乱码）。
- 风格默认：3D 卡通 claymorphism（黏土质感）/ 皮克斯风，圆润可爱、大头身比、柔和体积光影、明快干净；
  **禁止**写实人物、暗黑写实插画、摄影感、赛博朋克重色调。
- 画面构成：**左侧卡通角色 + 右侧功能介绍卡片**。角色身份必须贴合该应用能力；三张是**同一个角色**，但动作/表情/道具各不相同；
  **严禁每张都拿平板或手机**（最多一张）。
- 右侧卡片形态随功能变化（代码编辑器、终端、流程图/故障树、数据看板、图表、文稿排版页、检索列表、时间线、对比表格、思维导图、教案模板…），不要都是浏览器窗口。
- 图内文字：只保留一个**大号中文主标题**（=该张标签，必须原样可读），卡片内以图形元素为主，避免密集小字。
- 提示词里要显式写出风格词与配色，不要写实、不要水印。

# Output（严格 JSON，不要任何解释文字）
{
  "functions": ["功能一", "功能二", "功能三"],
  "style": "整体风格设定（英文，如 3D cartoon claymorphism, soft clay, Pixar-like, bright）",
  "palette": "统一配色（英文，主色/辅助色/背景色 + 氛围）",
  "background": "背景与质感（英文）",
  "character": "该条目固定角色设定（英文：identity, hair, outfit colors, body type）",
  "slides": [
    {
      "tag": "该张的中文标签（≤8字，纯中文）",
      "function": "对应的核心功能点",
      "pose": "该张角色动作与表情（可中文）",
      "props": "该张道具（可中文）",
      "cardStyle": "右侧卡片形态（可中文）",
      "cardContent": "卡片里画什么（可中文）",
      "prompt": "English-only scene description (roughly 60~110 words): composition, character action & props, right-side card form & content, and the big Chinese title to render (write it as: the big Chinese title \\"标签\\")"
    }
  ]
}`;

function buildUserMessage(m, ccfg, tags, slides) {
  const cases = (m.cases || []).slice(0, 6).map(x => "- " + String(x).replace(/\s+/g, " ").trim());
  const skillList = (m.skills && m.skills.length)
    ? m.skills.map(sk => `  · ${sk.remoteName || sk.internalName || sk.slug}：${(sk.desc || "").slice(0, 60)}`).join("\n")
    : "";
  return `应用信息：
- Agent 名称：${m.title}
- 能力描述：${m.desc || "(无)"}
- 类目：${m.category || "(未知)"}
- 所挂 Skill（共 ${(m.skills || []).length || 1} 个）：${skillList ? "\n" + skillList : "（单 Skill）"}
- 能力用例（来自各 Skill 的 SKILL.md，用来判断功能点、场景与道具）：
${cases.length ? cases.join("\n") : "-（无，请依据描述判断）"}
- 若该应用挂载多个 Skill，三个功能点须体现"多能力协同"，不可只覆盖其中一个 Skill。
${tags.length ? `- 参考标签（旧的粗标签，可微调）：${tags.join(" / ")}\n` : ""}- 出图张数：${slides}（恰好 ${slides} 个功能点）
- **整体风格必须用这一套（不要换）**：${presetOf(ccfg, m)}
- 额外要求：${ccfg.extraPrompt || "无"}
- 尺寸：16:9 横版 Banner；不要水印。

请先提炼 3 个核心功能点，再给出统一风格设定，最后按 Output 格式输出 ${slides} 张图的英文提示词。`;
}

/** 从模型输出里抠出 JSON（容忍 ```json 围栏与前后解释文字） */
function extractJson(text) {
  const t = String(text || "");
  const fence = t.match(/```(?:json)?\s*([\s\S]*?)```/);
  const body = fence ? fence[1] : t;
  const a = body.indexOf("{");
  const b = body.lastIndexOf("}");
  if (a < 0 || b <= a) throw new Error("模型未返回 JSON：" + t.slice(0, 200));
  return JSON.parse(body.slice(a, b + 1));
}

/** 条目级统一前缀（英文）：风格 + 配色 + 背景 + 固定角色。同条目所有张共用，保证风格一致 */
function sharedLead(theme) {
  return [
    "A 16:9 horizontal product banner.",
    `${theme.style}.`,
    theme.palette ? `Unified color palette: ${theme.palette}.` : "",
    theme.background ? `Background: ${theme.background}.` : "",
    theme.character ? `Same character in all three images: ${theme.character}.` : "",
    "Left side: the character. Right side: a rounded feature card. Keep the illustration consistent across the set."
  ].filter(Boolean).join(" ") + " ";
}

/** 该张独有部分：把"图内只出现这一个中文主标题"钉死，降低乱码概率 */
function slideTextClause(tag) {
  return tag ? ` The only readable on-image text is the large Chinese title "${tag}" (render exactly these characters, clean and legible); keep any other on-image text graphic rather than typographic.` : "";
}

/** 调文本模型为一个条目产出设计方案 */
function designOne(cfg, m, ccfg, tags) {
  const slides = tags.length;
  const msgs = [
    { role: "system", content: SYSTEM },
    { role: "user", content: buildUserMessage(m, ccfg, tags, slides) }
  ];
  const tmp = path.join(cfg.workDir, "_design_msgs.json");
  L.writeJson(tmp, msgs);
  const out = L.run(process.execPath, [L.blEntry(), "text", "chat",
    "--messages-file", tmp, "--model", ccfg.designModel || "qwen3.8-max",
    "--temperature", String(ccfg.designTemperature || 0.95), "--max-tokens", "4000",
    "--output", "json"],
    { cwd: cfg.workDir, env: { ...process.env, NO_COLOR: "1" }, timeout: 600000 });
  let text = String(out);
  try {
    const j = JSON.parse(text);
    text = j.text || j.content || (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || j.output || text;
  } catch { /* 已是纯文本 */ }
  const design = extractJson(text);

  // 兼容旧结构（palette/character/background 直接在顶层）
  const t = design.theme || {};
  const styleKey = pickStylePreset(ccfg, m);
  const theme = {
    style: presetOf(ccfg, m),              // 风格由预设表代码强制写入，不依赖模型自由发挥
    palette: String(t.palette || design.palette || "").trim(),
    background: String(t.background || design.background || "").trim(),
    character: String(t.character || design.character || "").trim()
  };
  design.stylePreset = styleKey;            // 记录本条用了哪个预设（便于核对/重跑）
  design.theme = theme;
  design.palette = theme.palette;          // 保留顶层字段，兼容 diversityReport 与旧读取方
  design.character = theme.character;
  design.background = theme.background;
  design.iconSet = design.iconSet || [];
  design.functions = (design.functions || []).slice(0, slides).map(x => String(x || "").trim());

  const lead = sharedLead(theme);
  const raw = (design.slides || []).slice(0, slides);
  if (!raw.length) throw new Error("模型未产出 slides");
  design.slides = raw.map((s, i) => {
    const body = String(s.prompt || "").trim();
    if (body.length < 150) throw new Error(`第 ${i + 1} 张英文提示词过短（${body.length} 字符），要求 60~110 词`);
    // 标签：传纯中文（英文/数字与中文混排容易渲染成乱码）
    let tag = String(s.tag || tags[i] || "").slice(0, 8) || String(tags[i] || m.title).slice(0, 8);
    return {
      idx: i + 1,
      tag,
      func: String(s.function || (design.functions[i] || "")),
      subtitle: String(s.subtitle || "").slice(0, 30),
      pose: String(s.pose || ""),
      props: String(s.props || ""),
      cardStyle: String(s.cardStyle || ""),
      cardContent: String(s.cardContent || ""),
      body,
      prompt: lead + body + slideTextClause(tag)
    };
  });
  return design;
}

const AVATAR_SYSTEM = `你是资深 AI 应用视觉策划师，为该应用设计 **1 张 1:1 头像**。

# 固定提示词模板（必须逐字沿用结构，只把 [] 占位符换成英文内容）
A [gender] figure seen from behind, turning to reveal about one-third of their profile; [hairstyle description]; wearing [accessories/clothing details]; [skin tone] skin; dramatic [color] studio lighting creating strong rim lighting along the contours of the face and shoulders; a [background color] gradient background (darker at the top, lighter at the bottom) with subtle [background texture]; horizontal motion-blur lines extending toward the right side of the frame, creating a sense of speed and a long-exposure time-lapse effect; cinematic portrait photography; shot on medium-format camera; shallow depth of field; high contrast; fashion magazine style; highly detailed skin texture; 8K resolution

# 占位符怎么填
- [gender]：male / female / androgynous
- [hairstyle description]：发型描述，贴合该 Agent 的能力与气质
- [accessories/clothing details]：服饰/配饰，与能力相关（工程师 dark utility jacket；医生 white clinical coat）
- [skin tone]：如 warm beige / deep brown / fair porcelain
- [color]：轮廓光颜色，如 cyan / violet / coral / amber
- [background color]：渐变底色，如 deep indigo / soft charcoal
- [background texture]：背景纹理，如 fine grain / subtle circuit lines / soft paper texture
不同 Agent 要给出不同的发型/服饰/颜色，不要套用同一套。

# 约束
- **图内不出现任何文字**：no letters, words, numbers, watermark or logo。
- 写实电影感人像，不是卡通；**不要加 Midjourney 参数**（--ar / --style / --v），尺寸由脚本控制。
- 若给出"轮播图配色"，轮廓光与背景色宜保持同色系。

# Output（严格 JSON，不要任何解释文字）
{
  "gender": "English",
  "hairstyle": "English",
  "outfit": "English",
  "skin": "English",
  "lightingColor": "English",
  "bgColor": "English",
  "bgTexture": "English",
  "prompt": "把上面模板填好的完整英文提示词，单行"
}`;

/** 无文字硬规则，由代码拼到提示词末尾（模板本身不含） */
const AVATAR_NO_TEXT = " No text, letters, numbers, watermark or logo anywhere in the image.";

/** 头像无需前缀：模板自带完整描述 */
function avatarLead() {
  return "";
}

/** 调文本模型为一个条目产生头像方案（priorTheme = 该条目轮播图主题，用于取同色系） */
function designAvatar(cfg, m, ccfg, priorTheme) {
  const msgs = [
    { role: "system", content: AVATAR_SYSTEM },
    { role: "user", content: `应用信息：
- Agent 名称：${m.title}
- 能力描述：${m.desc || "(无)"}
- 类目：${m.category || "(未知)"}
- 能力用例：
${((m.cases || []).slice(0, 4).map(x => "- " + String(x).replace(/\s+/g, " ").trim()).join("\n")) || "-（无）"}
${priorTheme && priorTheme.palette ? `- 轮播图配色（请用同色系）：${priorTheme.palette}\n` : ""}- 额外要求：${ccfg.extraPrompt || "无"}

请按模板输出这张头像的完整英文提示词（图内不要任何文字）。` }
  ];
  const tmp = path.join(cfg.workDir, "_avatar_msgs.json");
  L.writeJson(tmp, msgs);
  const out = L.run(process.execPath, [L.blEntry(), "text", "chat",
    "--messages-file", tmp, "--model", ccfg.designModel || "qwen3.8-max",
    "--temperature", String(ccfg.designTemperature || 0.9), "--max-tokens", "1500", "--output", "json"],
    { cwd: cfg.workDir, env: { ...process.env, NO_COLOR: "1" }, timeout: 600000 });
  let text = String(out);
  try {
    const j = JSON.parse(text);
    text = j.text || j.content || (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || j.output || text;
  } catch { /* 已是纯文本 */ }
  const raw = extractJson(text);
  const theme = {
    style: "cinematic fashion-magazine portrait",
    palette: [raw.lightingColor, raw.bgColor].filter(Boolean).join(" + "),
    background: String(raw.bgColor || "").trim(),
    character: [raw.gender, raw.hairstyle, raw.outfit, raw.skin].filter(Boolean).join(", ")
  };
  let body = String(raw.prompt || "").trim();
  if (body.length < 120) throw new Error(`头像提示词过短（${body.length} 字符）`);
  // 移除模型自行补入的 Midjourney 参数（本 CLI 不支持，尺寸由脚本控制）
  body = body.replace(/\s*--(ar|style|v|niji|q|chaos|stylize)\b[\w.\s-]*/gi, "").trim();
  if (!/(no text|no letters|no words)/i.test(body)) body += AVATAR_NO_TEXT;   // 模型已写过就不重复
  return { slug: m.slug, title: m.title, theme, fields: raw, body, prompt: body, generatedAt: new Date().toISOString() };
}

/**
 * 自检：
 *  - 条目内：N 张是否共用同一 theme 前缀（一致性）
 *  - 条目间：配色 / 角色 / 卡片形态是否雷同（多样性）
 *  - 简短描述是否 ≤4 汉字、是否含英文数字（乱码风险）
 */
function diversityReport(designs) {
  const rows = [];
  for (const [slug, d] of Object.entries(designs)) {
    for (const s of d.slides) rows.push({ slug, idx: s.idx, palette: (d.theme && d.theme.palette) || d.palette || "", character: (d.theme && d.theme.character) || d.character || "", card: s.cardStyle || "", tag: s.tag });
  }
  const dup = [];
  for (let i = 0; i < rows.length; i++) {
    for (let j = i + 1; j < rows.length; j++) {
      const cross = rows[i].slug !== rows[j].slug;
      const sameCard = !!rows[i].card && rows[i].card === rows[j].card;
      const sameChar = cross && !!rows[i].character && rows[i].character === rows[j].character;
      const samePalette = cross && !!rows[i].palette && rows[i].palette === rows[j].palette;
      if (sameCard || sameChar || samePalette) dup.push({ a: `${rows[i].slug}#${rows[i].idx}`, b: `${rows[j].slug}#${rows[j].idx}`, sameCard, sameChar, samePalette });
    }
  }
  const inconsistent = [], legacy = [];
  for (const [slug, d] of Object.entries(designs)) {
    const th = d.theme;
    if (!th) { legacy.push(slug); continue; }
    // 旧格式（主题字段是中文）→ 归为 legacy，不算一致性异常
    if (/[\u4e00-\u9fff]/.test(String(th.style) + String(th.palette) + String(th.background) + String(th.character))) { legacy.push(slug); continue; }
    const lead = sharedLead(th);
    for (const s of d.slides) if (!String(s.prompt || "").startsWith(lead)) inconsistent.push(`${slug}#${s.idx}`);
  }
  const sameCardInEntry = [];
  for (const [slug, d] of Object.entries(designs)) {
    const cards = d.slides.map(s => s.cardStyle).filter(Boolean);
    if (cards.length > 1 && new Set(cards).size === 1) sameCardInEntry.push(`${slug}：${cards[0]}`);
  }
  const badTags = [];
  for (const [slug, d] of Object.entries(designs)) {
    for (const s of d.slides) {
      if (/[A-Za-z0-9]/.test(s.tag || "")) badTags.push(`${slug}#${s.idx}「${s.tag}」含英文/数字（易乱码）`);
    }
  }
  return { rows, dup, inconsistent, legacy, sameCardInEntry, badTags };
}

module.exports = { designOne, diversityReport, SYSTEM, sharedLead, designAvatar, avatarLead, AVATAR_SYSTEM, AVATAR_NO_TEXT, slideTextClause, STYLE_PRESETS, STYLE_BY_CATEGORY, STRONG_SIGNALS, pickStylePreset, matchStrongSignal, presetOf };
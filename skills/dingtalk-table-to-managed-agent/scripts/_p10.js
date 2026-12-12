// 补丁：carousel.js 输出改成《资深 AI 应用视觉策划师》规范的格式（用数组拼行，避免模板嵌套）
const fs = require("fs");
const p = "carousel.js";
let s = fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n");
const hit = (re, w) => { if (!re.test(s)) throw new Error(w + " 未匹配"); };

const printFn = [
  '/** 按规范格式打印设计方案：核心功能 / 整体风格设定 / 每张的简短描述+提示词+生成命令 */',
  'function printDesign(slug, d, ccfg) {',
  '  const slides = d.slides || [];',
  '  log("");',
  '  log("## 核心功能（" + (d.title || slug) + "）");',
  '  const funcs = (d.functions && d.functions.length) ? d.functions : slides.map((s) => s.func || s.tag);',
  '  funcs.forEach((f, i) => log((i + 1) + ". " + f));',
  '  log("");',
  '  log("## 介绍图方案");',
  '  const th = d.theme || {};',
  '  log("**整体风格设定**：" + (th.style || "(未标注)"));',
  '  log("- 统一配色：" + (d.palette || "(未标注)"));',
  '  log("- 背景质感：" + (d.background || "(未标注)"));',
  '  log("- 固定角色：" + (d.character || "(未标注)") + "（三张同一角色，动作/道具不同）");',
  '  for (const sl of slides) {',
  '    log("");',
  '    log(sl.idx + ". **" + (sl.func || sl.tag) + "**");',
  '    log("   - 简短描述：" + sl.tag + (sl.cardStyle ? "　卡片=" + sl.cardStyle : ""));',
  '    if (sl.pose || sl.props) log("   - 动作/道具：" + [sl.pose, sl.props].filter(Boolean).join("；"));',
  '    const body = sl.body || sl.prompt || "";',
  '    log("   - 提示词（" + body.split(/\\s+/).length + " 词）：" + body);',
  '    const dir = path.join("work", "carousel", slug);',
  '    log("   - 生成命令：node scripts/carousel.js gen --only " + slug + " --slide " + sl.idx);',
  '    log("     底层等价：bl image generate --prompt \\"<上面提示词>\\" --size " + ccfg.size + " --model " + ccfg.model + " --watermark " + ccfg.watermark + " --out-dir " + dir + " --out-prefix slide" + sl.idx);',
  '  }',
  '}',
  ''
].join("\n");

hit(/function cmdDesign\(cfg\) \{/, "cmdDesign");
s = s.replace("function cmdDesign(cfg) {", printFn + "function cmdDesign(cfg) {");

// 用 printDesign 替换原来的简略打印块
const startMark = "    for (const m of list) {\n      const d = designs[m.slug];\n      if (!d) continue;";
const endMark = "  const { dup, inconsistent, legacy, sameCardInEntry";
const a = s.indexOf(startMark), b = s.indexOf(endMark);
if (a < 0 || b < 0 || b < a) throw new Error("打印块边界未找到");
s = s.slice(0, a) + "    for (const m of list) {\n      const d = designs[m.slug];\n      if (d) printDesign(m.slug, d, ccfg);\n    }\n" + s.slice(b);

// 自检输出加 badTags
s = s.replace(/const \{ dup, inconsistent, legacy, sameCardInEntry \} = D\.diversityReport\(designs\);/,
  "const { dup, inconsistent, legacy, sameCardInEntry, badTags } = D.diversityReport(designs);");
const cardWarn = 'if (sameCardInEntry.length) log(`⚠️ 条目内卡片形态单一：${sameCardInEntry.join(" | ")}（建议各区分为不同形态）`);';
if (!s.includes(cardWarn)) throw new Error("sameCardInEntry 警告行未匹配");
s = s.replace(cardWarn, cardWarn + '\n  if (badTags.length) log(`⚠️ 简短描述不合规（需 ≤4 汉字纯中文）：${badTags.slice(0, 6).join("；")}`);');

// plan 改为复用 printDesign
const planA = s.indexOf("// ---------- plan ----------"), planB = s.indexOf("// ---------- gen ----------");
if (planA < 0 || planB < 0) throw new Error("plan 块未找到");
const planFn = [
  "// ---------- plan ----------",
  "function cmdPlan(cfg) {",
  "  const ccfg = carouselCfg(cfg);",
  "  const { list } = pick(cfg, ccfg);",
  "  const designs = L.readJson(designPath(cfg), {});",
  "  for (const m of list) {",
  "    const d = designs[m.slug];",
  "    if (!d) { log(\"\"); log(\"### \" + m.title + \"  [未 design → 将用内置兜底模板]\"); continue; }",
  "    printDesign(m.slug, d, ccfg);",
  "  }",
  "  log(\"\");",
  "  log(\"模型 \" + ccfg.model + \"，尺寸 \" + ccfg.size + \"，去水印=\" + !ccfg.watermark + \"，一致性=\" + ccfg.consistency);",
  "}",
  "",
  ""
].join("\n");
s = s.slice(0, planA) + planFn + s.slice(planB);

fs.writeFileSync(p, s);
console.log("carousel.js 输出已改");
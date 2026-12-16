# ③ 视觉设计：每次现设计，脚手架只给结构

template/ 是**灰阶中性起点**，不是风格模板。蓝色 PPT 风只是 `references/case-oauth-explainer.md` 里的一个案例。

## 定 token（3–5 个主色即可）

按产品品牌/用户参考图现设计，改 `src/theme.ts` 的 `colors`：
- 最少改：`bg`/`bgLight`（背景渐变）、`panel`（卡片底）、`text`/`muted`（正文）、`accent`（强调）。
- 语义槽保持键名不变（components 读键不读值）：`track`、`leader`、`terminal`、`terminalText`、`panelBorder`。
- 深色底时记得同步 `text`/`muted` 为浅色；终端块 `terminal` 可与背景同色系但要有边框或亮度差。
- 中文字体栈已内置（PingFang SC 等）；换字体遵循 remotion-best-practices 的 fonts 规则（本地字体要 loadFont）。

## 幕组件写法

每幕一个 `src/scenes/XxxScene.tsx`，在 `src/scenes/index.ts` 注册（**顺序 = lines.json 幕序**）：

```tsx
export const PainScene: React.FC = () => {
  const entry = (dialogue as Record<string, DialogueEntry>).s1;
  const start = answerStartOf(entry.questionSeconds);   // 已是实测秒，不要再乘 scale
  const cardStyle = useSlideUp(start + 0.05 * entry.answerSeconds, 30);
  const terminalStyle = useSlideUp(start + 0.45 * entry.answerSeconds, 30);
  return (
    <SceneFrame sceneId="s1">
      <SceneShell kicker="01" title="幕标题">…</SceneShell>
    </SceneFrame>
  );
};
```

- `SceneFrame` 负责：背景、幕首尾淡入淡出、问/答音频定位、底部对话气泡带（`band={false}` 可关，做纯画面幕）。
- 可用组件：`SceneShell`（kicker+大标题+内容区）、`Card`（num 编号/leader 虚线引导）、`Chip`、`Terminal`（typedChars 打字机）、`SpeechBubble`、hooks `useFade/useSlideUp/usePop`。
- 角色形象（可选）：`bl image generate` 出透明底角色图放 `public/chars/`，幕内 `<Img src={staticFile("chars/x.png")}>` + 正弦 bob；计入 G2，非默认。
- 动画节拍 = `start + 比例 × entry.answerSeconds`（实测答秒），比例按旁白叙述顺序设计（首元素 ≈0.05，末元素 ≤0.75），保证全部元素在答窗口内出现。`answerScale` 只作诊断字段，**不要**写 `(start + offset) * answerScale`：start 已是实测秒，再乘 scale 是双重缩放；offset 若按剧本预估秒设计而 build 的公式预估不同，末元素会排到幕尾之后、成片里永远不出现（真跑踩过）。
- 打字机终端：容器滑入的同时用 `<Sequence from={round(delay*FPS)} layout="none">` 包住 `Terminal`，让 typedChars 从容器出现那一刻起打字；否则打字在幕首就跑完，出现时已是全文。

## still 单帧确认（铺全幕之前）

```sh
zsh -lic 'cd <project> && pnpm exec remotion still src/index.ts <Id> out/style.png --frame=<某幕中点帧> --browser-executable="<探测到的 Chrome>"'
```

把 still 给用户看风格；确认后再铺其余幕。每幕完成后 still 两帧自查：**中点帧**看溢出、**末段帧**（幕尾 −0.6s）看元素齐全——顺序弹入的卡片在中点帧可能还没出现，只查中点会漏掉「元素永不出现」缺陷。

## 溢出与测量

- 中文长句气泡/卡片：固定宽度 + 字号阶梯（26/24/22），超长台词回剧本拆幕，不缩字号到看不清。
- 精确 fit 用 remotion-best-practices 的 measuring-text / measuring-dom-nodes 规则；本 skill 不重复其 API。
- 内容区高度 = 1080 − 顶部 padding − 底部对话带（约 300px）；幕内元素总高超过即溢出，抽帧必查。

## 可选素材路线（G2）

- `bl image generate`：角色图/插画/封面静帧（qwen-image 系，--n≤6）。
- `bl video generate`：空镜/转场素材（wan 系，--image 首帧、--download）；下载后放 public/ 用 `<Video>`/`<Img>` 引入。
- 默认**不用**生成素材：代码渲染的画面已足够；素材只在该幕确实需要照片级内容时加。

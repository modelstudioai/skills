# 图像生成、视频生成与 3D 生成 API 对比

## 概述

百炼平台的多模态生成能力目前分为三条主线：**图像生成**（文生图、图像编辑、组图、图像翻译与电商创意工具）、**视频生成**（文生视频、图生视频、参考生视频、视频编辑、数字人与口型替换）、**3D 生成**（Tripo 系列的网格/Splat 生成、后处理与绑骨动画）。

三者在产品形态上高度相似——都遵循「模型 ID + input + parameters」的请求骨架，多数走异步任务模式，共用 `GET /api/v1/tasks/{task_id}` 查询结果；但在**输入约束、输出产物、地域覆盖、协议兼容性、计费口径和链路复杂度**上差异明显。开发者在选型时最常见的误区是：把三者当成"同一套 API 换个 model 字段"，结果踩到地域不匹配、协议版本不兼容、参数互斥、任务重复创建等问题。

本文从工程落地视角横向对比三类 API，给出选型建议与避坑清单，帮助开发者在需求评审阶段就确定技术路线。

---

## 一、核心维度总览

| 维度 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 产物形态 | 静态位图（含透明通道、长图、组图） | 带时间轴的音视频文件 | 三维资产（网格 / Gaussian Splat / 骨骼动画） |
| 能力边界 | T2I、I2I、多图参考、组图、图像翻译、创意工具 | T2V、I2V（首/尾/首尾帧）、参考生视频、视频编辑/延长、数字人、口型替换、超清 | 文生/图生 3D、Splat 重建、贴图、分割、补全、重拓扑、格式转换、绑骨、动画重定向 |
| 模型来源 | 千问 Qwen-Image、万相 Wan/WanX、Z-Image、可灵、Vidu | 万相 Wan、HappyWan、HappyHorse、PixVerse、可灵、Vidu、MiniMax | 仅 Tripo 系列（第三方托管） |
| 调用模式 | **同步 + 异步 + SDK**，部分千问模型支持 OpenAI 兼容协议 | **仅异步**（HTTP 必须带 `X-DashScope-Async: enable`） | **仅异步**（同上） |
| 接口组织 | 按模型族/能力拆分为多套接口与路径 | 通用合成路径 + 人像/数字人专用路径 | **单一端点**，靠 `model` 区分全部能力 |
| 地域覆盖 | 北京为主，部分模型支持新加坡；创意工具**仅北京** | 多地域（北京、新加坡、东京、法兰克福、弗吉尼亚等），各模型支持集合不同 | **仅华北2（北京）** |
| 前置开通 | 自研模型默认可用；可灵/Vidu 需在模型市场开通 | 第三方（PixVerse/Kling/Vidu/MiniMax）需控制台「立即开通」 | 必须先在控制台搜索 Tripo 并开通 |
| 链路复杂度 | 单次调用即可交付（FaceChain 需先训练） | 单次调用为主，数字人需前置图像检测 | **多任务串联**，后处理依赖前序 `task_id` |
| 典型耗时量级 | 秒级（长图类任务约 2–5 分钟） | 数十秒至数分钟 | 分钟级，完整资产链路需多轮任务叠加 |
| 计费口径 | 以**张**为主（部分工具明码标价） | 以**时长 × 分辨率/画质档位**为主 | 以**任务次数 × 模型档位/质量参数**为主 |

> 表中耗时为经验量级，实际以模型规格与并发情况为准；计费单价请以控制台模型详情页为准。

---

## 二、输入与输出规格对比

| 项目 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 文本输入 | `prompt`（各模型长度上限不同） | `input.prompt` | `input.prompt`，多语言，**最长 1024 字符** |
| 图像输入 | 单图/多图参考（如 qwen-image-2.1 系列最多 10 张） | 首帧 / 尾帧 / 首尾帧 / 参考图 | `input.image` 单图，或 `input.images` **固定 4 元素数组**（前、左、后、右） |
| 其他模态 | 涂抹图（局部重绘）、线稿、涂鸦 | 音频（数字人/对口型）、视频（续写/编辑）；HappyWan 最多 70 个参考输入（50 图 + 10 视频 + 10 音频） | 已有 3D 模型（`model_url` 或 `original_model_task_id`）、4×4 变换矩阵 |
| 输入互斥约束 | 部分接口区分 T2I / I2I 独立端点 | 按能力选择字段，All-in-One 接口内部区分 | **`prompt` / `image` / `images` 三者互斥**，同传报错 |
| 素材格式约束 | 常见 JPEG/PNG；FaceChain 要求人脸 >128×128、分辨率 256×256~4096×4096、≤5MB | 需公网可访问 URL；`oss://` 前缀须加 `X-DashScope-OssResourceResolve: enable` | JPEG/PNG，边长 [20, 6000] px（建议 >256），≤20MB；模型 URL ≤150MB |
| 输出格式 | 多数 PNG；图像翻译输出 JPG；Vidu 部分模型支持 PNG/JPEG/WebP 与透明背景 | 视频文件 URL（可灵 v4 固定输出有声视频） | GLB/GLTF/FBX/OBJ/STL/3MF/USDZ；Splat 输出 `.splat` |
| 输出规格 | qwen-image-3.0：512×512~2048×2048 总像素；wan2.6-t2i：总像素 [1280×1280, 1440×1440]、宽高比 [1:4, 4:1]；wan2.7-image-pro 非组图文生图支持 4K；可灵 v4 支持 2k/4k/8k | 万相 3.0 最长 30 秒 / 30 fps；HappyWan 最长 45 秒 / 默认 24 fps；可灵 v3 3–15 秒、v4 3–30 秒；数字人 480P/720P；PixVerse 超清固定 4K | H3.1 最高 200 万面（`geometry_quality=ultra`）；P1.0 最高 2 万面；贴图最高 8K（`texture_quality=extreme`） |
| 输出数量 | 1–6 张（早期千问）、1–9 张（可灵 v4 单图）、组图 2–10 或 `auto`；z-image-turbo 固定 1 张 | 通常 1 条视频 | 单任务单资产；动画重定向单次最多 5 个 |
| 特殊输出 | 透明通道图像（qwen-image-2.1 系列按提示词自动输出）、电商详情页长图 | 有声视频、口型对齐视频 | `pbr_model_url`（含 PBR）/ `base_model_url`（无贴图，需 `texture=false` 且 `pbr=false`） |

---

## 三、模型矩阵与代表能力

| 类别 | 代表模型 | 差异化能力 | 备注 |
| --- | --- | --- | --- |
| 图像 | `qwen-image-3.0-pro` / `qwen-image-3.0` | T2I + I2I 合并为同一接口，不指定 `size` 时自动推荐分辨率 | 新项目首选的统一接口 |
| 图像 | `qwen-image-2.0-pro` / `qwen-image-2.0` | 复杂文本渲染、多行/段落级排版 | 海报、带字物料 |
| 图像 | `qwen-mt-image-2.0` | 55 语种图像翻译、术语干预、商品主体检测 | **同步调用**，北京 + 新加坡 |
| 图像 | `wan2.7-image-pro` | 文生组图、图生组图、多图参考，pro 支持 4K | 组图/一致性场景 |
| 图像 | `wan2.6-t2i` | 纯文生图，尺寸自由度高 | 纯 T2I 优先于 `wan2.6-image` |
| 图像 | `z-image-turbo` | 轻量、出图快、中英文字渲染 | 高并发低成本场景 |
| 图像 | `kling/kling-v4-long-image-generation` | 电商详情页/网页长图，单次返回一张完整长图 | 约 2–5 分钟 |
| 视频 | 万相 3.0 / HappyWan | All-in-One，一个模型覆盖多任务 | HappyWan **仅支持业务空间专属域名** |
| 视频 | 万相 2.7 | 新版协议，多模态输入，支持首帧/首尾帧/视频续写 | 与 2.1–2.6 旧协议**请求体不兼容** |
| 视频 | `wan2.2-animate-move` / `-mix` | 图生动作、视频换人，`wan-std` / `wan-pro` 两档 | 仅 HTTP，画质与计费不同 |
| 视频 | `wan2.2-s2v-detect` + `wan2.2-s2v` | 音频驱动数字人，说话/唱歌/表演 | 需前置图像检测 |
| 视频 | VideoRetalk / `video-style-transform` | 口型替换、8 种预设风格重绘 | **仅北京**，仅 HTTP |
| 3D | `Tripo/Tripo-H3.1` | 高精度，支持 `geometry_quality`、`quad` | 官方版本 `v3.1-20260211` |
| 3D | `Tripo/Tripo-P1.0` | 专业版，最高 2 万面，速度更快 | `geometry_quality`、`quad` 传入被**静默忽略** |
| 3D | `Tripo/Tripo-ImageToSplat` | 单图生成 Gaussian Splat | 实时渲染/真实感重建 |
| 3D | Texture / Segmentation / Retopology / ConvertFormat / AutoRig / AnimationRetarget | 资产后处理与动画全链路 | 均复用同一端点 |

---

## 四、调用与工程约束对比

| 项目 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 主端点 | 按模型族区分路径（文生图 / 图像编辑 / 多模态生成等） | `POST /api/v1/services/aigc/video-generation/video-synthesis` | `POST /api/v1/services/aigc/video-generation/3d-generation` |
| 专用端点 | 创意工具、FaceChain 训练走 `/api/v1/fine-tunes` | `image2video/video-synthesis`（首尾帧 2.2、Animate、s2v、VideoRetalk）、`image2video/face-detect` | 无，全部能力共用一个端点 |
| 任务查询 | `GET /api/v1/tasks/{task_id}`（异步场景） | 同左 | 同左 |
| 推荐域名 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 同左，HappyWan 强制专属域名 | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 必需 Header | 异步场景需 `X-DashScope-Async: enable` | `X-DashScope-Async: enable` **必选**；`oss://` 素材需 `X-DashScope-OssResourceResolve: enable` | `X-DashScope-Async: enable` **必选** |
| SDK 支持 | DashScope SDK，部分千问支持 OpenAI 兼容协议 | DashScope SDK；VideoRetalk、万相视频编辑 2.1、Animate 系列**仅 HTTP** | 以 HTTP 异步为主 |
| 状态机 | 异步任务同平台状态枚举 | `PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN` | 同左 |
| 结果时效 | 结果 URL 有时效，需及时转存 | 同左 | `task_id` 有效期 **24 小时**，**请勿重复创建任务** |
| 常见报错 | 地域/模型未开通类错误 | 缺 Async 头 → `current user api does not support synchronous calls`；`oss://` 未解析 → `No connection adapters were found for 'oss://...'` | 缺 Async 头同上报错；参数互斥/矩阵元素数不为 16 → 400 |

> **易混淆点**：3D 生成的路径前缀是 `video-generation`，但它属于 3D 能力，不要按视频协议组织请求体；反之，视频与 3D 虽同前缀，`model` 与 `parameters` 完全不同。

---

## 五、计费与成本结构对比

| 维度 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 计费单位 | 按张（部分按训练次数） | 按生成时长 / 分辨率 / 画质档位 | 按任务次数，区分生成、后处理、动画 |
| 明确单价示例 | 涂鸦作画 `wanx-sketch-to-image-lite` 0.06 元/张；人像风格重绘 `wanx-style-repaint-v1` 0.12 元/张；FaceChain 形象训练 2.5 元/次 | Animate 的 `wan-std` / `wan-pro` 两档计费不同 | 生成与后处理各 `model` 独立计费 |
| 免费/体验 | `wanx-x-painting` 仅免费体验 | 部分第三方模型有开通授权流程 | 需开通后使用 |
| 成本放大因子 | 出图张数 `n`、组图 `series_amount`、分辨率（4K/8K） | 时长（最长 45 秒）、fps、4K 超清、pro 档位 | `geometry_quality=ultra`（200 万面）、`texture_quality=extreme`（8K）、链路任务数 |
| 成本优化建议 | 高并发用 turbo/flash 档，定稿再上 pro；批量组图替代多次单图 | 先用短时长 + std 档验证提示词，定稿再拉长/升档 | 先用 P1.0 快速验证形态，定稿再用 H3.1；后处理尽量复用 `original_model_task_id` 避免重复生成 |

> 具体单价随模型版本调整，务必以控制台模型详情页与账单为准；本表仅用于成本结构判断。

---

## 六、适用场景建议

### 6.1 优先选图像生成的场景

- **电商主图/详情页**：`wan2.7-image-pro` 组图保证主体一致；长详情页直接用 `kling/kling-v4-long-image-generation`。
- **带文字的海报、Banner、排版物料**：`qwen-image-2.0-pro` 的复杂文本渲染与段落级排版更稳。
- **跨境本地化**：`qwen-mt-image-2.0` 支持 55 语种互译、术语干预与商品主体检测，且为同步接口，适合嵌入实时流水线。
- **模特/写真类**：虚拟模特、鞋靴模特、创意海报、FaceChain 写真（注意均限北京，FaceChain 需先训练形象）。
- **高 QPS 缩略图/草图**：`z-image-turbo`、`wan2.2-t2i-flash`、涂鸦作画，单价低、延迟小。
- **需要透明通道素材**：`qwen-image-2.1-pro/turbo` 或 Vidu reference2image 系列。

### 6.2 优先选视频生成的场景

- **营销短视频、商品动态展示**：万相 3.0 或 HappyWan 的 All-in-One 接口，一个模型覆盖 T2V/I2V/参考生视频。
- **静态图转动态**：优先 wan2.7 新版图生视频（支持首帧、首尾帧、视频续写），早期接口仅支持首帧。
- **口播/数字人**：`wan2.2-s2v-detect` 做图像校验 → `wan2.2-s2v` 音频驱动；已有视频改口型用 VideoRetalk。
- **动作迁移/换人**：Animate 系列 `move` / `mix`，按预算选 `wan-std` 或 `wan-pro`。
- **多素材强控一致性**：HappyWan 支持最多 70 个参考输入（50 图 + 10 视频 + 10 音频），适合品牌资产复用。
- **画质兜底**：PixVerse 视频超清（固定 4K）用于成片 upscale。

### 6.3 优先选 3D 生成的场景

- **可编辑三维资产**（游戏、AR/VR、3D 打印）：`Tripo-H3.1` / `Tripo-P1.0` 生成网格，再重拓扑减面、转换 USDZ/FBX/STL。
- **实时渲染与真实感场景重建**：`Tripo-ImageToSplat`，输出 `.splat`，不适合需要网格编辑的场景。
- **部件级编辑**：网格分割 → 网格补全（`part_names`）→ 贴图（传分割任务 `task_id` + `texture_prompt`）。
- **角色动画**：RigCheck → AutoRig（`spec` 不为 `mixamo`）→ AnimationRetarget（单次最多 5 个）。
- **Web 3D 展示**：生成 → 重拓扑 → ConvertFormat 输出 GLTF/USDZ，控制面数以适配移动端。

### 6.4 组合链路建议

| 业务目标 | 推荐链路 |
| --- | --- |
| 电商商品全案 | 图像生成（主图/组图）→ 图生视频（动态展示）→ 图生 3D（可交互看货） |
| 游戏/AR 资产 | 图像生成（概念图，多视角）→ `Tripo.images` 四视角生成 3D → 重拓扑 → 绑骨 → 动画重定向 |
| 品牌数字人 | 图像生成（形象图）→ s2v-detect → s2v 音频驱动 → VideoRetalk 修正口型 |
| 跨境物料批量本地化 | 图像生成 → `qwen-mt-image-2.0` 翻译 → 视频生成（可选） |

> 跨类别串联时注意地域：3D 仅北京，若图像/视频模型选在新加坡或海外地域，需自行做跨地域素材中转与 API Key 切换。

---

## 七、面向开发者的选型参考

### 7.1 决策路径

```text
产物是静态图？
  ├─ 是 → 图像生成
  │       ├─ 需要文字排版 → qwen-image-2.0-pro
  │       ├─ 需要多图一致/组图 → wan2.7-image-pro / qwen-image-2.1-pro
  │       ├─ 需要翻译 → qwen-mt-image-2.0（同步）
  │       └─ 追求低成本高并发 → z-image-turbo / wan2.2-t2i-flash
  └─ 否 → 产物有时间轴？
          ├─ 是 → 视频生成
          │       ├─ 多任务统一接入 → 万相3.0 / HappyWan（All-in-One）
          │       ├─ 图生视频/续写 → wan2.7 新版协议
          │       └─ 数字人/口型 → s2v / VideoRetalk（仅北京）
          └─ 否（三维资产）→ 3D 生成（仅北京）
                  ├─ 要网格/可编辑 → Tripo-H3.1（高精度）/ P1.0（快）
                  └─ 要实时渲染重建 → Tripo-ImageToSplat
```

### 7.2 接入成本评估

| 评估项 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 最小可用改造 | 同步接口可直接请求-响应，改造量最小 | 必须实现任务提交 + 轮询 + 结果转存 | 同视频，且需实现多任务编排与依赖管理 |
| 是否需要状态存储 | 异步场景需要 | 需要（`task_id` 持久化） | **强需要**（后处理依赖前序 `task_id`，24 小时内有效） |
| 是否需要素材存储 | 参考图/涂抹图需公网 URL | 图/音/视频素材需公网 URL，注意 `oss://` 解析头 | 四视角图、模型 URL（≤150MB）需公网可访问 |
| 多地域部署难度 | 中（部分工具仅北京） | 高（各模型地域集合不同） | 低但受限（只能北京） |

### 7.3 通用工程实践

1. **地域三元组一致性**：模型、Endpoint URL、API Key 必须属于同一地域，这是三类 API 共同的最高频错误来源。
2. **统一使用业务空间专属域名** `{WorkspaceId}.{region}.maas.aliyuncs.com`。旧域名虽在部分文档标注可用，但 HappyWan 已强制专属域名，新接入不要沿用示例代码中的旧域名。
3. **异步头不可省**：视频与 3D 的 HTTP 调用缺失 `X-DashScope-Async: enable` 会直接报 `current user api does not support synchronous calls`。
4. **轮询策略**：指数退避（如 2s → 5s → 10s，上限 30s），设置总超时与最大轮询次数；终态为 `SUCCEEDED` / `FAILED` / `CANCELED`，`UNKNOWN` 应触发告警而非无限重试。
5. **幂等与去重**：提交前落库 `task_id`，失败重试优先查询已有任务，**不要重复创建任务**（3D 文档明确要求）。
6. **结果及时转存**：产物 URL 与 `task_id` 均有时效（3D 明确 24 小时），生成成功后立即下载转存至自有 OSS。
7. **协议版本锁定**：万相 2.7 为新版协议，与 2.1–2.6 旧版**URL 路径相同但请求体不兼容**，切换模型版本必须同步更换请求体结构，建议在代码中按模型版本做适配器分层。
8. **参数互斥与静默忽略**：3D 的 `prompt`/`image`/`images` 三者互斥；`geometry_quality`、`quad` 仅 H3.1 支持，P1.0 传入被静默忽略——不要依赖报错来发现配置错误，应在客户端做模型能力校验。
9. **无贴图模型的正确姿势**：需同时设置 `texture=false` 与 `pbr=false`，否则 `pbr=true` 会强制启用贴图。
10. **可观测性**：保留每次调用的 `request_id`，失败响应中的 `code` / `message` 一并入库，便于工单排查。

### 7.4 常见踩坑速查

| 现象 | 可能原因 | 涉及类别 |
| --- | --- | --- |
| `current user api does not support synchronous calls` | 缺少 `X-DashScope-Async: enable` | 视频、3D（图像异步场景同理） |
| `No connection adapters were found for 'oss://...'` | 缺少 `X-DashScope-OssResourceResolve: enable` | 视频 |
| 400 参数错误 | 3D 输入三者互斥；`transform` 矩阵元素数不为 16 | 3D |
| 模型不存在 / 无权限 | 第三方模型未在控制台开通；地域与 Key 不匹配 | 三类 |
| 换模型后请求体报错 | 万相 2.7 新协议 vs 2.1–2.6 旧协议 | 视频 |
| 输出面数/四边面配置不生效 | P1.0 静默忽略 `geometry_quality` / `quad` | 3D |
| 域名解析或鉴权失败 | HappyWan 使用了通用域名 | 视频 |
| 后处理找不到模型 | 前序 `task_id` 超过 24 小时；或该接口仅支持 `original_model_task_id` | 3D |

---

## 八、延伸阅读

- 图像生成：千问-图像生成与编辑 API 参考、千问-文生图/图像编辑 API 参考（早期模型）、万相-图像生成与编辑 2.7 API 参考、万相-文生图 V2 版 API 参考、Z-Image API 参考、可灵-图像生成 API 参考、Vidu-图像生成 API 参考、创意工具与 FaceChain 人物形象训练 API 详情。
- 视频生成：视频生成总入口、万相 3.0-视频生成 API 参考、HappyWan-视频生成 API 参考、万相 2.7-图生视频 API 参考、万相-文生视频 API 参考（2.1–2.6 旧版）、万相-数字人、VideoRetalk 视频生成 API 参考。
- 3D 生成：Tripo-文生/图生 3D 模型、Tripo-图片生成 Gaussian Splat。

> 本文中的模型清单、规格与价格随版本迭代变化，落地前请以对应 API 参考文档与控制台模型详情页为准。

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)



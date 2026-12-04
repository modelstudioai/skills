# 通义千问通用模型与 Qwen-MT 翻译模型对比

## 背景与目的

在百炼平台上，"把一段中文变成英文"这件事有两条截然不同的技术路径：一条是调用通义千问（Qwen）通用文本生成模型，用提示词让它翻译；另一条是调用 Qwen-MT 专用机器翻译模型系列，用结构化的翻译参数下发任务。两者都能产出译文，但在**接口协议、输入组织方式、翻译可控性、多模态覆盖和工程约束**上差异很大。

本文面向需要在百炼上做翻译相关功能的开发者，横向对比这两类方案的关键维度，给出场景建议与选型决策路径，帮助在集成前就避开"参数名不通用""模型不支持同步调用""地域不可用"这类返工成本较高的坑。

> 本文事实依据为两份来源文档：[文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 与 Qwen-MT 系列 API 参考（[Qwen-MT](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)、[图像翻译](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)、[Qwen-MT-Uni](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）。文档未覆盖的内容（尤其是计费细则）本文会明确标注为"需核实"，不做推断。

---

## 一、定位差异速览

- **通义千问通用模型**：通用文本生成能力集合，翻译只是其众多任务之一。优势是任务泛化（改写、摘要、解释、结构化抽取可与翻译在同一次调用中完成）、多轮对话、以及四套协议接口的生态兼容性。
- **Qwen-MT 系列**：面向翻译任务垂直优化的专用模型族，分为纯文本（Qwen-MT）、图像（Qwen-MT-Image）、全模态（Qwen-MT-Uni）三条产品线。优势是把翻译工程中的常见需求——语种指定、术语干预、翻译记忆、领域风格、敏感词保留、图像主体文字跳过——做成了**一等公民参数**，而不是靠提示词描述。

一句话概括：**通用模型是"会翻译的对话模型"，Qwen-MT 是"带翻译控制面的翻译引擎"。**

---

## 二、关键维度对比

| 维度 | 通义千问通用模型（Qwen 文本生成） | Qwen-MT 系列（专用翻译） |
| --- | --- | --- |
| 产品定位 | 通用文本生成，翻译为其中一类任务 | 垂直机器翻译，翻译参数结构化 |
| 代表模型 | Qwen 系列商用版 / 开源版各规格（清单以控制台与模型列表文档为准） | 文本：`qwen-mt-plus` 等；图像：`qwen-mt-image-2.0`、`qwen-mt-image`；全模态：`qwen-mt-uni` |
| 输入模态 | 文本消息列表（多模态能力视具体模型而定） | 文本 / 图片 / 音频 / 文档（按产品线区分） |
| 输入组织方式 | `messages` 消息列表，承载多轮上下文 | 文本：待译文本放在 `messages` **最后一条 user 消息**；图像：`input.image_url`；Uni：`input.fileUrl` 或 `input.source_texts`（二选一必填） |
| 多轮上下文 | 支持，由调用方拼接历史（Responses 接口由服务端托管） | **不支持多轮上下文语义**，每次调用为独立翻译任务 |
| 翻译控制参数 | 无专用参数，靠 system / user 提示词表达 | 文本：`translation_options`；图像 / Uni：`input` + `ext` |
| 语种指定 | 提示词描述，无字段约束 | `source_lang` / `target_lang` 显式字段，源语言可 `auto` |
| 术语干预 | 提示词内约定，一致性不保证 | 文本 `terms`、图像 `ext.terminologies`、Uni `ext.glossary`（字段名不统一，见第四节） |
| 翻译记忆 | 需自行构造 few-shot 示例 | 文本模型 `tm_list` 原生支持相似句对参考 |
| 领域 / 风格提示 | 提示词自由描述 | `domains`（文本）/ `ext.domainHint`（图像、Uni，英文，建议 ≤200 词） |
| 敏感词保留原文 | 无原生机制 | 图像 / Uni 支持 `ext.sensitives`（**完全匹配、区分大小写**，建议 ≤50 个） |
| 图像主体文字处理 | 不适用 | `ext.config.imageSegment=true` 跳过人物 / 商品 / Logo 上的文字，默认 `false` |
| 输出格式 | 模型自由文本，格式由提示词约束（可要求 JSON 等，但不保证） | 文本：译文文本；Uni：`source_texts` 输出形状与输入一致（string→string，array→array）；图像：图像结果 |
| 可用协议 | 四套：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages、DashScope 原生 | 文本：仅 OpenAI 兼容 `chat/completions`；图像 / Uni：仅 DashScope 原生 |
| API 路径 | 按所选接口而定（详见各接口子文档） | 文本 `/compatible-mode/v1/chat/completions`；图像 `/api/v1/services/aigc/image2image/image-synthesis`；Uni `/api/v1/services/aigc/multimodal-generation/generation` |
| 同步 / 异步 | 同步调用，支持流式增量返回 | 文本：同步；`qwen-mt-image-2.0`：同步 + 异步；`qwen-mt-image`：**仅异步**；`qwen-mt-uni`：同步 + 异步 |
| 内置工具能力 | Responses 接口内置联网搜索、代码解释器、网页内容提取；其他接口走标准 function call 回路 | 无内置工具链，能力聚焦翻译本身 |
| 思考（thinking） | Messages 接口明确支持；其他接口开关参数不统一 | 来源文档未提及 |
| 鉴权 | 百炼 API Key（OpenAI 兼容走 SDK `api_key`，DashScope 走原生鉴权） | 百炼 API Key（`Authorization: Bearer` 或 SDK `api_key`），**各地域 API Key 不通用** |
| 地域覆盖 | 来源文档未列举，以接口子文档 / 控制台为准 | 北京、新加坡；文本模型另支持美国（弗吉尼亚）。`qwen-mt-image` **仅北京**，`qwen-mt-image-2.0` 北京 + 新加坡 |
| 计费方式 | **来源文档未列出**，需核实（通用模型通常按输入/输出 token 计量，内置工具是否单独计费需查子文档） | **来源文档未列出**，需核实（图像/音频/文档类输入的计量单位与文本 token 不同，须按产品线分别确认） |
| 典型场景 | 翻译 + 改写 / 摘要 / 问答混合任务、对话式翻译助手、需要工具链的 Agent | 批量文本本地化、术语强约束的专业翻译、图片内文字翻译、文档/音频整体翻译 |

---

## 三、输入输出结构对比（同一诉求，两种写法）

### 通用模型：翻译意图写在提示词里

```python
completion = client.chat.completions.create(
    model="<qwen-通用模型名>",
    messages=[
        {"role": "system", "content": "你是专业译者。将用户内容译为英文，"
                                      "『生物传感器』统一译为 biological sensor，只输出译文。"},
        {"role": "user", "content": "我看到这个视频后没有笑"},
    ],
)
```

术语一致性、"只输出译文"、语种方向全部依赖提示词遵循度，输出可能夹带解释性文字，需要下游做清洗与校验。

### Qwen-MT 文本：翻译意图写在参数里

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English",
            "terms": [{"source": "生物传感器", "target": "biological sensor"}],
        }
    },
)
```

语种与术语是结构化字段，语义边界清晰，便于把翻译配置沉淀成可复用的配置数据（而非散落在各处的提示词模板）。

> Python SDK 用 `extra_body` 传 `translation_options`；Node.js SDK（需 v18+ 且运行在 ES Module 环境）与裸 HTTP 请求则把它放在请求体**顶层**。这是跨语言迁移时最容易踩的差异之一。

---

## 四、术语与干预字段对照（跨模型迁移必读）

三条 Qwen-MT 产品线 + 通用模型的干预方式互不通用，**不能直接复用参数结构**：

| 能力 | 通用模型 | Qwen-MT 文本 | Qwen-MT-Image | Qwen-MT-Uni |
| --- | --- | --- | --- | --- |
| 术语表字段 | 提示词 | `translation_options.terms` | `ext.terminologies` | `ext.glossary` |
| 术语对键名 | — | `source` / `target` | `src` / `tgt` | `src` / `tgt` |
| 术语数量上限 | — | 文档未列出 | 文档未列出 | 最多 100 组，支持空目标词（保持原文） |
| 翻译记忆 | few-shot 示例 | `tm_list`（结构同 `terms`） | — | — |
| 领域提示 | 提示词 | `domains` | `ext.domainHint` | `ext.domainHint` |
| 敏感词 | — | — | `ext.sensitives` | `ext.sensitives` |
| 语种取值风格 | 自然语言 | 语种全称（`Chinese`）或 `auto` | 全称或编码，大小写不敏感，源目标不可相同 | 语言代码（`zh`、`ko`），`source_lang` 可省略自动识别 |

注意语种表示法也不统一：文本模型用**全称**，Uni 用**代码**，图像两者皆可。做统一翻译中台时，建议在业务侧维护一份语种枚举，再按目标模型做映射适配。

---

## 五、适用场景建议

### 优先选通义千问通用模型

- **翻译只是流水线中的一环**：例如"读取外文邮件 → 翻译 → 摘要 → 生成回复草稿"，一次调用或一条 Agent 链路即可完成，拆成 MT + 通用模型反而增加编排成本。
- **对话式翻译助手**：用户会追问"为什么这里用被动语态""换个更口语的说法"，需要多轮上下文——Qwen-MT 文本模型明确不支持多轮语义。
- **需要内置工具**：联网搜索补充背景知识、代码解释器处理数据、网页内容

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)



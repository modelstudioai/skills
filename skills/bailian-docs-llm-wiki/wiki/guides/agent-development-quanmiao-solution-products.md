# agent development quanmiao solution products

全妙解决方案类产品是百炼平台官方应用库中的一组预置 AI 能力，涵盖搜索/RAG、视频理解、公文写作、新闻聚合、PPT 生成与智能审校等场景。随着平台模型能力升级，原有全妙 API 已提供基于通义千问系列模型的迁移替代方案，开发者可按业务需求选择对应产品组合完成切换。

## 产品矩阵总览

根据 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)，全妙解决方案包含以下子模块：

| 原服务标识 | 能力定位 | 推荐替代方向 |
|---|---|---|
| `miaosou_postpaid` | 搜索 / RAG / 多模态检索 | 百炼知识库 + 通义千问模型 |
| `video_postpaid` | 视频分析与理解 | 百炼多模态/全模态模型 |
| `documenttools_postpaid` | 公文写作辅助 | qwen3.7-plus + Prompt 工程 |
| `newshotlist_postpaid` | 新闻热点聚合 | 大模型 + 联网搜索工具 |
| `miaobi` | 通用文本生成与写作 | qwen3.7-plus / qwen3.7-max |
| `pptgeneration_mixpaid` | AI 自动生成 PPT | Vibe PPT 方案 + 百炼模型 |
| 智能审校 | 文稿内容审查校对 | 百炼审校 API + 内容安全 |

详细迁移规划见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

## 核心模型与关键参数

### 搜索 / RAG 链路组件

| 环节 | 推荐模型/产品 | 关键规格 |
|---|---|---|
| 文档解析 | 阿里云文档智能（DocMind） | PDF/图片/表格 → Markdown/结构化数据 |
| 文本向量 | text-embedding-v4 | 512 维，8K Token |
| 图文向量 | qwen3-vl-embedding / tongyi-embedding-vision-plus | 跨模态检索 |
| 重排序 | qwen3-rerank / gte-rerank-v2 | Top-N 精排 |
| 生成 | qwen3.7-plus / qwen3.6-plus | 1M 上下文，Function Call，JSON Mode |
| 托管 | 百炼知识库（RAG Knowledge Base） | — |

### 视频理解模型选型

| 场景 | 模型 | 限制 |
|---|---|---|
| 通用视频理解 | qwen3.7-plus | 单视频 ≤ 2h / 2GB，1M 上下文 |
| 成本敏感 | qwen3.6-flash | 同上，效果略降 |
| 视频+音频联合理解 | qwen3.5-omni-plus / flash | 最长 1h 视频 |
| 长视频库检索 | 百炼知识库（音视频搜索） | ASR + 帧提取 + 向量化 |

> **注意**：Qwen-Omni 系列（qwen3.5-omni-*）**必须**设置 `stream=True`，否则调用会失败。视频的视觉信息与音频信息分开计费，长视频场景需提前评估成本。

### 写作与生成

- **通用写作（妙笔替代）**：qwen3.7-plus / qwen3.7-max 适合长文、创意、代码；高并发场景用 qwen3.6-plus / qwen3.6-flash 降本。
- **公文助手**：通过系统 Prompt 锁定格式、风格、术语，无需额外产品封装。
- **PPT 生成**：大纲由 qwen3.6-plus 生成，配图用 wan2.7-image-pro（通义万相），渲染层可选 pptxgenjs / python-pptx。

### 智能审校

推荐组合：qwen3.7-plus（语义级纠错 + JSON Mode 输出错误位置与建议）+ 阿里云内容安全 Green（涉政/暴恐/色情等合规硬拦截）。PDF/图片类稿件先经 DocMind 解析再送审。

## 使用方式

### 短视频/单视频分析

直接调用 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，传入视频 URL 与 Prompt：

```python
from openai import OpenAI

client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", api_key="your-key")
resp = client.chat.completions.create(
    model="qwen3.7-plus",
    messages=[{"role": "user", "content": [
        {"type": "video_url", "video_url": {"url": "https://..."}},
        {"type": "text", "text": "总结视频要点并输出时间戳"}
    ]}],
    response_format={"type": "json_object"}
)
```

### 长视频库检索

1. 视频上传至 OSS
2. 百炼控制台创建「音视频搜索」类型知识库，配置 ASR 转写与向量模型
3. 调用 `Retrieve` API 做片段召回
4. 将召回片段拼入 qwen3.7-plus 生成最终答案

### 迁移输出格式兼容

若原全妙接口有固定输出 Schema（标签、摘要、时间戳等），在新接口上通过 Prompt + JSON Mode 复刻即可，无需修改下游消费逻辑。

## 限制与注意事项

1. **Omni 流式强制**：qwen3.5-omni 系列不支持非流式调用。
2. **视频时长差异**：通用模型支持 2h，Omni 系列仅 1h——需要音频理解时注意时长上限收窄。
3. **计费拆分**：视频视觉帧与音频分别计量，2h 视频成本可能显著高于纯文本等价 Token 量。
4. **审校分层**：大模型审校覆盖语义/语法/专业知识，但涉政等硬合规场景建议串联内容安全 Green 做兜底，不要仅依赖 Prompt。
5. **自建 vs 托管**：搜索/RAG 场景若对召回精度要求极高，可考虑 OpenSearch 检索增强版或 Elasticsearch 托管集群替代百炼知识库的默认分块策略。

更多子产品的具体接入细节，参考 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 中链接的妙笔/妙策/审校及妙搜/妙读开发文档。

## 来源文档

- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)
- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)



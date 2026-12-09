# agent development quanmiao solution products

全妙解决方案类产品是百炼平台官方应用库中的一组预置 AI 能力，涵盖搜索/RAG、视频理解、公文写作、新闻聚合、文本生成（妙笔）、PPT 自动生成和智能审校等场景。本文档汇总各产品的推荐替代模型、迁移路径与关键限制，帮助开发者在百炼生态内完成能力对接或自建方案选型。

---

## 产品总览与文档索引

根据 [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md)，该类目下包含以下子文档：

| 子文档 | 覆盖范围 |
|--------|----------|
| 全妙商品迁移方案建议 | 7 类产品的替代模型与迁移路径 |
| 妙笔、妙策和审校 | 文本生成与内容审核详细用法 |
| 妙搜和妙读 | 搜索 RAG 与文档阅读详细用法 |
| 开发文档 | API 接入与调用规范 |

---

## 支持的模型与功能映射

以下信息整理自 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

### 1. 搜索 / RAG / 多模态（原 `miaosou_postpaid`）

| 组件 | 推荐模型/产品 | 关键参数 |
|------|---------------|----------|
| 文档解析 | 阿里云文档智能（DocMind） | PDF/图片/表格 → Markdown/结构化数据 |
| 文本向量 | text-embedding-v4 | 512 维，8K Token |
| 图文向量 | qwen3-vl-embedding / tongyi-embedding-vision-plus | 跨模态检索 |
| 重排序 | qwen3-rerank / gte-rerank-v2 | Top-N 精排 |
| 生成 | qwen3.7-plus / qwen3.6-plus | 1M 上下文，Function Call，JSON Mode |
| 托管 | 百炼知识库（RAG Knowledge Base） | — |

### 2. 视频理解（原 `video_postpaid`）

| 场景 | 推荐模型 | 限制 |
|------|----------|------|
| 通用视频理解 | qwen3.7-plus | 单视频 ≤ 2h / 2GB，1M 上下文 |
| 成本敏感 | qwen3.6-flash | 同上，效果略降 |
| 视频+音频 | qwen3.5-omni-plus / flash | ≤ 1h 视频，**必须 `stream=True`** |
| 长视频库检索 | 百炼知识库（音视频搜索） | ASR + 帧提取 + 向量化 |

### 3. 公文助手（原 `documenttools_postpaid`）

直接调用 qwen3.7-plus / qwen3.6-plus，通过系统 Prompt 锁定公文格式、风格与术语。

### 4. 新闻聚合（原 `newshotlist_postpaid`）

使用 qwen3.7-plus / qwen3.6-plus 的**联网搜索内置工具**抓取热点并做摘要聚合；也可自建爬虫 + OpenSearch/ES 索引 + 大模型摘要链路。

### 5. 妙笔（原 `miaobi`）

| 定位 | 推荐模型 |
|------|----------|
| 最强通用生成 | qwen3.7-plus / qwen3.7-max |
| 高并发/成本优化 | qwen3.6-plus / qwen3.6-flash |

### 6. AIPPT（原 `pptgeneration_mixpaid`）

- **大纲生成**：qwen3.6-plus / qwen3.7-plus
- **配图生成**：wan2.7-image-pro（通义万相）
- **渲染输出**：pptxgenjs（前端）/ python-pptx（后端）

### 7. 智能审校

| 层级 | 方案 |
|------|------|
| 语义级纠错/合规 | qwen3.7-plus + Prompt + JSON Mode（返回错误位置、原文、建议修改） |
| 安全合规硬拦截 | 阿里云内容安全（Green） |
| 文档/图片输入 | DocMind 解析 + qwen3.5-omni-plus 视觉审核 |

---

## 使用方式

### 短视频/单视频分析

```python
# OpenAI 兼容接口示例
from openai import OpenAI

client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", api_key="YOUR_KEY")
resp = client.chat.completions.create(
    model="qwen3.7-plus",
    messages=[{
        "role": "user",
        "content": [
            {"type": "video_url", "video_url": {"url": "https://..."}},
            {"type": "text", "text": "请总结视频内容并输出 JSON"}
        ]
    }],
    response_format={"type": "json_object"}
)
```

### 长视频库检索

1. 视频上传至 OSS
2. 百炼控制台创建「音视频搜索」类型知识库
3. 配置 ASR 转写 + 向量模型
4. 调用 `Retrieve` API 召回片段 → qwen3.7-plus 生成答案

### RAG 自建链路

DocMind 解析 → text-embedding-v4 向量化 → 百炼知识库托管 → qwen3-rerank 精排 → qwen3.7-plus 生成

---

## 限制与注意事项

> **注意**：Qwen-Omni 系列（qwen3.5-omni-plus / flash）**强制要求 `stream=True`**，非流式调用会报错。视频时长上限为 1 小时，低于 qwen3.7-plus 的 2 小时上限，选型时需区分。

- 视频的视觉信息与音频信息**分开计费**，长视频调用前务必评估成本。
- 原全妙接口若封装了固定输出 Schema（标签、摘要、时间戳等），迁移后需通过 Prompt + JSON Mode 复刻。
- 智能审校的政敏/合规场景建议将大模型审校与阿里云内容安全（Green）串联，不要仅依赖单一模型判断。

> **注意**：[官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) 中列出的「妙搜和妙读」「妙笔、妙策和审校」子文档可能包含更细粒度的 API 参数与计费说明，迁移前应对照查阅，避免仅依据迁移建议中的概要信息做最终决策。

---

## 其他可选方案速查

| 场景 | 同生态替代 | 开源/第三方 |
|------|-----------|-------------|
| 搜索 RAG | OpenSearch 检索增强版 / ES 托管 | 自建向量库 + Qwen |
| 视频理解 | 阿里云视觉智能开放平台 | — |
| 公文/写作 | WPS AI、钉钉 AI 助理、通义效率 | — |
| 新闻聚合 | OpenSearch + 爬虫 | FreshRSS + Scrapy + 大模型 |
| PPT | 通义效率 PPT、WPS AI PPT | pptxgenjs / python-pptx |
| 审校 | 阿里云内容安全 | pycorrector / ERNIE-CSC / MacBERT-CSC |

更多迁移细节与完整模型对照表参见 [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md)。

## 来源文档

- [全妙商品迁移方案建议](../../raw/_short/quanmiao-product-migration-b93a6d8c28ff0d54.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-product-migration)
- [官方应用-全妙解决方案类产品](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-solution-products)



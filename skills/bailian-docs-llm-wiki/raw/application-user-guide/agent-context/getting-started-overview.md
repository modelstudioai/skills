---
source_url: https://help.aliyun.com/zh/model-studio/parse/getting-started-overview
---

# 产品概览

了解 ParseX 平台包含的功能，包含Parse、Extract、配置等相关能力。

ParseX 面向开发者和 Agent 提供文档智能能力，将文档、图片和音视频转换为可读取的内容，或从图文材料中取得指定字段，帮助 Agent 应用完成文档相关任务。

![ParseX 与 Agent 的分工。应用接收材料和任务；ParseX 通过文档解析提供可读取的内容，或通过信息抽取提供指定字段；Agent 应用使用结果完成问答、分析或信息核验。后续业务判断由应用组织。](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9db5.jpg)

例如，合同核验 Agent 可以先使用 ParseX 取得合同金额和付款期限，再结合业务规则检查这些条款。

<a id="两种核心能力"></a>

## 两种核心能力

-   [Parse 文档解析](getting-started-overview/overview.md)：将文件解析为便于阅读、检索与下游处理的内容。
-   [Extract 信息提取](getting-started-overview/extract-overview.md)：根据业务字段定义，从文档中提取关键字段结果。

<a id="选择解析还是抽取"></a>

## 选择解析还是抽取

| 比较项 | 文档解析 | 信息抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料中的内容 | 获得你指定的信息 |
| 输入 | 文档、图片、音频或视频 | 图文材料，或可复用的图文解析结果 |
| 需要说明的要求 | 内容范围、图片和媒体处理等要求 | 字段名称、类型和含义 |
| 输出 | 正文、表格、图片描述，或媒体内容及时间位置 | 字段值和原文来源等结构化信息 |
| 选择依据 | Agent 需要阅读材料、理解上下文 | 应用已经明确要取哪些数据 |

<a id="面向-agent-的典型场景"></a>

## 面向 Agent 的典型场景

| Agent 要完成的任务 | ParseX 提供的内容 | 应用如何继续使用 |
| --- | --- | --- |
| 回答产品手册中的问题 | 手册正文、表格和图示说明 | 建立检索内容，查找相关段落并组织回答 |
| 分析经营报告 | 报告内容，或预先指定的期间、金额和指标 | 结合历史数据计算变化、解释原因 |
| 核验合同信息 | 合同主体、金额、期限及原文来源 | 按业务规则逐项检查，并向用户展示依据 |
| 查找培训视频中的操作步骤 | 视频片段内容及对应时间位置 | 检索相关步骤，引导用户回看片段 |
| 整理访谈录音 | 语音内容和对应时间位置 | 围绕研究问题归纳观点，并回听原话 |

<a id="标准工作流"></a>

## 标准工作流

1.  **选择 Parse 或 Extract**
    
    需要文档内容和结构时使用 Parse；需要固定业务字段时使用 Extract。
    
2.  **在控制台验证结果**
    
    提交样本并检查结果。Parse 重点核对内容完整性与结构，Extract 重点核对字段定义、字段值和缺失情况。
    
3.  **固定并复用配置**
    
    将验证通过的定义保存为配置，后续调用时可以复用该配置
    
4.  **通过 API 或 CLI 调用**
    
    按 [REST API 接入](getting-started-overview/integration-overview/rest-api.md)提交任务并查询结果；也可在终端用 `bl parsex parse submit` / `bl parsex extract submit` 提交，详见[使用 CLI](getting-started-overview/integration-overview/cli.md)。

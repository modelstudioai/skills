# application [support](support.md)

本页面汇总阿里云百炼**应用（Application）侧的支持类信息**，包括应用中心与知识库的常见问题、关键调用参数、数据管理约束、合规备案入口、相关协议以及售后服务边界。内容面向在百炼上构建 Agent / RAG 应用并需要排障、对接或走合规流程的开发者，可作为问题定位与责任边界判定的速查页。

---

## 一、支持的功能与能力

### 1.1 应用中心与插件

- **官方插件**：文档列出六款内置能力——Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索；其中部分插件需提交申请并通过后方可使用。
- **自定义插件**：自定义 API 插件遵循协议传给大模型，由模型理解参数并调用；自定义函数由模型学习入参信息并返回完整结果。
- **计费**：自定义插件服务本身暂不收费，但配置智能体 API 过程中涉及的 **prompt 优化、应用调用、测试窗测试**会产生费用。

> **注意**：上述插件清单来自 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 编写时的快照，插件市场会持续更新，实际可用插件与申请状态请以控制台插件页面为准。

> **注意**：FAQ 中"Agent 与 Assistant API 的最大区别"一条表述较为笼统（仅说明 Assistant API 提供多种类便于调优），未给出接口级差异。做技术选型时请以对应 API 参考文档为准，不要以该 FAQ 描述作为接口能力依据。

### 1.2 知识库与 RAG

- **检索方式**：多知识库检索为**并行**执行，各知识库按自身用户配置检索，随后按得分统一选取 topN。
- **适用场景**：问答/对话系统、文本摘要、知识图谱构建与推理、教育培训、客服、内容创作、智能搜索与推荐等。
- **回复不准时的优化路径**：在测试窗中点击模型回复下方的问题反馈按钮，勾选问题类型提交；或**复制 RequestId** 通过阿里云工单反馈。RequestId 是排障的关键凭据，建议在业务日志中固定记录。

### 1.3 数据管理

| 项目 | 说明 |
| --- | --- |
| 支持格式 | pdf / doc / docx |
| PDF 后缀 | 必须为**小写** `pdf`，否则报错 `140010` |
| MD5 参数 | 上传接口必填，用于校验文件完整性 |
| 单业务空间文档上限 | 10 万个，超出需提交工单申请扩容 |
| 结构化数据空行 | 遇到空行后**后续数据不再识别**；首行为空行则判定为空文件 |

> **注意**：结构化数据"100 条只导入 20 条"的典型原因即为表格中存在空行。导入前请先清洗空行，再核对导入条数。

---

## 二、关键参数

| 参数 / 配置 | 取值 | 作用 |
| --- | --- | --- |
| `stream` | `True` | 开启流式输出 |
| `incremental_output` | `True` | 增量式流式输出（仅返回新增内容，而非每次全量） |
| `MD5` | 文件 MD5 | 上传文件接口的完整性校验，必填 |
| 自定义插件 Header | 仅 `authorization` | 不支持自定义 header 透传 |

**增量流式输出示例**（解决"每次都在前一次基础上全量回复"的问题）：

```python
responses = Application.call(
    app_id="your_app_id",
    prompt="your prompt",
    stream=True,              # 流式输出
    incremental_output=True,  # 增量式流式输出
)
for resp in responses:
    print(resp.output.text, end="")
```

**Markdown 渲染**：模型输出中的 `**xxx**` 是 Markdown 加粗标记，平台不做渲染。需在前端解析 Markdown 语法后展示，否则用户会看到裸的星号。

---

## 三、使用方式与常见流程

### 3.1 自定义插件对接

1. 按插件协议定义 API 与参数描述，交由大模型理解与调用。
2. 鉴权仅通过 `authorization` header 传递；**不要依赖模型透传业务自定义 header**——即使客户端侧显示已透传，服务端也不会收到。若业务必须携带额外上下文，请改为放入请求 body 或 query 参数。

### 3.2 应用/小程序上架备案

1. 参考「应用合规备案」文档完成备案流程。
2. 通过[大模型百炼合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage&trackFrom=topic-llm2&showDrawer=true)申请通义千问系列模型的合作协议。
3. 在[审核列表](https://smartservice.console.aliyun.com/service/audit-list)查看审核进度。

### 3.3 相关协议

[相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 页面维护以下三份文本，集成与商用前建议逐份确认：

- [阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html)
- [阿里云百炼体验功能特别说明](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20260716114753386/20260716114753386.html)
- [开源模型协议条款说明](https://help.aliyun.com/zh/model-studio/open-source-model-terms)

> **注意**：[Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 末尾仅给出「阿里云百炼服务协议」一条链接，未覆盖体验功能与开源模型条款。涉及公测/体验功能或开源模型商用时，须以 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 页面的完整清单为准。

---

## 四、售后服务范围与限制

依据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，服务期限内提供 7×24 电话咨询（95187、400 电话）、智能在线与标准工单支持，具体标准按阿里云官网公布的客户服务权益执行。

### 4.1 基础售后覆盖范围

- 模型服务与产品功能、架构咨询；
- 使用与配置的最佳实践；
- 使用咨询、技术问题及故障诊断；
- **百炼 API 及官方 SDK** 的故障诊断；
- 管理控制台相关问题；
- 阿里云账号、财务、合同及计费问题咨询。

### 4.2 第三方工具对接：支持边界

对接 Cursor、Windsurf、Cline、OpenClaw 等外部工具时，边界如下：

| 提供方向性建议 | **不在支持范围** |
| --- | --- |
| 确认百炼 API 接口与服务端可用状态 | 第三方工具的安装、部署、配置、升级与日常使用指导 |
| 官方 API 调用示例与 SDK 使用说明参考 | 第三方工具的功能、交互逻辑与内部实现排查 |
| 协助核查服务端调用明细与计费记录 | 其他云厂商/社区产品的配置与运维 |
| 基本连通性测试建议（如 curl 测试服务地址可达性） | 用户业务代码的编写、调试与实现 |
| — | 本地环境（内网、代理、VPN、防火墙、OS）导致的连通性/兼容性问题 |
| — | 第三方工具显示的 Token 数、费用预估与百炼计费数据的差异解释 |
| — | 基于百炼原生能力之上的第三方自建业务支持 |

**排障建议顺序**：先用 curl 直连百炼服务地址验证可达性与鉴权 → 核对控制台调用明细与计费记录 → 若直连正常而第三方工具异常，则问题大概率在工具侧或本地网络侧，应联系相应服务主体。

### 4.3 责任声明与增值服务

- 第三方工具不构成阿里云的代理、受托或联合服务主体，阿里云不对其陈述、承诺或行为承担责任；阿里云仅负责百炼平台自身（服务端架构、API 接口、计量计费、控制台）的运营维护。
- 若排查确认问题来源于非阿里云侧，阿里云给予方向性建议并引导联系对应服务主体。
- 需要业务代码编写指导、定制化集成方案等深度支持时，需订购**付费售后增值服务（如支持计划）**或联系阿里云商务经理沟通定制化方案。

---

## 五、快速排查清单

| 现象 | 优先检查项 |
| --- | --- |
| 上传报错 `140010` | 文件类型是否为 pdf/doc/docx；PDF 后缀是否小写 |
| 结构化数据导入条数偏少 | 表格中是否存在空行 |
| 流式回复每次都是全量 | 是否设置 `incremental_output=True` |
| 自定义插件服务端收不到 header | 是否使用了 `authorization` 以外的 header（不支持） |
| 输出中出现 `**xxx**` | 前端是否解析 Markdown |
| RAG 回复不准确 | 各知识库检索配置与 topN；携带 RequestId 提交工单 |
| 文档数达 10 万上限 | 提交工单申请扩容 |
| 第三方工具报错但直连正常 | 属工具侧/本地环境问题，不在基础售后范围 |

更多问答条目见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)，售后责任判定见 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)



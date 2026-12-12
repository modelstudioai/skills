# application support

百炼应用（Agent / 智能体应用、知识库 RAG）的服务支持入口汇总，包含常见问题、相关协议与售后服务范围三部分。本页面向开发者，提炼 [服务支持](../../raw/application-user-guide/application-support.md) 下各子文档中与集成、调试、配额和报障直接相关的信息，便于快速定位问题归属与求助渠道。

## 支持内容构成

| 类别 | 内容 | 原始文档 |
| --- | --- | --- |
| 常见问题 | 应用中心、数据管理、应用/小程序备案、服务协议 | [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) |
| 相关协议 | 百炼服务协议、体验功能特别说明、开源模型协议条款 | [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) |
| 售后范围 | 基础售后支持范围、增值服务、第三方工具支持边界 | [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) |

## 支持的能力与功能要点

### 插件

- 官方内置插件共六款：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索；其中部分插件需申请通过后方可使用。
- 自定义 API 插件：平台按协议将参数描述传给大模型，由模型理解并调用；自定义函数由模型学习传入参数信息并返回完整结果。
- 自定义插件服务本身暂不收费，但配置智能体 API 过程中涉及的 **prompt 优化、应用调用、测试窗测试** 会产生费用。

> **注意**：内置插件清单与"自定义插件暂不收费"来自 FAQ 快照，插件目录与计费策略可能随版本调整，实际以控制台插件列表与最新计费文档为准。

### 知识库与 RAG

- 多知识库检索为**并行**执行：按各知识库的用户配置分别检索，再按得分统一选取 topN，不存在串行先后顺序。
- 回复内容中的 `**xxx**` 为 Markdown 加粗标记，需在前端渲染时解析 Markdown 语法，平台不负责渲染。

### 模型接入约束

- 基于 Chat Completions API 的 Agent 工具，**要求所接入模型支持该接口**；不支持该接口的模型无法直接接入。

## 关键参数

| 参数 / 项 | 位置 | 说明 |
| --- | --- | --- |
| `stream=True` | 应用/模型调用 | 开启流式输出 |
| `incremental_output=True` | 应用/模型调用 | 增量式流式输出（否则每次返回全量累积文本） |
| `MD5` | 上传文件接口（必填） | 校验上传文件完整性 |
| `authorization` | 自定义插件请求头 | 唯一支持透传的 header |

增量流式输出示例：

```python
stream = True              # 设置输出方式为流式输出
incremental_output = True  # 增量式流式输出
```

> **注意**：自定义插件调用**不支持自定义 header 透传**，仅支持 `authorization`。若业务依赖其他 header（如租户标识、追踪 ID），需改为通过请求体参数或 URL 传递，不要依赖模型透传。

## 使用方式

### 效果问题反馈

1. 在测试窗中点击模型回复下方的**问题反馈**按钮，勾选问题类型并提交。
2. 或**复制 RequestId**，通过阿里云工单提交，便于定位单次调用。

### 配额扩容

- 单业务空间文档上限为 **10 万个**；超出需提交阿里云工单申请扩容。

### 应用/小程序上架备案

1. 按"应用合规备案"指引完成备案流程。
2. 通过[大模型百炼合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage&trackFrom=topic-llm2&showDrawer=true)申请通义千问系列模型合作协议，并在审核列表查看进度。

### 售后支持渠道

- 服务期限内提供 7×24 电话咨询（95187、400 电话）、智能在线与标准工单支持，具体标准按阿里云官网公布的客户服务权益执行。
- 覆盖范围：产品功能与架构咨询、最佳实践、使用与故障诊断、百炼 API 与官方 SDK 问题、控制台问题、账号与财务/合同/计费咨询。
- 更深度的支持（业务代码编写指导、定制化集成方案等）需订购付费增值服务或联系商务经理。

## 限制和注意事项

### 数据上传与导入

- 上传文件仅支持 `pdf` / `doc` / `docx`。报错 `140010`（"上传文件仅支持 pdf/doc/docx 文件"）时，若文件确为 PDF，请确认**后缀为小写 `pdf`**。
- 结构化数据导入时，**遇到空行即停止识别**其后所有数据；若首行为空行则视为空文件。导入条数远少于源数据时优先排查空行。

### 第三方工具的支持边界

对接非百炼平台的第三方工具时，官方仅提供"方向性建议"，包括：确认百炼 API 与服务端可用状态、提供官方调用示例与 SDK 说明、协助核查服务端调用明细与计费记录、基本连通性测试建议（如 curl 测试服务地址可达性）。

**不在支持范围内**（需自行或联系工具提供方解决）：

- 第三方工具的安装、部署、配置、升级、补丁、测试、优化等日常运维；
- 第三方工具的功能、交互逻辑与内部实现排查；
- 用户业务代码的编写、调试与实现；
- 用户本地环境（内网、代理、VPN、防火墙、操作系统等）导致的连通性/兼容性问题；
- 第三方工具显示的 Token 数、费用预估、调用统计与百炼计费数据的差异解释；
- 其他云厂商/社区产品的配置运维，以及基于百炼原生能力之上的第三方自建业务支持。

责任划分：阿里云仅负责百炼服务端技术架构、API 接口、计量计费系统与控制台功能；第三方工具不构成其代理或联合服务主体。排查确认问题源于非阿里云侧后，仅给出方向性建议并引导联系相应服务主体。

> **注意**：FAQ 中"Agent 与 Assistant API 的最大区别"一条表述较为笼统，且 Assistant API 相关能力可能已迭代，集成选型请以最新 API 参考文档为准，不要以该 FAQ 条目作为接口能力依据。

> **注意**：[相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 中的协议链接带有版本时间戳（如服务协议 `20230728213935489`、体验功能特别说明 `20260716114753386`），条款可能更新；签署或合规审查前请从该页面获取当前生效版本，并单独确认[开源模型协议条款说明](https://help.aliyun.com/zh/model-studio/open-source-model-terms)对所选模型的具体约束。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)



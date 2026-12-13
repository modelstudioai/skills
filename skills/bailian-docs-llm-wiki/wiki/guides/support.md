# support

本页汇总阿里云百炼平台的服务支持体系，包括服务开通与账号权限、API/SDK 与 CLI 的常见支持问题、模型能力边界、计费与协议入口，以及售后服务的覆盖范围与排除项。开发者遇到调用报错、限流、参数不生效或计费疑问时，可先在此定位问题类别，再跳转到对应的原始文档。支持入口的总目录见 [服务支持](../../raw/model-user-guide/support.md)。

## 支持内容导航

| 类别 | 说明 | 原始文档 |
| --- | --- | --- |
| 常见问题 | 计费、API/SDK、产品、模型中心、幻觉、CLI 六大类 FAQ | [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) |
| 相关协议 | 服务协议、SLA、体验功能说明、开源/三方模型条款 | [相关协议](../../raw/model-user-guide/support/related-agreements.md) |
| 售后范围 | 基础售后、增值服务、第三方工具支持边界 | [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) |

## 服务开通与账号权限

- **无需手动开通**：使用阿里云主账号，或具备 `AliyunBailianFullAccess` 系统策略的 RAM 账号登录百炼控制台，满足实名认证等条件后系统自动开通。
- **RAM 授权要求**：必须由主账号在 RAM 控制台授予 `AliyunBailianFullAccess`，其他管控层权限不可替代，否则提示无权限。
- **余额要求**：账户可用额度需 ≥ 0 元，否则无法开通。
- **关闭服务**：开通后不支持关闭。若仅需停止 API 调用，删除控制台（北京/新加坡）中已创建的 API-Key 即可。
- **数据隔离**：通过主账号为不同子账号授予不同业务空间权限，业务空间之间数据互不影响。
- **数据处理**：传输数据采用 AES-256 加密，不用于模型训练；但依据法规要求，平台会存储模型与应用调用产生的数据，具体条款见服务协议。

## API / SDK 支持要点

- **错误码 `100004`（参数缺失）**：Completion API 缺少必填参数或参数格式书写错误。请求体需包含 `RequestId`、`AppId`、`Prompt` 等字段，鉴权使用 `Authorization: Bearer <API-Key>`。
- **SDK 语言**：DashScope SDK 支持 Java 与 Python；多模态实时交互模型请参考 Realtime API 相关文档。
- **Assistant API 限制**：
  - 不支持在一次 function call 中依次调用两个本地函数，需拆分为两个 Assistant API 分别处理返回。
  - 暂不支持 memory 配置能力。
- **`doc_reference_type` 不生效**：该参数仅在**旧版应用**中生效；新版应用需在应用配置页开启「展示回答来源」开关，开关关闭时参数设置无效。

> **注意**：`doc_reference_type` 属于旧版应用遗留参数，新版应用请以控制台开关为准，不要依赖该参数控制答案来源展示。

## CLI 与凭据配置

CLI 的模型调用与控制台命令使用不同凭据，Token Plan 未扣减通常是 Profile 选错所致。

| 操作 | 命令 |
| --- | --- |
| 查看当前生效凭据 | `bl auth status --output json` |
| 登录 Token Plan Profile | `bl auth login --config token-plan --api-key <sk-sp-Key>` |
| 查看全部 Profile | `bl config list` |
| 切换 Profile | `bl config use --name token-plan` |
| 控制台登录 | `bl auth login --console` |

- 仅配置 Token Plan API Key 时，模型调用类命令可用；`app list`、`usage free`、`workspace` 等控制台类命令需先完成控制台登录。
- Token Plan 席位管理类命令还需阿里云 OpenAPI AK/SK 凭据。

更多 CLI 问答详见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 的「CLI 相关」章节。

## 模型与训练能力边界

**已支持**

- 图片训练微调（如 `qwen3-vl-plus`）。
- 完形填空类语料作为训练集（上传时指定问题与答案）。
- 千问系列支持 14 种语言：中文、英文、阿拉伯语、西班牙语、法语、葡萄牙语、德语、意大利语、俄语、日语、韩语、越南语、泰语、印度尼西亚语。

**不支持**

- 本地自行训练的模型上传（「自定义模型」仅指平台上已训练完成、用于二次训练的模型）。
- 训练后的开源模型导出。
- 直接对接 MySQL / Hive 等结构化数据源（规划中，优先对接 RDS）。
- 生成文本添加隐式标识。
- 官方独立手机端应用（仅 Web 控制台）。

**训练与调优建议**

- 仅用垂直领域数据做 SFT 易遗忘通用知识；需保证任务定义清晰、答案准确简洁、prompt 表达多样。
- 循环次数等超参无固定规律，需实验确定；数千条复杂任务数据通常约 20 轮。
- 不能仅凭 loss 判断过拟合，最终以人工评估为准。
- 基模型升级后是否重训由业务效果评估决定，非强制。

> **注意**：FAQ 中同时出现 `qwen3.5-flash`、`Qwen3.7` 与 `qwen-plus-latest` 等命名。按文档说明，`qwen-plus-latest` 属于 Qwen3 系列，Qwen3.5 / Qwen3.7 为并列的独立系列而非 Qwen3 子版本。模型命名与可用版本变动较快，实际选型请以百炼控制台模型市场的当前列表为准。

## 关键参数与限流

- **降低幻觉的随机性参数**：调低 `temperature`、`top_k`、`top_p` 使输出更保守；部分场景调低 `max_tokens` 可避免模型在给出关键信息后继续编造。
- **其他降幻觉手段**：选用更高级别模型（Max > Plus > Turbo）、提示词约束（如「仅基于提供的文档回答，信息不足请回答不知道」）、RAG、插件/MCP 代做数值计算、生成后二次校验。
- **限流重试**：等待时间取决于自身 RPS/RPM 配额。例如 120 RPM ≈ 每秒 2 次请求，若在 0.2 秒内提交 2 次，第 3 次被限流，约需等待 0.8 秒。
- **生成速度**：非固定值，受服务整体负载与请求并发影响，无用户侧调速接口。

## 计费与协议

- 后付费**按分钟级出账、按月结算**；扣款明细在「费用与成本」查询，开票在「发票管理」提交。
- 部分模型支持预付费（节省计划与资源包）。
- 万相会员与百炼计费体系相互独立，**万相会员权益不适用于百炼 API 调用**。
- 协议清单（服务协议、模型推理 SLA、体验功能特别说明、AOQ SDK 隐私政策、开源模型条款、三方模型条款）见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)。
- 应用上架小程序等商店所需的备案号与合作协议，通过「应用合规备案」流程及合作协议自助申请助手提交。

## 售后支持范围

**基础售后（服务期限内，7×24）**：官网、电话（95187 / 400 电话）、智能在线与标准工单，覆盖产品功能与架构咨询、最佳实践、故障诊断、官方 API 与 SDK 问题、控制台问题、账号与财务计费咨询。具体标准以官网公布的客户服务权益为准；支持计划等增值服务需另行订购。

**第三方工具对接的支持边界**（详见 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)）：

| 提供方向性建议 | 不在支持范围 |
| --- | --- |
| 确认百炼 API 与服务端可用状态 | 第三方工具（Grok Build、Windsurf、Cline、OpenClaw 等）的安装、部署、配置、升级与日常运维 |
| 官方 API 调用示例与 SDK 使用说明 | 第三方工具的功能、交互逻辑与内部实现排查 |
| 核查服务端调用明细与计费记录 | 用户业务代码编写调试、本地网络/代理/VPN/防火墙问题 |
| 基本连通性测试建议（如 curl 探测服务地址） | 第三方工具显示的 Token 数/费用预估与百炼计费数据的差异解释 |

> **注意**：第三方工具不构成阿里云的代理或联合服务主体。排查确认问题来源于非阿里云侧后，官方仅提供方向性建议并引导联系对应服务方；深度集成、定制开发需联系商务经理沟通付费方案。

## 联系方式

- 业务合作 / 售前：服务热线 **4008013260**，或官网「售前咨询」。
- 产品使用问题反馈：官网「售后服务」提交工单。
- 控制台体验中心最多展示 **100 条历史对话记录**（无时间限制）；未登录状态与推理报错的对话不保存，排查问题时请自行留存请求与响应日志。

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)



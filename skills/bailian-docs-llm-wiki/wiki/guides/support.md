# support

本页面汇总阿里云百炼平台的服务支持体系，包括售后支持范围、常见问题（计费、API/SDK、CLI、模型中心）、关键参数与排查方式，以及使用限制与相关协议。面向开发者，用于快速定位「哪些问题官方负责、哪些需要自行处理」以及常见报错的解决入口。支持体系由 [服务支持](../../raw/model-user-guide/support.md) 目录下的常见问题、售后说明与相关协议三部分构成。

## 支持的服务与功能范围

依据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，在服务期限内提供 7×24 电话咨询（95187、400 电话）、智能在线与标准工单支持，覆盖：

- 模型服务与产品功能、架构咨询；
- 模型服务的使用与配置最佳实践；
- 使用咨询、技术问题与故障诊断；
- **百炼官方 API 与官方 SDK** 的故障诊断；
- 百炼管理控制台相关问题；
- 阿里云账号、财务、合同与计费问题。

更深度的支持（业务代码编写指导、定制化集成方案）需订购付费支持计划或联系商务经理。

### 明确不在支持范围内

对接第三方工具（如 Grok Build、Windsurf、Cline、OpenClaw 等）时，官方仅提供「方向性建议」，包括：确认 API 与服务端可用状态、提供官方调用示例与 SDK 说明、协助核查服务端调用明细与计费记录、基本连通性测试建议（如 curl 探测服务地址可达性）。

以下问题**不提供**专业支持：

| 类别 | 说明 |
| --- | --- |
| 第三方工具本身 | 安装、部署、配置、升级、补丁、调优、日常运维 |
| 第三方产品逻辑 | 功能、交互、内部实现问题排查 |
| 其他云厂商/社区产品 | 配置与运维 |
| 用户业务代码 | 编写、调试与实现 |
| 本地环境 | 内网、代理、VPN、防火墙、操作系统导致的连通性/兼容性问题 |
| 计费口径差异 | 第三方工具显示的 Token 数、费用预估与阿里云计费数据的差异解释 |

> **注意**：第三方工具不构成阿里云的代理或联合服务主体。计费与用量应以百炼服务端调用明细和费用中心数据为准，不要以第三方客户端的统计为准。

## 关键参数与配置

### 应用 Completion API

必填参数缺失或格式错误会返回错误码 `100004`（参数缺失）。请求示例：

```http
curl --location 'https://bailian.aliyuncs.com/v2/app/completions' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer <YOUR_API_KEY>' \
--data '{
  "RequestId": "B8265C3E-9248-56C0-8665-A37A12F06F6B",
  "AppId": "3cc760a7ef5d47d09255dd28b06b94d8",
  "Prompt": "今天深圳天气如何？",
  "User": "1",
  "Bot": "1"
}'
```

### 生成随机性参数（降低幻觉）

- `temperature`、`top_k`、`top_p`：调低可使输出更保守，代价是创造力下降；
- `max_tokens`：适当调低可避免模型在给出关键信息后继续编造内容。

其他降低幻觉的手段：选用更高级别模型（Max > Plus > Turbo）、提示词约束（如「仅基于提供的文档回答，信息不足请回答我不知道」）、RAG、插件/MCP 完成数值计算、生成后二次校验。

### `doc_reference_type`

> **注意**：该参数**仅在旧版本应用中生效**。新版本应用需在应用配置页面开启「展示回答来源」开关；开关关闭时，设置 `doc_reference_type` 不会生效。

### 限流参数

限流以 RPS/RPM 计量。例如限流为 120 RPM（约每秒 2 次），若在 0.2 秒内提交 2 次请求，第 3 次会被限流，需等待约 0.8 秒后重试。重试等待时间应根据自身限流值计算，而非固定值。

## 使用方式

### 开通与关闭

- **开通**：无需手动点击开通。使用阿里云主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录百炼控制台，满足实名认证等条件后自动开通。RAM 账号需由主账号在 RAM 控制台授予该系统策略（其他管控层权限不可用）。
- **关闭**：服务开通后暂不支持关闭。若通过 API 调用，删除控制台（北京/新加坡）中已创建的 API-Key 即可阻断后续调用。
- **数据隔离**：主账号为不同子账号授予不同业务空间权限，业务空间之间数据互不影响。

### API / SDK

- DashScope SDK 支持 Java 与 Python；多模态交互模型参见 Realtime API 文档。
- 错误码含义与解决方案参见 API 参考中的「错误码」页面。
- Assistant API 当前**不支持**在一次 function call 中依次调用两个本地函数，可创建两个 Assistant API 分别处理；也**不支持** memory 配置。

### CLI（`bl`）

Token Plan 与普通 API Key 属于不同 Profile，凭据来源决定计费口径：

```bash
bl auth status --output json          # 查看当前生效凭据（脱敏）
bl config list                        # 查看全部 Profile
bl config use --name token-plan       # 切换当前 Profile
bl auth login --config token-plan --api-key <sk-sp-Key>   # 使用订阅 Key 登录
bl auth login --console               # 控制台登录
```

- CLI 调用未扣减 Token Plan，通常是因为当前生效的是 `default` Profile 的普通 API Key。
- 仅配置 Token Plan API Key 时，模型调用类命令可用；`app list`、`usage free`、`workspace` 等控制台类命令需先完成控制台登录；Token Plan 席位管理还需阿里云 OpenAPI AK/SK。

更多 CLI 问答见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 的「CLI 相关」章节及 CLI 安装与鉴权页。

### 计费与账务

- 后付费按分钟级出账、按月结算；部分模型支持预付费（节省计划与资源包）。
- 扣款明细在「费用与成本」查看，开票在「发票管理 → 开具发票」申请。
- 开通服务要求阿里云账户余额不小于 0 元。

> **注意**：万相会员与百炼计费体系相互独立，**万相会员权益不适用于百炼 API 调用**。

## 限制与注意事项

**平台能力限制**

- 生成文本**不支持**添加隐式标识。
- 无官方独立手机 App，主要通过 Web 控制台访问。
- 体验中心最多展示 100 条历史对话记录（无时间限制）；未登录状态的对话与推理报错的对话不保存。
- 结构化数据（MySQL、Hive 等）对接当前不支持，规划中优先对接 RDS。

**模型训练限制**

- 已支持图片训练（如 qwen3-vl-plus 微调）；本地自行训练的模型**不支持上传**，「自定义模型」仅指平台上已训练完成、用于二次训练的模型。
- 训练完成的开源模型**不支持导出**。
- 千问系列支持 14 种语言（中、英、阿、西、法、葡、德、意、俄、日、韩、越、泰、印尼）。
- 仅用垂直领域数据做 SFT 可能导致通用能力遗忘；需保证任务定义清晰、答案准确简洁、[prompt](prompt.md) 表达多样。超参（如循环次数）无固定规律，需实验确定；不能仅凭 loss 判断过拟合，最终以人工评估为准。
- 生成速度不固定，受服务整体负载与请求并发影响，无「调速」接口。

**模型版本口径**

> **注意**：`qwen-plus-latest` 指 qwen-plus 的最新版本，属于 Qwen3 系列；Qwen3.5、Qwen3.7 是与 Qwen3 并列的独立系列，不是 Qwen3 的子版本。文档中出现的 `qwen3.5-flash` 等型号请以控制台模型广场的实时列表为准。

**数据与合规**

- 阿里云不会将用户数据用于模型训练；传输数据经 AES-256 加密。但依据法规要求，平台会存储模型与应用调用产生的数据，具体见服务协议中的数据处理条款。
- 应用上架小程序等应用商店需完成合规备案；千问系列合作协议可通过自助申请助手提交并跟踪审核进度。

## 相关协议

协议清单见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)，主要包括：

- 阿里云百炼服务协议
- 阿里云百炼模型推理服务等级协议（SLA）
- 阿里云百炼体验功能特别说明
- 阿里云百炼 AOQ SDK 隐私权政策
- 开源模型协议条款说明
- 三方模型服务协议和使用条款清单

> **注意**：调用三方模型或开源模型时，除百炼服务协议外还需遵守对应模型自身的许可与使用条款。

## 联系方式

- 售前/业务合作：阿里云服务热线 **4008013260**，或官网「售前咨询」。
- 产品使用问题：登录阿里云官网，通过「售后服务」提交工单或在线反馈。
- 售后基础支持热线：95187 / 400 电话（7×24）。

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)



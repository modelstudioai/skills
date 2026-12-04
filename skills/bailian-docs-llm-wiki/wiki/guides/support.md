# support

本页汇总阿里云百炼平台的支持资源，包括常见问题解答、相关协议与售后服务范围。开发者可在此快速定位计费、API 调用、模型训练等高频问题的答案，了解平台的服务边界与法律条款。

## 常见问题速查

### 计费与账户

- **模型单价**：在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)查看各模型介绍与定价。
- **账单周期**：按分钟级出账，按月结算。扣款明细前往[费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)查询。
- **预付费**：部分模型支持节省计划与资源包，详见计费文档。
- **开通条件**：阿里云账户余额需 ≥ 0 元，且已完成实名认证。使用主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台即可自动开通，无需手动操作。
- **关闭服务**：开通后暂不支持关闭。如需停止 API 调用，删除控制台中的 API-Key 即可。
- **万相会员**：与百炼计费体系独立，不适用于百炼 API 调用。

更多计费细节参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 的"计费相关"章节。

### API / SDK

| 问题 | 要点 |
|------|------|
| Completion API 报错 `100004`（参数缺失） | 检查必填参数是否齐全、格式是否正确（如 JSON 字段名大小写） |
| SDK 安装 | DashScope SDK 支持 Java 和 Python；多模态交互模型另有 Realtime API SDK |
| Assistant API function call | 当前不支持在一次调用中依次触发两个本地函数，需创建两个 Assistant 分别处理 |
| Assistant API memory | 暂不支持 memory 配置 |
| `doc_reference_type` 不生效 | 该参数仅在旧版应用中生效；新版应用需在控制台开启"展示回答来源"开关 |

错误码完整列表及解决方案见平台错误码文档。

### CLI

- **Token Plan 未扣减**：确认当前生效凭据是否为订阅 API Key（`token-plan` Profile），而非普通 API Key（`default` Profile）。用 `bl auth status --output json` 检查。
- **切换到 Token Plan**：`bl auth login --config token-plan --api-key <sk-sp-Key>`，或 `bl config use --name token-plan`。
- **功能限制**：仅配置 Token Plan API Key 时，模型调用类命令可用；控制台类命令（`app list`、`usage free` 等）需先完成控制台登录。

### 模型与训练

- **千问系列语言支持**：14 种（中、英、阿拉伯、西班牙、法、葡萄牙、德、意大利、俄、日、韩、越南、泰、印度尼西亚）。
- **图片训练**：已支持，qwen3-vl-plus 可进行微调。
- **自定义模型上传**：仅支持对平台已训练完成的模型进行二次训练，本地训练的模型不支持上传。
- **训练后模型导出**：目前不支持。
- **结构化数据对接**（MySQL、Hive 等）：当前不支持，RDS 对接开发中。
- **限流恢复**：等待时间取决于 RPS/RPM 配额。例如 120 RPM ≈ 2 QPS，超限后约需等待至下一个计数窗口。
- **qwen-plus-latest 版本归属**：属于 Qwen3 系列。Qwen3.5、Qwen3.7 是独立并列的模型系列，并非 Qwen3 的子版本。

> **注意**：FAQ 中提到"qwen3.5-flash"与"qwen-max"的选型对比，但 qwen-plus-latest 明确归属 Qwen3 系列而非 Qwen3.5。选择模型时请以控制台模型市场的实际版本说明为准，避免混淆系列命名。

### 降低模型幻觉

按效果从高到低排列的常用手段：

1. **选用更强模型**（Max > Plus > Turbo）
2. **RAG / 插件 / MCP**：让模型基于检索结果或工具返回值作答
3. **提示词工程**：限定回答范围、要求引用来源、分步推理
4. **调低随机性参数**：减小 `temperature`、`top_k`、`top_p`
5. **后处理验证**：用二次 AI 校验回答正确性（增加成本和延迟）

详细策略参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 的"模型幻觉问题"章节。

## 相关协议

使用百炼服务前请阅读以下协议：

- **阿里云百炼服务协议** — 数据处理、隐私与安全条款（平台会存储调用数据，但不会用于模型训练，传输数据经 AES-256 加密）
- **模型推理服务等级协议（SLA）**
- **体验功能特别说明**
- **AOQ SDK 隐私权政策**
- **开源模型协议条款说明**
- **三方模型服务协议和使用条款清单**

完整链接列表见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)。

## 售后服务范围

### 基础支持（免费）

在服务期限内提供 7×24 电话（95187 / 400）、智能在线和标准工单支持，覆盖：

- 产品功能与架构咨询
- 使用配置最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同与计费咨询

### 增值服务（付费）

支持计划等深度技术支持需在阿里云官网订购。业务代码编写指导、定制化集成方案等需联系商务经理。

### 第三方工具对接边界

平台**仅提供方向性建议**的范围：

- ✅ 确认百炼 API 接口及服务端可用状态
- ✅ 官方 API 调用示例与 SDK 使用说明
- ✅ 核查服务端调用明细和计费记录
- ✅ 基本连通性测试建议（如 curl 测试）

**不在支持范围内**的事项：

- ❌ 第三方工具（Windsurf、Cline 等）的安装、部署、配置与日常运维
- ❌ 用户业务代码的编写与调试
- ❌ 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- ❌ 第三方工具显示的 Token 数量 / 费用预估与阿里云计费数据的差异解释

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，阿里云不对第三方工具的陈述、承诺或行为承担责任。问题经排查确认来源于非阿里云侧时，将引导联系相应服务主体。

完整售后条款见 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)。

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 / 售前咨询 | 热线 **4008013260** 或[官网售前咨询](https://smartservice.console.aliyun.com/service/pre-sales-chat) |
| 产品使用问题反馈 | [官网售后服务](https://smartservice.console.aliyun.com/service/robot-chat) |
| 千问合作协议申请 | [自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage) |

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)



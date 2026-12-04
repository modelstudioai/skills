# support

本页面汇总阿里云百炼平台的支持资源，包括常见问题解答、相关服务协议以及售后服务范围说明。开发者可在此快速定位计费、API 调用、模型使用等常见问题的解决方案，并了解平台提供的技术支持边界。

## 常见问题速查

### 计费与账户

- **模型价格**：各模型的收费单价请参见[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)。
- **账单周期**：按分钟级出账，按月结算。扣款明细可在[费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)中查看。
- **预付费服务**：部分模型支持节省计划与资源包，详见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)中的计费相关章节。
- **开通条件**：阿里云账户余额需不小于 0 元；RAM 账号需主账号授予 `AliyunBailianFullAccess` 系统策略。
- **万相会员**：万相会员与百炼 API 计费体系相互独立，万相会员权益不适用于百炼的 API 调用。

### API / SDK 调用

- **错误码查询**：API 调用返回的状态码及解决方案请参见错误码文档。
- **SDK 安装**：DashScope SDK 支持 Java 和 Python；多模态交互模型另有 Realtime API SDK。
- **参数缺失（100004）**：检查必填参数是否齐全，以及参数格式是否正确。正确的 Completion API 调用示例见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **Assistant API 限制**：当前不支持依次调用两个本地函数（function call），也不支持 memory 配置功能。变通方案是手动创建两个 Assistant API 分别处理。
- **`doc_reference_type` 不生效**：该参数仅在旧版本应用中生效。新版本应用需在应用操作页面开启"展示回答来源"开关。

### CLI 使用

- **Token Plan 未扣减**：通常是因为当前生效凭据为普通 API Key（`default` Profile）。需使用订阅 API Key 登录 `token-plan` Profile：
  ```bash
  bl auth login --config token-plan --api-key <sk-sp-Key>
  ```
- **查看当前凭据**：`bl auth status --output json`
- **切换 Profile**：`bl config use --name <profile>`
- **功能限制**：仅配置 Token Plan API Key 时，模型调用类命令可用，但控制台类命令（如 `app list`、`workspace`）需先完成控制台登录（`bl auth login --console`）。

### 模型相关

| 问题 | 要点 |
|------|------|
| 千问支持语言数 | 14 种（中、英、阿拉伯、西班牙、法、葡萄牙、德、意大利、俄、日、韩、越南、泰、印度尼西亚） |
| 图片训练 | 已支持，qwen3-vl-plus 模型支持训练微调 |
| 自定义模型上传 | 仅支持平台上已训练完成的模型进行二次训练，本地训练的模型不支持上传 |
| 训练后模型导出 | 目前不支持 |
| 结构化数据对接 | 当前不支持 MySQL/Hive 等，RDS 对接开发中 |
| qwen-plus-latest 归属 | 属于 Qwen3 系列，Qwen3.5/Qwen3.7 是独立并列系列 |
| 生成速度 | 非固定值，受服务负载和请求并发影响 |
| 限流恢复 | 取决于具体 RPS/RPM 限流值，例如 120 RPM 下约需等待 0.8 秒 |

### 降低模型幻觉

模型幻觉指 LLM 无中生有、虚构事实的现象。推荐以下缓解策略：

1. **选择更强模型**：Max > Plus > Turbo
2. **提示词工程**：限定回答范围，要求引用来源，分步引导
3. **RAG**：检索增强生成，严格限制回答在检索知识范围内
4. **插件/MCP**：将数值计算等任务交由外部工具完成
5. **参数调优**：降低 `temperature`、`top_k`、`top_p` 等随机性参数
6. **后处理验证**：用 AI 二次校验回答正确性（会增加成本和延迟）

## 相关协议

使用百炼平台前，建议阅读以下协议文件，完整列表见[相关协议](../../raw/model-user-guide/support/related-agreements.md)：

- **阿里云百炼服务协议** — 平台使用的总体条款，包含数据处理、隐私和安全条款
- **模型推理服务等级协议（SLA）** — 服务可用性承诺
- **体验功能特别说明** — 体验中心功能的补充条款
- **开源模型协议条款说明** — 开源模型的使用许可
- **三方模型服务协议和使用条款清单** — 第三方模型的独立条款

> **注意**：阿里云百炼会存储模型与应用调用时产生的数据（依据法律法规要求），但不会将用户数据用于模型训练。传输数据经 AES-256 加密。具体条款以服务协议为准。

## 售后服务范围

根据[阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，平台提供以下支持：

### 基础售后（免费）

通过官网、电话（95187 / 400）及阿里云 APP 提供 **7×24** 支持，覆盖：

- 产品功能与架构咨询
- 使用配置最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询

### 增值服务（付费）

如需业务代码编写指导、定制化集成方案等深度技术支持，需订购付费支持计划或联系商务经理。

### 第三方工具支持边界

当百炼服务与第三方工具（如 Grok Build、Windsurf、Cline、OpenClaw 等）对接时：

**平台可协助的范围：**
- 确认百炼 API 接口及服务端可用状态
- 提供官方 API 调用示例及 SDK 使用说明
- 核查服务端调用明细和计费记录
- 基本连通性测试建议（如 curl 测试）

**不在支持范围内：**
- 第三方工具的安装、部署、配置、升级及日常运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具内部 Token 统计与阿里云计费数据之间的差异解释

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，阿里云不对第三方工具的陈述、承诺或行为承担责任。经排查确认问题来源于非阿里云侧时，平台仅提供方向性建议并引导联系相应服务方。

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 | 服务热线 **4008013260** 或[官网售前咨询](https://smartservice.console.aliyun.com/service/pre-sales-chat) |
| 产品使用问题 | [官网售后服务](https://smartservice.console.aliyun.com/service/robot-chat) |
| 合作协议申请 | [大模型百炼合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage) |

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)



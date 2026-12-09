# support

本页面汇总阿里云百炼平台的服务支持体系，包括常见问题解答、相关协议与售后服务范围。开发者可在此快速定位计费、API/SDK 调用、模型训练等高频问题的解决方案，并了解技术支持的边界与联系方式。

## 服务支持概览

百炼平台的服务支持由三部分组成：[服务支持](../../raw/model-user-guide/support.md) 目录下的常见问题、相关协议和售后说明。以下按主题整理核心内容。

---

## 常见问题速查

### 计费与账户

- **模型价格**：各模型收费单价参见百炼控制台模型市场及模型调用计费文档。
- **结算方式**：后付费按分钟级出账、按月结算。部分模型支持预付费（节省计划与资源包）。
- **开通条件**：阿里云账户余额须 ≥ 0 元；需完成实名认证。使用 RAM 账号需主账号授予 `AliyunBailianFullAccess` 策略。
- **关闭服务**：开通后暂不支持关闭，可通过删除 API-Key 阻止后续调用。
- **万相会员**：与百炼 API 计费体系独立，万相会员权益不适用于百炼 API 调用。

详细问答见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

### API / SDK

| 问题 | 要点 |
|------|------|
| Completion API 报错 `100004` | 缺少必须参数或参数格式错误，检查 JSON body 中的必填字段 |
| SDK 安装 | DashScope SDK 支持 Java 和 Python；多模态交互模型参见 Realtime API |
| Assistant API function call | 不支持依次调用两个本地函数，需手动创建两个 Assistant API 分别处理 |
| Assistant API memory | 当前暂不支持 memory 配置功能 |
| `doc_reference_type` 不生效 | 仅在旧版应用中生效；新版应用需在操作页面开启"展示回答来源"开关 |

### CLI 使用

- **Token Plan 未扣减**：默认 Profile 使用普通 API Key，需切换到 `token-plan` Profile：
  ```bash
  bl auth login --config token-plan --api-key <sk-sp-Key>
  bl config use --name token-plan
  ```
- **查看当前凭据**：`bl auth status --output json`
- **功能限制**：仅配置 Token Plan API Key 时，控制台类命令（`app list`、`usage free`、`workspace`）不可用，需先完成控制台登录。

### 模型相关

- **千问系列语言支持**：14 种（中、英、阿拉伯、西班牙、法、葡萄牙、德、意大利、俄、日、韩、越南、泰、印度尼西亚）。
- **图片训练**：已支持，qwen3-vl-plus 模型支持训练微调。
- **模型导出**：训练完的开源模型目前不支持导出。
- **结构化数据对接**：MySQL/Hive 等当前不支持，RDS 对接开发中。
- **限流等待**：取决于 RPS/RPM 配额，例如 120 RPM 即每秒 2 次请求，超出后需等待至下一时间窗口。
- **qwen-plus-latest**：属于 Qwen3 系列，Qwen3.5、Qwen3.7 是独立并列系列，非 Qwen3 子版本。

### 降低模型幻觉

1. 选择更强模型（Max > Plus > Turbo）
2. 提示词工程：限定回答范围、要求引用来源、分步引导
3. [RAG 检索增强生成](../concepts/rag-retrieval.md)
4. 插件/MCP 处理数值计算等易幻觉任务
5. 降低 `temperature`、`top_k`、`top_p` 等随机性参数
6. 后处理验证（增加成本与延迟）

---

## 相关协议

百炼平台涉及的主要法律协议包括：

- 阿里云百炼服务协议
- 模型推理服务等级协议（SLA）
- 体验功能特别说明
- AOQ SDK 隐私权政策
- 开源模型协议条款说明
- 三方模型服务协议和使用条款清单

完整列表及链接见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)。

> **注意**：阿里云百炼会依据法律法规存储模型与应用调用时产生的数据，但不会将用户数据用于模型训练。传输数据经 AES-256 加密。具体条款以服务协议为准。

---

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，售后支持分为基础服务和增值服务。

### 基础服务（7×24）

通过官网、电话（95187/400）、智能在线和标准工单提供，覆盖：

- 产品功能与架构咨询
- 使用配置最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询

### 第三方工具对接的支持边界

**提供支持的方向**：
- 确认百炼 API 接口及服务端可用状态
- 官方 API 调用示例及 SDK 使用说明
- 服务端调用明细和计费记录核查
- 基本连通性测试建议（如 curl 测试）

**不提供支持的范围**：
- 第三方工具（Grok Build、Windsurf、Cline、OpenClaw 等）的安装、部署、配置与运维
- 用户业务代码编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具显示的 Token/费用统计与阿里云计费数据的差异解释
- 基于百炼原生能力之上的第三方自建业务支持

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，阿里云不对第三方工具的陈述、承诺或行为承担责任。问题经排查确认来源于非阿里云侧时，仅提供方向性建议。

### 增值服务

如需深度技术支持（业务代码编写指导、定制化集成方案等），可通过阿里云官网订购付费支持计划，或联系商务经理沟通定制方案。

---

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 | 服务热线 **4008013260** 或官网售前咨询 |
| 产品使用问题 | 官网售后服务（智能在线 / 工单） |
| 紧急故障 | 电话 **95187** |

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)



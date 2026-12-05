# support

本页汇总阿里云百炼平台的服务支持信息，包括常见问题解答、相关协议和售后服务范围。开发者可在此快速定位计费、API/SDK 使用、模型训练等常见问题的解决方案，并了解技术支持的边界与联系方式。

---

## 服务开通与账号

- **开通方式**：无需手动开通。使用阿里云主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录[百炼控制台](https://bailian.console.aliyun.com/)，满足实名认证条件后系统自动开通。
- **关闭服务**：目前不支持关闭已开通的百炼服务。如需停止调用，删除控制台中已创建的 API-Key 即可。
- **数据隔离**：通过主账号为不同子账号授予不同业务空间权限，实现数据隔离。
- **数据安全**：传输数据经 AES-256 加密；根据法规要求，平台会存储调用产生的数据，但不会用于模型训练。

详见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中"产品相关"章节。

---

## 计费要点

| 项目 | 说明 |
|------|------|
| 出账周期 | 按分钟级出账，按月结算 |
| 预付费 | 部分模型支持节省计划与资源包 |
| 账单查询 | [费用与成本控制台](https://usercenter2.aliyun.com/finance/expense-report/expense-detail) |
| 开票 | 费用与成本 → 发票管理 → 开具发票 |
| 万相会员 | 与百炼 API 计费体系独立，不适用于百炼调用 |

> **注意**：开通服务时若提示"账户可用额度小于0"，需先充值使余额 ≥ 0 元。

---

## API/SDK 常见问题

### 错误码与参数

- Completion API 报错 `100004`（参数缺失）：检查必填参数是否齐全及格式是否正确。
- 完整错误码列表参见平台错误码文档。

### SDK 安装

DashScope SDK 支持 **Java** 和 **Python**。多模态交互模型另有 Realtime API SDK。

### Assistant API 限制

- **Function Call**：不支持在一次调用中依次调用两个本地函数。变通方案：创建两个 Assistant API 分别处理。
- **Memory**：当前暂不支持 memory 配置功能。

### doc_reference_type 参数

该参数仅在旧版本应用中生效。新版本应用需在应用操作页面开启"展示回答来源"开关。

---

## CLI 使用要点

| 场景 | 操作 |
|------|------|
| 查看当前凭据 | `bl auth status --output json` |
| 切换到 Token Plan | `bl config use --name token-plan` |
| 登录 Token Plan | `bl auth login --config token-plan --api-key <sk-sp-Key>` |
| 控制台类命令 | 需先完成 `bl auth login --console` |

> **注意**：仅配置 Token Plan API Key 时，模型调用类命令可用，但控制台类命令（如 `app list`、`usage free`、`workspace`）不可用，需额外完成控制台登录。

---

## 模型相关

### 支持的训练能力

- 文本训练：支持自定义 SFT 数据集上传。
- 图片训练：qwen3-vl-plus 模型支持图片微调。
- 训练完的开源模型**不支持导出**。
- 本地自行训练的模型**不支持上传**到平台。

### 千问系列语言支持

共 14 种：中文、英文、阿拉伯语、西班牙语、法语、葡萄牙语、德语、意大利语、俄语、日语、韩语、越南语、泰语、印度尼西亚语。

### 模型版本说明

- `qwen-plus-latest` 属于 Qwen3 系列。Qwen3.5、Qwen3.7 是独立并列的模型系列，并非 Qwen3 的子版本。

### 降低模型幻觉的方法

1. 选择更高级别模型（Max > Plus > Turbo）
2. 提示词工程：限定回答范围、要求引用来源
3. [RAG 检索增强生成](../concepts/rag-retrieval-augmented-generation.md)
4. 插件/MCP 处理结构化计算
5. 降低 `temperature`、`top_k`、`top_p` 等随机性参数
6. 后处理验证（增加成本和延迟）

### 限流恢复

等待时间取决于具体限流值。例如 120 RPM 限流下，连续请求被拒后约需等待不到 1 秒即可重试。

---

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，基础售后提供 **7×24** 电话（95187/400）、智能在线和标准工单支持。

**支持范围内：**
- 百炼模型服务功能、架构咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、计费问题

**不在支持范围内：**
- 第三方工具（如 Windsurf、Cline 等）的安装、配置、运维
- 用户业务代码编写与调试
- 用户本地环境（内网、代理、VPN、防火墙）导致的连通性问题
- 第三方工具显示的 Token/费用统计与阿里云计费数据的差异解释

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，阿里云不对其陈述和行为承担责任。问题经排查确认来源于非阿里云侧时，仅提供方向性建议。

---

## 相关协议

使用前请阅读以下协议文件，详见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)：

- 阿里云百炼服务协议
- 模型推理服务等级协议（SLA）
- 体验功能特别说明
- AOQ SDK 隐私权政策
- 开源模型协议条款说明
- 三方模型服务协议和使用条款清单

---

## 联系方式

| 渠道 | 用途 |
|------|------|
| 4008013260 / [售前咨询](https://smartservice.console.aliyun.com/service/pre-sales-chat) | 业务合作 |
| [售后服务](https://smartservice.console.aliyun.com/service/robot-chat) | 产品使用问题反馈 |
| 95187 / 400 电话 | 7×24 技术支持 |

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)




# support

百炼平台的服务支持体系涵盖常见问题解答、服务协议和售后技术支持三大板块。开发者可通过本文快速定位计费、API 调用、模型训练等高频问题的解决方案，并了解售后服务的覆盖范围与边界。

---

## 服务开通与账号

- **自动开通**：使用阿里云主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录[百炼控制台](https://bailian.console.aliyun.com/)，满足实名认证条件后系统自动开通，无需手动操作。
- **RAM 授权**：RAM 用户需由主账号在 RAM 控制台授予 `AliyunBailianFullAccess` 系统策略（其他管控层权限不可用）。
- **关闭服务**：目前不支持关闭已开通的百炼服务。如需停止 API 调用，删除控制台中的 API-Key 即可。
- **余额要求**：账户可用额度须 ≥ 0 元才能成功开通。

详细问答参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

---

## 计费要点

| 项目 | 说明 |
|------|------|
| 模型调用计费 | 按分钟级出账，按月结算；具体单价见控制台模型市场 |
| 预付费 | 部分模型支持节省计划与资源包 |
| 万相会员 | 与百炼 API 计费体系独立，**不适用于**百炼 API 调用 |
| 扣款明细 | 前往「费用与成本」控制台查看 |
| 开票 | 费用与成本 → 发票管理 → 开具发票 |

> **注意**：万相会员权益不能抵扣百炼 API 费用，两套计费体系完全独立，请勿混淆。

---

## API / SDK 常见限制

以下信息整理自 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中的 API/SDK 章节：

- **DashScope SDK** 支持 Java 和 Python；多模态交互模型另有 Realtime API SDK。
- **Assistant API**：当前不支持单次调用中依次触发两个本地函数（function call），也不支持 memory 配置。变通方案是创建两个 Assistant API 分别处理。
- **`doc_reference_type` 参数**：仅在旧版应用中生效。新版应用需在应用操作页面开启「展示回答来源」开关。
- **错误码 `100004`**（参数缺失）：检查必填参数是否齐全及格式是否正确。
- **限流恢复**：等待时间取决于 RPS/RPM 配额。例如 120 RPM ≈ 2 QPS，超限后约需等待至下一个时间窗口。

---

## 模型能力与训练注意事项

### 语言与模型选择

- 千问系列支持 **14 种语言**（中、英、阿拉伯、西班牙、法、葡、德、意、俄、日、韩、越、泰、印尼）。
- `qwen-plus-latest` 属于 **Qwen3 系列**；Qwen3.5、Qwen3.7 是独立并列系列，并非 Qwen3 的子版本。

### 训练相关

- 已支持图片训练（`qwen3-vl-plus` 可微调）。
- 本地自行训练的模型**不支持上传**到百炼平台；平台内已训练完成的模型可用于二次训练。
- 训练完的开源模型**不支持导出**。
- 仅用垂直领域数据做 SFT 可能导致通用知识遗忘，建议保证数据质量、任务定义清晰、[prompt](prompt.md) 多样化。
- 超参无固定规律，需实验确定；大模型即使 loss 显示过拟合，实际效果仍可能提升，最终以人工评估为准。

### 降低幻觉的方法

1. 选择更强模型（Max > Plus > Turbo）
2. Prompt 工程：限定回答范围、要求引用来源
3. [RAG 检索增强生成](../concepts/rag-retrieval-augmented-generation.md)
4. 插件 / MCP 处理结构化计算
5. 降低 `temperature`、`top_k`、`top_p` 等随机性参数
6. 后处理验证（增加成本和延迟）

---

## CLI 与 Token Plan

- Token Plan 需使用订阅 API Key 登录 `token-plan` Profile：
  ```bash
  bl auth login --config token-plan --api-key <sk-sp-Key>
  ```
- 切换 Profile：`bl config use --name token-plan`
- 查看当前凭据：`bl auth status --output json`
- 仅配置 Token Plan API Key 时，控制台类命令（`app list`、`workspace` 等）不可用，需额外完成控制台登录。

---

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，基础售后提供 **7×24** 电话（95187 / 400）、智能在线和标准工单支持，覆盖：

**包含：**
- 百炼模型服务功能、架构咨询与最佳实践
- 百炼 API 及官方 SDK 故障诊断
- 控制台、账号、计费相关问题
- 第三方工具接入百炼时的基本连通性测试建议

**不包含：**
- 第三方工具（Windsurf、Cline、OpenClaw 等）的安装、配置、运维
- 用户业务代码编写与调试
- 用户本地环境（内网、代理、VPN、防火墙）导致的连通性问题
- 第三方工具显示的 Token 统计与阿里云计费数据之间的差异解释

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，其运行维护由用户及工具提供方负责。如需深度技术支持（业务代码指导、定制化集成），需联系商务经理沟通付费方案。

---

## 相关协议

使用前请阅读 [相关协议](../../raw/model-user-guide/support/related-agreements.md) 页面列出的法律文件，核心包括：

- 阿里云百炼服务协议（含数据处理与隐私条款）
- 模型推理服务等级协议（SLA）
- 开源模型协议条款说明
- 三方模型服务协议和使用条款清单

百炼承诺不会将用户数据用于模型训练，传输数据经 AES-256 加密。但依据法规要求，平台会存储模型与应用调用产生的数据。

---

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 / 售前 | 热线 4008013260 或官网售前咨询 |
| 产品使用问题 / 售后 | 官网售后服务工单 |

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)




# support

本页面汇总阿里云百炼平台的服务支持信息，包括常见问题解答、相关协议和售后服务范围。开发者可在此快速定位计费、API/SDK 使用、模型训练、CLI 配置等常见问题的解决方案，并了解平台的支持边界与联系方式。

---

## 服务开通与账号

- **开通方式**：无需手动开通。使用阿里云主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录[百炼控制台](https://bailian.console.aliyun.com/)，满足实名认证条件后系统自动开通。
- **关闭服务**：目前不支持关闭已开通的百炼服务。如需停止调用，删除控制台中已创建的 API-Key 即可。
- **数据隔离**：通过主账号为不同子账号授予不同的业务空间权限，各业务空间数据互不影响。
- **数据安全**：传输数据经 AES-256 加密；平台不会将用户数据用于模型训练，但会根据法规要求存储调用产生的数据。

> **注意**：RAM 账号开通时必须由主账号授予 `AliyunBailianFullAccess` 系统策略，其他管控层权限不可替代。

详见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中"产品相关"章节。

---

## 计费要点

| 项目 | 说明 |
|------|------|
| 模型调用计费 | 按分钟级出账，按月结算 |
| 预付费 | 部分模型支持节省计划与资源包 |
| 账单查询 | [费用与成本控制台](https://usercenter2.aliyun.com/finance/expense-report/expense-detail) |
| 开票 | 费用与成本控制台 → 发票管理 → 开具发票 |
| 账户余额 | 需 ≥ 0 元才能开通服务 |

> **注意**：万相会员与百炼 API 计费体系相互独立，万相会员权益不适用于百炼的 API 调用。

---

## API/SDK 常见问题

### 错误码与参数

- Completion API 报错 `100004`（参数缺失）：检查必填参数是否齐全及格式是否正确。
- 完整错误码列表参见平台错误码文档。

### SDK 安装

DashScope SDK 支持 **Java** 和 **Python**。多模态交互模型的 SDK 请参见 Realtime API 文档。

### Assistant API 限制

- **Function Call**：不支持在一次调用中依次调用两个本地函数。变通方案：创建两个 Assistant API 分别处理。
- **Memory**：当前暂不支持 memory 配置功能。

### doc_reference_type 参数

该参数仅在旧版本应用中生效。新版本应用需在应用操作页面开启"展示回答来源"开关。

详细问答参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中"API/SDK相关"章节。

---

## 模型能力与训练

### 支持的语言

千问系列模型支持 **14 种语言**：中文、英文、阿拉伯语、西班牙语、法语、葡萄牙语、德语、意大利语、俄语、日语、韩语、越南语、泰语、印度尼西亚语。

### 模型选择参考

| 模型 | 定位 |
|------|------|
| qwen-max | 顶级性能，适合复杂任务和高精度场景 |
| qwen-plus-latest | Qwen3 系列最新版本（非 Qwen3.5/3.7 子版本） |
| qwen3.5-flash | 速度与资源效率优先，费用较低 |

> **注意**：Qwen3.5、Qwen3.7 是独立模型系列，与 Qwen3 并列，并非 Qwen3 的子版本。`qwen-plus-latest` 属于 Qwen3 系列。

### 训练相关

- **图片训练**：已支持，qwen3-vl-plus 模型支持图片微调。
- **自定义模型上传**：仅支持对已在平台训练完成的模型进行二次训练，不支持上传本地训练的模型。
- **模型导出**：训练完的开源模型目前不支持导出。
- **结构化数据对接**：当前不支持 MySQL/Hive 等，RDS 对接开发中。

### SFT 最佳实践

仅使用垂直领域数据进行 SFT 可能导致通用知识遗忘。建议：
1. **任务定义清晰**：避免同一 [prompt](prompt.md) 对应模棱两可的答案
2. **数据质量高**：答案准确简洁，避免冗余
3. **数据多样性**：同一语义用多种 [prompt](prompt.md) 表达
4. **超参调优**：循环次数无固定规律，需实验确定；评估效果以人工评估为准，不应仅依赖 loss

### 降低模型幻觉

按优先级排列的策略：
1. 选择更强的模型（Max > Plus > Turbo）
2. 提示词工程（限定回答范围、分步引导）
3. RAG 检索增强生成
4. 插件/MCP 调用外部工具处理计算类任务
5. 降低 `temperature`、`top_k`、`top_p` 等随机性参数
6. 后处理验证（增加成本和延迟）

### 限流处理

等待时间取决于具体限流值（RPS/RPM）。例如 120 RPM 即每秒 2 次请求，超出后需等待约 0.8 秒。

---

## CLI 相关

| 操作 | 命令 |
|------|------|
| 查看当前凭据 | `bl auth status --output json` |
| 登录 Token Plan | `bl auth login --config token-plan --api-key <sk-sp-Key>` |
| 切换 Profile | `bl config use --name token-plan` |
| 查看全部 Profile | `bl config list` |
| 控制台登录 | `bl auth login --console` |

> **注意**：仅配置 Token Plan API Key 时，模型调用类命令可用，但控制台类命令（如 `app list`、`usage free`、`workspace`）需先完成控制台登录。Token Plan 席位管理还需阿里云 OpenAPI AK/SK 凭据。

---

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，平台提供 **7×24** 基础售后支持（电话 95187/400、智能在线、标准工单）。

### 支持范围内

- 百炼模型服务功能、架构咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费问题

### 支持范围外

- 第三方工具（如 Windsurf、Cline 等）的安装、配置、运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题
- 第三方工具显示的 Token 统计与阿里云计费数据的差异解释
- 基于百炼原生能力之上的第三方自建业务支持

对于第三方工具接入百炼的场景，平台仅提供方向性建议（如确认 API 可用状态、提供调用示例、协助核查计费记录、基本连通性测试建议），不承担第三方工具的运维责任。

---

## 相关协议

平台涉及的主要协议包括：
- 阿里云百炼服务协议
- 模型推理服务等级协议（SLA）
- 体验功能特别说明
- AOQ SDK 隐私权政策
- 开源模型协议条款说明
- 三方模型服务协议和使用条款清单

完整协议列表及链接参见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)。

---

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 / 售前咨询 | 服务热线 **4008013260** 或官网售前咨询 |
| 产品使用问题反馈 | 官网售后服务（需登录阿里云） |
| 深度技术支持（定制集成等） | 联系阿里云商务经理，订购付费增值服务 |

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)



# support

百炼平台的服务支持体系涵盖常见问题解答、相关协议与售后服务范围三大板块。开发者可通过本文快速定位计费、API 调用、模型训练等高频问题的解决方案，并了解售后支持的边界与联系方式。

## 服务支持总览

[服务支持](../../raw/model-user-guide/support.md)页面汇总了三个核心子模块：

| 模块 | 说明 |
|------|------|
| 常见问题（FAQ） | 计费、API/SDK、产品使用、模型中心、CLI 等分类问答 |
| 相关协议 | 服务协议、SLA、隐私政策、开源模型条款等法律文件 |
| 售后说明 | 基础售后与增值服务的覆盖范围及第三方工具支持边界 |

## 常见问题速查

详细内容参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。以下按场景归纳关键信息。

### 计费

- **后付费账单**：按分钟级出账，按月结算。扣款明细前往「费用与成本」控制台查看。
- **预付费**：部分模型支持节省计划与资源包，详见节省计划文档。
- **开通门槛**：阿里云账户余额须 ≥ 0 元。
- **万相会员**与百炼 API 计费体系独立，万相会员权益不适用于百炼 API 调用。

### API / SDK

- **DashScope SDK** 支持 Java 和 Python；多模态交互模型另有 Realtime API SDK。
- **错误码 `100004`**（参数缺失）：检查必填参数是否齐全、格式是否正确。完整错误码列表见错误码参考文档。
- **Assistant API 限制**：不支持在一次 function call 中依次调用两个本地函数（需拆分为两个 Assistant）；暂不支持 memory 配置。
- **`doc_reference_type` 参数**：仅在旧版应用中生效。新版应用需在应用操作页面开启「展示回答来源」开关。

> **注意**：`doc_reference_type` 的行为在新旧版本应用间存在差异。如果你使用的是新版应用，该参数设置不会生效，必须通过控制台 UI 开关控制。

### 产品与账号

- **开通方式**：无需手动开通。主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台后自动开通。RAM 账号需先由主账号在 RAM 控制台授予该系统策略。
- **关闭服务**：开通后暂不支持关闭。删除所有 API-Key 即可阻止后续调用。
- **数据隔离**：通过业务空间权限管理实现不同子账号间的数据隔离。
- **数据安全**：传输数据经 AES-256 加密；平台不会将用户数据用于模型训练，但依据法规会存储调用产生的数据。
- **体验中心历史记录**：最多保留 100 条，无时间限制；未登录状态及推理报错的对话不保存。

### 模型中心

- **千问系列语言支持**：14 种（中、英、阿拉伯、西班牙、法、葡萄牙、德、意大利、俄、日、韩、越南、泰、印度尼西亚）。
- **图片训练**：已支持，qwen3-vl-plus 可进行训练微调。
- **自定义模型上传**：仅支持平台内已训练模型的二次训练，不支持上传本地训练的模型。
- **训练后开源模型导出**：目前不支持。
- **结构化数据对接**（MySQL、Hive 等）：当前不支持，RDS 对接开发中。
- **`qwen-plus-latest`** 属于 Qwen3 系列。Qwen3.5、Qwen3.7 是独立并列的模型系列，并非 Qwen3 的子版本。

> **注意**：文档中提及的 qwen3.5-flash 与 qwen-max 选型建议来自 FAQ 原文，但 Qwen3.5 系列与 Qwen3 系列为并列关系，命名上容易混淆，请以控制台模型市场的实际标注为准。

### 降低模型幻觉

按效果从高到低的推荐手段：

1. **选择更强模型**（Max > Plus > Turbo）
2. **RAG 检索增强生成**——严格限制回答在检索知识范围内
3. **提示词工程**——添加"仅基于文档回答"等约束指令
4. **插件 / MCP**——将数值计算等任务交由外部工具完成
5. **调低随机性参数**——降低 `temperature`、`top_k`、`top_p`
6. **后处理验证**——用 AI 二次校验回答（增加成本和延迟）

### CLI

- Token Plan 需使用订阅 API Key 登录 `token-plan` Profile：
  ```bash
  bl auth login --config token-plan --api-key <sk-sp-Key>
  bl config use --name token-plan
  ```
- 查看当前凭据：`bl auth status --output json`
- 仅配置 Token Plan API Key 时，控制台类命令（`app list`、`workspace` 等）不可用，需额外完成控制台登录。

## 相关协议

[相关协议](../../raw/model-user-guide/support/related-agreements.md)页面列出了以下法律文件：

| 协议 | 要点 |
|------|------|
| 阿里云百炼服务协议 | 数据处理、隐私与安全条款 |
| 模型推理服务等级协议（SLA） | 服务可用性承诺与赔偿标准 |
| 体验功能特别说明 | 体验中心功能的使用限制 |
| AOQ SDK 隐私权政策 | SDK 端数据采集与处理规范 |
| 开源模型协议条款说明 | 各开源模型的许可证要求 |
| 三方模型服务协议和使用条款清单 | 非千问系列第三方模型的使用条款 |

开发者在集成前应确认所用模型对应的协议条款，尤其是开源模型和三方模型的许可限制。

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，支持边界如下：

### 基础售后（7×24）

通过官网、电话（95187 / 400）、智能在线和标准工单提供，覆盖：

- 百炼模型服务功能与架构咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询

### 第三方工具支持边界

**提供支持的方向**：确认百炼 API 可用状态、官方调用示例参考、服务端调用明细核查、基本连通性测试建议。

**不提供支持的范围**：
- 第三方工具（如 Windsurf、Cline 等）的安装、部署、配置与日常运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具显示的 Token 统计与阿里云计费数据之间的差异解释

简言之：**阿里云仅负责百炼平台自身**（服务端架构、API 接口、计量计费、控制台），第三方工具的运行维护由用户及工具提供方负责。如需深度技术支持（业务代码指导、定制化集成），可联系商务经理沟通付费增值服务。

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 / 售前咨询 | 服务热线 **4008013260** 或官网售前咨询入口 |
| 产品使用问题 / 售后反馈 | 官网售后服务入口提交工单 |

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)



# token plan team edition

Token Plan 团队版是面向企业或团队的 AI 模型订阅服务，通过席位（坐席）机制管理成员权限与用量。它支持多档位套餐、共享用量包以及 SSO/钉钉集成，旨在帮助团队高效分配 API Key 并监控 Credits 消耗。目前该服务仅支持华北2（北京）地域。

## 支持的模型与功能

团队版支持多种主流大模型及领域模型，涵盖文本生成、视觉理解、图片/视频生成及语音处理等能力。具体模型列表及计费规则详见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

*   **千问系列**：包括 `qwen4-max`、`qwen3.8-max`、`qwen-image-2.0` 等，支持推理、视觉理解及多模态生成。
*   **第三方模型**：支持 DeepSeek (`deepseek-v4-pro`)、月之暗面 (`kimi-k3.1-pro`)、智谱 AI (`glm-5.4`)、MiniMax 及 HappyHorse/HappyWan 视频生成模型。
*   **内置工具**：通过 Responses API 调用时自动触发联网搜索 (`web_search`)、代码解释器 (`code_interpreter`) 等工具，按 Credits 抵扣。
*   **特殊说明**：
    *   `auto` 模型不支持 `tool_choice` 和 `thinking_budget` 参数。
    *   `decision-model` 需单独接入，消耗 Credits。
    *   部分 DeepSeek 模型在夜间时段（22:00 - 次日 08:00）享有 Credits 五折优惠。

> **注意**：原 `qwen4-max-preview` 模型已下线，请求将自动路由至 `qwen4-max` 并按标准价格计费，建议开发者更新配置中的模型 ID。

## 关键参数：套餐与额度

团队版采用“席位 + 共享用量包”的混合计费模式。每个席位绑定一个成员和一个独立的 API Key，不可共享。详细定价见 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

| 类型 | 规格 | 月度额度 (Credits) | 适用场景 |
| :--- | :--- | :--- | :--- |
| **标准坐席** | ¥150/坐席/月 | 25,000 | 轻度使用 |
| **高级坐席** | ¥550/坐席/月 | 100,000 | 日常高频编程/办公 |
| **尊享坐席** | ¥1,298/坐席/月 | 250,000 | 重度核心开发 |
| **共享用量包** | ¥5,000/个 | 625,000 | 跨坐席弹性补充，有效期1个月 |

*   **额度隔离**：各坐席月度 Credits 独立计量，不跨坐席共享。
*   **抵扣顺序**：优先扣除坐席自身额度，不足部分从共享用量包抵扣。
*   **升级折算**：加购或升级席位时，费用和新增额度均按剩余订阅时长折算。

## 使用方式：团队管理与接入

管理员需在 Token Plan 控制台进行组织设置、成员管理及席位分配。操作流程参考 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 1. 身份认证与加入
*   **阿里云账号**：主账号或 RAM 子账号可直接登录控制台管理。RAM 子账号需先由主账号授权。
*   **SSO/钉钉集成**：支持 SAML 2.0 标准协议对接企业 IdP，或直接接入钉钉。配置后，成员通过管理平台地址登录即可自动加入组织。
    *   *前提条件*：若组织内已有成员，编辑 SSO 配置前需先移除所有成员。

### 2. 席位分配与 API Key 获取
*   **手动添加**：管理员在控制台添加成员（用户名仅限英文、数字、下划线），分配席位后系统自动生成 API Key 和 Base URL。
*   **自动加入**：通过 SSO 或钉钉登录的成员，管理员可在后台为其分配席位。
*   **重置密钥**：若需更换成员的 API Key，管理员可在“成员管理”中执行重置操作，原 Key 立即失效。

### 3. 用量控制
*   **共享额度上限**：所有者和管理员可为特定成员设置共享用量包的消耗上限，防止个别成员过度占用资源。该设置每 24 小时仅可修改一次。
*   **监控分析**：通过“团队用量分析”页面查看各坐席总额度、已用比例及成员明细。

## 限制和注意事项

*   **地域限制**：目前仅支持**华北2（北京）**地域。海外调用需自行确认合规性。
*   **退订规则**：
    *   已有用量消耗的坐席**不可退订**。
    *   退订后 API Key 变为不可用；重新购买成功后，原 API Key 恢复可用。
    *   退款原路返回，预计 1-3 个工作日到账。
*   **席位回收逻辑**：
    *   若成员**未使用** Credits，移出组织后席位回到资源池，可重新分配。
    *   若成员**已使用** Credits，移出后席位**不会**回到资源池，无法再分配给其他成员。
*   **版本共存**：团队版与个人版可同时持有，各自独立计费，互不影响。
*   **降配限制**：团队版不支持直接降配。如需更低档位，需等待当前订阅到期后重新订阅。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)



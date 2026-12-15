# token plan team edition

Token Plan 团队版是面向企业或团队协作场景的 AI 模型订阅服务，支持多坐席管理、独立 API Key 分配及共享用量包机制。该版本目前仅支持华北2（北京）地域，提供标准、高级、尊享三种坐席档位，并兼容千问、DeepSeek、月之暗面等主流大模型。开发者可通过控制台进行成员管理、席位分配及用量监控，实现精细化的成本控制与权限隔离。

## 支持的模型与功能

团队版支持多种模态的大模型调用，涵盖文本生成、视觉理解、图片生成、视频生成及语音处理等领域。具体模型列表如下：

*   **千问系列**：包括 `qwen4-max`、`qwen3.8-max/flash`、`qwen-image-2.0/3.0-pro`（图片）、`qwen-audio-3.0-*`（语音）等。其中 `auto` 模型可智能匹配底层模型以平衡效果与成本。
*   **第三方模型**：支持 DeepSeek (`deepseek-v4-pro/flash`)、月之暗面 (`kimi-k3.1-pro/k2.x`)、智谱 AI (`glm-5.x`)、MiniMax (`MiniMax-M2.5`) 以及 HappyHorse/HappyWan 视频生成模型。
*   **领域模型**：支持 `decision-model`，需单独接入决策模型流程。
*   **内置工具**：通过 Responses API 调用时，自动支持联网搜索 (`web_search`)、代码解释器 (`code_interpreter`)、网页抓取 (`web_extractor`) 等能力，按 Credits 抵扣 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

> **注意**：
> *   `qwen4-max-preview` 已下线，原 ID 请求将自动路由至 `qwen4-max`，但不再享受预览期折扣，建议更新配置中的模型 ID。
> *   `auto` 模型不支持 `tool_choice` 和 `thinking_budget` 相关参数。
> *   部分 DeepSeek 模型在夜间时段（22:00 - 次日 08:00）享有 Credits 消耗五折优惠。

## 关键参数与计费规则

团队版采用“坐席 + 共享用量包”的混合计费模式，核心参数如下：

### 坐席类型与额度
每个坐席绑定一个成员和一个独立的 API Key，月度 Credits 独立计量，不跨坐席共享。

| 坐席类型 | 价格 (CNY/月) | 月度额度 (Credits) | 适用场景 |
| :--- | :--- | :--- | :--- |
| 标准坐席 | ¥150 | 25,000 | 轻度使用 |
| 高级坐席 | ¥550 | 100,000 | 日常高频编程/办公 |
| 尊享坐席 | ¥1,298 | 250,000 | 重度依赖/核心开发 |

### 共享用量包
用于补充个别坐席超出套餐额度的用量，有效期为 1 个月，到期未用清零。
*   **价格**：¥5,000/个
*   **额度**：625,000 Credits/个
*   **控制策略**：管理员可为单个成员设置共享用量包的额度上限，默认不限制 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 使用方式与管理

### 访问入口与角色权限
*   **主账号/RAM 用户**：登录 Token Plan 控制台，在“我的订阅”页面进入团队版卡片进行管理。RAM 子账号使用前需由主账号完成授权。
*   **SSO/钉钉成员**：通过管理员分发的管理平台地址登录，自动加入组织。
*   **角色权限**：
    *   **所有者/管理员**：拥有添加/移除成员、分配/回收席位、修改角色、设置共享额度上限及查看全量用量的权限。
    *   **成员**：仅能使用分配的 API Key 调用模型，无法查看团队整体订阅信息 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 席位与成员操作
1.  **添加成员**：支持手动添加（仅 API 调用）或通过 SSO/钉钉自动加入。手动添加时需填写用户名（英文字母、数字、下划线）。
2.  **分配席位**：在成员管理中为目标成员选择席位版本，系统自动生成 API Key 和 Base URL。
3.  **重置 API Key**：若密钥泄露或需更换，可在成员列表中点击“重置”，原 Key 立即失效。
4.  **移出成员**：
    *   若成员**未使用** Credits，移出后席位回到资源池，可重新分配。
    *   若成员**已使用** Credits，移出后席位**不会**回到资源池，无法再分配给其他成员 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

### 身份认证集成
*   **SAML 2.0**：需配置 SP Entity ID、ACS URL 及证书，并与企业 IdP 同步信息。注意：组织内有成员时无法编辑 SSO 配置，需先清空成员。
*   **钉钉**：需创建企业内部应用，获取 Client ID/Secret，配置回调域名 `https://account-enterprise.bailian.aliyunportal.com/api/v1/auth/dingtalk/callback`，并开通通讯录读权限。

## 限制和注意事项

*   **地域限制**：目前仅支持**华北2（北京）**地域。海外调用需自行确认符合当地法律法规。
*   **退订规则**：已有用量消耗的坐席不可退订。退款原路返回，预计 1-3 个工作日到账。退订后 API Key 失效，重新购买成功后原 Key 恢复可用。
*   **升降配限制**：团队版不支持降配。如需更低档位，需等待当前订阅到期后重新订阅。升级坐席按剩余时长补缴差价，新增额度按比例折算发放。
*   **续费影响**：续费不增加当前订阅周期的剩余额度，仅延长服务时间。
*   **并发持有**：团队版与个人版可同时持有，各自独立计费，互不影响。

## 来源文档

- [团队版](../../raw/token-plan-user-guide/token-plan-team-edition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-edition)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-overview)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-team-management)



# support

阿里云百炼平台提供涵盖计费、API 调用、模型训练及合规备案的全方位技术支持体系。开发者可通过控制台自助解决常见问题，或依据售后服务范围获取官方咨询与故障诊断支持。本文汇总了核心支持资源、关键限制条件及联系渠道，旨在帮助开发者高效排查问题并合规使用服务。

## 1. 支持资源与联系方式

百炼平台的服务支持入口主要包含常见问题解答（FAQ）、相关协议文档以及售后说明 [服务支持](../../raw/model-user-guide/support.md)。

*   **自助查询**：优先查阅 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)，其中涵盖了从账号开通到模型微调的具体技术细节。
*   **人工支持**：
    *   **售前/业务合作**：拨打阿里云服务热线 `4008013260` 或通过官网“售前咨询”入口沟通。
    *   **售后/技术反馈**：登录阿里云官网，通过“售后服务”机器人或提交工单进行反馈。
*   **服务等级**：提供 7×24 小时的电话、智能在线及标准工单支持，具体权益参照阿里云客户服务标准 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)。

## 2. 计费与账户管理

### 计费模式
*   **结算周期**：后付费账单按分钟级出账，按月结算。
*   **预付费服务**：部分模型支持节省计划与资源包，需单独购买。
*   **价格查询**：模型单价请在百炼控制台“模型市场”查看，部署与训练费用详见相关计费文档。
*   **开票流程**：在费用与成本控制台的“发票管理”页面申请开具发票。

### 账户权限
*   **开通服务**：无需手动点击开通按钮。使用主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台，完成实名认证后系统自动开通。
*   **余额要求**：账户可用额度必须大于等于 0，否则无法成功调用服务。
*   **关闭服务**：百炼服务一旦开通暂不支持直接关闭。若需停止 API 调用，请在控制台删除已创建的 API-Key。

> **注意**：万相会员权益与阿里云百炼计费体系相互独立，万相会员不支持百炼 API 调用。

## 3. API 调用与 SDK 开发

### 常见报错与调试
*   **参数缺失 (Error 100004)**：检查必填参数是否遗漏或格式错误。确保 `Content-Type` 为 `application/json`，且 `Authorization` Header 正确携带 Bearer Token。
*   **错误码查询**：所有 API 状态码及解决方案请参见官方错误码文档。
*   **SDK 安装**：DashScope SDK 支持 Java 和 Python。[多模态交互](../concepts/multimodal-interaction.md)模型需参考 Realtime API 文档。

### 功能限制
*   **Assistant API**：
    *   目前不支持在一次调用中依次执行两个本地函数，建议创建多个 Assistant 实例分别处理。
    *   当前版本暂不支持 Memory 配置功能。
*   **CLI 工具鉴权**：
    *   默认 Profile 使用普通 API Key，不扣减 Token Plan。
    *   若需使用 Token Plan，必须通过 `bl auth login --config token-plan` 切换至订阅制 Profile。
    *   仅配置 Token Plan API Key 时，控制台管理类命令（如 `app list`）不可用，需额外完成控制台登录或使用 AK/SK。

### 应用配置生效逻辑
*   **doc_reference_type 参数**：该参数仅在旧版本应用中生效。在新版本应用中，需在应用操作页面开启“展示回答来源”开关，否则参数设置无效。

## 4. 模型能力与训练支持

### 模型选择与性能
*   **千问系列语言支持**：支持中文、英文、阿拉伯语等 14 种语言。
*   **版本对应关系**：`qwen-plus-latest` 属于 Qwen3 系列最新版本，而非 Qwen3.5 或 Qwen3.7 的子版本。Qwen3.5/3.7 为独立并列系列。
*   **生成速度**：非固定值，受服务负载及用户并发请求影响。
*   **限流等待**：触发限流后，等待时间取决于 RPS/RPM 阈值。例如 120 RPM 限流下，连续快速请求被拒后需等待约 0.8 秒重试。

### 训练与微调
*   **数据隔离**：不同业务空间的数据互不影响，可通过 RAM 权限实现隔离。
*   **图片训练**：`qwen3-vl-plus` 等模型支持图片训练微调。
*   **自定义模型上传**：仅支持上传已在百炼平台训练完成的模型进行二次训练，不支持上传本地自训模型。
*   **导出限制**：训练后的开源模型目前不支持导出。
*   **幻觉抑制最佳实践**：
    1.  选用更高阶模型（Max > Plus > Turbo）。
    2.  优化 Prompt，明确约束回答范围（如“仅基于文档回答”）。
    3.  结合 RAG 检索增强，严格限制知识边界。
    4.  降低 `temperature`、`top_p` 等随机性参数。
    5.  引入插件/MCP 处理结构化数据计算，避免模型直接运算产生幻觉。

> **注意**：大模型服务平台百炼生成的文本不支持添加隐式标识。此外，虽然阿里云承诺不将用户数据用于模型训练，但根据法律法规要求，会存储模型与应用调用产生的数据，具体条款见《阿里云百炼服务协议》。

## 5. 合规与协议

在使用百炼服务前，请务必阅读并遵守以下法律文件 [相关协议](../../raw/model-user-guide/support/related-agreements.md)：

*   **基础协议**：《阿里云百炼服务协议》、《阿里云百炼模型推理服务等级协议（SLA）》。
*   **特定场景**：《阿里云百炼体验功能特别说明》、《阿里云百炼 AOQ SDK 隐私权政策》。
*   **模型相关**：《开源模型协议条款说明》、《三方模型服务协议和使用条款清单》。

若产品需上架微信小程序等应用商店，需通过“大模型百炼合作协议备案自助申请助手”提交申请以获取备案号和合作协议。

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)



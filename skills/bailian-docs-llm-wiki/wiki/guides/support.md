# support

阿里云百炼平台提供涵盖模型服务、API 调用及控制台使用的全方位技术支持，包括 7×24 小时的基础售后咨询与付费增值服务。开发者可通过官方渠道获取故障诊断、最佳实践指导及合规协议说明，但需注意平台对第三方工具集成及非阿里云侧问题的支持边界。

## 售后服务范围与支持方式

阿里云百炼为购买服务期限内的用户提供基础售后支持，渠道包括官网、电话（95187、400）及智能在线工单。支持内容主要覆盖产品功能咨询、架构建议、API/SDK 故障诊断、控制台问题以及账号财务相关事务 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)。

对于更深度的需求，如业务代码编写指导或定制化集成方案，用户需联系商务经理沟通付费增值服务。此外，平台提供了详细的法律与服务协议，包括《阿里云百炼服务协议》、SLA 及开源模型条款等，用户在使用前应仔细阅读 [相关协议](../../raw/model-user-guide/support/related-agreements.md)。

> **注意**：针对外部第三方工具（如 AI 编程助手、其他云厂商服务等），阿里云仅提供方向性建议（如 API 可用性确认、连通性测试），不负责其安装配置、内部逻辑排查或与阿里云计费数据差异的解释。若问题根源在于用户本地环境或非阿里云侧服务，平台将引导用户联系相应服务主体。

## 常见问题解答 (FAQ)

### 计费与账户
*   **开通与关闭**：使用主账号或有权限的 RAM 账号登录控制台即自动开通服务，无需手动点击。服务开通后暂不支持关闭，如需停止调用，可删除 API-Key [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
*   **账单查询**：后付费按分钟出账、按月结算。扣款明细可在“费用与成本”控制台查看，发票申请通过“发票管理”页面进行。
*   **万相会员**：万相会员权益独立于百炼 API 计费体系，不支持用于百炼 API 调用。

### API 与 SDK 使用
*   **参数错误**：若 Completion API 报错 `100004`，通常因缺少必须参数或格式错误。请检查 `RequestId`、`AppId`、`Prompt` 等字段是否正确传入。
*   **Assistant API 限制**：目前不支持在一次调用中依次执行两个本地函数，也不支持 memory 配置功能。
*   **文档引用参数**：`doc_reference_type` 仅在旧版本应用中生效；新版本应用需在控制台开启“展示回答来源”开关。
*   **CLI 鉴权**：使用 CLI 时，若希望消耗 Token Plan 额度，需确保当前生效的 Profile 为订阅制的 `token-plan`，而非默认的普通 API Key。部分控制台类命令仍需额外的 AK/SK 凭据。

### 模型能力与训练
*   **多语言支持**：千问系列模型支持中文、英文、日语、韩语等 14 种语言。
*   **微调与部署**：支持图片训练（如 qwen3-vl-plus）。训练完成的开源模型目前不支持导出。自定义模型上传仅支持平台内已训练完成的模型二次训练，不支持本地模型直接上传。
*   **幻觉处理**：模型幻觉指无依据的自信断言。降低幻觉的方法包括选用更强模型（Max > Plus > Turbo）、优化 Prompt、使用 RAG 技术、调整温度参数（temperature/top_p）以及引入后处理验证机制。
*   **限流等待**：触发限流后的等待时间取决于具体的 RPM/RPS 限制值，例如 120 RPM 意味着每秒约 2 次请求，超限后需等待相应秒数恢复。

## 关键注意事项

1.  **数据隐私与安全**：阿里云严格保护用户数据，绝不用于模型训练，传输过程采用 AES-256 加密。但根据法规要求，平台会存储模型与应用调用产生的数据 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
2.  **历史对话保留**：控制台体验中心最多保留 1000 条历史记录，不设时间限制。未登录状态及推理报错时的对话不会被保存。
3.  **隐式标识**：百炼生成的文本目前不支持添加隐式标识。
4.  **移动端访问**：百炼暂无官方独立手机 App，主要通过 Web 控制台访问。

## 来源文档

- [相关协议](../../raw/model-user-guide/support/related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/after-sales-service-scope)
- [服务支持](../../raw/model-user-guide/support.md) · [官网](https://help.aliyun.com/zh/model-studio/support)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio)



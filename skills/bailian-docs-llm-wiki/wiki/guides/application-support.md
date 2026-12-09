# application support

百炼平台的应用支持体系涵盖常见问题解答、售后服务范围和相关协议三个方面。开发者在使用 Agent 应用、知识库（RAG）、自定义插件等功能时遇到的问题，可通过官方 FAQ、工单系统或电话咨询获取帮助。本文汇总了关键技术要点和服务边界，便于开发者快速定位问题。

## 支持的插件与功能

百炼应用中心目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

**自定义插件**方面：
- 自定义插件服务本身暂不收费，但涉及 [prompt](prompt.md) 优化、应用调用及测试窗测试时会产生费用。
- 自定义 API 插件遵循协议传给大模型进行理解；函数类插件由大模型学习传入参数并返回完整结果。
- **不支持自定义 header 透传**，仅支持 `authorization`。

**模型接入限制**：不支持 Chat Completions API 的模型无法直接接入基于该接口的 Agent 工具。

## 关键参数与配置

### 流式输出

应用回复默认为全量模式。如需增量式流式输出，需同时设置两个参数：

```python
stream=True              # 启用流式输出
incremental_output=True  # 增量式流式输出
```

### RAG 检索行为

多知识库检索采用**并行**方式，根据每个知识库的用户配置分别检索，再按得分选取 topN 结果。

### 数据上传注意事项

| 场景 | 说明 |
|------|------|
| PDF 文件后缀 | 必须为小写 `.pdf`，否则报错 140010 |
| 文档数量上限 | 每个业务空间最多 10 万个文档，超出需提交工单申请扩容 |
| MD5 参数 | 上传接口必填，用于验证文件完整性 |
| 结构化数据空行 | 遇到空行后停止识别后续数据；首行为空则视为空文件 |

> **注意**：结构化数据导入时，空行会导致后续数据被截断丢弃，这是产品策略而非 bug。导入前务必清理表格中的空行。

## 售后支持范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后提供 7×24 小时支持（电话 95187/400、智能在线、标准工单），覆盖以下范围：

**包含：**
- 百炼模型服务功能、架构咨询及最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询
- 第三方工具接入百炼时的方向性建议（API 可用状态确认、调用示例参考、连通性测试建议等）

**不包含：**
- 第三方工具（如 Windsurf、Cline 等）的安装、部署、配置及日常运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具内部 Token 统计与阿里云计费数据的差异解释

如需深度技术支持（业务代码指导、定制化集成方案），可联系商务经理沟通付费增值服务。

## 合规备案与协议

应用上架到应用市场或小程序平台前，需完成合规备案并申请合作协议。具体流程参见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 中列出的法律条款，包括：

- **阿里云百炼服务协议** — 平台使用的基础服务条款
- **体验功能特别说明** — 试用/公测功能的额外约束
- **开源模型协议条款** — 使用开源模型时需遵守的许可要求

备案可通过阿里云控制台的「大模型百炼合作协议备案自助申请助手」提交，审核进度在审核列表中查看。

## 问题反馈渠道

当 RAG 应用回复不准确或遇到其他技术问题时：
1. 点击模型回复下方的**问题反馈按钮**，勾选问题类型并提交
2. **复制 RequestId**，通过阿里云工单提交，便于后端定位

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)



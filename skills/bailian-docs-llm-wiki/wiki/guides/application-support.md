# application support

百炼平台的应用支持体系涵盖常见问题解答、售后服务范围说明和相关协议三大板块。开发者在使用 Agent 应用、知识库（RAG）、插件及数据管理等功能时，可通过本文快速定位常见问题的解决方案，并了解售后支持的边界与合规要求。

---

## 支持的功能与插件

百炼应用中心目前提供以下六款官方插件：

| 插件名称 | 说明 |
|---------|------|
| Python 代码解释器 | 执行 Python 代码片段 |
| 计算器 | 数学运算 |
| 图片生成 | 文生图能力 |
| 夸克搜索 | 联网搜索 |
| 生成二维码 | 文本转二维码 |
| GitHub 搜索 | 检索 GitHub 仓库/代码 |

部分插件需提交申请通过后方可使用。自定义插件服务本身暂不收费，但配置智能体 API 时涉及的 [prompt](prompt.md) 优化、应用调用及测试窗测试会产生费用。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

### RAG 知识检索增强

- **检索方式**：多知识库并行检索，按各知识库的用户配置独立检索后，根据得分选取 topN 结果。
- **适用领域**：问答系统、对话系统、文本摘要、知识图谱构建与推理、客户服务、智能搜索与推荐等。
- **回复不准确时的反馈途径**：点击模型回复下方的问题反馈按钮提交，或复制 `RequestId` 通过阿里云工单反馈。

---

## 关键参数与使用方式

### 流式增量输出

默认情况下应用每次返回全量内容。如需增量式[流式输出](../concepts/streaming-output.md)，设置以下参数：

```python
stream = True              # 启用流式输出
incremental_output = True  # 增量式流式输出（仅返回新增部分）
```

### 自定义插件 Header 透传

调用自定义插件时，**不支持自定义 header 透传**，仅支持 `authorization` header。如果业务场景需要传递额外鉴权信息，需在插件服务端自行处理。

### Markdown 渲染

大模型输出中的 `**xxxxx**` 是 Markdown 加粗语法标识，需在前端渲染时解析 Markdown 语法并做对应展示，平台侧不做自动转换。

### 文件上传注意事项

- PDF 文件后缀必须为**小写** `pdf`，否则触发错误码 `140010`。
- 上传接口的 `MD5` 参数用于校验文件完整性，为必填项。
- 结构化数据导入时，表格中若存在空行，空行之后的数据将不被识别；首行为空则视为空文件。

---

## 限制与配额

| 限制项 | 默认值 | 扩容方式 |
|-------|--------|---------|
| 单业务空间文档数上限 | 10 万 | 提交阿里云工单申请 |
| 上传文件格式 | pdf / doc / docx | — |
| 自定义 Header 透传 | 仅 authorization | 不支持扩展 |

---

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后提供 7×24 电话咨询（95187 / 400）、智能在线和标准工单支持，覆盖以下范围：

**支持范围内：**
- 百炼模型服务功能、架构咨询与最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询
- 确认 API 接口及服务端可用状态
- 基本连通性测试建议（如 curl 测试服务地址可达性）

**明确不在支持范围内：**
- 第三方工具（如 Windsurf、Cline 等）的安装、部署、配置与运维
- 用户业务代码的编写、调试与实现
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具显示的 Token 数量/费用预估与阿里云计费数据的差异解释
- 基于百炼原生能力之上的第三方自建业务支持

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，阿里云不对第三方工具的陈述、承诺或行为承担责任。问题经排查确认来源于非阿里云侧时，仅提供方向性建议并引导联系相应服务方。如需深度技术支持（业务代码指导、定制化集成方案），需联系商务经理沟通付费增值服务。

---

## 合规备案与协议

应用上架到应用市场或小程序平台前，需完成合规备案：

1. 参考应用合规备案指南进行备案。
2. 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型的合作协议，提交后可在审核列表查看进度。

相关协议文档汇总见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)，包括：

- 阿里云百炼服务协议
- 阿里云百炼体验功能特别说明
- 开源模型协议条款说明

> **注意**：[服务支持](../../raw/application-user-guide/application-support.md) 页面作为入口索引，实际技术细节分散在各子文档中。开发过程中遇到问题建议优先查阅 FAQ 文档，再通过工单渠道获取人工支持。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)




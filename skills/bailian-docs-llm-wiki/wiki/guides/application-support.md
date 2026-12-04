# application [support](support.md)

本页面汇总阿里云百炼平台应用开发过程中的常见支持资源，包括 Agent 应用与知识库的常见问题、平台相关协议以及售后服务范围。开发者可据此快速定位问题排查方向、了解平台能力边界及获取技术支持的途径。

## 常见问题速查

### 插件与 API

百炼目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索（部分需申请开通）。自定义插件服务本身暂不收费，但涉及 prompt 优化、应用调用及测试窗测试时会产生费用。

关键限制：
- **自定义 Header 不支持透传**，仅支持 `authorization` 字段。
- Assistant API 会遵循协议将自定义 API 插件参数传给大模型进行理解；对于函数，大模型会学习传入的参数信息并返回完整结果。

更多细节参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

### RAG 检索增强

- 多知识库检索为**并行**执行，根据各知识库配置分别检索后按得分选取 topN。
- 回复不准确时，可通过回复下方的问题反馈按钮提交，或复制 RequestId 通过工单反馈。

### 流式输出配置

如需增量式流式输出（避免每次全量重复），设置：

```python
stream = True              # 启用流式输出
incremental_output = True  # 增量式流式输出
```

### 数据管理注意事项

| 场景 | 说明 |
|------|------|
| 文件上传报错 140010 | PDF 文件后缀必须为小写 `.pdf` |
| 业务空间文档上限 | 默认 10 万个，超出需提交工单申请扩容 |
| MD5 参数 | 用于验证上传文件完整性，必填 |
| 结构化数据导入缺失 | 表格中存在空行会导致后续数据不被识别 |

详细问答列表见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

## 相关协议

使用百炼平台前请确认以下协议条款：

- **阿里云百炼服务协议** — 平台基础服务条款
- **阿里云百炼体验功能特别说明** — 体验/公测功能的额外约束
- **开源模型协议条款说明** — 开源模型的许可与使用限制

完整链接见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

> **注意**：应用上架到应用市场或小程序平台时，需完成合规备案并申请通义千问系列模型合作协议，可通过百炼合作协议备案自助申请助手提交。

## 售后服务范围

### 基础支持（免费）

在服务期限内提供 7×24 小时支持（电话 95187/400、智能在线、标准工单），覆盖：

- 模型服务与产品功能咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、计费问题

### 第三方工具对接边界

当百炼服务与外部第三方工具（如 Windsurf、Cline 等）集成时：

**平台提供支持的范围：**
- 确认百炼 API 接口及服务端可用状态
- 官方 API 调用示例及 SDK 使用说明
- 服务端调用明细和计费记录核查
- 基本连通性测试建议（如 curl 测试）

**不在支持范围内：**
- 第三方工具的安装、部署、配置及日常运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题
- 第三方工具显示的 Token/费用统计与阿里云计费数据的差异解释

如需深度技术支持（业务代码指导、定制化集成方案），建议联系商务经理沟通付费增值服务。完整说明见 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)



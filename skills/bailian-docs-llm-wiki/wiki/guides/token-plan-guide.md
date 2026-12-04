# token plan guide

Token Plan 是百炼平台提供的 Token 用量套餐方案，用于管理和规划模型调用的 Token 消耗。本指南汇总了 Token Plan 的核心概念、使用方式及相关约束，帮助开发者快速了解并接入 Token Plan 体系。

## 概述与核心功能

Token Plan 为用户提供了一套结构化的 Token 额度管理机制。根据 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) 文档的目录结构，Token Plan 体系包含以下核心模块：

- **Token Plan 概览**：介绍 Token Plan 的基本概念、适用场景及支持的模型范围。
- **用量与额度**：说明 Token 消耗的计量方式、额度分配规则及用量查询方法。
- **权限与使用规范**：定义不同角色的访问权限和调用行为约束。
- **常见问题（FAQ）**：汇总开发者在使用过程中的高频疑问与解答。

## 关键参数与使用方式

开发者在接入 Token Plan 时，需关注以下要点：

1. **额度管理**：了解当前套餐的 Token 总额度、已用量及剩余额度，合理规划调用频次。
2. **权限配置**：根据团队角色分配相应的 API 调用权限，确保符合使用规范。
3. **用量监控**：定期检查 Token 消耗趋势，避免超额导致服务中断。

具体的参数配置和接口调用细节，请参阅 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) 中各子文档的详细说明。

## 限制和注意事项

- Token Plan 的额度和权限受套餐等级约束，超出额度后可能触发限流或拒绝服务。
- 使用前务必确认账号已完成必要的权限授权，避免因权限不足导致调用失败。
- 不同模型对 Token 的计算方式可能存在差异，请以实际计费规则为准。

> **注意**：原始文档为目录索引页，各子模块（概览、用量与额度、权限与使用规范、FAQ）的具体内容需分别查阅对应子文档。建议开发者按照 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) 中的链接顺序依次阅读，以获得完整的使用指引。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)



# coding plan guide

Coding Plan 是百炼平台面向编程场景的订阅计划。当前文档对应的是旧版 Coding Plan，新版用户请参考最新文档。本文汇总旧版 Coding Plan 的核心信息、使用方式与注意事项，帮助开发者快速了解该计划的适用范围与限制。

## 概述

根据 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 的目录结构，旧版 Coding Plan 主要包含两部分内容：

- **Coding Plan 概述**：介绍计划的基本定义、适用模型与计费方式
- **常见问题（FAQ）**：汇总使用过程中常见的疑问与解答

> **注意**：本文档标注为"旧版"，意味着平台可能已推出新版 Coding Plan。开发者在接入前应确认当前可用的计划版本，避免基于过时信息进行开发。

## 支持的模型与功能

旧版 Coding Plan 的具体支持模型列表及功能范围，请参阅原始文档中的 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 子页面。该页面详细说明了：

- 计划覆盖的模型范围
- 各模型的调用配额与计费规则
- 编程场景下的功能特性

## 关键参数与使用方式

开发者在使用 Coding Plan 时，需关注以下要点：

1. **计划绑定**：确认 API Key 或工作空间已正确关联 Coding Plan 订阅
2. **模型选择**：在 API 请求中指定计划支持的模型标识
3. **配额管理**：关注 Token 用量与计划额度的消耗情况

具体的参数配置与调用示例，请参考 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 中链接的详细文档。

## 限制与注意事项

- **版本时效性**：当前文档为旧版，部分接口或计费规则可能已变更，请以平台最新公告为准
- **配额限制**：Coding Plan 通常有 Token 总量或调用频次上限，超出后可能降级为按量计费或拒绝请求
- **模型兼容性**：并非所有百炼平台模型都纳入 Coding Plan 覆盖范围，调用前需确认目标模型是否在计划内

## 常见问题

使用过程中遇到的典型问题（如计费异常、配额查询、模型不可用等），可查阅原始文档中的 [常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 页面获取解答。

> **注意**：由于原始文档仅提供了目录索引，具体的模型列表、参数细节和 FAQ 内容需进入对应子页面查看。建议开发者直接访问上述链接获取完整信息。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md)



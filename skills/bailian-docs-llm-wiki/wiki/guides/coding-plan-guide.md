# coding plan guide

Coding Plan 是百炼平台面向编程场景的订阅计划。当前文档对应的是旧版 Coding Plan，主要包含概述和常见问题两部分内容。开发者在使用前应确认所参考的版本是否仍适用于当前产品形态。

## 支持的模型与功能

根据 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 的目录结构，该计划的核心说明位于「Coding Plan概述」子页面中。原始文档本身未列出具体支持的模型清单或功能矩阵，建议直接查阅概述页获取完整的模型支持范围和能力说明。

## 关键参数

原始文档为索引页，未直接暴露计费参数、Token 配额、并发限制等具体数值。相关参数需参考 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 下链接的概述子文档。

## 使用方式

1. 进入百炼控制台，找到 Coding Plan 相关入口。
2. 按照概述页中的订阅流程完成开通。
3. 在 API 调用时指定对应的模型标识，即可使用 Coding Plan 覆盖的额度。

具体接入步骤和代码示例以概述子页面为准。

## 限制和注意事项

- **版本状态**：该文档明确标注为「旧版」。如果你正在对接新版 Coding Plan，请以新版文档为准，避免按旧版参数配置导致计费或调用异常。
- **信息完整性**：当前索引页仅包含两个子链接（概述、常见问题），未提供独立的限制说明章节。遇到配额、速率、地域等问题时，优先查阅常见问题页。

> **注意**：本文档标题带有"旧版"标记，可能存在与当前线上版本不一致的信息。在依据 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 进行开发前，务必核实是否有更新版本的文档发布。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md)



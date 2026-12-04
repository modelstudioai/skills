# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互世界生成与推演模型的 API 入口。当前该分类下收录了 HappyOyster 系列模型的 Open API，按交互模式划分为 Adventure、Directing 和 Acting 三套接口。本页作为导航与总览，具体的请求参数、响应结构与示例代码以各子 API 参考文档为准。

## 支持的模型与功能

根据 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 的目录结构，世界模型 API 目前包含以下模型系列与接口：

| 模型系列 | 接口 | 状态 | 参考文档路径 |
| --- | --- | --- | --- |
| HappyOyster | Adventure Open API | 可用 | `world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md` |
| HappyOyster | Directing Open API | 可用 | `world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md` |
| HappyOyster | Acting Open API | 邀测中 | `world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md` |

三套接口面向不同的交互范式：Adventure 侧重探索式交互，Directing 侧重指令/导演式控制，Acting 侧重角色行为驱动。选型时请先确认业务所需的交互方式，再进入对应子文档。

> **注意**：[世界模型](../../raw/model-api-reference/world-model-api-reference.md) 原文为目录索引页，仅给出接口名称与文档链接，未描述各接口的能力边界与适用场景。上文中关于交互范式的说明为基于接口命名的归纳，实际语义请以子 API 参考文档为准。

## 关键参数

原始索引文档未列出任何请求参数、响应字段或模型 ID。开发对接时，请在对应子文档中确认以下信息：

- 模型标识（`model` 取值）与是否支持多版本；
- 鉴权方式与调用端点（同步 / 异步、是否需轮询任务状态）；
- 输入内容格式（文本、图像、视频或控制指令）及其字段约束；
- 输出形态（帧序列、视频文件 URL、状态事件等）与有效期；
- 计费单位与并发/限流配额。

> **注意**：不要依据本页推断参数名或默认值。世界模型各接口的参数集合彼此独立，Adventure、Directing、Acting 之间不保证字段兼容，跨接口迁移代码时需逐项核对。

## 使用方式

1. 在 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 目录中确定目标接口（Adventure / Directing / Acting）。
2. 打开对应的 Open API 参考文档，获取端点、鉴权与请求体定义。
3. 按文档构造请求并完成一次最小调用，验证鉴权与配额是否生效。
4. 若接口为异步任务型，实现提交任务 → 查询状态 → 拉取结果的完整链路，并处理超时与失败重试。
5. 对 Acting Open API，先完成邀测资格申请再进入联调。

## 限制与注意事项

- **Acting Open API 处于邀测阶段**：未获得邀测权限的账号调用可能返回权限类错误，上线计划需预留申请与审批时间。
- **接口稳定性差异**：邀测接口的参数与响应结构可能在正式发布前变更，建议将调用逻辑封装在适配层内，避免直接耦合到业务代码。
- **文档层级**：世界模型入口页不承载参数细节，任何字段级问题都应回到子 API 参考文档核对，避免以本页作为实现依据。
- **信息时效**：模型列表与接口状态会随平台迭代变化，若发现新增模型系列或接口下线，请以最新的原始 API 参考目录为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)



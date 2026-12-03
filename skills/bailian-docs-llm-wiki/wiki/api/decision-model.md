# decision model

决策模型（decision model）是百炼平台专为结构化决策任务设计的推理服务，一次前向计算即可同步返回多个维度的判定结果（分类、是非判断、有序评分）及其概率分布与置信度，**不生成自由文本**。适用于工单分流、内容审核、智能体路由、结果校验等低延迟、高确定性要求的场景。其核心能力聚焦于从 `state`（业务上下文）中提取结构化判断，而非语言生成。

## 支持的模型与功能

- **正式版模型**：`decision-model`，推荐用于生产环境，上下文长度上限为 268,288 Token，支持图像输入（单图 `image` 或多图 `images`），并兼容全部三种问题类型（`choice` / `noul` / `score`）。详情见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。
- **预览版模型**：`decision-model-preview`，已于 **2026 年 12 月 14 日下线**，不再接受新请求；其上下文上限仅 65,536 Token，且不支持图像输入。请勿在新代码中引用该模型名。
- **核心功能**：
  - 同步返回多问题判定结果（最多 16 个问题）；
  - 每个 `choice` 和 `score` 问题额外返回置信度（confidence score）；
  - `noul` 类型直接输出 `true`/`false` 及对应概率；
  - 支持文本 + 图像联合决策（正式版专属），单请求最多 16 张图，每图支持 URL 或 Base64 Data URL 格式。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `String` | 是 | 固定为 `"decision-model"`（预览版已停用） |
| `state` | `String` / `Object` / `Array` | 是 | 业务上下文，可为纯文本、JSON 对象或数组；对象将被序列化后送入模型 |
| `image` | `Object` | 否 | 单图输入，格式 `{ "url": "https://..." }` 或 `{ "url": "data:image/png;base64,..." }` |
| `images` | `Array<Object>` | 否 | 多图输入，每个元素同 `image` 格式；总图数 ≤ 16 |
| `questions` | `Object` | 是 | 键为自定义 question ID，值为问题对象，含 `type`、`instructions`、`criteria` 字段 |

> **注意**：`image` / `images` 在 DashScope Python SDK 中**尚未作为 `client.decision.create` 的具名参数开放**，必须通过 `extra_body` 透传（详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中的 Python 示例）。Java SDK 当前**不支持图像输入**，需改用 HTTP 直调。

问题对象中 `criteria` 的结构依 `type` 而异：
- `choice`：`{ "option_a": "描述A", "option_b": "描述B", ..., "other": "兜底项" }`（1–255 项）；
- `noul`：可选 `{ "true": "是的依据", "false": "否的依据" }`（非必需，但建议提供以提升一致性）；
- `score`：`["等级1描述", "等级2描述", ..., "等级N描述"]`（2–255 级，**强烈建议使用 3–7 级**，确保语义可区分）。

## 使用方式

- **协议与端点**：统一使用 `POST /compatible-mode/v1/systemone`，Endpoint 需按地域拼接，例如华北2（北京）为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`（`{WorkspaceId}` 替换为实际业务空间 ID）。
- **认证**：Header 中携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 需提前配置为环境变量（参见 [配置 API Key 到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)）。
- **SDK 调用**：
  - Python：DashScope SDK ≥ 2.0.1（基础调用），≥ 2.1.0（支持图像输入透传）；
  - Java：DashScope SDK ≥ 2.23.3（`DecisionModel.call`），但**暂不支持图像输入**；
- **调试建议**：开发前务必通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 在线体验，选择预设场景快速验证逻辑与输出格式 —— 此为最高效的原型验证方式，详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 限制和注意事项

- **问题数量**：单次请求最多 16 个 `questions`，延迟随问题数近似线性增长；
- **选项与等级**：`choice` 最多 255 个选项；`score` 等级数范围为 2–255，但实践中 **3–7 级效果最优且稳定**；
- **上下文长度**：`decision-model` 上限为 268,288 Token；超长 `state` 将被拒绝（非截断）；
- **图像限制**：每张图需可公开访问（URL）或合法 Base64 编码；单请求最多 16 张图，每图不超过 20 MB（未明文写入文档，但为服务端硬限）；
- > **注意**：原始文档中 Java SDK 示例代码片段被意外截断（末尾缺失 `}` 和 `}`），完整实现请严格参照 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 提供的 Java 示例代码块，避免因语法错误导致编译失败。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)



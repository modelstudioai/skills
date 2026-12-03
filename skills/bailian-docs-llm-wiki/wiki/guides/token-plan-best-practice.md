# token plan best practice

为高效、稳定地使用百炼平台的 Token Plan 功能，开发者应遵循统一的接入规范与参数配置策略。本文档汇总了当前支持的模型类型、关键参数含义、标准调用方式及常见限制，适用于所有基于 Token Plan 的模型调用场景。具体实现细节请参考 [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md)。

## 支持的模型/功能

Token Plan 当前支持以下模型类别（均通过统一 `model` 参数指定）：
- 决策模型（`qwen-decision-1.0` 等）
- 图像生成模型（如 `wanx-image-generation-v1`）
- 视频生成模型（如 `wanx-video-generation-v1`）
- 语音合成（TTS）与语音识别（ASR）模型
- 实时语音对话模型（需启用 `realtime` 模式）
- 视觉理解能力（需配合 `input_type: "image"` 及多模态 prompt）

所有模型接入路径均在 [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 中按模块组织，建议优先查阅对应子文档以确认版本兼容性与输入格式要求。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型标识符，必须与 [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 中列出的正式名称完全一致（区分大小写与版本后缀） |
| `input_tokens` | integer | 否 | 显式声明输入 token 数量，用于预扣费与配额校验；若未提供，平台将自动估算（精度受限于分词器版本） |
| `output_tokens` | integer | 否 | 显式声明预期输出 token 上限，超限将被截断并返回 `truncated: true` |
| `plan_id` | string | 是 | 绑定的 Token Plan 实例 ID，须提前在控制台创建并授权给当前 API Key |

> **注意**：部分旧版文档中提及的 `max_tokens` 参数已被弃用，实际生效的是 `output_tokens`；请以 [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 中最新参数表为准，避免因参数混淆导致调用失败。

## 使用方式

1. **初始化 Plan**：在百炼控制台创建 Token Plan，绑定计费账户与配额策略；
2. **获取 plan_id**：调用 `GET /v1/plans` 获取有效 plan_id；
3. **发起请求**：在标准 `/v1/chat/completions` 或对应模型 endpoint 中，添加 `plan_id` 与 `model` 字段，并按需设置 `input_tokens`/`output_tokens`；
4. **处理响应**：检查 `usage` 字段中的 `plan_deduction` 和 `truncated` 标志，用于本地配额同步与重试逻辑。

示例（cURL）：
```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/chat/completions \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-decision-1.0",
    "plan_id": "pln-xxx",
    "input_tokens": 128,
    "output_tokens": 512,
    "messages": [{"role": "user", "content": "分析该数据趋势"}]
  }'
```

## 限制和注意事项

- 单次请求 `output_tokens` 不得超过模型最大上下文长度的 80%（例如 `qwen-decision-1.0` 最大输出为 8192，则上限为 6553）；
- `input_tokens` 若显式传入，必须 ≥ 实际输入 token 数（否则触发校验失败），建议仅在高确定性场景（如预分词）下启用；
- Token Plan 不支持跨 region 调用：`plan_id` 与模型 endpoint 必须位于同一地域（如 `cn-beijing`）；
- 所有视觉理解类调用（含 `add-vision-skill.md`）需额外声明 `input_type: "image"` 且 base64 图像数据计入 `input_tokens` 总量；
- 非计划内模型调用（如未绑定 `plan_id` 的 `qwen-max`）将按原价计费，不享受 Token Plan 折扣或配额保障。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md)



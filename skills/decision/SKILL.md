---
name: decision
description: 调用百炼决策模型 decision-model-preview（System One 闭集判断模型）完成单选、判定、评分等结构化决策。当用户或工作流需要"从有限候选中选一个"（工单分派、路由分流、动作选择）、"是/否判定"（是否升级、是否放行、是否通知）或"分级评分"（严重程度、风险等级、优先级）时使用本 Skill。触发词：决策、判断、分派、路由、门禁、评分、严重度、优先级、是否需要。不适用于开放式规划、长链推理、多轮对话式咨询或需要生成自由文本的任务（这类需求直接由 Agent 自身完成，不调用本 Skill）。
---

# Decision / 决策判断（decision-model-preview）

本 Skill 封装百炼决策模型 `decision-model-preview` 的调用。该模型是 System One（快思考）闭集判断模型：
**只负责做判断**——输入业务状态（state）和一组闭集问题（questions），返回类型化答案（choice / noul / score），
每个答案附带概率分布与置信度。工作流、权限、计算和动作仍由代码（Agent）负责。

典型职能（JEV 模式）：路由/分流、验证/门禁、动作选择/实时控制、分级评分。

## 入口命令

```bash
python3 scripts/decision.py <request.json>
```

- `request.json`：决策请求文件，结构见下文「请求参数」。
- 脚本位于本 Skill 目录的 `scripts/` 子目录。若当前工作目录不是 Skill 根目录，先用 glob/bash 定位
  本 Skill 目录（含 `SKILL.md` 与 `scripts/decision.py`），再执行。
- 密钥从环境变量 `DASHSCOPE_API_KEY` 读取（由运行环境注入，如 bl CLI 鉴权链）；端点可用环境变量
  `DECISION_BASE_URL` 覆盖（默认为当前工作区端点）。

## 请求参数

```json
{
  "model": "decision-model-preview",
  "state": { "ticket_id": "T-1001", "content": "订单支付后超过 24 小时仍未到账……" },
  "questions": {
    "department": {
      "type": "choice",
      "instructions": "应该由哪个团队处理？",
      "criteria": { "billing": "支付、退款和账单问题", "technical": "产品故障和集成问题" }
    },
    "escalate": { "type": "noul", "instructions": "是否需要立即通知值班人员？" },
    "severity": {
      "type": "score",
      "instructions": "这个问题有多严重？",
      "criteria": ["轻微问题，不影响功能", "部分功能受影响，但存在替代方案",
                   "核心功能不可用，没有替代方案", "造成严重业务或安全影响"]
    }
  }
}
```

- `state`：业务上下文对象，自由结构。把与判断相关的业务事实（工单内容、订单状态、用户诉求等）放进 state。
  不要放入密钥等敏感信息。
- `questions`：决策问题集，key 为问题名（ snake_case 标识符），每个问题必含：
  - `instructions`（string，必填）：问题文本，用业务语言描述判断标准。
  - `type`（必填，三选一）：
    - `"choice"`：单选。`criteria` 为 `{选项key: 选项描述}` 映射，必填。
    - `"noul"`：判定（是/否）。无 `criteria`。返回 0~1 的判定值（越接近 1 越倾向"是"）。
    - `"score"`：评分。`criteria` 为按程度递进的分级描述数组（index 0 最轻，末位最重），必填。
- `model` 可省略，脚本默认 `decision-model-preview`。

**构造问题前先把开放问题压缩成闭集**：明确候选选项、判定的两个方向、或评分的分级刻度，再交给模型。

## 输出约定

脚本成功时向 stdout 输出（exit code 0）：

```json
{
  "ok": true,
  "request_id": "1fd3a387-0c05-9e49-a03e-20cad1c75d5a",
  "model": "decision-model-preview",
  "answers": {
    "department": { "type": "choice", "choice": "billing", "confidence": 0.88,
                    "probabilities": { "billing": 0.94, "technical": 0.06 } },
    "escalate":   { "type": "noul", "noul": 0.99 },
    "severity":   { "type": "score", "score": 2.25, "legend": { "0": "……", "3": "……" },
                    "probabilities": { "0": 0.0, "1": 0.01, "2": 0.73, "3": 0.26 },
                    "confidence": 0.91 }
  },
  "validation": { "valid": true, "checked": { "department": "choice", "escalate": "noul", "severity": "score" } },
  "usage": { "input_tokens": 125 },
  "latency_ms": 47.4
}
```

- `answers` 按请求中每个 question key 返回：
  - `choice`：`choice`（选中项 key，必在 criteria keys 内）+ `probabilities`（各选项概率）+ `confidence`。
  - `noul`：`noul`（0~1 数值）。≥0.5 视为"是"，否则视为"否"。
  - `score`：`score`（0 到 len(criteria)-1 的连续值，可四舍五入到最近分级）+ `legend`（index→分级描述）+
    `probabilities`（各分级概率）+ `confidence`。
- `validation`：脚本已校验答案的类型、取值范围与请求一致（校验失败见下）。
- `latency_ms`、`usage.input_tokens`：本次判断延迟与输入 token 数。

## 使用流程（Agent 决策点）

1. 识别当前任务中的判断点（分派给谁 / 是否升级 / 严重程度）。
2. 汇总业务事实构造 `state`；把判断标准写成闭集 `questions`（choice/noul/score）。
3. 将请求写入临时 JSON 文件，运行入口命令。
4. 读取 stdout 的 JSON 结果；`ok=true` 且 `validation.valid=true` 时按 `answers` 执行后续动作。
5. **置信度回退**：若某答案 `confidence` 偏低（如 < 0.6）或概率分布平坦（无明显主导项），不要盲从模型，
   改由 Agent 自行推理或请求人工确认——这是低成本判断与高成本推理的分层边界。

## 失败处理（代码侧回退，不要反复重试）

| 退出码 | 含义 | 处理 |
| --- | --- | --- |
| 0 | 成功且校验通过 | 直接使用 `answers` |
| 2 | 请求文件或参数不合法（stderr 有 `error.details`） | 修正请求结构后重试一次 |
| 3 | API/网络错误（含 401 鉴权、403 端点访问、超时） | 401 检查 `DASHSCOPE_API_KEY`；不要连续重试，向用户如实报告失败并停止该判断链 |
| 4 | 响应校验失败 | 不要使用该结果，报告失败原因 |

错误详情输出在 stderr（JSON）。模型判断失败时，由 Agent 说明失败并给出人工兜底建议，不得编造答案。

## 边界（不要越界使用）

- 只做闭集判断：不要用它生成自由文本、做开放式规划、长期记忆或多步推理。
- 一次请求的 questions 应聚焦同一业务场景的相关判断点；不相关的判断分多次请求。
- 判断结果只是建议：执行侧（路由、分派、放行动作）由 Agent/代码完成，并对结果负责。

## 示例

`examples/ticket-routing.json`：工单分派 + 升级判定 + 严重度评分（三类问题的完整示例，可直接作为模板。
运行：`python3 scripts/decision.py examples/ticket-routing.json`）。

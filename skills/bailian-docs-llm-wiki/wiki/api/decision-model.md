# decision model

决策模型（decision-model）是百炼提供的结构化决策模型，通过 TypeSafe System One 协议一次前向即返回分类、是非判断与量表评分，并附带概率分布与置信度，**不生成文本**。由于没有文本输出，延迟与成本与输出长度无关，适合工单分流、内容审核、智能体路由与结果校验等高频决策场景。总览与资源入口见 [决策模型](../../raw/model-api-reference/decision-model.md)。

## 支持的模型与能力

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持文本与图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版，仅文本场景，即将下线 | 65,536 Token |

> **注意**：`decision-model-preview` 将于 **2026 年 12 月 14 日下线**，且上下文上限仅为正式版的约 1/4。新接入请直接使用 `decision-model`，存量调用尽快迁移。

支持三类问题（可混合在一次请求中）：

- `choice`：多选一分类，返回选中项与置信度。
- `noul`：是非判断（true / false）。
- `score`：有序量表评分，返回等级与置信度。

图像输入（仅正式版）支持单图、多图与按题绑定的 asset 引用三种模式。模型能力、价格与限流详情参见 [决策模型](../../raw/model-api-reference/decision-model.md) 中指向的模型信息页。

## 关键参数

接口：`POST /compatible-mode/v1/systemone`，`Content-Type: application/json`，`Authorization: Bearer $DASHSCOPE_API_KEY`。

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` / `decision-model-preview` |
| `state` | String / Object / Array | 是 | 待决策的业务状态：工单文本、对话或结构化对象（对象会被序列化后送入模型） |
| `questions` | Object | 是 | 问题表，key 为自定义问题 id，value 为问题对象 |
| `image` | Object | 否 | 单图，对全部问题可见 |
| `images` | Array\<Object\> | 否 | 多图（非空数组），全部图片对全部问题可见 |
| `assets` | Object | 否 | asset ID → 图片对象映射，按引用位置决定作用域 |

问题对象字段：

- `type`（必选）：`choice` / `noul` / `score`。
- `instructions`（可选）：问题描述或评判标准，可为 String / Object / Array；使用 `assets` 时可在字符串中引用 asset ID，将图片绑定到本题。
- `criteria`（视类型）：
  - `choice`：选项名 → 选项描述 的映射，1–255 项，建议给出全量选项并补 `other` 兜底。
  - `noul`：可选 `{"true": …, "false": …}` 描述。
  - `score`：从低到高的等级描述数组，2–255 级，建议 3–7 级且每级语义可清晰区分。

### 图像输入要点

- `image` / `images` / `assets` **三者互斥**，最多出现一个（显式 `null` 也算出现）。
- 图片来源二选一：
  - `url`：可公开访问的 HTTP/HTTPS URL，或 `data:image/png;base64,...` 形式的 Data URL（MIME 需与实际文件一致）。服务端会真实下载，重定向逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
  - `data_base64`：**纯 Base64**，不带 Data URL 前缀；带前缀返回 `IMAGE_BASE64_INVALID`。
- `type` 固定为 `image`：在 `image` / `images` 中可省略，在 `assets` 中必填，缺失返回 `IMAGE_TYPE_INVALID`。
- `url` 与 `data_base64` 必须恰好一个非空，否则返回 `IMAGE_SOURCE_INVALID`；图片对象不接受未定义字段（返回 `INVALID_FIELD`），历史字段 `format` 可携带但值被忽略，实际格式按字节判定。
- **作用域差异**：`image` / `images` 中的图片自动对所有问题可见，无法指定某题只看某张图；`assets` 中的图片按引用位置生效——写在 `state` 中共享给全部题目，写在某题的 `instructions` / `criteria` 中则只属于该题。需要「多图 + 每题各看一张」时使用 `assets`。

完整参数定义与错误码见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编写代码前可先在控制台 System One Playground 用预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助）试跑，查看判定结果、概率分布与 Token 用量。

### 请求地址

将 `{WorkspaceId}` 替换为业务空间 ID：

| 地域 | Endpoint |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 中国香港 | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1/systemone` |

> **注意**：美国、德国、日本、中国香港四个地域在原文中仅标注支持 `decision-model`（正式版），预览版在这些地域可用性未说明，跨地域部署前请先确认。

### HTTP 调用

```bash
curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "decision-model",
    "state": "用户反馈无法登录，已重试三次。",
    "questions": {
      "category": {
        "type": "choice",
        "instructions": "工单属于哪一类？",
        "criteria": {"login": "登录问题", "billing": "计费问题", "other": "其他"}
      },
      "escalate": {"type": "noul", "instructions": "是否需要立即通知值班人员？"},
      "severity": {
        "type": "score",
        "instructions": "问题严重程度？",
        "criteria": ["轻微", "部分功能受影响", "核心功能不可用", "严重业务/安全影响"]
      }
    }
  }'
```

### SDK 调用

- **Python**：DashScope SDK **2.0.1+**，`client.decision.create(...)`，SDK 依据 `workspace` 与 `region` 自动拼接端点；安装 `pip install -U "dashscope>=2.0.1"`。
- **Java**：DashScope SDK **2.23.3+**，`DecisionModel.call`，Maven 坐标 `com.alibaba:dashscope-sdk-java`。
- 失败时 Python 抛 `DashScopeError`，Java 抛 `ApiException`。

图像输入需 Python SDK **2.1.0+**，且 `image` / `images` / `assets` 尚未成为 `create` 的具名参数，需经 `extra_body` 透传：

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

result = client.decision.create(
    model="decision-model",
    state="请看图片内容做判断。",
    questions={
        "animal": {"type": "choice", "instructions": "图中有什么？",
                   "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}},
    },
    extra_body={"image": {"url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg"}},
)

print(result.answers["animal"].choice)
print(result.usage.input_tokens, result.latency_ms)
```

> **注意**：DashScope **Java SDK 暂不支持图像输入**，Java 侧的图像场景请改用 HTTP 调用。另外文本调用的最低 SDK 版本（Python 2.0.1）与图像调用（2.1.0）不同，升级时勿混淆。

本地图片可先读为字节再转 Base64：作为 `data_base64` 传入时用纯 Base64，作为 `url` 传入时需拼 `data:image/png;base64,` 前缀。多图将 `image` 换为 `images: [{"url": ...}, ...]`。更多示例（Base64 截图、双截图 `assets` 按题绑定）见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 限制与注意事项

- **问题数上限 16**，延迟随问题数近线性增长；高频链路建议只保留必要问题。
- `choice` 选项 ≤ 255；`score` 等级 2–255（推荐 3–7 级）。
- `state` 超出模型上下文上限会被直接拒绝（正式版 268,288 Token，预览版 65,536 Token），长对话/长文档需先裁剪或摘要。
- 图像 URL 必须公网可访问；服务端会实际下载并逐跳校验重定向协议，内网地址与非 HTTP(S) 跳转会失败。
- `image` / `images` / `assets` 互斥，且显式 `null` 也视为「出现」，构造请求体时应删除未使用的键而非置 `null`。
- 输出为结构化判定（含概率分布，`choice` / `score` 附置信度），不要按文本生成接口的方式解析；建议基于置信度设置阈值与人工兜底分支，`choice` 保留 `other` 选项避免强制误分类。
- 医疗导诊等高风险场景仅作为辅助判断，不应直接驱动最终决策。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)



# bailian application calling

百炼应用调用指通过 DashScope SDK 或 HTTP API，将已在百炼控制台创建并发布的**智能体应用**与**工作流应用**集成到业务系统。两类应用共用同一套 `apps/{app_id}/completion` 接口与鉴权方式，差异主要体现在参数传递（自定义插件/节点透传）和限流口径上。本页汇总调用入口、关键参数、限流规则与常见坑点，便于开发者快速接入。

## 支持的应用类型与能力

| 应用类型 | 说明 | 参考文档 |
| --- | --- | --- |
| 智能体应用（Agent 1.0） | 单 Agent + 插件/知识库编排，支持自定义插件参数透传 | [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) |
| 工作流应用 | 可视化节点编排，支持同步调用与异步任务；已替代原「智能体编排应用」 | [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) |

整体入口与子能力索引见 [应用调用](../../raw/application-user-guide/bailian-application-calling.md)。

> **注意**：[应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) 明确指出「智能体编排应用已被工作流应用替代」。旧文档或旧代码中出现的「智能体编排应用 / flow-agent 编排」应按工作流应用处理，不要再新建该类应用。

补充约束：

- 工作流应用调用文档标注**仅适用于华北2（北京）地域**，其他地域的可用性需另行确认。
- **百炼工作流不支持使用文生图大模型**，需要图像生成请走模型 API 而非工作流节点。
- 除本文的 completion 接口外，工作流也可通过 Responses API 调用（见应用 API 参考中的 OpenAI Responses API 文档）。

## 前提条件

1. 在密钥管理页创建 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`（推荐，避免硬编码泄露）。
2. 在应用中心创建并发布应用，从应用卡片复制 `APP_ID`。
3. SDK 调用需安装 DashScope SDK：
   - Python：`python3 -m pip install -U dashscope`
   - Java：Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java`，建议版本 **≥ 2.12.0**。
4. 使用自定义插件透传时，插件与应用必须位于**同一业务空间**，且插件已发布、应用已重新发布。

> **注意**：SDK 版本要求在不同文档中不一致——[调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) 与工作流文档建议 Java SDK ≥ 2.12.0，而参数传递文档的 Python 示例注释为「需要 dashscope 2.0.1 及以上版本」。实际开发请统一升级到最新版 SDK，低版本可能缺少 `biz_params`、`client.apps.completions` 等接口。

## 使用方式

### HTTP 接口

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/APP_ID/completion \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "input": {
        "prompt": "你是谁？"
    },
    "parameters": {},
    "debug": {}
}'
```

智能体应用与工作流应用的同步调用请求结构完全一致，仅 `APP_ID` 不同。

### Python SDK

```python
import os
import dashscope
from dashscope import DashScopeError

client = dashscope.Client(api_key=os.getenv("DASHSCOPE_API_KEY"))
try:
    response = client.apps.completions.create(
        app_id='APP_ID',
        prompt='你是谁？')
    print(response.text)
except DashScopeError as e:
    print(f'request_id={e.request_id}, code={e.code}, message={e.message}')
```

### Java SDK

```java
ApplicationParam param = ApplicationParam.builder()
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .appId("APP_ID")
        .prompt("你是谁？")
        .build();
ApplicationResult result = new Application().call(param);
System.out.println(result.getOutput().getText());
```

官方示例还覆盖 PHP、Node.js（axios）、C#（HttpClient）、Go（net/http），均为对同一 HTTP 端点的封装，请求体结构不变。

## 关键参数

### 请求参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `app_id` | URL 路径 / SDK `app_id`、`appId` | 应用 ID，必填 |
| `input.prompt` | body | 用户输入文本，必填 |
| `input.biz_params` | body | 业务透传参数容器，用于自定义插件/自定义节点传参 |
| `parameters` | body | 预留参数对象，示例中传空 `{}` |
| `debug` | body | 预留调试对象，示例中传空 `{}` |
| `Authorization` | header | `Bearer $DASHSCOPE_API_KEY` |

### 响应字段

| 字段 | 说明 |
| --- | --- |
| `output.text` | 应用最终输出文本 |
| `output.finish_reason` | 结束原因，正常完成为 `stop` |
| `output.session_id` | 会话 ID，可用于多轮上下文关联 |
| `usage.models[]` | 各模型节点的 `model_id`、`input_tokens`、`output_tokens` |
| `request_id` | 请求唯一标识，排障时提供给工单 |

### 自定义参数透传（biz_params）

自定义插件的输入参数必须在插件工具配置中将**传参方式设为「业务透传」**，否则 API 传入的值不会生效。调用时按插件 ID 分组传参：

```json
{
  "input": {
    "prompt": "寝室公约内容",
    "biz_params": {
      "user_defined_params": {
        "your_plugin_code": { "article_index": 2 }
      }
    }
  }
}
```

- `your_plugin_code` 替换为插件卡片上的**插件 ID**。
- 内层键值对即插件工具中定义的输入参数（名称、类型需与配置一致）。
- 智能体应用：通过应用关联的插件透传；工作流应用：通过**插件节点**透传。
- 插件描述、工具描述、参数名称与参数描述都会影响大模型的取参判断，应使用自然语言、含义明确并尽量给出示例。

完整步骤（创建插件 → 关联应用 → API 调用）见 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)。

## 限流规则

限流按**应用**与**账号**两个维度独立生效，任一触发即拒绝请求。

| 维度 | 统计口径 | 默认上限 |
| --- | --- | --- |
| 单应用并发 | 按 `app_id` 统计的每秒请求数 | 100 QPS |
| 账号总流量 | 同一阿里云主账号下全部应用的全部 API 请求，按每分钟统计 | 15000 QPM |

- 工作流**异步任务的提交请求与同步调用共享单应用 QPS 配额**。
- 工作流中的大模型类节点（大模型、意图分类、参数提取、多模态生成、带检索的大模型等）另受所调用模型自身 RPM/TPM 约束，与应用维度限流相互独立。
- 触发表现：HTTP `429`，错误码 `Throttling.RateQuota`，SDK 抛出对应异常，通常一分钟内自动恢复。

详见 [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)。

### 规避建议

1. **指数退避重试**：捕获 429 后按 1s、2s、4s、8s 递增等待，设置最大重试次数与最长等待时间；限流窗口内不要密集重试。
2. **客户端削峰**：请求队列或令牌桶限速，平摊瞬时高峰。
3. **多应用分流**：按场景拆分应用分摊单应用 QPS，但账号 QPM 仍合并计算。
4. **备选应用 fallback**：主应用限流时切换备选应用。
5. **异步化/批处理**：非实时请求改用工作流异步任务，结果在任务中心查看。
6. **提前扩容**：预计量级上涨时联系阿里云商务经理申请提额。

> **注意**：工作流报 `Throttling.RateQuota` 时，触发点可能是**节点调用的模型**而非应用配额。两者错误码相同，需结合 `usage.models[].model_id` 与模型 RPM/TPM 配额分别排查，盲目提升应用配额无效。

## 限制与注意事项

- **地域限制**：工作流应用调用文档声明仅适用于华北2（北京）。
- **能力限制**：工作流不支持文生图大模型。
- **空间隔离**：插件只能关联同一业务空间内的智能体应用。
- **发布生效**：插件测试通过后需发布插件，关联到应用后还需**重新发布应用**，否则线上调用取不到新配置。
- **透传开关**：插件输入参数未设为「业务透传」时，`biz_params` 传值不生效。
- **密钥安全**：生产环境禁止硬编码 API Key，统一走环境变量或密钥托管。
- **排障信息**：异常时务必记录 `request_id`、`code`、`message`，对照错误码文档定位。

## 来源文档

- [应用调用](../../raw/application-user-guide/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)



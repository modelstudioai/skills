---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/create
---

# 创建评测任务

创建评测任务并返回任务 ID。

<a id="接口"></a>

<a id="h-evo-tasks-create-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaltasks/create`

从一份已发布的评测集版本创建任务。system 使用评测集现有内容开展评分；agent 和 workflow 会先调用已发布应用。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-tasks-create-body"></a>

## 请求体

`name`string必填

名称，最多 128 字符。

`description`string可选

描述，最多 512 字符。

`type`string可选

任务类型 Common。

`evalSetVersions`array<object>必填

恰好一项。evalSetVersionId 来自发布回执，版本必须已发布并含样本。

`evalTargets`array<EvalTarget>必填

必填，1–10 项。type 取 system、agent、workflow 之一。system 直接评测已有数据，agent 或 workflow 需指定一个已发布的应用版本。

`type`string

必填。system 为无应用推理，agent 为智能体应用，workflow 为工作流应用。

`config`

包含以下子字段：

`appId`string

agent 或 workflow 时提供应用 ID。

`appVersion`integer

agent 或 workflow 时提供应用的已发布版本号。

`graders`array<RunGrader>可选

自动评估配置，最多 50 项。使用自定义评估器时传已发布的版本 ID。

`graderId`string

必填。CUSTOM 时为已发布版本 ID；直接引用 TEMPLATE 时为模板 key。

`graderGroupId`string

自定义评估器关联的组 ID。

`source`string

必填。自定义版本使用 CUSTOM，预置模板使用 TEMPLATE。

`fieldMappings`array<FieldMapping>

必填。至少一项，绑定评估器输入所需字段。

`modelId`string

可选。仅适用于 source=TEMPLATE 的预置 LLM 评估器。省略时使用模板配置。CUSTOM 版本和非 LLM 模板须省略，否则返回 Eval.InvalidParams。

`annotationIds`array<string>可选

人工标注配置 ID，最多 50 项。

`columnConfig`object可选

可省略。创建时服务端根据评测集、评估器与任务配置生成报告列，传入此字段不会改变报告列。

`mappings`array<FieldMapping>可选

任务级字段映射，例如将评测集字段绑定到目标变量。

`from`string

任务 mappings 中填目标输入，如 systemParams.query。评估器 fieldMappings 中填评估器输入变量名，如 reference。

`to`string

任务 mappings 中直接填评测集字段路径，如 input。评估器 fieldMappings 中填 eval\_set.reference 或 output.content 等来源路径。绑定轨迹时使用 output.trajectory 并启用轨迹采集。

`dataType`string

字段类型；数组可声明元素类型。

`itemDataType`string

字段类型；数组可声明元素类型。

`taskConcurrency`integer可选

取值为 1–50，指定任务的并发上限。省略时，调度器在推理和评分阶段分别使用服务端的默认配置，两个阶段的默认值可能不同。

`collectTrajectory`boolean可选

默认 false。采集轨迹要求关联受支持的应用目标。

<a id="请求示例"></a>

<a id="h-evo-tasks-create-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/create" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "name": "问答质量评测",
  "type": "Common",
  "evalSetVersions": [
    {
      "evalSetVersionId": "esv_abcdef0123456789"
    }
  ],
  "evalTargets": [
    {
      "type": "system"
    }
  ],
  "graders": [
    {
      "graderGroupId": "egg_0123456789abcdef",
      "graderId": "eg_0123456789abcdef0123456789abcdef",
      "source": "CUSTOM",
      "fieldMappings": [
        {
          "from": "reference",
          "to": "eval_set.reference",
          "dataType": "String"
        }
      ]
    }
  ],
  "taskConcurrency": 1
}'
```

<a id="响应字段"></a>

<a id="h-evo-tasks-create-response"></a>

## 响应字段

HTTP 202。公共响应字段见[概览](../../api-overview.md)。

`data`string

评测任务 ID。

<a id="响应示例"></a>

<a id="h-evo-tasks-create-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 202,
  "data": "et_0123456789abcdef0123456789abcdef",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-create-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalTaskNameDuplicated | 存在同名评测任务。 |
| 400 | Eval.EvalSetEmpty | 评测集版本没有可供评测的样本。 |
| 400 | Eval.GraderNotPublished | 自定义评估器版本未发布。 |
| 400 | Eval.AppNotExist | 启用应用版本校验时，指定的应用或应用版本在当前业务空间不存在。 |
| 503 | Eval.AppVersionCheckFailed | 启用应用版本校验时，暂时无法校验应用版本。任务尚未创建，请稍后重试。 |

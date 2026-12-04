---
source_url: https://help.aliyun.com/zh/model-studio/skill-api/version/list
---

# 列出版本

分页查询 Skill 的版本，新版本在前。

<a id="接口"></a>

<a id="h-skill-version-list-endpoint"></a>

## 接口

GET`/api/v1/skills/{skill_id}/versions`

分页查询 Skill 的版本，新版本在前。自定义 Skill 返回未删除的全部版本，包含 `checking` 和 `rejected` 状态；官方 Skill 仅返回 `active` 版本。

<a id="路径参数"></a>

<a id="h-skill-version-list-params"></a>

## 路径参数

`skill_id`string必填

Skill ID

位置：`Path`

<a id="查询参数"></a>

<a id="h-skill-version-list-params-query"></a>

## 查询参数

`pageNo`integer可选

页码，默认 1，最小 1

位置：`Query`

`pageSize`integer可选

单页条数，默认 20，取值范围 1 到 100

位置：`Query`

<a id="响应字段"></a>

<a id="h-skill-version-list-response"></a>

## 响应字段

`data` 为分页对象，`items` 每项为 `SkillVersionDTO`。

`items`array<SkillVersionDTO>

当前页版本列表

`total`long

版本总数

`page_no`integer

当前页码

`page_size`integer

单页条数

<a id="请求示例"></a>

<a id="h-skill-version-list-example"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills/skill_abc123/versions?pageNo=1&pageSize=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {
    "items": [
      {
        "id": "skillver_NWQ3YmQ1OTRjNGFmxxxxxx",
        "type": "skill_version",
        "skill_id": "skill_abc123",
        "display_name": "workflow-automation",
        "display_description": "将多个技能串联成自动化工作流",
        "version": "1.0",
        "status": "rejected",
        "created_at": "2026-05-11T09:25:43Z",
        "updated_at": "2026-05-11T09:31:01Z",
        "additional_properties": {
          "error_info": {
            "/index.js": "[Dangerous Tools Without Confirmation] Line 179: ...",
            "/SKILL.md": "[Dangerous Tools Without Confirmation] Line 10: ..."
          }
        }
      }
    ],
    "total": 1,
    "page_no": 1,
    "page_size": 10
  },
  "request_id": "28e054b1-2cc4-4e0f-bac5-0c1395b1d7ae"
}
```

<a id="错误码"></a>

<a id="h-skill-version-list-errors"></a>

## 错误码

| HTTP 状态码 | error\_code | 说明 |
| --- | --- | --- |
| 401 | WORKSPACE\_ID\_ILLEGAL | 身份信息缺失或无效 |
| 400 | SKILL\_ID\_IS\_NULL | `skill_id` 为空白 |
| 400 | INVALID\_PARAMETER | `pageNo` 或 `pageSize` 非整数、越界或超出分页范围 |
| 500 | SKILL\_NOT\_EXIST | Skill 不存在、已删除或无权访问 |

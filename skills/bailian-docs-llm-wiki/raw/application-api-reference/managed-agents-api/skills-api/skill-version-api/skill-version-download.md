---
source_url: https://help.aliyun.com/zh/model-studio/skill-version-download
---

# 下载 Skill 包

返回 OSS 预签名 URL（file\_url），有效期 2 小时，可直接 GET 该 URL 拿到 zip 包内容。

<a id="前提"></a>

<a id="h-skdl-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-skdl-endpoint"></a>

## 接口

GET`/skills/{skill_id}/versions/{version}/content`

<a id="路径参数"></a>

<a id="h-skdl-path"></a>

## 路径参数

`skill_id`string必填

Skill ID，格式 `skill_xxx`

`version`string必填

版本号

<a id="响应字段"></a>

## 响应字段

`skill_id`string

所属技能 ID

`version`string

版本号

`file_url`string

OSS 预签名下载 URL，有效期 2 小时

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-skdl-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/skills/skill_xxx/versions/1.0/content" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
content = client.skills.versions.download("skill_xxx", "1.0")
print(content["file_url"])
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
JsonObject content = client.skills().downloadVersion("skill_xxx", "1.0");
System.out.println(content.get("file_url").getAsString());
```

<a id="响应示例"></a>

<a id="h-skdl-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "skill_id": "skill_xxx",
  "version": "1.0",
  "file_url": "https://<oss-bucket>.oss-cn-xxx.aliyuncs.com/...?Expires=...&Signature=YOUR_SIGNATURE",
  "request_id": "xxx"
}
```

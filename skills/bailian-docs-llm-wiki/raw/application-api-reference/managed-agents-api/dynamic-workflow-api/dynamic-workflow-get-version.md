---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version
---

# 获取 Dynamic Workflow 固定版本

获取指定动态工作流的固定发布版本，包含该版本固定的脚本和输入 Schema。

<a id="前提"></a>

<a id="h-dwfv-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwfv-endpoint"></a>

## 接口

**GET** `/dynamic_workflows/{workflow_id}/versions/{version}`

<table><tbody><tr><td><a id="h-dwfv-path"></a><h2>路径参数</h2><p><strong>workflow_id</strong> <code>string</code> <strong>（必选）</strong></p><p>工作流 ID，格式 <code>wf_&amp;lt;ULID&amp;gt;</code></p><p><strong>version</strong> <code>int</code> <strong>（必选）</strong></p><p>发布版本号，大于等于 1</p></td><td><a id="h-dwfv-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl &quot;$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwfv-dto"></a><h3>响应字段</h3><p><strong>id</strong> <code>string</code></p><p>工作流 ID</p><p><strong>type</strong> <code>string</code></p><p>固定为 <code>dynamic_workflow</code></p><p><strong>name / description</strong> <code>string</code></p><p>名称与描述</p><p><strong>status / archived</strong> <code>string / bool</code></p><p><code>status</code> 固定为 <code>published</code>；<code>archived</code> 表示是否已归档</p><p><strong>version</strong> <code>int</code></p><p>发布版本号，与路径参数一致</p><p><strong>script / input_schema</strong> <code>string / object</code></p><p>该版本固定的完整脚本与输入 Schema</p><p><strong>created_at / updated_at</strong> <code>string</code></p><p>创建 / 最近修改时间，ISO 8601</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwfv-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
  &quot;id&quot;: &quot;wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot;,
  &quot;type&quot;: &quot;dynamic_workflow&quot;,
  &quot;name&quot;: &quot;sum-workflow&quot;,
  &quot;description&quot;: &quot;两个整数求和&quot;,
  &quot;status&quot;: &quot;published&quot;,
  &quot;archived&quot;: false,
  &quot;version&quot;: 1,
  &quot;script&quot;: &quot;export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }&quot;,
  &quot;input_schema&quot;: {},
  &quot;created_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
  &quot;updated_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
  &quot;request_id&quot;: &quot;req_example&quot;
}
</code></pre></td></tr></tbody></table>

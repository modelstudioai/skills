---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive
---

# 归档 Dynamic Workflow

归档动态工作流定义。归档不改变状态和版本，归档后支持只读查询。

<a id="前提"></a>

<a id="h-dwa-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwa-endpoint"></a>

## 接口

**POST** `/dynamic_workflows/{workflow_id}/archive`

<a id="语义"></a>

<a id="h-dwa-semantic"></a>

## 语义

归档不新增发布版本，不修改 `status` 或 `version`，由 `archived` 字段表示归档状态。归档后仍可只读查询，但不能编辑或发起新的执行；历史 Run 和执行结果保留。

<table><tbody><tr><td><a id="h-dwa-path"></a><h2>路径参数</h2><p><strong>workflow_id</strong> <code>string</code> <strong>（必选）</strong></p><p>工作流 ID，格式 <code>wf_&amp;lt;ULID&amp;gt;</code></p></td><td><a id="h-dwa-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl -X POST &quot;$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwa-dto"></a><h3>响应字段</h3><p><strong>id</strong> <code>string</code></p><p>工作流 ID</p><p><strong>type</strong> <code>string</code></p><p>固定为 <code>dynamic_workflow</code></p><p><strong>name / description</strong> <code>string</code></p><p>名称与描述</p><p><strong>status / archived</strong> <code>string / bool</code></p><p><code>status</code> 保持 <code>published</code>；归档后 <code>archived</code> 为 <code>true</code></p><p><strong>version</strong> <code>int</code></p><p>归档前的发布版本号</p><p><strong>script / input_schema</strong> <code>string / object</code></p><p>完整脚本与输入 Schema</p><p><strong>created_at / updated_at</strong> <code>string</code></p><p>创建 / 最近修改时间，ISO 8601</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwa-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
  &quot;id&quot;: &quot;wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot;,
  &quot;type&quot;: &quot;dynamic_workflow&quot;,
  &quot;name&quot;: &quot;sum-workflow&quot;,
  &quot;description&quot;: &quot;两个整数求和&quot;,
  &quot;status&quot;: &quot;published&quot;,
  &quot;archived&quot;: true,
  &quot;version&quot;: 3,
  &quot;script&quot;: &quot;export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }&quot;,
  &quot;input_schema&quot;: {},
  &quot;created_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
  &quot;updated_at&quot;: &quot;2026-11-21T10:30:00Z&quot;,
  &quot;request_id&quot;: &quot;req_example&quot;
}
</code></pre></td></tr></tbody></table>

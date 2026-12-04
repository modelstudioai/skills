---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-update
---

# 更新 Dynamic Workflow

部分更新动态工作流并发布下一版本。省略的字段保持原值，请求体为 {} 时不升版。

<a id="前提"></a>

<a id="h-dwu-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwu-endpoint"></a>

## 接口

**POST** `/dynamic_workflows/{workflow_id}`

<table><tbody><tr><td><a id="h-dwu-path"></a><h2>路径参数</h2><p><strong>workflow_id</strong> <code>string</code> <strong>（必选）</strong></p><p>工作流 ID，格式 <code>wf_&amp;lt;ULID&amp;gt;</code></p><a id="h-dwu-req"></a><h2>请求体</h2><p><strong>name</strong> <code>string</code> <strong>（可选）</strong></p><p>名称。提供时须非空且不超过 128 个字符；不允许清空</p><p><strong>description</strong> <code>string / null</code> <strong>（可选）</strong></p><p>描述，可清空</p><p><strong>script</strong> <code>string</code> <strong>（可选）</strong></p><p>完整 JavaScript。提供时须为有效脚本；不允许清空</p><p><strong>input_schema</strong> <code>object / null</code> <strong>（可选）</strong></p><p>输入 JSON Schema。省略保持原值；<code>null</code> 或 <code>{}</code> 清空为 <code>{}</code>；声明根 <code>type</code> 时必须为 <code>object</code>。服务端不转换参数类型，也不自动填充 <code>default</code></p></td><td><a id="h-dwu-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl -X POST &quot;$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
  -H &quot;Content-Type: application/json&quot; \
  -d '{&quot;description&quot;:&quot;更新后的说明&quot;}'
</code></pre><p>返回 <code>200</code> 与本次写入的固定版本资源。有字段更新时生成并发布递增版本；请求体 <code>{}</code> 直接返回当前资源，不升版。并发编辑冲突返回 <code>409</code>。</p></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwu-dto"></a><h3>响应字段</h3><p><strong>id</strong> <code>string</code></p><p>工作流 ID</p><p><strong>type</strong> <code>string</code></p><p>固定为 <code>dynamic_workflow</code></p><p><strong>name / description</strong> <code>string</code></p><p>名称与描述</p><p><strong>status / archived</strong> <code>string / bool</code></p><p><code>status</code> 固定为 <code>published</code>；<code>archived</code> 表示是否已归档</p><p><strong>version</strong> <code>int</code></p><p>本次写入的发布版本号</p><p><strong>script / input_schema</strong> <code>string / object</code></p><p>完整脚本与输入 Schema</p><p><strong>created_at / updated_at</strong> <code>string</code></p><p>创建 / 最近修改时间，ISO 8601</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwu-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
  &quot;id&quot;: &quot;wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot;,
  &quot;type&quot;: &quot;dynamic_workflow&quot;,
  &quot;name&quot;: &quot;sum-workflow&quot;,
  &quot;description&quot;: &quot;更新后的说明&quot;,
  &quot;status&quot;: &quot;published&quot;,
  &quot;archived&quot;: false,
  &quot;version&quot;: 3,
  &quot;script&quot;: &quot;export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }&quot;,
  &quot;input_schema&quot;: {},
  &quot;created_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
  &quot;updated_at&quot;: &quot;2026-11-21T10:15:00Z&quot;,
  &quot;request_id&quot;: &quot;req_example&quot;
}
</code></pre></td></tr></tbody></table>

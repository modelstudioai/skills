---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-create
---

# 创建 Dynamic Workflow

创建动态工作流并发布版本 1。请求体包含名称、描述、JavaScript 脚本和可选输入 Schema。

<a id="前提"></a>

<a id="h-dwc-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwc-endpoint"></a>

## 接口

**POST** `/dynamic_workflows`

<table><tbody><tr><td><a id="h-dwc-req"></a><h2>请求体</h2><p><strong>name</strong> <code>string</code> <strong>（必选）</strong></p><p>工作流名称，非空，最多 128 个字符</p><p><strong>description</strong> <code>string</code> <strong>（可选）</strong></p><p>工作流用途说明</p><p><strong>script</strong> <code>string</code> <strong>（必选）</strong></p><p>完整 JavaScript。第一条语句为静态的 <code>export const meta</code>，正文从 <code>args</code> 读取输入并 <code>return</code> JSON 对象</p><p><strong>input_schema</strong> <code>object / null</code> <strong>（可选）</strong></p><p>输入约束，描述工作流的 <code>args</code> 对象。不传、<code>null</code> 或 <code>{}</code> 均保存为 <code>{}</code>；声明根 <code>type</code> 时必须为 <code>object</code>。服务端不转换参数类型，也不自动填充 <code>default</code></p></td><td><a id="h-dwc-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl -X POST &quot;$AGENTSTUDIO_URL/dynamic_workflows&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
  -H &quot;Content-Type: application/json&quot; \
  --data-binary @- &lt;&lt;'EOF'
{
  &quot;name&quot;: &quot;sum-workflow&quot;,
  &quot;description&quot;: &quot;两个整数求和&quot;,
  &quot;script&quot;: &quot;export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }&quot;
}
EOF
</code></pre><p>返回 <code>200</code> 与完整资源，<code>version=1</code>。创建成功即已发布，服务端生成 <code>id</code>，请求体不传资源 ID。</p></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwc-dto"></a><h3>响应字段</h3><p><strong>id</strong> <code>string</code></p><p>工作流 ID，格式 <code>wf_&amp;lt;ULID&amp;gt;</code></p><p><strong>type</strong> <code>string</code></p><p>固定为 <code>dynamic_workflow</code></p><p><strong>name / description</strong> <code>string</code></p><p>名称与描述</p><p><strong>status / archived</strong> <code>string / bool</code></p><p><code>status</code> 固定为 <code>published</code>；<code>archived</code> 表示是否已归档</p><p><strong>version</strong> <code>int</code></p><p>发布版本号，创建后为 1</p><p><strong>script / input_schema</strong> <code>string / object</code></p><p>完整脚本与输入 Schema</p><p><strong>created_at / updated_at</strong> <code>string</code></p><p>创建 / 最近修改时间，ISO 8601</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwc-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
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

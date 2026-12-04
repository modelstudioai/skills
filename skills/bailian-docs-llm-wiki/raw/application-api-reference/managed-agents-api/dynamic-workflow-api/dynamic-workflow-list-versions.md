---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions
---

# 列出 Dynamic Workflow 版本

分页查询指定动态工作流的已发布版本，按版本号倒序返回。

<a id="前提"></a>

<a id="h-dwv-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwv-endpoint"></a>

## 接口

**GET** `/dynamic_workflows/{workflow_id}/versions`

<table><tbody><tr><td><a id="h-dwv-path"></a><h2>路径参数</h2><p><strong>workflow_id</strong> <code>string</code> <strong>（必选）</strong></p><p>工作流 ID，格式 <code>wf_&amp;lt;ULID&amp;gt;</code></p><a id="h-dwv-query"></a><h2>Query 参数</h2><p><strong>limit</strong> <code>int</code> <strong>（可选）</strong></p><p>单页条数，范围 1～100，默认 20</p><p><strong>page</strong> <code>string</code> <strong>（可选）</strong></p><p>分页游标。首次不传，后续传上一次响应的 <code>next_page</code></p></td><td><a id="h-dwv-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl &quot;$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions?limit=20&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwv-dto"></a><h3>响应字段</h3><p><strong>data</strong> <code>array</code></p><p>已发布版本摘要列表，按版本号倒序。每项包含 <code>id</code>、<code>type</code>、<code>name</code>、<code>description</code>、<code>status</code>、<code>archived</code>、<code>version</code>、<code>created_at</code>、<code>updated_at</code>；<code>script</code> 与 <code>input_schema</code> 固定为 <code>null</code></p><p><strong>next_page</strong> <code>string / null</code></p><p>下一页游标，为上一页最后一个公开版本号的字符串；<code>null</code> 表示已到末页</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwv-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
  &quot;data&quot;: [
    {
      &quot;id&quot;: &quot;wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot;,
      &quot;type&quot;: &quot;dynamic_workflow&quot;,
      &quot;name&quot;: &quot;sum-workflow&quot;,
      &quot;description&quot;: &quot;两个整数求和&quot;,
      &quot;status&quot;: &quot;published&quot;,
      &quot;archived&quot;: false,
      &quot;version&quot;: 3,
      &quot;script&quot;: null,
      &quot;input_schema&quot;: null,
      &quot;created_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
      &quot;updated_at&quot;: &quot;2026-11-21T10:15:00Z&quot;
    }
  ],
  &quot;next_page&quot;: &quot;2&quot;,
  &quot;request_id&quot;: &quot;req_example&quot;
}
</code></pre></td></tr></tbody></table>

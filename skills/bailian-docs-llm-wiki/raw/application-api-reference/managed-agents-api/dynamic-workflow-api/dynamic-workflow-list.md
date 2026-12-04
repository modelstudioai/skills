---
source_url: https://help.aliyun.com/zh/model-studio/dynamic-workflow-list
---

# 列出 Dynamic Workflow

分页查询工作空间下的动态工作流，默认只返回未归档记录。

<a id="前提"></a>

<a id="h-dwl-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-dwl-endpoint"></a>

## 接口

**GET** `/dynamic_workflows`

<table><tbody><tr><td><a id="h-dwl-query"></a><h2>Query 参数</h2><p><strong>limit</strong> <code>int</code> <strong>（可选）</strong></p><p>单页条数，范围 1～100，默认 20</p><p><strong>page</strong> <code>string</code> <strong>（可选）</strong></p><p>分页游标。首次不传，后续传上一次响应的 <code>next_page</code> 翻下一页</p><p><strong>include_archived</strong> <code>bool</code> <strong>（可选）</strong></p><p>是否包含已归档工作流，默认 <code>false</code></p></td><td><a id="h-dwl-eg"></a><h2>请求示例</h2><a id="code-block"></a><pre class="language-bash"><code>curl &quot;$AGENTSTUDIO_URL/dynamic_workflows?limit=20&amp;include_archived=true&quot; \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></td></tr></tbody></table>

<table><tbody><tr><td><a id="h-dwl-dto"></a><h3>响应字段</h3><p><strong>data</strong> <code>array</code></p><p>工作流摘要列表，按工作流 ID 倒序。每项包含 <code>id</code>、<code>type</code>、<code>name</code>、<code>description</code>、<code>status</code>、<code>archived</code>、<code>version</code>、<code>created_at</code>、<code>updated_at</code>；<code>script</code> 与 <code>input_schema</code> 固定为 <code>null</code></p><p><strong>next_page</strong> <code>string / null</code></p><p>下一页游标；<code>null</code> 表示已到末页</p><p><strong>request_id</strong> <code>string</code></p><p>本次请求的唯一标识</p></td><td><a id="h-dwl-resp"></a><h2>响应示例</h2><a id="code-block-2"></a><pre class="language-json"><code>{
  &quot;data&quot;: [
    {
      &quot;id&quot;: &quot;wf_01M7RMD9PRNVEPY2QKW1MA36TE&quot;,
      &quot;type&quot;: &quot;dynamic_workflow&quot;,
      &quot;name&quot;: &quot;sum-workflow&quot;,
      &quot;description&quot;: &quot;两个整数求和&quot;,
      &quot;status&quot;: &quot;published&quot;,
      &quot;archived&quot;: false,
      &quot;version&quot;: 2,
      &quot;script&quot;: null,
      &quot;input_schema&quot;: null,
      &quot;created_at&quot;: &quot;2026-11-19T01:00:00Z&quot;,
      &quot;updated_at&quot;: &quot;2026-11-20T08:30:00Z&quot;
    }
  ],
  &quot;next_page&quot;: null,
  &quot;request_id&quot;: &quot;req_example&quot;
}
</code></pre></td></tr></tbody></table>

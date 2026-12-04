---
source_url: https://help.aliyun.com/zh/model-studio/decision-model-api
---

# 决策模型 API

调用 POST /compatible-mode/v1/systemone 接口使用百炼决策模型（decision-model / decision-model-preview），一次前向返回分类、评分、是非判断及其概率分布与置信度，不生成文本。适用于工单分流、内容审核、智能体路由与结果校验等高频结构化决策场景。

<a id="前提条件"></a>

<a id="dm-010"></a>

## 前提条件

已创建 API Key 并配置为环境变量 `DASHSCOPE_API_KEY`。配置方法请参见[配置 API Key 到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。

> **重要**
>
> **预览版在线体验**：在编写代码前，可先通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 在线体验决策模型。选择预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助），输入业务内容并运行模型，查看判断结果、概率分布与 Token 用量，再修改条件观察结果变化。

<a id="请求说明"></a>

<a id="dm-020"></a>

## 请求说明

**协议**：TypeSafe System One（`POST /compatible-mode/v1/systemone`）

一次请求携带业务 `state` 与若干 typed 问题（`choice` / `noul` / `score`），模型一次前向返回每个问题的判定结果与概率分布，其中 `choice` 与 `score` 额外返回置信度，**不生成文本**，因此延迟与成本与输出长度无关。

**请求地址**

调用时请将 `{WorkspaceId}` 替换为业务空间 ID，详见[地域与域名](../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

| 地域 | Endpoint |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 美国（弗吉尼亚）<br>`decision-model` | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 德国（法兰克福）<br>`decision-model` | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 日本（东京）<br>`decision-model` | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 中国香港<br>`decision-model` | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1/systemone` |

<table><tbody><tr><td><a id="请求参数"></a><a id="dm-100"></a><h2>请求参数</h2><p><strong>Content-Type</strong> · <code>String</code> · Header · 必选</p><p>请求类型：<code>application/json</code>。</p><p><strong>Authorization</strong> · <code>String</code> · Header · 必选</p><p>API-Key，格式：<code>Bearer $DASHSCOPE_API_KEY</code>。</p><p><strong>model</strong> · <code>String</code> · Body · 必选</p><p>模型名，取值：</p><ul><li><code>decision-model</code>：正式版。<a href="../../model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md">模型详情</a>。</li><li><code>decision-model-preview</code>（<a href="../../product-updates/service-announcements/product-announcements.md#announcement-118907">2026 年 12 月 14 日下线</a>）</li></ul><p><strong>state</strong> · <code>String / Object / Array</code> · Body · 必选</p><p>待决策的业务状态：工单文本、对话或结构化对象（对象会被序列化后送模型）。</p><p>以下图像输入参数用于正式版 <code>decision-model</code>。</p><p><strong>image</strong> · <code>Object</code> · Body · 可选</p><p>单图输入，图片对全部问题可见，题目无需再引用。与 <code>images</code>、<code>assets</code> 互斥。</p><a id="accordion-image-对象属性"></a><section><p>image 对象属性</p><div><p><strong>image.url</strong> · <code>String</code> · Body · 二选一</p><p>可公开访问的 HTTP/HTTPS 图像 URL，或 <code>data:image/png;base64,...</code> 格式的 Base64 Data URL（MIME 类型应与图像文件一致）。服务端会实际下载；跳转逐跳重新校验协议，禁止跳到 FTP 等非 HTTP(S) 协议。</p><p><strong>image.data_base64</strong> · <code>String</code> · Body · 二选一</p><p>图片字节的纯 Base64，不带 <code>data:image/...;base64,</code> 前缀。带前缀会返回 <code>IMAGE_BASE64_INVALID</code>；Data URL 请改用 <code>url</code>。</p><p><strong>image.type</strong> · <code>String</code> · Body · 可选</p><p>固定 <code>image</code>。在 <code>image</code> / <code>images</code> 中可省略，在 <code>assets</code> 中必填。</p></div></section><p><strong>images</strong> · <code>Array&lt;Object&gt;</code> · Body · 可选</p><p>多图输入，非空数组，元素格式与 <code>image</code> 相同。全部图片对全部问题可见，无法指定某题只看某张图。与 <code>image</code>、<code>assets</code> 互斥。</p><p><strong>assets</strong> · <code>Object</code> · Body · 可选</p><p>asset ID → 图片对象 的映射。key 为调用方自定义的非空字符串，即该图片的 asset ID。与 <code>image</code> / <code>images</code> 互斥（三者最多出现一个，显式 <code>null</code> 也算出现）。</p><p>与 <code>image</code> / <code>images</code> 的关键差别：<code>assets</code> 中的图片不会自动对所有问题可见，而是按 ID 被引用的位置决定作用域——写在 <code>state</code> 里共享给全部题目，写在某题的 <code>instructions</code> / <code>criteria</code> 里则只属于该题。这使「多张图 + 每道题各看一张」成为可能，同时避免把无关图片塞进每道题的上下文。</p><a id="accordion-assets-对象属性"></a><section><p>assets 对象属性</p><div><p><strong>assets.&lt;asset_id&gt;.type</strong> · <code>String</code> · Body · 必填</p><p>固定 <code>image</code>。在 <code>assets</code> 中不可省略，缺失返回 <code>IMAGE_TYPE_INVALID</code>。</p><p><strong>assets.&lt;asset_id&gt;.url</strong> · <code>String</code> · Body · 二选一</p><p>可公开访问的 HTTP/HTTPS 图像 URL，或 Base64 Data URL。服务端会实际下载；跳转逐跳重新校验协议，禁止跳到 FTP 等非 HTTP(S) 协议。</p><p><strong>assets.&lt;asset_id&gt;.data_base64</strong> · <code>String</code> · Body · 二选一</p><p>图片字节的纯 Base64，不带 Data URL 前缀。<code>url</code> 与 <code>data_base64</code> 必须恰好一个非空，否则返回 <code>IMAGE_SOURCE_INVALID</code>。图片对象不接受未定义的字段，传入其他字段返回 <code>INVALID_FIELD</code>；历史字段 <code>format</code> 仍可携带，其值被忽略，实际格式按字节判定。</p></div></section><p>图像输入可通过 HTTP 调用，也可使用 DashScope Python SDK 2.1.0 及以上经 <code>extra_body</code> 透传 <code>image</code> / <code>images</code> / <code>assets</code>；它们尚未成为 <code>client.decision.create</code> 的具名参数。DashScope Java SDK 暂不支持图像输入，请使用 HTTP 调用。</p><p><strong>questions</strong> · <code>Object</code> · Body · 必选</p><p>问题表。key 为调用方自定义的问题 id；value 为问题对象，字段如下。</p><a id="accordion-问题对象属性"></a><section><p>问题对象属性</p><div><p><strong>type</strong> · <code>String</code> · 必选</p><p>问题类型，取值：</p><ul><li><code>choice</code>：多选一</li><li><code>noul</code>：是否判断</li><li><code>score</code>：有序量表</li></ul><p><strong>instructions</strong> · <code>String / Object / Array</code> · 可选</p><p>问题描述或评判标准，可为字符串、对象或数组。使用 <code>assets</code> 时，可在字符串值中引用 asset ID，把图片绑定到本题。</p><p><strong>criteria</strong> · <code>Object / Array</code> · 视类型</p><ul><li><code>choice</code>：选项名 → 选项描述 的映射（1–255 项，建议给全量选项并补 <code>other</code> 兜底）。</li><li><code>noul</code>：可选 <code>{&quot;true&quot;:…, &quot;false&quot;:…}</code> 描述。</li><li><code>score</code>：从低到高的等级描述数组（2–255 级，建议 3–7 级且每级可清晰区分）。</li></ul></div></section><strong>接口限制与建议</strong><ul><li>问题数上限 16（延迟随问题数近线性增长）。</li><li><code>choice</code> 选项 ≤ 255。</li><li><code>score</code> 等级 2–255（建议 3–7 级）。</li><li>上下文上限 <code>decision-model</code> 为 268,288 Token；<code>decision-model-preview</code> 为 65,536 Token，超长 <code>state</code> 会被拒绝。</li></ul></td><td><a id="请求示例"></a><a id="dm-400"></a><h2>请求示例</h2><ul><li><strong>Python</strong>：DashScope SDK <strong>2.0.1 及以上</strong>（<code>client.decision.create</code>），SDK 会根据业务空间与地域自动拼接端点；图像输入需 <strong>2.1.0 及以上</strong>（经 <code>extra_body</code> 透传）。安装：<code>pip install -U &quot;dashscope&gt;=2.0.1&quot;</code>，参见<a href="../preparations/install-sdk.md">安装 SDK</a>。</li><li><strong>Java</strong>：DashScope SDK <strong>2.23.3 及以上</strong>（<code>DecisionModel.call</code>），Maven 依赖坐标为 <code>com.alibaba:dashscope-sdk-java</code>，完整接口说明参见<a href="https://dashscope.github.io/dashscope-sdk-java/zh/">DashScope Java SDK 官方文档</a>。</li><li>调用失败时，Python SDK 抛出 <code>DashScopeError</code> 异常，Java SDK 抛出 <code>ApiException</code>。</li></ul><a id="sec-tabs"></a><section><a id="图像输入示例"></a><section><a id="图像输入示例-h4"></a><h4>图像输入示例</h4><a id="sec-tabs-2"></a><section><a id="图片-url-curl"></a><section><a id="图片-url-curl-h4"></a><h4>图片 URL（curl）</h4><a id="code-block"></a><pre class="language-bash"><code>curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
  -H 'Content-Type: application/json' \
  -d '{
    &quot;model&quot;: &quot;decision-model&quot;,
    &quot;state&quot;: &quot;请看图片内容做判断。&quot;,
    &quot;image&quot;: {&quot;url&quot;: &quot;https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg&quot;},
    &quot;questions&quot;: {
      &quot;animal&quot;: {
        &quot;type&quot;: &quot;choice&quot;,
        &quot;instructions&quot;: &quot;图中有什么？&quot;,
        &quot;criteria&quot;: {&quot;dog&quot;: &quot;狗&quot;, &quot;cat&quot;: &quot;猫&quot;, &quot;other&quot;: &quot;其他&quot;}
      }
    }
  }'
</code></pre></section><a id="base64-图片-python"></a><section><a id="base64-图片-python-h4"></a><h4>Base64 图片（Python）</h4><p>将 <code>/path/to/screenshot.png</code> 替换为本地 PNG 截图路径。多图时，将 <code>image</code> 替换为 <code>images: [{&quot;url&quot;: ...}, ...]</code>。</p><a id="code-block-2"></a><pre class="language-python"><code>import base64
import json
import os
import urllib.request

with open(&quot;/path/to/screenshot.png&quot;, &quot;rb&quot;) as image_file:
    img_b64 = base64.b64encode(image_file.read()).decode()

body = {
    &quot;model&quot;: &quot;decision-model&quot;,
    &quot;state&quot;: &quot;请根据工单截图判断用户遇到的问题。&quot;,
    &quot;image&quot;: {&quot;url&quot;: f&quot;data:image/png;base64,{img_b64}&quot;},
    &quot;questions&quot;: {
        &quot;error_code&quot;: {
            &quot;type&quot;: &quot;choice&quot;,
            &quot;instructions&quot;: &quot;截图中显示的错误码是什么？&quot;,
            &quot;criteria&quot;: {&quot;E-7788&quot;: &quot;磁盘空间不足&quot;, &quot;500&quot;: &quot;HTTP 500&quot;, &quot;other&quot;: &quot;其他或未出现&quot;},
        },
        &quot;escalate&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否需要立即通知值班人员？&quot;},
        &quot;severity&quot;: {
            &quot;type&quot;: &quot;score&quot;,
            &quot;instructions&quot;: &quot;问题严重程度？&quot;,
            &quot;criteria&quot;: [&quot;轻微&quot;, &quot;部分功能受影响&quot;, &quot;核心功能不可用&quot;, &quot;严重业务/安全影响&quot;],
        },
    },
}
request = urllib.request.Request(
    &quot;https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone&quot;,
    data=json.dumps(body).encode(),
    headers={
        &quot;Authorization&quot;: f&quot;Bearer {os.environ['DASHSCOPE_API_KEY']}&quot;,
        &quot;Content-Type&quot;: &quot;application/json&quot;,
    },
)
with urllib.request.urlopen(request) as response:
    print(json.dumps(json.load(response), ensure_ascii=False, indent=2))
</code></pre></section><a id="dashscope-python"></a><section><a id="dashscope-python-h4"></a><h4>DashScope Python</h4><p>需要 DashScope Python SDK 2.1.0 及以上。</p><a id="code-block-3"></a><pre class="language-python"><code>import os

import dashscope

# 以下为华北2（北京）地域的配置，调用时请将&quot;{WorkspaceId}&quot;替换为真实的业务空间ID，各地域的配置不同。
# 图像输入的 image/images 尚未成为 create 的具名参数，经 extra_body 透传后与 state、questions 一并进入请求体。
client = dashscope.Client(
    # 若没有将API Key配置到环境变量中，请将下行替换为自己的API Key：api_key=&quot;sk-xxx&quot;
    api_key=os.getenv(&quot;DASHSCOPE_API_KEY&quot;),
    workspace=&quot;{WorkspaceId}&quot;,
    region=&quot;cn-beijing&quot;,
)

result = client.decision.create(
    model=&quot;decision-model&quot;,
    state=&quot;请看图片内容做判断。&quot;,
    questions={
        &quot;animal&quot;: {&quot;type&quot;: &quot;choice&quot;, &quot;instructions&quot;: &quot;图中有什么？&quot;,
                   &quot;criteria&quot;: {&quot;dog&quot;: &quot;狗&quot;, &quot;cat&quot;: &quot;猫&quot;, &quot;other&quot;: &quot;其他&quot;}},
    },
    # 本地图片可先转成 Base64 Data URL 再传入（格式见上方 Base64 示例）；多图改为 images: [{&quot;url&quot;: ...}, ...]
    extra_body={&quot;image&quot;: {&quot;url&quot;: &quot;https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg&quot;}},
)

print(result.answers[&quot;animal&quot;].choice)   # 选中选项
print(result.usage.input_tokens, result.latency_ms)
</code></pre></section></section></section><a id="售后工单双截图-assets"></a><section><a id="售后工单双截图-assets-h4"></a><h4>售后工单双截图（assets）</h4><p>用户声称商品已签收，要求核实并放款。订单图显示“待收货”，物流图显示“派送中”且无签收记录。<code>order_status</code> 只引用订单图，<code>signed</code> 只引用物流图，<code>payout_risk</code> 同时引用两张图。<code>state</code> 不包含 asset ID，因此图片不会自动共享。</p><a id="code-block-4"></a><pre class="language-python"><code>import json
import os
import urllib.request

ORDER_IMAGE_URL = &quot;https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f96b6.png&quot;
TRACKING_IMAGE_URL = &quot;https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f96b5.png&quot;

body = {
    &quot;model&quot;: &quot;decision-model&quot;,
    &quot;state&quot;: {
        &quot;ticket_id&quot;: &quot;AS-20261203-0417&quot;,
        &quot;customer_claim&quot;: &quot;用户称商品已签收但订单仍显示待收货，要求核实并放款。&quot;,
        &quot;evidence&quot;: &quot;两张截图由用户在工单中上传，各题已绑定对应截图。&quot;,
    },
    &quot;assets&quot;: {
        &quot;order_page&quot;: {&quot;type&quot;: &quot;image&quot;, &quot;url&quot;: ORDER_IMAGE_URL},
        &quot;tracking_page&quot;: {&quot;type&quot;: &quot;image&quot;, &quot;url&quot;: TRACKING_IMAGE_URL},
    },
    &quot;questions&quot;: {
        &quot;order_status&quot;: {
            &quot;type&quot;: &quot;choice&quot;,
            &quot;instructions&quot;: {
                &quot;question&quot;: &quot;这张订单截图中的订单状态是什么？&quot;,
                &quot;screenshot&quot;: &quot;order_page&quot;,
            },
            &quot;criteria&quot;: {
                &quot;pending_payment&quot;: &quot;待付款&quot;,
                &quot;pending_delivery&quot;: &quot;待收货&quot;,
                &quot;completed&quot;: &quot;已完成&quot;,
                &quot;refunded&quot;: &quot;已退款&quot;,
                &quot;other&quot;: &quot;其他或无法判断&quot;,
            },
        },
        &quot;signed&quot;: {
            &quot;type&quot;: &quot;noul&quot;,
            &quot;instructions&quot;: {
                &quot;question&quot;: &quot;这张物流截图是否显示包裹已签收？&quot;,
                &quot;screenshot&quot;: &quot;tracking_page&quot;,
            },
            &quot;criteria&quot;: {&quot;true&quot;: &quot;已签收&quot;, &quot;false&quot;: &quot;未签收或无签收记录&quot;},
        },
        &quot;payout_risk&quot;: {
            &quot;type&quot;: &quot;score&quot;,
            &quot;instructions&quot;: {
                &quot;question&quot;: &quot;结合这两张截图，用户诉求与证据是否一致？&quot;,
                &quot;order&quot;: &quot;order_page&quot;,
                &quot;tracking&quot;: &quot;tracking_page&quot;,
            },
            &quot;criteria&quot;: [
                &quot;证据一致，可自动放款&quot;,
                &quot;证据基本一致，建议抽查&quot;,
                &quot;证据不足，需人工复核&quot;,
                &quot;证据与诉求矛盾，应拒绝放款&quot;,
            ],
        },
    },
}

request = urllib.request.Request(
    &quot;https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone&quot;,
    data=json.dumps(body).encode(),
    headers={
        &quot;Authorization&quot;: f&quot;Bearer {os.environ['DASHSCOPE_API_KEY']}&quot;,
        &quot;Content-Type&quot;: &quot;application/json&quot;,
    },
)
with urllib.request.urlopen(request) as response:
    result = json.load(response)

print(result[&quot;answers&quot;][&quot;order_status&quot;][&quot;choice&quot;])
print(result[&quot;answers&quot;][&quot;signed&quot;][&quot;noul&quot;])
print(result[&quot;answers&quot;][&quot;payout_risk&quot;][&quot;score&quot;])
print(result[&quot;usage&quot;][&quot;input_tokens&quot;], result[&quot;latency_ms&quot;])
</code></pre></section><a id="工单分流示例"></a><section><a id="工单分流示例-h4"></a><h4>工单分流示例</h4><p>一次请求同时完成“派单团队 choice”“是否升级 noul”“严重度 score”三项决策。以下以华北2（北京）地域为例。</p><a id="sec-tabs-3"></a><section><a id="dashscope-python-2"></a><section><a id="dashscope-python-2-h4"></a><h4>DashScope Python</h4><a id="code-block-5"></a><pre class="language-python"><code>import os

import dashscope

# 以下为华北2（北京）地域的配置，调用时请将&quot;{WorkspaceId}&quot;替换为真实的业务空间ID，各地域的配置不同。
# 决策模型端点固定挂在业务空间网关的 compatible-mode 路径下，SDK 会根据 workspace 与 region 自动拼接。
client = dashscope.Client(
    # 若没有将API Key配置到环境变量中，请将下行替换为自己的API Key：api_key=&quot;sk-xxx&quot;
    api_key=os.getenv(&quot;DASHSCOPE_API_KEY&quot;),
    workspace=&quot;{WorkspaceId}&quot;,
    region=&quot;cn-beijing&quot;,
)

result = client.decision.create(
    model=&quot;decision-model&quot;,
    state={&quot;ticket_id&quot;: &quot;T-1001&quot;, &quot;content&quot;: &quot;订单支付后超过 24 小时仍未到账，用户无法继续使用核心服务。&quot;},
    questions={
        &quot;department&quot;: {&quot;type&quot;: &quot;choice&quot;, &quot;instructions&quot;: &quot;应该由哪个团队处理？&quot;,
                       &quot;criteria&quot;: {&quot;billing&quot;: &quot;支付、退款和账单问题&quot;, &quot;technical&quot;: &quot;产品故障和集成问题&quot;}},
        &quot;escalate&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否需要立即通知值班人员？&quot;},
        &quot;severity&quot;: {&quot;type&quot;: &quot;score&quot;, &quot;instructions&quot;: &quot;这个问题有多严重？&quot;,
                     &quot;criteria&quot;: [&quot;轻微问题，不影响功能&quot;, &quot;部分功能受影响，但存在替代方案&quot;,
                                  &quot;核心功能不可用，没有替代方案&quot;, &quot;造成严重业务或安全影响&quot;]},
    },
)

print(result.answers[&quot;department&quot;].choice)   # 选中选项
print(result.answers[&quot;escalate&quot;].noul)       # P(yes)
print(result.answers[&quot;severity&quot;].score)      # 概率加权等级索引
print(result.usage.input_tokens, result.latency_ms)
</code></pre></section><a id="dashscope-java"></a><section><a id="dashscope-java-h4"></a><h4>DashScope Java</h4><a id="code-block-6"></a><pre class="language-java"><code>import com.alibaba.dashscope.decision.DecisionModel;
import com.alibaba.dashscope.decision.DecisionModelParam;
import com.alibaba.dashscope.decision.DecisionModelResult;
import com.alibaba.dashscope.decision.DecisionQuestion;
import com.alibaba.dashscope.utils.JsonUtils;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class DecisionDemo {
  public static void main(String[] args) throws Exception {
    // API Key 默认从环境变量 DASHSCOPE_API_KEY 读取。
    // 构造参数为业务空间 ID 与地域，SDK 会拼接
    // https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1/systemone
    Map&lt;String, Object&gt; state = new HashMap&lt;&gt;();
    state.put(&quot;ticket_id&quot;, &quot;T-1001&quot;);
    state.put(&quot;content&quot;, &quot;订单支付后超过 24 小时仍未到账，用户无法继续使用核心服务，要求立即处理。&quot;);

    Map&lt;String, String&gt; options = new LinkedHashMap&lt;&gt;();
    options.put(&quot;billing&quot;, &quot;支付、退款和账单问题&quot;);
    options.put(&quot;technical&quot;, &quot;产品故障和集成问题&quot;);

    List&lt;String&gt; levels = Arrays.asList(
        &quot;轻微问题，不影响功能&quot;,
        &quot;部分功能受影响，但存在替代方案&quot;,
        &quot;核心功能不可用，没有替代方案&quot;,
        &quot;造成严重业务或安全影响&quot;);

    Map&lt;String, DecisionQuestion&gt; questions = new LinkedHashMap&lt;&gt;();
    questions.put(&quot;department&quot;, DecisionQuestion.choice(&quot;应该由哪个团队处理？&quot;, options));
    questions.put(&quot;escalate&quot;, DecisionQuestion.noul(&quot;是否需要立即通知值班人员？&quot;));
    questions.put(&quot;severity&quot;, DecisionQuestion.score(&quot;这个问题有多严重？&quot;, levels));

    DecisionModelParam param = DecisionModelParam.builder()
        .model(&quot;decision-model&quot;)
        .state(state)
        .questions(questions)
        .build();

    DecisionModel decisionModel = new DecisionModel(&quot;{WorkspaceId}&quot;, &quot;cn-beijing&quot;);
    DecisionModelResult result = decisionModel.call(param);

    System.out.println(JsonUtils.toJson(result));
  }
}
</code></pre></section><a id="typesafe-python"></a><section><a id="typesafe-python-h4"></a><h4>TypeSafe Python</h4><a id="code-block-7"></a><pre class="language-python"><code>import os
from typesafe_sdk import TypeSafeClient

client = TypeSafeClient(
    api_key=os.environ[&quot;DASHSCOPE_API_KEY&quot;],
    base_url=&quot;https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode&quot;,
)

result = client.system_one(
    model=&quot;decision-model&quot;,
    state={&quot;ticket_id&quot;: &quot;T-1001&quot;, &quot;content&quot;: &quot;订单支付后超过 24 小时仍未到账，用户无法继续使用核心服务。&quot;},
    questions={
        &quot;department&quot;: {&quot;type&quot;: &quot;choice&quot;, &quot;instructions&quot;: &quot;应该由哪个团队处理？&quot;,
                       &quot;criteria&quot;: {&quot;billing&quot;: &quot;支付、退款和账单问题&quot;, &quot;technical&quot;: &quot;产品故障和集成问题&quot;}},
        &quot;escalate&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否需要立即通知值班人员？&quot;},
        &quot;severity&quot;: {&quot;type&quot;: &quot;score&quot;, &quot;instructions&quot;: &quot;这个问题有多严重？&quot;,
                     &quot;criteria&quot;: [&quot;轻微问题，不影响功能&quot;, &quot;部分功能受影响，但存在替代方案&quot;,
                                  &quot;核心功能不可用，没有替代方案&quot;, &quot;造成严重业务或安全影响&quot;]},
    },
)

print(result.answers[&quot;department&quot;])   # choice, confidence, probabilities
print(result.answers[&quot;escalate&quot;])     # noul P(yes)
print(result.answers[&quot;severity&quot;])     # score, legend, probabilities
</code></pre></section><a id="curl"></a><section><a id="curl-h4"></a><h4>curl</h4><a id="code-block-8"></a><pre class="language-bash"><code>curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
  -H 'Content-Type: application/json' \
  -d '{
    &quot;model&quot;: &quot;decision-model&quot;,
    &quot;state&quot;: {&quot;ticket_id&quot;: &quot;T-1001&quot;, &quot;content&quot;: &quot;订单支付后超过 24 小时仍未到账，用户无法继续使用核心服务，要求立即处理。&quot;},
    &quot;questions&quot;: {
      &quot;department&quot;: {&quot;type&quot;: &quot;choice&quot;, &quot;instructions&quot;: &quot;应该由哪个团队处理？&quot;,
                     &quot;criteria&quot;: {&quot;billing&quot;: &quot;支付、退款和账单问题&quot;, &quot;technical&quot;: &quot;产品故障和集成问题&quot;}},
      &quot;escalate&quot;:   {&quot;type&quot;: &quot;noul&quot;,  &quot;instructions&quot;: &quot;是否需要立即通知值班人员？&quot;},
      &quot;severity&quot;:   {&quot;type&quot;: &quot;score&quot;, &quot;instructions&quot;: &quot;这个问题有多严重？&quot;,
                     &quot;criteria&quot;: [&quot;轻微问题，不影响功能&quot;, &quot;部分功能受影响，但存在替代方案&quot;,
                                  &quot;核心功能不可用，没有替代方案&quot;, &quot;造成严重业务或安全影响&quot;]}
    }
  }'
</code></pre></section></section></section><a id="是非判断示例"></a><section><a id="是非判断示例-h4"></a><h4>是非判断示例</h4><p>对一个 <code>noul</code> 问题返回 P(yes) 概率，0=否 1=是。以下以华北2（北京）地域为例。</p><a id="sec-tabs-4"></a><section><a id="dashscope-python-3"></a><section><a id="dashscope-python-3-h4"></a><h4>DashScope Python</h4><a id="code-block-9"></a><pre class="language-python"><code>import os

import dashscope

client = dashscope.Client(
    # 若没有将API Key配置到环境变量中，请将下行替换为自己的API Key：api_key=&quot;sk-xxx&quot;
    api_key=os.getenv(&quot;DASHSCOPE_API_KEY&quot;),
    workspace=&quot;{WorkspaceId}&quot;,
    region=&quot;cn-beijing&quot;,
)

result = client.decision.create(
    model=&quot;decision-model&quot;,
    state=&quot;这段评论是否在索要退款？&quot;,
    questions={&quot;refund&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否在索要退款？&quot;}},
)

print(result.answers[&quot;refund&quot;].noul)   # P(yes)
</code></pre></section><a id="dashscope-java-2"></a><section><a id="dashscope-java-2-h4"></a><h4>DashScope Java</h4><a id="code-block-10"></a><pre class="language-java"><code>import com.alibaba.dashscope.decision.DecisionModel;
import com.alibaba.dashscope.decision.DecisionModelParam;
import com.alibaba.dashscope.decision.DecisionModelResult;
import com.alibaba.dashscope.decision.DecisionQuestion;
import java.util.LinkedHashMap;
import java.util.Map;

public class DecisionDemo {
  public static void main(String[] args) throws Exception {
    Map&lt;String, DecisionQuestion&gt; questions = new LinkedHashMap&lt;&gt;();
    questions.put(&quot;refund&quot;, DecisionQuestion.noul(&quot;是否在索要退款？&quot;));

    DecisionModelParam param = DecisionModelParam.builder()
        .model(&quot;decision-model&quot;)
        .state(&quot;这段评论是否在索要退款？&quot;)
        .questions(questions)
        .build();

    DecisionModel decisionModel = new DecisionModel(&quot;{WorkspaceId}&quot;, &quot;cn-beijing&quot;);
    DecisionModelResult result = decisionModel.call(param);

    System.out.println(result.getAnswers().get(&quot;refund&quot;).getNoul());   // P(yes)
  }
}
</code></pre></section><a id="typesafe-python-2"></a><section><a id="typesafe-python-2-h4"></a><h4>TypeSafe Python</h4><a id="code-block-11"></a><pre class="language-python"><code>import os
from typesafe_sdk import TypeSafeClient

client = TypeSafeClient(
    api_key=os.environ[&quot;DASHSCOPE_API_KEY&quot;],
    base_url=&quot;https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode&quot;,
)

result = client.system_one(
    model=&quot;decision-model&quot;,
    state=&quot;这段评论是否在索要退款？&quot;,
    questions={&quot;refund&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否在索要退款？&quot;}},
)

print(result.answers[&quot;refund&quot;])   # noul P(yes)
</code></pre></section><a id="curl-2"></a><section><a id="curl-2-h4"></a><h4>curl</h4><a id="code-block-12"></a><pre class="language-bash"><code>curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
  -H 'Content-Type: application/json' \
  -d '{
    &quot;model&quot;: &quot;decision-model&quot;,
    &quot;state&quot;: &quot;这段评论是否在索要退款？&quot;,
    &quot;questions&quot;: {
      &quot;refund&quot;: {&quot;type&quot;: &quot;noul&quot;, &quot;instructions&quot;: &quot;是否在索要退款？&quot;}
    }
  }'
</code></pre></section></section></section></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="返回参数"></a><a id="dm-300"></a><h2>返回参数</h2><p><strong>model</strong> · <code>String</code></p><p>模型名回显。</p><p><strong>request_id</strong> · <code>String</code></p><p>请求 ID，用于问题排查。</p><p><strong>answers</strong> · <code>Object</code></p><p>答案表，key 与请求中的问题 id 一一对应，value 为答案对象，字段如下。</p><a id="accordion-答案对象属性"></a><section><p>答案对象属性</p><div><p><strong>type</strong> · <code>String</code></p><p>与问题类型一致（<code>choice</code> / <code>noul</code> / <code>score</code>）。</p><p><strong>choice</strong> · <code>String</code></p><p><code>choice</code> 类型：选中的选项名。</p><p><strong>noul</strong> · <code>Float</code></p><p><code>noul</code> 类型：P(yes)，0=否 1=是。</p><p><strong>score</strong> · <code>Float</code></p><p><code>score</code> 类型：等级索引的概率加权期望，可落在两级之间（如 <code>1.43</code>）。</p><p><strong>probabilities</strong> · <code>Object</code></p><p>每个选项 / 等级的概率（和为 1）。</p><p><strong>confidence</strong> · <code>Float</code></p><p>该答案的置信度（<code>choice</code> / <code>score</code> 类型返回）。</p><p><strong>legend</strong> · <code>Object</code></p><p><code>score</code> 类型：等级索引 → 等级描述。</p></div></section><p><strong>usage</strong> · <code>Object</code></p><p>计量信息：</p><ul><li><code>input_tokens</code>（Integer）：输入 token 数。</li></ul><p><strong>latency_ms</strong> · <code>Float</code></p><p>服务端耗时（毫秒）。</p></td><td><a id="返回示例"></a><a id="dm-500"></a><h2>返回示例</h2><a id="sec-tabs-5"></a><section><a id="工单分流示例-2"></a><section><a id="工单分流示例-2-h4"></a><h4>工单分流示例</h4><p>以下为工单分流示例的返回结果（节选），概率与置信度以实际返回为准。</p><a id="code-block-13"></a><pre class="language-json"><code>{
  &quot;model&quot;: &quot;decision-model&quot;,
  &quot;request_id&quot;: &quot;7b986c65-b223-9341-b5f0-b988e27ecaac&quot;,
  &quot;answers&quot;: {
    &quot;department&quot;: {
      &quot;type&quot;: &quot;choice&quot;,
      &quot;choice&quot;: &quot;billing&quot;,
      &quot;confidence&quot;: 0.88,
      &quot;probabilities&quot;: {&quot;billing&quot;: 0.94, &quot;technical&quot;: 0.06}
    },
    &quot;escalate&quot;: {
      &quot;type&quot;: &quot;noul&quot;,
      &quot;noul&quot;: 0.99
    },
    &quot;severity&quot;: {
      &quot;type&quot;: &quot;score&quot;,
      &quot;score&quot;: 2.25,
      &quot;confidence&quot;: 0.91,
      &quot;legend&quot;: {
        &quot;0&quot;: &quot;轻微问题，不影响功能&quot;,
        &quot;1&quot;: &quot;部分功能受影响，但存在替代方案&quot;,
        &quot;2&quot;: &quot;核心功能不可用，没有替代方案&quot;,
        &quot;3&quot;: &quot;造成严重业务或安全影响&quot;
      },
      &quot;probabilities&quot;: {&quot;0&quot;: 0.0, &quot;1&quot;: 0.01, &quot;2&quot;: 0.73, &quot;3&quot;: 0.26}
    }
  },
  &quot;usage&quot;: {&quot;input_tokens&quot;: 125},
  &quot;latency_ms&quot;: 52.9
}
</code></pre></section><a id="售后工单双截图示例"></a><section><a id="售后工单双截图示例-h4"></a><h4>售后工单双截图示例</h4><p>使用 <code>assets</code> 按题绑定两张截图时，返回如下（节选）。订单状态为 <code>pending_delivery</code>，<code>signed</code> 接近 0，最高风险档的概率约为 0.87。概率、置信度、Token 用量和耗时会随模型版本与输入变化，以实际调用为准。</p><a id="code-block-14"></a><pre class="language-json"><code>{
  &quot;model&quot;: &quot;decision-model&quot;,
  &quot;request_id&quot;: &quot;15a284ab-4d04-91e2-9f09-76491dae8008&quot;,
  &quot;answers&quot;: {
    &quot;order_status&quot;: {
      &quot;type&quot;: &quot;choice&quot;,
      &quot;choice&quot;: &quot;pending_delivery&quot;,
      &quot;confidence&quot;: 0.9999901652336121,
      &quot;probabilities&quot;: {
        &quot;pending_payment&quot;: 3.6634898492593493e-7,
        &quot;pending_delivery&quot;: 0.9999921321868896,
        &quot;completed&quot;: 0.0000033668684409349225,
        &quot;refunded&quot;: 4.810578957403777e-8,
        &quot;other&quot;: 0.000004223978066875134
      }
    },
    &quot;signed&quot;: {
      &quot;type&quot;: &quot;noul&quot;,
      &quot;noul&quot;: 0.00005330973363015801
    },
    &quot;payout_risk&quot;: {
      &quot;type&quot;: &quot;score&quot;,
      &quot;score&quot;: 2.8109508976340294,
      &quot;confidence&quot;: 0.810950911603868,
      &quot;legend&quot;: {
        &quot;0&quot;: &quot;证据一致，可自动放款&quot;,
        &quot;1&quot;: &quot;证据基本一致，建议抽查&quot;,
        &quot;2&quot;: &quot;证据不足，需人工复核&quot;,
        &quot;3&quot;: &quot;证据与诉求矛盾，应拒绝放款&quot;
      },
      &quot;probabilities&quot;: {
        &quot;0&quot;: 0.011254648678004742,
        &quot;1&quot;: 0.037222571671009064,
        &quot;2&quot;: 0.08083999902009964,
        &quot;3&quot;: 0.8706827759742737
      }
    }
  },
  &quot;usage&quot;: {
    &quot;input_tokens&quot;: 3011
  },
  &quot;latency_ms&quot;: 574.7
}
</code></pre></section></section></td></tr></tbody></table>

<a id="图片引用与作用域"></a>

<a id="dm-assets-refs"></a>

## 图片引用与作用域

-   字符串值必须与 asset ID 完全相等才算引用。不解析子串、Markdown 图片语法或对象键。例如 `{"screenshot":"order_page"}` 引用图片，`{"screenshot":"见 order_page 截图"}` 不引用。
-   `state` 中引用的图片共享给全部问题；某题的 `instructions` 或 `criteria` 描述中引用的图片只进入该题。一题可引用多个 ID。
-   每个 asset 至少被引用一次，否则整个请求返回 `ASSET_UNREFERENCED`，不会静默丢图。
-   图片按 `state`、该题 `instructions`、各候选描述的模板块顺序附加；对象按键的字典序、数组按元素顺序遍历。图片附在引用文本之后，并带 `Asset "<ID>"` 标签。同题内同一 ID 只附加一次。
-   建议使用 `order_page`、`tracking_page` 等语义化 ID。ID 会进入模型文本；避免与业务文本已有字符串值重名，否则会被当成图片引用。

<a id="assets-与-image-images-的关系"></a>

<a id="dm-assets-choice"></a>

## assets 与 image/images 的关系

`image` / `images` 是共享图片的便捷入口：服务端生成 `__image_1`、`__image_2` 等内部 ID，避开与业务文本重名，并将原始 `state` 包装为包含 `content` 和 `images` 的对象；`assets` 保留原始 `state`。

所有问题看同一张图时可用 `image`；所有问题看同一组图时可用 `images`。需要每题只看特定图片或图片与业务字段对应时，使用 `assets` 按题绑定，避免无关图片进入各题上下文。两条路径的输入 Token 开销不同；具体用量与判定结果以实际调用为准。

<a id="容量与格式限制"></a>

<a id="dm-assets-limits"></a>

## 容量与格式限制

-   每题最多 4 张图；同一 asset 被多题引用时，在每题各计一次。每请求最多 16 个图片 asset，URL 与 Base64 合计；不同 ID 即使 URL 或字节相同也分别计数，不做内容去重。超限直接拒绝，不丢图、不截断。
-   仅支持可完整解码的单帧 JPEG、PNG、WebP。格式按实际字节判定，不依赖 URL 后缀或 `Content-Type`；处理 EXIF 旋转后转换为 RGB。
-   单图下载预算默认 30 秒，整请求期限默认 30 秒。任一图片失败则整个请求失败，不返回部分答案。单图字节数、像素数及请求体大小由部署配置决定，无固定公开上限；配置容量后会执行大小预检。

<a id="图片相关错误码"></a>

<a id="dm-assets-errors"></a>

## 图片相关错误码

错误响应包含 `error_code`、定位字段的 JSON Pointer `details.field` 和失败阶段 `details.stage`。协议或取值非法使用 `InvalidParameter`；容量超限使用 `ValidationError`。下列参数错误返回 HTTP 400，源站不可用和请求超时除外。

<a id="accordion-错误码与触发条件"></a>

错误码与触发条件

-   `MEDIA_FIELDS_CONFLICT` · HTTP 400 · `InvalidParameter` · `schema`：同时出现多个媒体字段（含 null）。
-   `MEDIA_FIELD_INVALID` · HTTP 400 · `InvalidParameter` · `schema`：image 不是对象或 images 不是非空数组。
-   `ASSET_ID_INVALID` · HTTP 400 · `InvalidParameter` · `schema`：ID 为空或空白字符串。
-   `IMAGE_TYPE_INVALID` · HTTP 400 · `InvalidParameter` · `schema`：缺少 type 或值不是 image。
-   `IMAGE_SOURCE_INVALID` · HTTP 400 · `InvalidParameter` · `schema`：url 与 data\_base64 不是恰好一个非空。
-   `IMAGE_URL_INVALID` · HTTP 400 · `InvalidParameter` · `schema`：URL 协议或 Data URL 非法。
-   `INVALID_FIELD` · HTTP 400 · `InvalidParameter` · `schema`：未定义的图片字段（format 除外）。
-   `ASSET_UNREFERENCED` · HTTP 400 · `InvalidParameter` · `references`：asset 没有整串匹配的引用。
-   `IMAGE_NOT_SUPPORTED` · HTTP 400 · `InvalidParameter` · `limits`：部署未开启图片能力。
-   `IMAGE_COUNT_EXCEEDED` · HTTP 400 · `ValidationError` · `limits`：单题超过 4 张图。
-   `IMAGE_REQUEST_COUNT_EXCEEDED` · HTTP 400 · `ValidationError` · `limits`：请求超过 16 个图片 asset，在下载或解码前拒绝。
-   `IMAGE_BASE64_INVALID` · HTTP 400 · `InvalidParameter` · `decode`：不是严格的纯 Base64。
-   `IMAGE_EMPTY_DATA` · HTTP 400 · `InvalidParameter` · `decode`：图片数据为空。
-   `IMAGE_FORMAT_UNSUPPORTED` · HTTP 400 · `InvalidParameter` · `decode`：实际格式不是 JPEG、PNG、WebP。
-   `IMAGE_MULTIFRAME_UNSUPPORTED` · HTTP 400 · `InvalidParameter` · `decode`：动图或多帧图片。
-   `IMAGE_DECODE_FAILED` · HTTP 400 · `InvalidParameter` · `decode`：图片无法完整解码。
-   `IMAGE_PIXELS_EXCEEDED` · HTTP 400 · `ValidationError` · `decode`：像素数超过部署上限。
-   `IMAGE_URL_UNAVAILABLE` · HTTP 400 · `InvalidParameter` · `download`：图片 URL 返回非 2xx。
-   `IMAGE_HOST_NOT_FOUND` · HTTP 400 · `InvalidParameter` · `download`：图片主机无法解析。
-   `IMAGE_BYTES_EXCEEDED` · HTTP 400 · `ValidationError` · `download`：图片字节数超过部署上限。
-   `IMAGE_DOWNLOAD_TIMEOUT` · HTTP 400 · `InvalidParameter` · `download`：下载超出单图预算（默认 30 秒），可重试。
-   `IMAGE_UPSTREAM_UNAVAILABLE` · HTTP 503 · `ServiceUnavailable` · `download`：图片源站不可用，HTTP 503 / ServiceUnavailable，可重试。
-   `REQUEST_TIMEOUT` · HTTP 500 · `ResponseTimeout` · `request`：整请求期限到期（默认 30 秒），HTTP 500 / ResponseTimeout，可重试。

<a id="code-block-15"></a>

```json
{
  "code": "InvalidParameter",
  "error_code": "ASSET_UNREFERENCED",
  "message": "<400> InternalError.Algo.InvalidParameter: [ASSET_UNREFERENCED] Asset tracking_page has no matching full-string reference.",
  "details": {"stage": "references", "asset_id": "tracking_page", "field": "/assets/tracking_page"},
  "request_id": "0cd8d01b-a8c2-4ceb-9f11-f8dbc6a31d6b"
}
```

<a id="错误码"></a>

<a id="dm-600"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[错误信息](../preparations/error-code.md)。

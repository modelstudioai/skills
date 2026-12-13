---
source_url: https://help.aliyun.com/zh/model-studio/multimodal-sdk-server-proxy
---

# 使用服务端代理访问方式接入移动端SDK

通过自建服务端代理转发移动端 SDK 的 WebSocket 流量，真实 API Key 只保留在服务器，降低移动端密钥泄漏风险。

移动端 App 在客户端代码中硬编码或存储永久 API Key，容易因反编译、抓包或日志输出而泄漏，危害与防范手段参见[API Key 泄漏防范](../model-user-guide/security-and-compliance/api-key-leak-prevention.md)。本文介绍服务端代理接入方案：手机连接您自己的服务器，由服务器使用真实 API Key 连接百炼服务，手机端 API Key 填写任意非空占位值（例如 `placeholder`）或您系统自定义的安全 token，真实 Key 全程不出服务器。

<a id="方案选择与配套防护"></a>

## 方案选择与配套防护

移动端接入推荐以下两种方案，可按是否已有自建服务端选择：

-   **服务端代理（本文）**：真实 API Key 完全保留在服务器，代理替换鉴权后转发流量，适合需要统一用户鉴权、访问控制和用量管理的场景。
-   **临时 API Key**：由服务端生成短时效的临时 API Key 下发客户端，客户端直连百炼服务，适合不便自建代理的场景，参见[生成临时 API Key](../model-api-reference/more-about-models/generate-temporary-api-key.md)。

无论采用哪种方案，建议同时在管控台完成以下防护：

1.  **使用独立业务空间**：为移动端业务分配非默认业务空间和独立 API Key，隔离权限与成本，缩小单个 Key 泄漏的影响面，参见[一业务一 Key 与业务空间隔离](../model-user-guide/security-and-compliance/api-key-leak-prevention.md#one-key-per-business)。
2.  **开启免费额度用完即停**：在控制台[免费额度](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota)页面，对非预期使用的模型开启用完即停，免费额度耗尽时自动停止服务，避免意外扣费，参见[免费额度用完即停](../model-user-guide/test-1/new-free-quota.md#d1cb80ac11i92)。
3.  **设置费用限额**：为业务空间或单个 API Key 设置预算与告警，并开启达预算即停，参见[预算管理](../model-user-guide/test-1/budget-management.md)。

<a id="架构"></a>

## 架构

手机 SDK 以占位 API Key 通过 WSS（默认 443 端口）连接您的代理服务器；代理依次完成连接接入、鉴权替换（使用服务端 API Key）、上游建联（独立连接百炼服务）和双向转发，文本、音频等数据原样转发。

![服务端代理架构：手机 SDK 经客户代理服务器连接百炼服务](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f9742.png)

<a id="客户端配置"></a>

## 客户端配置

| SDK 配置 | 填写内容 |
| --- | --- |
| 服务地址 | `wss://客户域名/api-ws/v1/inference`，默认 443 端口 |
| API Key | 任意非空占位值，例如 `placeholder` |

客户域名应指向运行代理的服务器，并使用与域名匹配的 TLS 证书。

<a id="服务端配置"></a>

## 服务端配置

下载示例包，复制其中的 `.env.example` 为服务器本机的 `.env.local`，由服务器管理员填写以下两项：

<a id="code-block"></a>

```dotenv
UPSTREAM_URL=wss://dashscope.aliyuncs.com/api-ws/v1/inference
DASHSCOPE_API_KEY=YOUR_SERVER_KEY
```

-   `UPSTREAM_URL`：百炼服务地址，**不是客户代理域名**，默认值通常不需要修改。
-   `DASHSCOPE_API_KEY`：服务器真实 API Key，**不是手机的占位值**。不要提交到仓库、写进 App、打印到日志或贴到聊天里。

代理默认使用 WSS、443 端口。本地直接运行示例进行测试时，也需要在服务器部署环境中提供证书和私钥路径：

<a id="code-block-2"></a>

```bash
export TLS_CERT_FILE="/absolute/path/to/server-chain.pem"
export TLS_KEY_FILE="/absolute/path/to/server.key.pem"
```

确保本地服务同样以 WSS 和 443 端口提供访问。

<a id="示例选择"></a>

## 示例选择

下载[示例压缩包](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/files/6a4b3c2d1e0f9743.zip)，包含 Node.js、Python、Go、Java、Nginx 五种实现示例和证书生成脚本，可作为开发模板。环境要求、启动命令和调试步骤参见压缩包内各示例目录的 README。

示例用于理解和验证链路，不是完整生产网关。上线前您需要接入自己的用户鉴权、访问控制和用量管理等。

<a id="代理行为与限制"></a>

## 代理行为与限制

-   为每条手机连接建立一条独立的百炼服务连接，用服务器 Key 替换手机的占位鉴权。
-   原样转发文本、音频等数据，不检查或修改 Start、app\_id、workspace\_id 等业务内容。
-   WebSocket 连接数据原样转发，不自动重连或重发消息；连接出错时明确结束，避免重复对话。
-   四种应用示例（Node.js、Python、Go、Java）还包含并发、消息大小、发送超时和失联检查。Nginx 是字节转发通道，不能照搬应用示例的消息大小和心跳限制。业务 HeartBeat 仍由 SDK 发送并转发。

<a id="常见问题"></a>

## 常见问题

| 现象 | 先检查什么 |
| --- | --- |
| 启动失败 | Key 是否填写、证书路径是否正确、443 是否被占用或没有权限 |
| 证书不受信任 | 客户端是否信任签发 CA、证书是否过期、服务器是否提供完整链 |
| 域名/IP 不匹配 | 连接地址是否出现在证书 SAN 中，改端口不能解决这个问题 |
| 502/504 | 服务器能否访问百炼服务、真实 Key 是否有效、上游握手是否失败或超时 |
| 429 | 已达到同时连接数量上限 |
| 1009 | 消息太大，或待发送数据超过示例的限制 |

`/healthz` 返回正常只说明代理在运行，不代表百炼服务已连接，更不代表完整对话成功。最终应使用实际 APP 验证握手、Start 返回和完整对话。

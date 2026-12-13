# application use cases

百炼应用（智能体 / RAG 应用）可以通过 AppFlow 无代码集成到网站、企业微信、微信公众号和钉钉等渠道，也可以基于本地知识库自建检索链路、仅把生成环节交给云端模型 API。本页汇总各场景的通用架构、关键参数、接入方式与已知限制，便于开发者选型和排障。完整教程索引见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 场景总览

| 场景 | 检索位置 | 集成方式 | 教程 |
| --- | --- | --- | --- |
| 网站 AI 助手 | 云端知识库 | AppFlow「AI 助手」+ Web 页面集成脚本 | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 AI 助手 | 云端知识库 | AppFlow 连接流 + 企业微信自建应用 API 接收消息 | [在企业微信集成AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号智能客服 | 云端知识库 | AppFlow 连接流（区分是否已认证） | [10分钟实现微信公众号智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉 AI 机器人 | 云端知识库 | AppFlow 连接流 + 钉钉机器人 HTTP 回调 | [在钉钉创建AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG | 本地向量库 | Python + LlamaIndex/Gradio，云端调用千问 API | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

## 通用架构

渠道类场景的链路一致：

```
用户消息 → 渠道应用（网站/企微/公众号/钉钉）
        → AppFlow（连接流或 AI 助手，持有百炼凭证）
        → 百炼应用（应用 ID 指定，规划模型 + 知识库检索）
        → 回复原路返回
```

所有渠道都需要先在百炼侧完成三件事：

1. 创建智能体应用，在配置页选择模型、编写角色 Prompt（例：`你叫小助，可以帮助用户解答产品选购、使用等方面的问题。`）。
2. 在右侧调试区验证后**发布**应用；未发布的应用无法被 API 调用。
3. 获取 **应用 ID**（我的应用 / 应用管理页面的应用卡片）与 **API Key**（API Key 页面创建，完整密钥仅在创建时显示一次）。

## 支持的模型与功能

- **渠道场景模型**：网站教程默认使用**智能模式（`AUTO`）**由平台自动平衡成本与效果，也可显式指定 `千问-Plus` 等模型；企微/公众号/钉钉教程统一以 `千问-Plus` 为示例（效果、速度、成本均衡）。
- **本地 RAG 场景模型**：可选 `qwen-max`（效果优先）、`qwen-plus`（均衡）、`qwen3.5-flash`（速度与价格优先）。
- **嵌入模型**：本地 RAG 默认调用百炼 embedding API；可切换为本地部署模型（示例为 ModelScope 的 `iic/nlp_gte_sentence-embedding_chinese-large`）。
- **RAG 能力**：云端知识库支持文档解析、切片、向量化与检索；本地方案支持结构化（xlsx/csv）与非结构化（pdf/docx）数据、临时文件问答与持久化知识库。
- **扩展能力**（钉钉场景）：AppFlow 中追加 SLS 日志节点记录对话；使用 AI 卡片模板展示引用文档来源；在卡片中渲染 DeepSeek 思考过程：

```html
<font color="grey-400"> 思考过程： {{Node2.reasoning}} </font> <br><br> 推理结果： {{Node2.text}}
```

## 关键参数

### 百炼应用侧

| 参数 | 说明 |
| --- | --- |
| 模型 / 智能模式 `AUTO` | 规划区域的模型选择，`AUTO` 由平台自动选模 |
| 提示词（Prompt） | 设定角色与回答风格，如限制回答长度 |
| 温度 | 越高生成随机性越大 |
| 最大回复长度 | 生成 token 上限 |
| 携带上下文轮数 | 设为 1 表示不参考历史对话 |
| 召回片段数 | 检索返回的相关文本段数量，越大信息越多但噪声也越多 |
| 相似度阈值 | 剔除低于该分值的片段；为 0 表示不剔除 |
| 知识调用方式 | 旧版应用可设为**必定调用**；文件处理支持全文引用 / 切片检索 / 自定义处理 |

### AppFlow 侧

| 渠道 | 必填凭证与参数 |
| --- | --- |
| 网站 | 百炼 API Key、**应用 Id**、站点选择（公共云国内站）、**业务空间标识 AgentKey**；Web 集成选择**匿名方式**并复制悬浮挂件部署脚本 |
| 企业微信 | 企业 ID、应用 AgentId、Secret；百炼 API Key、应用 Id；产出 **WebhookUrl / Token / EncodingAESKey / IP 白名单** |
| 微信公众号 | 公众号 AppID（扫码授权，须主管理员账号）、百炼 API Key、应用 ID |
| 钉钉 | Client ID、Client Secret；百炼 API Key、应用 Id；模版类型保持**公共模版**；产出 WebhookUrl |

## 使用方式

### 网站嵌入

1. AppFlow 控制台 → **模型服务 > AI 助手** → 创建 AI 助手，类型选**智能体 Agent**。
2. **导入模型**选择阿里云百炼，新建连接凭证填入 API Key；参数配置填入应用 Id 与 AgentKey。
3. **集成 > web 页面集成**，创建集成并配置样式、头像、预置问题。
4. 在集成页底部**登录配置 > 匿名方式**复制悬浮挂件脚本，粘贴到网站 HTML 指定位置后重新部署。可用官方 `index.html` 模板本地预览，或用函数计算 FC 模板一键部署示例站点。

### 企业微信

创建企业内部应用 → 用 AppFlow「企业微信自建应用大模型自动回复」模板建流 → 在应用详情**设置 API 接收**填入 WebhookUrl、Token、EncodingAESKey → 将 AppFlow 给出的 IP 加入**企业可信 IP** → 搜索应用发消息验证。

### 微信公众号

按认证状态选择不同模板：已认证走**客服消息**接口；未认证只能使用**被动回复**，响应必须在 **5 秒**内完成。授权后 AppFlow 自动完成公众号服务器配置，填入应用 ID 后发布即可对话。

### 钉钉

创建钉钉应用（需开发者权限）→ 开通 `Card.Streaming.Write`、`Card.Instance.Write` 权限 → AppFlow 建流拿到 WebhookUrl → 添加机器人能力，**消息接收模式必须选 HTTP 模式**并填入 WebhookUrl → 创建版本并发布 → 群内添加机器人后 @ 提问。

### 本地 RAG

```bash
# Python 3.9 ~ 3.12
pip install -r requirements.txt
# 将百炼 API Key 配置到环境变量后启动
uvicorn main:app --port 7866
```

访问 `http://127.0.0.1:7866` 进入 Gradio 界面。目录约定：`File/Unstructured`（非结构化）、`File/Structured`（结构化）、`VectorStore`（知识库）。切换本地嵌入模型时，取消 `chat.py` 与 `create_kb.py` 中相关注释：

```python
from langchain_community.embeddings import ModelScopeEmbeddings
from llama_index.embeddings.langchain import LangchainEmbedding
embeddings = ModelScopeEmbeddings(model_id="modelscope/iic/nlp_gte_sentence-embedding_chinese-large")
EMBED_MODEL = LangchainEmbedding(embeddings)
```

提示词在 `chat.py` 的 `prompt_template` 中修改；页面底部**通过 API 使用**可获取 Gradio 自动生成的 API 文档用于业务集成。

## 限制和注意事项

- **应用版本差异**：网站教程基于新版智能体（Agent 2.0），知识库需先创建**知识检索服务**并发布，再在应用的**知识库 > 检索策略**中关联；企微/公众号/钉钉教程仍使用旧版智能体入口，直接在应用配置中挂载知识库。

> **注意**：新旧版应用的知识库引用路径不通用。新版必须「知识库 → 知识检索服务（发布）→ 应用关联」，旧版为「数据连接上传 → 创建知识库 → 应用直接添加知识库」。按旧版截图在新版控制台操作会找不到对应入口。

> **注意**：计费口径不一致。[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 明确指出 AppFlow AI 助手本身不收费，但模型调用、知识库实例运行、函数计算 FC 均按各自产品计费，新用户免费额度不能覆盖全部资源；而企微/钉钉/公众号教程仍保留「免费额度可完全覆盖」「0 元」的旧表述。以实际计费规则为准，勿据此估算成本。

> **注意**：模型名称在不同文档中不统一（`千问-Plus`/`千问Flash` 与 `qwen-plus`/`qwen3.5-flash`）。集成时以控制台模型选择器和 API 文档中的实际模型 ID 为准。

- **业务空间一致性**：智能体与 API Key 必须属于同一业务空间，`AgentKey` 填错会鉴权失败。
- **钉钉**：AppFlow 仅支持 HTTP 模式，选 Stream 模式不会返回消息。
- **企业微信**：一个可信 IP 只能服务于一个企业，复用会被判定为第三方服务商导致接口不可用；域名主体校验不通过时需使用企业自有备案域名（AppFlow 域名管理 CNAME）或 Nginx/计算巢代理转发。
- **微信公众号**：开启服务器配置后原有自定义菜单会失效，未认证账号无法二者兼得；已认证账号可通过 `menu/create` 接口重建菜单。AppFlow 的**运行一次**不含消息输入，测试报错属正常现象。
- **文件限制**：云端知识库单文档最大 100 MB 或 1000 页、单图片 20 MB、单次最多 200 个文件，解析通常需 1~6 分钟；本地 RAG 临时文件支持 pdf/docx/txt/xlsx/csv，持久化非结构化仅支持 pdf/docx，受 embedding API 限流影响不建议传入超过 100 MB 的文件；临时文件优先级高于知识库，页面刷新后丢失。
- **本地环境**：Windows 若报 `DLL load failed while importing _cext`，执行 `pip install msvc-runtime`；使用本地嵌入模型可能需要安装 VC++ Redistributable。
- **上线前**：建议组织业务人员参与人工评测，效果不达预期时依次优化提示词、补充知识、调整切分策略与召回参数。

## 常见故障速查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | API Key 状态、AgentKey 与智能体是否同业务空间、应用 Id 是否正确 |
| 网站 `Failed to stream content` | 前端请求地址仍为示例默认值（如 `/chat`）；挂件脚本非本账号集成页生成；用 F12 查看实际请求 |
| 公众号无回复 | AppFlow 运行日志定位失败节点；应用 Id 含空格或填错；认证状态与模板不匹配；公众号凭证错误 |
| 企微域名校验失败 | 配置企业自有域名或内网代理（ECS/托管实例/计算巢 Nginx） |
| 钉钉机器人不回复 | 消息接收模式是否为 HTTP；卡片权限是否开通；应用版本是否发布 |

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)



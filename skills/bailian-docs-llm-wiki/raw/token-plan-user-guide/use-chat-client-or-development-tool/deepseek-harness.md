---
source_url: https://help.aliyun.com/zh/model-studio/deepseek-harness
---

# DeepSeek Harness

在 DeepSeek Harness（DSH）中使用阿里云百炼模型。

DSH 是 DeepSeek Harness 的常用简称，DSH 与 DeepSeek Harness 指同一个工具。

<a id="快速开始"></a>

<a id="dsh-quickstart-h"></a>

## 快速开始

<a id="dsh_install_h"></a>

1.  1
    
    启动 Web UI
    
    运行以下命令启动 DeepSeek Harness Web UI：
    
    <a id="code-block"></a>
    
    ```bash
    dsh web
    ```
    
    默认地址为 `http://127.0.0.1:3080`，本机启动时会自动打开浏览器。
    
2.  2
    
    获取 API Key
    
    根据计费方案获取对应的 API Key：
    
    -   Token Plan 个人版：[创建或查看 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)
    -   Token Plan 团队版：[分配坐席并获取 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list)
    -   按量计费：[百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key?spm=5176.28197581.0.0.307f29a4lC7Vbh)
    -   Coding Plan：[Coding Plan API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)
    
3.  3
    
    配置模型
    
    <a id="dsh_config_h"></a>
    
    在 Web UI 中进入 **设置 → 模型**，点击 **添加模型提供商**。Token Plan 使用内置 provider；按量计费和 Coding Plan 使用自定义模型 API。
    
    <a id="sec-tabs"></a>
    
    <a id="token-plan"></a>
    
    <a id="token-plan-h4"></a>
    
    #### Token Plan
    
    <a id="dsh_tpp_h"></a>
    
    <a id="dsh_tp_h"></a>
    
    在 **第三方模型提供商** 中选择 provider，填入上一步获取的 Token Plan API Key 并保存。模型列表由 DeepSeek Harness 内置目录提供。
    
    | 配置项 | 值 |
    | --- | --- |
    | Provider（个人版） | `qwen-token-plan-individual-cn` |
    | Provider（团队版） | `qwen-token-plan-cn` |
    | API 密钥 | 上一步获取的 Token Plan API Key |
    | 模型 | 由内置目录提供，可在模型目录中增减；套餐支持范围见[个人版](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)或[团队版](../token-plan-team-edition/token-plan-team-overview.md#tpto-h-models) |
    
    <a id="按量计费"></a>
    
    <a id="按量计费-h4"></a>
    
    #### 按量计费
    
    <a id="dsh_payg_h"></a>
    
    按量计费没有内置 provider，切换到 **自定义模型 API**。
    
    | 配置项 | 值 |
    | --- | --- |
    | Provider ID | `bailian`（可自定义） |
    | 显示名称 | Alibaba Cloud Model Studio（可自定义） |
    | 基础 URL | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 替换为 [Workspace ID](../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain) |
    | API 协议 | OpenAI Chat Completions |
    | API 密钥 | 上一步获取的百炼 API Key |
    | 模型 | 例如 `qwen3.8-max`、`qwen3.8-flash` |
    
    <a id="coding-plan"></a>
    
    <a id="coding-plan-h4"></a>
    
    #### Coding Plan
    
    <a id="dsh_cp_h"></a>
    
    Coding Plan 没有内置 provider，切换到 **自定义模型 API**。
    
    | 配置项 | 值 |
    | --- | --- |
    | Provider ID | `bailian-coding`（可自定义） |
    | 显示名称 | Alibaba Cloud Model Studio（可自定义） |
    | 基础 URL | `https://coding.dashscope.aliyuncs.com/v1` |
    | API 协议 | OpenAI Chat Completions |
    | API 密钥 | 上一步获取的 Coding Plan API Key |
    | 模型 | 填写[支持的文本生成模型](../coding-plan-guide/coding-plan.md) |
    
    保存后，在 Web UI 的模型选择器中选择已添加的模型。
    
4.  4
    
    验证
    
    <a id="dsh_verify_h"></a>
    
    在 Web UI 中发送一条消息，模型正常返回响应即表示配置成功。
    

<a id="通过配置文件接入"></a>

<a id="dsh-config-file-h"></a>

## 通过配置文件接入

除了上述方式，也可以通过配置文件接入。

1.  1
    
    打开或新建配置文件
    
    `~/.dsh/profiles/web/cordis.patch.yml`
    
2.  2
    
    写入配置
    
    按计费方案添加以下配置。只添加对应条目，不要覆盖已有配置。启动前设置 `BAILIAN_API_KEY` 环境变量：
    
    <a id="code-block-2"></a>
    
    ```bash
    export BAILIAN_API_KEY="YOUR_API_KEY"
    ```
    
    <a id="sec-tabs-2"></a>
    
    <a id="token-plan-个人版"></a>
    
    <a id="token-plan-个人版-h4"></a>
    
    #### Token Plan 个人版
    
    <a id="code-block-3"></a>
    
    ```yaml
    - id: llm-pi-ai
      config:
        providers:
          qwen-token-plan-individual-cn:
            apiKeyEnv: BAILIAN_API_KEY
            compat:
              supportsDeveloperRole: false
            models:
              - id: auto
              - id: qwen4-max
              - id: qwen4-35b-a3b
              - id: qwen3.8-max
              - id: qwen3.8-flash
              - id: qwen3.7-max
              - id: qwen3.7-plus
              - id: qwen3.6-flash
              - id: deepseek-v4.1-flash
              - id: deepseek-v4.1-flash-1017
              - id: deepseek-v4.1-flash-1214
              - id: deepseek-v4-pro
              - id: deepseek-v4-pro-0813
              - id: deepseek-v4-flash-0731
              - id: glm-5.4
              - id: glm-5.3
              - id: glm-5.2
    ```
    
    <a id="token-plan-团队版"></a>
    
    <a id="token-plan-团队版-h4"></a>
    
    #### Token Plan 团队版
    
    <a id="code-block-4"></a>
    
    ```yaml
    - id: llm-pi-ai
      config:
        providers:
          qwen-token-plan-cn:
            apiKeyEnv: BAILIAN_API_KEY
            compat:
              supportsDeveloperRole: false
            models:
              - id: auto
              - id: qwen4-max
              - id: qwen4-35b-a3b
              - id: qwen3.8-max
              - id: qwen3.8-flash
              - id: qwen3.7-max
              - id: qwen3.7-plus
              - id: qwen3.6-plus
              - id: qwen3.6-flash
              - id: deepseek-v4.1-flash
              - id: deepseek-v4.1-flash-1017
              - id: deepseek-v4.1-flash-1214
              - id: deepseek-v4-pro
              - id: deepseek-v4-pro-0813
              - id: deepseek-v4-flash-0731
              - id: kimi-k2.7-code
              - id: kimi-k2.6
              - id: kimi-k2.5
              - id: glm-5.4
              - id: glm-5.3
              - id: glm-5.2
              - id: glm-5.1
              - id: glm-5
              - id: MiniMax-M2.5
    ```
    
    <a id="按量计费-2"></a>
    
    <a id="按量计费-2-h4"></a>
    
    #### 按量计费
    
    将 `{WorkspaceId}` 替换为真实的 [Workspace ID](../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)：
    
    <a id="code-block-5"></a>
    
    ```yaml
    - id: llm-pi-ai
      config:
        providers:
          bailian:
            apiKeyEnv: BAILIAN_API_KEY
            api: openai-completions
            baseURL: https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
            compat:
              supportsDeveloperRole: false
            models:
              - id: qwen3.8-max
              - id: qwen3.7-plus
              - id: qwen3.8-flash
              - id: deepseek-v4-pro-0813
              - id: deepseek-v4.1-flash
    ```
    
    <a id="coding-plan-2"></a>
    
    <a id="coding-plan-2-h4"></a>
    
    #### Coding Plan
    
    <a id="code-block-6"></a>
    
    ```yaml
    - id: llm-pi-ai
      config:
        providers:
          bailian-coding:
            apiKeyEnv: BAILIAN_API_KEY
            api: openai-completions
            baseURL: https://coding.dashscope.aliyuncs.com/v1
            compat:
              supportsDeveloperRole: false
            models:
              - id: qwen3.7-plus
              - id: qwen3.6-plus
              - id: kimi-k2.5
              - id: glm-5
              - id: MiniMax-M2.5
              - id: qwen3.5-plus
    ```
    
    > **说明**
    >
    > Token Plan 使用内置 provider 时，`models` 可省略，DeepSeek Harness 会使用内置目录中的全部模型；上面的 `models` 列表用于显式限定模型。`auto` 不在内置目录中，需要保留时请显式写入 `models`。
    
    > **说明**
    >
    > 使用 qwen4-max 时，需要显式缓存可添加 `compat.cacheControlFormat: anthropic`；需要更高输出可设置 `maxTokens: 262144`。qwen4-max 的上下文长度为 1M Token；非思考模式最大输出 131,072 Token，思考与最终回答合计最大 262,144 Token；默认 reasoning\_effort=high，thinking\_budget=131072。
    

保存后重启 DeepSeek Harness，在模型选择器中选择已添加的模型。

<a id="错误码"></a>

<a id="dsh_error_h"></a>

## 错误码

配置过程中遇到报错，参考对应计费方案的常见问题文档：

-   Token Plan：[Token Plan 常见问题](../token-plan-guide/token-plan-faq.md#tpt-h-errors)
-   按量计费：[错误码](../../model-api-reference/preparations/error-code.md)
-   Coding Plan：[Coding Plan 常见问题](../coding-plan-guide/coding-plan-faq.md#e07ad90b4f3l0)

<a id="常见问题"></a>

<a id="dsh_faq_h"></a>

## 常见问题

<a id="accordion-如何按量计费接入节省计划与资源包"></a>

如何按量计费接入节省计划与资源包？

按量计费接入方式不变，使用百炼通用 API Key 和 Base URL。购买节省计划或资源包后自动生效，调用费用按抵扣顺序自动抵扣。详情参见[节省计划与资源包](../../model-user-guide/test-1/savings-plan-and-resource-package.md#h2-usage)。

<a id="accordion-fetch-available-models-返回-401-或模型列表为空"></a>

Fetch available models 返回 401 或模型列表为空

Token Plan 的内置 provider 直接读取 DeepSeek Harness 内置目录，不请求 `GET /models`。按量计费和 Coding Plan 的自定义 provider 会请求 Base URL 下的 `/models`，接口不支持或密钥无效时可能返回 401/404；此时在模型目录中手动添加模型 ID 即可。

<a id="dsh_faq_fetch_h"></a>

<a id="accordion-token-plan-应该选择哪个-provider"></a>

Token Plan 应该选择哪个 provider

个人版：中国站选择 `qwen-token-plan-individual-cn`，国际站选择 `qwen-token-plan-individual`。团队版：中国站选择 `qwen-token-plan-cn`，国际站选择 `qwen-token-plan`。

Provider 列表由 DeepSeek Harness 安装的 pi-ai 目录提供。旧版本（例如 pi-ai 1.3.0、DSH 0.1）没有个人版 provider；升级 DSH 到包含 pi-ai 1.7.0 及以上的版本后会出现。列表中没有个人版 provider 时，个人版选择团队版 provider，并只保留个人版支持的模型。自定义 Provider ID 必须使用小写。

<a id="dsh_faq_provider_h"></a>

<a id="accordion-报错-missing-credential"></a>

报错 MISSING\_CREDENTIAL

在 Web UI 的 **设置 → 模型** 中重新输入 API Key 并保存；或确认环境变量 `BAILIAN_API_KEY` 已设置并重启 DeepSeek Harness。

<a id="dsh_faq_missing_cred_h"></a>

<a id="accordion-报错-invalid-parameter-error-developer-is-not-one-of-system-assistant-user-tool-function"></a>

报错 invalid\_parameter\_error: developer is not one of \[system, assistant, user, tool, function\]

推理模型的系统提示词会以 `developer` 角色发送，百炼 OpenAI 兼容接口的 Chat Completions 协议只接受 `system`、`assistant`、`user`、`tool` 和 `function` 角色，因此请求被拒绝。Web UI 的设置表单没有该字段，需要编辑 `~/.dsh/profiles/web/cordis.patch.yml`，在已有的 `llm-pi-ai` 条目下，为对应 provider 添加以下配置（“通过配置文件接入”的示例已包含），保存后重启 DeepSeek Harness：

<a id="code-block-7"></a>

```yaml
        compat:
          supportsDeveloperRole: false
```

使用其他 provider 时替换 Provider ID。设置后系统提示词改用 `system` 角色发送。部分旧版本（例如 DSH 0.1）不支持该开关，请升级到最新版本。

<a id="dsh_faq_dev_role_h"></a>

<a id="accordion-配置后找不到已添加的模型"></a>

配置后找不到已添加的模型

重启 DeepSeek Harness，再在 Web UI 的模型选择器中选择。新增模型时，在 **设置 → 模型** 中编辑该提供商，在模型目录中添加模型 ID 并保存；也可以编辑 `cordis.patch.yml` 的 `models`。

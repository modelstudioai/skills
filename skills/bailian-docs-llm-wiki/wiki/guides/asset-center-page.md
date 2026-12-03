# asset center page

资产中心是百炼平台中统一管理、查看和调用各类 AI 资产（如模型、Prompt、知识库、工作流等）的核心界面。开发者可通过该页面快速定位已部署或已授权的资产，执行调试、版本切换、权限配置等操作。所有资产均按类型分类展示，并支持关键词搜索与标签筛选。

## 支持的模型/功能

资产中心当前支持以下资产类型：
- **大模型**：Qwen 系列（Qwen1.5、Qwen2、Qwen2.5）、Qwen-VL、Qwen-Audio（详见 [资产中心](../../raw/model-user-guide/asset-center-page.md)）；
- **Prompt 模板**：支持结构化 Prompt 的保存、复用与 A/B 测试；
- **知识库**：对接向量库的文档集合，支持增量更新与切片策略配置；
- **工作流（Workflow）**：可视化编排的多步骤 AI 流程，可发布为 API；
- **插件（Plugin）**：符合 OpenAPI 规范的外部服务封装（参见 [资产中心](../../raw/model-user-guide/asset-center-page.md)）。

> **注意**：原始文档中提及“支持 Llama 系列模型接入”，但当前平台控制台实际未开放 Llama 模型的注册入口，该描述已过时；请以控制台可用模型列表为准（[资产中心](../../raw/model-user-guide/asset-center-page.md)）。

## 关键参数

在资产中心操作单个资产时，以下参数常需关注：
- `asset_id`：全局唯一标识符，用于 API 调用（如 `/v1/assets/{asset_id}/invoke`）；
- `version`：模型/Prompt/工作流的版本号，默认为 `latest`，支持指定语义化版本（如 `v1.2.0`）；
- `visibility`：取值为 `private`（仅创建者可见）、`team`（团队内共享）或 `public`（平台级公开，需审核）；
- `input_schema` / `output_schema`：工作流与插件必需的 JSON Schema 定义，影响前端表单渲染与后端校验。

## 使用方式

1. 登录百炼控制台 → 进入「资产中心」页；
2. 选择左侧导航栏中的资产类型（如「模型」→「Qwen2.5」）；
3. 在列表中点击目标资产卡片，进入详情页；
4. 可执行：  
   - 点击「调试」发起实时推理请求；  
   - 点击「API 调用」获取 SDK 示例与 cURL 命令；  
   - 点击「版本管理」切换或回滚版本；  
   - 点击「权限设置」调整 `visibility` 与成员角色。

全部操作均通过 RESTful API 实现，完整接口定义见 [资产中心](../../raw/model-user-guide/asset-center-page.md)。

## 限制和注意事项

- 单个账号最多创建 500 个资产（含各类型），超出后需删除闲置资产方可新增；
- 工作流最大节点数为 50，嵌套深度限制为 5 层；
- 知识库上传单文件上限为 100 MB，总容量受团队配额约束；
- 所有资产的 `asset_id` 一经生成不可修改，重命名仅影响显示名称；
- 非 `admin` 角色无法修改 `public` 权限资产，且无法查看其他团队的 `team` 资产。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md)



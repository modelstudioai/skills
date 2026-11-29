# 技能（Skill）

技能（Skill）是百炼平台中封装前端逻辑、UI 交互与业务能力的可复用自动化单元，用于扩展大模型在特定场景下的执行能力（如 PDF 解析、文档摘要、周报生成等）。它以 ZIP 包为交付形态，通过标准化元数据声明行为契约，由平台统一托管、版本化管理并按需调用。

## 在百炼平台的不同场景中，这个概念如何使用

- **Agent 编排场景**：Skill 作为原子能力被 Agent 引用（如 `uses: my-org/pdf-summarizer@1.0`），在运行时由平台解析输入 Schema、校验权限，并路由至对应版本执行；支持与 MCP 工具协同编排，形成“模型推理 + 技能执行”闭环。
- **应用构建场景**：开发者可在应用配置中直接绑定已发布的 Skill，无需编写集成代码；前端可通过 SDK 触发 Skill 执行，并接收结构化结果或 UI 组件渲染指令（如弹窗、文件下载）。
- **能力分发场景**：通过 Agent Store 注册 Skill 后，支持设置 `visibility: public/org/private`，实现跨团队共享或上架市场；官方 Skill 经平台审核后对所有用户可见，自定义 Skill 默认仅本工作空间可用。
- **API 集成场景**：通过 Skill API（`/api/v1/skills`）完成全生命周期管理——创建即上传 ZIP 包，更新即发布新版本，删除即级联清除所有版本记录；调用方通过 `GET /skills/{skill_id}/versions/{version}/content` 获取预签名下载 URL。

## 关键参数和配置

- **`skill_id`**：Skill 唯一标识符，创建成功后由服务端返回（格式如 `sk_abc123`）；Agent Store 中注册时使用语义化 ID（如 `org-name/skill-name@v1.2.0`），二者通过后台映射关联。
- **`version`**：版本号严格采用 `major.minor` 格式（如 `1.0`），由服务端自动递增，不可手动指定；查询/下载必须显式传入该字段。
- **ZIP 包约束**：
  - 必须包含 UTF-8 或 GBK 编码的 `SKILL.md` 文件，其中声明 `name`（显示名）和 `description`（功能描述）；
  - 上传大小 ≤ 50 MB，解压后总大小 ≤ 100 MB；
  - 不支持嵌套 ZIP 或符号链接，安全扫描失败时响应中含 `error_info` 字段定位问题文件。
- **状态控制**：Skill 版本有四种状态：`checking`（审核中）、`active`（已发布）、`rejected`（审核未通过）、`deleted`（已删除）；自定义 Skill 的 `checking`/`rejected` 版本仍可通过版本 ID 查询详情（含错误信息），官方 Skill 的非 `active` 版本则不可访问。
- **可见性参数（Agent Store 场景）**：注册时需指定 `visibility`（`public`/`org`/`private`），`public` 技能需通过平台内容与安全审核，且 `openapi.yaml` 中敏感字段（如 `api_key`）必须标记 `x-bailian-sensitive: true`。

## 面向开发者，简洁实用

- ✅ **快速上手**：用 `curl -X POST ... -F "file=@my-skill-v1.0.zip"` 即可创建 Skill；确保 ZIP 内含合法 `SKILL.md` 即可触发自动校验。
- ✅ **调试要点**：调用失败优先检查 `request_id` 和错误码（如 `SKILL_INVALID_MD_FILE`、`SKILL_PACKAGE_TOO_LARGE`），详见 [Skill API 错误码文档](overview/errors-9f5f81ed72f2a1c6.md)。
- ✅ **版本演进**：每次 `POST /skills/{skill_id}/versions` 都会生成新 `version`，旧版本保持可用；删除 Skill 将**永久清除所有版本**，无回收站。
- ✅ **安全合规**：禁止在 ZIP 中打包可执行二进制、动态库或 shell 脚本；所有网络请求需经平台代理，不支持直连外部地址。
- ⚠️ **注意限制**：Skill API 分页满足 `pageNo × pageSize ≤ 10000`；Agent Store 中 `openapi.yaml` 文件上限 512 KB，描述长度上限 2048 字符。

## 关联主题页

- [overview](../api/overview.md)
- [overview 1efecd5ed9835b67](../api/overview-1efecd5ed9835b67.md)
- [agent store](../guides/agent-store.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [application support](../guides/application-support.md)



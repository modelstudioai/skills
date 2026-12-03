# changelog group

`changelog group` 是百炼 CLI 中用于批量管理模型更新日志的命令组，支持按模型、版本或时间范围检索和聚合变更记录。它面向模型开发者与运维人员，提供结构化输出（如 JSON/Markdown）以便集成到 CI/CD 或内部文档系统。该功能依赖平台后端统一日志服务，不直接访问模型仓库。

## 支持的模型/功能

- 支持所有已接入百炼平台的官方模型（如 `qwen-max`、`qwen-plus`、`qwen-turbo`）及用户私有微调模型（需具备 `model:read` 权限）  
- 功能包括：按模型 ID 查询历史变更、按语义版本号范围过滤、导出指定时间段内的全部变更摘要、生成版本间差异对比  
- 不支持对未发布模型（`draft` 状态）或已归档模型（`archived`）执行变更检索；此类限制详见 [更新日志](../../raw/cli/changelog-group.md)

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `--model` | string | 是 | 模型唯一标识（如 `qwen-max`），支持通配符 `qwen-*`（仅限 CLI v3.2.0+） |
| `--from-version` / `--to-version` | string | 否 | 语义版本号（如 `1.2.0`），用于范围查询；若仅指定其一，则默认另一端为最新/初始版本 |
| `--since` / `--until` | ISO8601 时间字符串 | 否 | 时间范围过滤（如 `2024-01-01T00:00:00Z`），精度至秒；注意时区必须为 UTC |
| `--format` | `json` \| `markdown` \| `text` | 否 | 默认为 `markdown`；JSON 格式包含完整字段（含 `commit_id`, `author`, `change_type`） |

> **注意**：`--since` 和 `--until` 在 v3.1.0 版本中存在时区解析缺陷（[更新日志](../../raw/cli/changelog-group.md) 中未明确标注），建议显式使用 `Z` 后缀并避免本地时区字符串。

## 使用方式

基础查询（获取 `qwen-max` 最近 5 条变更）：
```bash
bailian changelog group --model qwen-max --limit 5
```

版本差异对比（输出 `1.3.0` 到 `1.4.0` 的全部 breaking change）：
```bash
bailian changelog group --model qwen-plus \
  --from-version 1.3.0 --to-version 1.4.0 \
  --filter-type breaking --format json
```

批量导出多个模型的变更摘要（需配合 shell 脚本）：
```bash
for m in qwen-turbo qwen-plus; do
  bailian changelog group --model "$m" --since 2024-06-01T00:00:00Z --format markdown >> changelogs.md
done
```

## 限制和注意事项

- 单次请求最多返回 100 条记录（`--limit` 上限），分页需通过 `--offset` 手动实现，无游标式分页支持  
- 时间范围查询（`--since`/`--until`）最大跨度为 90 天，超出将报错 `date_range_too_large`；该限制在 [更新日志](../../raw/cli/changelog-group.md) 中有明确说明  
- 对私有模型执行查询时，若模型权限策略中禁用了 `changelog:read`，即使拥有 `model:read` 也无法获取任何变更条目（ACL 策略优先级高于模型归属）  
- 输出中的 `change_type` 字段值（如 `feature`/`fix`/`breaking`）由提交时的 PR 标签自动推断，非人工标注；若原始 PR 未打标签，该字段为空 —— 此行为与平台 Web 控制台展示逻辑一致，但 CLI 不提供 fallback 提示

## 来源文档

- [更新日志](../../raw/cli/changelog-group.md)



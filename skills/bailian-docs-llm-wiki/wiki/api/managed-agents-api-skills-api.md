# managed agents api skills api

Managed Agents API 的 Skills 模块允许开发者通过 zip 包封装工具组合与文档，实现技能的创建、版本管理及挂载。技能上传后需经过安全扫描，仅状态为 `active` 的版本可被智能体使用，且挂载时必须锁定具体版本号而非 `latest`。该模块提供了完整的 CRUD 接口及版本控制能力，支持自建（customer）与官方（official）两种来源的技能管理。

## 核心概念与生命周期

技能以 `.zip` 包形式存在，根目录必须包含 `SKILL.md` 文件用于声明名称与描述。所有操作均基于 RESTful API，需配置 Endpoint 与鉴权信息。

### 状态流转
技能及其版本具有明确的生命周期状态，直接影响其可用性：
*   **checking**：新建或上传新版本后的初始状态，正在进行安全扫描。
*   **active**：扫描通过，**唯一**可挂载到智能体的状态。
*   **rejected**：命中安全风险，不可挂载。可通过查询版本详情获取具体的错误原因。
*   **deleted**：技能已被删除。

> **注意**：在挂载技能到智能体时，**不能**将版本锁定为 `latest`，必须指定具体的版本号字符串。这是为了确保智能体行为的可复现性与稳定性。详见 [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) 中的响应字段说明。

## API 功能概览

Skills API 主要包含两类资源的操作：**Skill（技能实体）** 和 **Skill Version（技能版本）**。

### 1. 技能实体管理 (Skill)

| 操作 | HTTP 方法 | 路径 | 说明 |
| :--- | :--- | :--- | :--- |
| 创建 | POST | `/skills` | 从已上传的 `file_id` 创建新技能 |
| 查询 | GET | `/skills/{skill_id}` | 获取技能元数据及最新版本号 |
| 列出 | GET | `/skills` | Cursor 分页列出技能，支持按来源过滤 |
| 删除 | DELETE | `/skills/{skill_id}` | 删除技能及全部版本 |

#### 关键参数说明
*   **创建请求体**：仅包含 `file_id`。`name` 和 `description` 由服务端自动从 zip 包内的 `SKILL.md` 解析生成，无需手动传入。
*   **列表过滤**：支持 `source` 参数筛选 `customer`（自建）或 `official`（阿里云百炼官方），默认值为 `customer`。
*   **分页机制**：采用 Cursor 分页，首次请求不传 `page`，后续请求传入上一次响应中的 `next_page` 值。

### 2. 技能版本管理 (Skill Version)

每个技能可以拥有多个版本，版本 ID 格式为 `skillver_xxx`。

| 操作 | HTTP 方法 | 路径 | 说明 |
| :--- | :--- | :--- | :--- |
| 上传新版本 | POST | `/skills/{skill_id}/versions` | 为已有技能上传新的 zip 包 |
| 列出版本 | GET | `/skills/{skill_id}/versions` | 按版本号倒序返回所有版本 |
| 查询版本 | GET | `/skills/{skill_id}/versions/{version}` | 获取特定版本的元数据与状态 |
| 下载包 | GET | `/skills/{skill_id}/versions/{version}/content` | 获取 OSS 预签名 URL 下载 zip 包 |

#### 版本特性
*   **版本号生成**：上传新版本时，版本号由服务端自动生成，客户端无需指定。
*   **独立性**：上传新版本不会影响已挂载旧版本的智能体，确保线上服务稳定。
*   **错误排查**：若版本状态为 `rejected`，响应中的 `additional_properties.error_info` 会按文件路径列出具体的安全审查问题。

## 使用方式示例

以下展示如何通过 Python SDK 完成一个典型的工作流：上传文件 -> 创建技能 -> 检查状态 -> 挂载。

```python
# 1. 假设已通过 File API 上传 zip 包获得 file_id
file_id = "file_xxx"

# 2. 创建技能
skill = client.skills.create(file_id=file_id)
print(f"Created skill: {skill.id}, Status: {skill.status}")

# 3. 轮询等待状态变为 active (实际生产中建议使用回调或异步任务)
while skill.status == 'checking':
    import time
    time.sleep(5)
    skill = client.skills.retrieve(skill.id)

if skill.status == 'active':
    # 4. 挂载时需指定具体版本号，例如 latest_version
    print(f"Ready to mount version: {skill.latest_version}")
else:
    print("Skill rejected or failed.")
```

对于 Java 开发者，SDK 调用方式类似，需注意构建参数对象：

```java
// 创建技能
Skill skill = client.skills().create(SkillCreateParam.builder()
    .fileId("file_xxx").build());

// 查询特定版本
SkillVersion v = client.skills().retrieveVersion(skill.getId(), "1.0");
System.out.println(v.getStatus()); // checking / active / rejected
```

## 限制与注意事项

1.  **文件格式要求**：上传的文件必须是 `.zip` 格式，且根目录下必须包含 `SKILL.md` 文件。
2.  **安全扫描延迟**：创建或更新版本后，状态会立即进入 `checking`。只有当状态变更为 `active` 后才能挂载。如果长时间处于 `checking` 或变为 `rejected`，请检查 zip 包内容是否包含危险代码或不合规文本。
3.  **下载链接时效性**：调用下载接口返回的是 OSS 预签名 URL，有效期仅为 **2 小时**。请在获取 URL 后尽快执行下载操作。
4.  **删除影响范围**：删除技能（DELETE `/skills/{skill_id}`）会移除该技能的所有版本记录。虽然已挂载旧版本的智能体仍可继续运行且会话历史不受影响，但该技能将无法再被挂载到任何新的智能体中。
5.  **来源区分**：官方技能（`source=official`）通常由阿里云维护，用户只能读取和挂载，无法修改或删除；自建技能（`source=customer`）拥有完全的管理权限。

> **注意**：不同文档对“挂载”的描述略有侧重，但核心约束一致：**仅 `active` 状态可挂载**，且**必须指定具体版本号**。请勿尝试使用 `latest` 作为版本标识符进行挂载，这会导致 API 报错或行为未定义。参考 [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) 与 [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) 中的共同约束。

## 来源文档

- [创建 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-create)
- [Skill](../../raw/application-api-reference/managed-agents-api/skills-api.md) · [官网](https://help.aliyun.com/zh/model-studio/skills-api)
- [查询 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-get)
- [列出 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-list)
- [上传 Skill 新版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-create.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-create)
- [删除 Skill](../../raw/application-api-reference/managed-agents-api/skills-api/skill-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-delete)
- [列出 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-list)
- [下载 Skill 包](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-download.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-download)
- [查询 Skill 版本](../../raw/application-api-reference/managed-agents-api/skills-api/skill-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/skill-version-get)



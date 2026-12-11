# 环境变量说明

系统共 50 个环境变量。必配 4 项，其余有默认值。托管 Agent 环境下全部配置写入 `secrets.json` 作为 File 资源挂载。

## 一、必配项

| 变量 | 说明 |
|---|---|
| DING_WEBHOOK_URL | 钉钉群机器人 Webhook |
| DING_SECRET | 机器人加签密钥 |
| DASHSCOPE_API_KEY | 百炼 API 密钥（模型精选+向量去重） |
| OSS_BUCKET | 对象存储桶名（仅 STATE_BACKEND=oss 时需要） |

## 二、推送目标

| 变量 | 默认值 | 说明 |
|---|---|---|
| DING_DRY_RUN | false | true 时只输出日志不发送 |
| TITLE_PREFIX | 每日精选 | 日报标题前缀 |
| REALTIME_TITLE_PREFIX | 🔥 实时速递 | 实时标题前缀 |

## 三、模型与精选

| 变量 | 默认值 | 说明 |
|---|---|---|
| QWEN_MODEL | qwen3.7-flash | 托管环境建议 qwen3.8-flash |
| LLM_TIMEOUT_MS | 120000 | 模型请求超时（毫秒） |
| TOP_N | 20 | 日报条数目标 |
| REALTIME_TOP_N | 3 | 实时条数目标 |
| EXTRA_PROMPT | 无 | 追加至精选提示词 |
| EMBEDDING_MODEL | text-embedding-v4 | 向量去重模型 |
| DEDUP_SIMILARITY | 0.78 | 语义去重阈值（0 表示关闭） |

注意：DASHSCOPE_API_KEY 在沙箱内可能被预定义为空字符串，载入逻辑须覆盖空值。

## 四、信息源

### 日报源

| 变量 | 默认值 | 说明 |
|---|---|---|
| SOURCES | github,hackernews,baidu,36kr,rss | 参与日报抓取的源 |
| GITHUB_MIN_STARS | 100 | GitHub 最低星标数 |
| GITHUB_DAYS | 4 | GitHub 时间范围（天） |
| GITHUB_TOKEN | 无 | GitHub 令牌（提高配额） |
| HN_TOP | 40 | HN 热榜条数 |
| HN_FRESH_HOURS | 48 | 热榜时效（小时） |
| ZHIHU_LIMIT | 30 | 知乎热榜条数 |
| ZHIHU_COOKIE | 无 | 知乎 Cookie（未配置返回 401） |
| BAIDU_LIMIT | 30 | 百度热搜条数 |
| KR_LIMIT | 20 | 36kr 条数 |
| V2EX_LIMIT | 20 | V2EX 条数 |
| AIHOT_URL | https://aihot.news | AIHOT 站点 |
| AIHOT_MAX | 40 | AIHOT 条数 |

### 实时源

| 变量 | 默认值 | 说明 |
|---|---|---|
| FRESH_SOURCES | hnnew,ghevents | 实时抓取源组 |
| RSS_URLS | 无 | 日报 RSS（格式：名称\|URL，逗号分隔） |
| RSS_URLS_REALTIME | 无 | 实时 RSS（未配置回退至 RSS_URLS） |

## 五、时效窗口

| 变量 | 默认值 | 说明 |
|---|---|---|
| FRESH_WINDOW_MINUTES | 120 | 实时 HN/GitHub 窗口（分钟），须≥触发间隔 |
| RSS_FRESH_HOURS | 24 | 实时 RSS 窗口（小时） |
| RSS_FRESH_HOURS_DAILY | 168 | 日报 RSS 窗口（小时） |
| HN_FRESH_HOURS | 48 | 日报 HN 窗口（小时） |
| GITHUB_DAYS | 4 | 日报 GitHub 范围（天） |

## 六、实时推送节奏

| 变量 | 默认值 | 说明 |
|---|---|---|
| REALTIME_MIN_INTERVAL_MINUTES | 9 | 两次实时最小间隔（分钟） |
| REALTIME_DAILY_CAP | 30 | 当日总量上限 |
| REALTIME_QUIET_START | 无 | 静默时段起点（分钟数或时分） |
| REALTIME_QUIET_END | 无 | 静默时段终点 |

## 七、状态存储

| 变量 | 默认值 | 说明 |
|---|---|---|
| STATE_BACKEND | oss | 状态后端（oss/table） |
| STATE_FILE | 无 | 本地文件路径（调试用） |
| OSS_REGION | cn-hangzhou | OSS 区域 |
| DINGTABLE_MCP_URL | 无 | 钉钉 MCP URL（别名 DINGTALK_MCP_URL） |
| DINGTABLE_BASE_ID | 无 | 台账 baseId |
| DINGTABLE_TABLE_ID | 无 | 台账 tableId |
| DINGTABLE_FIELDS_JSON | 无 | 显式指定字段 id 的 JSON |

STATE_BACKEND=table 时日报跨天去重读取台账。OSS 自定义域名须用 `{bucket}.oss-{region}.aliyuncs.com`。

## 八、巡检与运维

| 变量 | 默认值 | 说明 |
|---|---|---|
| AGENTSTUDIO_BASE_URL | 无 | 托管 Agent 基础地址 |
| MONITOR_DEPLOYMENTS | 无 | 巡检目标（格式：名称=部署id，逗号分隔） |

## 九、正文抓取与详情页

托管 Agent 环境下降级（沙箱内无 OSS 凭证）。

| 变量 | 默认值 | 说明 |
|---|---|---|
| FULLTEXT_ENABLED | false | 是否抓取正文并翻译 |
| MAX_FULLTEXT | 10 | 每轮抓取条数上限 |
| FULLTEXT_MAX_CHARS | 5000 | 正文长度上限 |
| DETAIL_BASE_URL | 无 | 详情页服务地址 |
| DETAIL_DATA_DIR | 无 | 详情页数据目录 |

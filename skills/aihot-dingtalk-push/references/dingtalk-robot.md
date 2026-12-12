# 钉钉群机器人：配置与推送

## 1 创建机器人

1. 进入目标群 → 群设置 → 智能群助手 → 添加机器人 → 自定义
2. 填写名称，选择安全设置（本系统须使用**加签**方式）
3. 复制 Webhook 地址（`https://oapi.dingtalk.com/robot/send?access_token=<token>`）
4. 若选择加签，同时复制以 SEC 开头的密钥

## 2 安全设置

| 方式 | 说明 | 适用场景 |
|---|---|---|
| 加签 | 每次请求计算 timestamp 与 sign | 出口 IP 不固定（本系统采用） |
| 自定义关键词 | 消息须包含预设关键词 | 每条消息须包含关键词 |
| IP 白名单 | 仅允许白名单内 IP | 出口 IP 固定 |

## 3 加签算法

```js
const crypto = require("node:crypto");

function signedUrl(webhook, secret) {
  if (!secret) return webhook;
  const ts = Date.now();
  const stringToSign = `${ts}\n${secret}`;
  const sign = crypto.createHmac("sha256", secret)
    .update(stringToSign)
    .digest("base64");
  const sep = webhook.includes("?") ? "&" : "?";
  return `${webhook}${sep}timestamp=${ts}&sign=${encodeURIComponent(sign)}`;
}
```

**四项易错点**：
1. HMAC 密钥为 secret，待签内容为 `timestamp + "\n" + secret`
2. timestamp 为毫秒级（秒级返回 310000）
3. 签名结果须 base64 编码
4. base64 结果须 URL 编码

时间戳与服务端相差超过一小时将被拒绝。

## 4 消息格式

```json
{
  "msgtype": "markdown",
  "markdown": { "title": "🔥 实时速递 2026-10-22", "text": "### 1. [标题](https://example.com/article)\n> 简介…" },
  "at": { "isAtAll": false }
}
```

HTTP 200 不代表发送成功，须检查 `errcode` 字段：

```js
const j = await res.json();
if (j.errcode !== 0) throw new Error(`钉钉返回错误 ${j.errcode}：${j.errmsg}`);
```

## 5 限制条件

| 限制 | 数值 |
|---|---|
| 发送频率 | 每分钟 20 条，超出后限流 10 分钟 |
| markdown 文本长度 | 约 20000 字节 |
| markdown.title | 建议截断至 50 字符 |

## 6 错误码

| errcode | 含义 | 处置 |
|---|---|---|
| 0 | 成功 | — |
| 310000 | 签名校验失败/时间戳错误 | 核对加签算法四项要求 |
| 130101 | 发送频率超限 | 等待 10 分钟 |
| 300001 | access_token 错误 | 重新获取 Webhook |
| -1 | feedCard 图片无法公网访问 | 改用 markdown 类型 |

## 7 配置自检

```bash
# 不实际发送
DING_DRY_RUN=true node runtime/index.js

# 发送测试消息
node -e '
const c=require("node:crypto");
const hook=process.env.DING_WEBHOOK_URL, sec=process.env.DING_SECRET;
const ts=Date.now(), sign=c.createHmac("sha256",sec).update(ts+"\n"+sec).digest("base64");
fetch(hook+(hook.includes("?")?"&":"?")+"timestamp="+ts+"&sign="+encodeURIComponent(sign),
  {method:"POST",headers:{"content-type":"application/json"},
   body:JSON.stringify({msgtype:"text",text:{content:"连通性测试"}})})
 .then(r=>r.json()).then(j=>console.log(j));
'
```

成功判定：群内出现消息，脚本输出 `{ errcode: 0, errmsg: 'ok' }`。

## 8 与托管 Agent 的关系

- webhook 与 secret 写入 `secrets.json`，作为 File 资源挂载至 `/uploads/secrets.json`
- 程序启动时读取并写入环境变量（沙箱会将部分变量预定义为空字符串，读取逻辑须覆盖空值）
- **不得使用 Vault**：加签需本地 HMAC，Vault 仅提供占位符

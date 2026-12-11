# 可选多分镜视频合成后端

接受已有视频 URL 或真实 VideoGenerate task_id，按输入顺序拼接，混入每段配音，烧录中文段落字幕，输出 MP4、SRT 和 WAV。它不提交图片、视频或配音生成任务，也不自动保存/发布百炼工作流。

## 运行与配置

Python 3.12、Pillow（requirements.txt）、ffmpeg/ffprobe、中文字体。Dockerfile 和 compose.yaml 提供依赖与持久卷配置；镜像构建及具体部署环境须实际验证。无容器时安装同等依赖，并指定 RENDER_FONT 为真实中文字体路径。

- `RENDER_TOKEN`：至少 24 字符的服务令牌，通过平台 Secret/受控环境配置。
- `RENDER_PUBLIC_BASE_URL`：实际服务 HTTPS 根地址，外部部署必填。
- `VIDEO_MCP_URL`：当前账号实际可调用的视频查询 MCP HTTPS 入口，包内不带账号默认值。
- `DASHSCOPE_API_KEY`：对该查询服务有效的 Key，只查询已有任务。
- `RENDER_DATA_DIR`：持久数据目录。一个目录仅运行一个服务进程。
- `RENDER_MEDIA_HOSTS`：按实际素材主机逐个扩展允许列表，逗号分隔。

```bash
python3 -m pip install -r requirements.txt
python3 test_renderer.py
# 在已授权目标服务器配置环境后运行，或使用已有容器环境：
docker compose build
docker compose up -d
```

默认端口仅绑定 localhost；通过已有 HTTPS 反向代理接入，保留 Authorization、Content-Type、Accept 和 Range。避免日志记录完整签名查询串。`GET /health` 仅证明存活，不能证明渲染通过。

## MCP 契约

Streamable HTTP `/mcp`，`Authorization: Bearer <RENDER_TOKEN>`：

- `submit_render(shots_json, idempotency_key)`：完整对象数组 JSON 字符串，每项有 caption、audio_url 及 task_id/video_url 二选一。
- `get_render(render_id)`：只查询；SUCCEEDED 时返回 video_url、subtitle_url、audio_url。

同一幂等键与同一输入复用任务，同键不同输入拒绝。状态 QUEUED/AWAITING_VIDEO/RENDERING/SUCCEEDED/FAILED。重启后续接未完成任务；失败不重新生成素材。成功下载链接使用 24 小时票据，可重新查询取得新票据。

默认每任务 1–20 段、每段旁白不超过 60 秒、总时长不超过 5 分钟、每段字幕不超过 200 字；超限拒绝。640×480、25 fps，等比留边，字幕依照每段配音时长，视频裁尾或定格，旁白不截断。需要其他画幅/长片段时修改契约并重新测试。

## 百炼接入与验收

在用户指定空间登记实际 HTTPS `/mcp`，读取真实 serverCode/serverName 与两工具 Schema。用已有素材做小样本，核验视频/音轨/字幕/顺序，再在授权范围内替换工作流节点并备份、保存、回读。不能把旧服务任务 ID 交给这个查询入口，也不能用静态测试或本地成品代替目标云端闭环验收。

# getting started

百炼平台 CLI 工具为开发者提供命令行方式访问模型服务的能力。本文档汇总 CLI 的安装、鉴权配置及基本使用流程，帮助你快速上手。完整入门指引参见 [开始使用](../../raw/cli/getting-started.md)。

## 支持的模型与功能

CLI 支持调用百炼平台上已部署的文本生成、多模态等模型服务，具体可用模型列表以平台控制台为准。核心功能包括：

- 模型推理调用（同步/流式）
- API Key 管理与鉴权
- 本地调试与参数配置

详细能力说明见 [概览](../../raw/cli/getting-started/overview.md)。

## 关键参数

| 参数 | 说明 |
|------|------|
| `--api-key` | 百炼平台分配的 API Key，用于身份验证 |
| `--model` | 指定调用的模型 ID |
| `--prompt` / `--messages` | 输入内容，支持单轮或多轮对话格式 |
| `--stream` | 启用流式输出 |
| `--temperature` | 采样温度，控制生成随机性 |

> **注意**：部分参数名称可能随版本更新变化，请以实际安装版本的帮助文档为准。

## 使用方式

### 1. 安装与鉴权

通过包管理器或官方脚本安装 CLI 后，需配置 API Key 完成鉴权。推荐将密钥写入环境变量或配置文件，避免在命令中明文传递。安装步骤详见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

### 2. 快速调用

完成鉴权后即可发起首次请求。典型流程如下：

```bash
# 设置 API Key
export DASHSCOPE_API_KEY="your-api-key"

# 发起一次文本生成请求
bailian chat --model qwen-turbo --prompt "你好"
```

更多示例和场景覆盖请参考 [快速开始](../../raw/cli/getting-started/quickstart.md)。

## 限制和注意事项

- API Key 属于敏感凭证，请勿提交至代码仓库或公开分享。
- CLI 依赖网络连通性，确保运行环境可访问百炼服务端点。
- 不同模型的上下文长度、速率限制各异，调用前请确认目标模型的配额与约束。
- 若遇到鉴权失败或超时错误，优先检查 Key 有效性及网络代理配置。

## 来源文档

- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)



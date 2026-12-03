# 多模态内容生成 API 对比

为帮助开发者在百炼平台快速识别、评估并选型适合业务需求的多模态生成能力，本文对平台当前提供的三大核心生成类 API —— **图像生成（Image Generation）**、**视频生成（Video Generation）** 和 **3D 生成（3D Generation）** —— 进行系统性横向对比。对比聚焦于技术实现一致性、调用体验差异、模型能力边界及生产就绪度，旨在规避因地域错配、协议误用、免费额度陷阱或参数兼容性问题导致的集成失败。

> ⚠️ 重要前提：所有多模态 API 均严格遵循「地域强隔离」原则——API Key、Endpoint 域名、模型标识三者必须属于同一地域（如 `cn-beijing`、`ap-southeast-1`、`us-east-1`），跨地域调用将直接返回 `401 Unauthorized` 或 `404 Not Found` 错误，且无降级提示。

---

## 关键维度对比表

| 维度 | 图像生成（Image Generation） | 视频生成（Video Generation） | 3D 生成（3D Generation） |
|------|-----------------------------|-----------------------------|---------------------------|
| **输入格式** | • 文本（`prompt`）<br>• 单图 URL（`input.image_url`，I2I/编辑）<br>• 首尾帧 URL（仅 `kling/kling-v3-omni-image-generation`）<br>• 支持中英文混合提示词 | • 文本（`input.prompt`）<br>• 单图 URL（首帧）<br>• 首尾帧 URL（`first_frame_url` + `last_frame_url`）<br>• 参考图/视频 URL 列表（`reference_urls`）<br>• 原始视频 URL（编辑场景） | • 文本（`input.prompt`）<br>• 单图/多图 URL（`input.image` / `input.images`）<br>• 已生成模型任务 ID（`original_model_task_id`）<br>• 公网模型文件 URL（`model_url`，GLB/GLTF/FBX/OBJ/STL） |
| **输出格式** | • PNG（全部主流模型）<br>• Base64 编码（同步调用可选）<br>• 直链 URL（异步调用必返，有效期 24 小时） | • MP4（H.264 编码，全部模型）<br>• 直链 URL（异步返回，有效期 24 小时）<br>• 无 Base64 输出（因体积过大） | • GLB（默认）、GLTF、FBX、OBJ、STL（由 `parameters.format` 控制）<br>• Splat（`.splat`，仅 `Tripo-ImageToSplat`）<br>• 直链 URL（异步返回，有效期 24 小时） |
| **支持模型（代表）** | • 通用生成：`qwen-image-3.0-pro`、`wan2.7-image-pro`、`z-image-turbo`<br>• 编辑工具：`wan2.5-i2i-preview`、`wanx-style-repaint-v1`（⚠️仅免费）<br>• 多模态延伸：`kling/kling-v3-omni-image-generation`、`vidu/viduq3.1-fast_reference2image` | • 全栈视频：`wan2.7`、`wan3.0`、`happyhorse`、`pixverse`<br>• 高质量长时序：`vidu/viduq3-pro_text2video`<br>• 关键帧控制：`kling/kling-v4-omni-reference-video-generation`<br>• 跨模态对齐：`minimax` | • 基础生成：`Tripo/Tripo-H3.1`（高精度）、`Tripo/Tripo-P1.0`（快速）<br>• 后处理：`Tripo/Tripo-Texture`、`Tripo/Tripo-Retopology`、`Tripo/Tripo-Segmentation`<br>• 动画：`Tripo/Tripo-AutoRig`、`Tripo/Tripo-AnimationRetarget` |
| **API 端点（统一路径）** | `POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` | `POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis` | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`<br>（⚠️**仅限华北2北京地域**） |
| **调用模式** | • **同步 & 异步混合**：<br> ✓ `qwen-image-3.0-pro`、`z-image-turbo` → 同步返回<br> ✗ `wan2.5-i2i-preview`、`kling`、`vidu` → 强制异步（需 `X-DashScope-Async: enable`） | • **全异步强制**：<br> 所有模型均需两步：`POST /video-synthesis` 创建任务 → `GET /tasks/{id}` 轮询<br> 必须携带 `X-DashScope-Async: enable` | • **全异步强制**：<br> 统一使用 `/3d-generation` 接口，创建后轮询 `/tasks/{id}`<br> 必须携带 `X-DashScope-Async: enable` |
| **计费方式** | • 按次计费（1 次 = 1 张图）<br>• `n=4` 生成 4 张 → 计 4 次<br>• FaceChain 训练：2.5 元/次（独立计费）<br>• ⚠️ 多个创意工具（如 `wanx-style-repaint-v1`）**仅限免费额度，用尽即不可用，不支持付费开通** | • 按秒计费（Video Duration × Resolution Tier）<br>• 例：`wan2.7` 生成 5 秒 1080p 视频 ≈ 1.2 元<br>• 免费额度按模型独立发放（如 VideoRetalk 1800 秒/月） | • 按任务计费（1 次任务 = 1 次调用）<br>• 基础生成（H3.1/P1.0）：0.8–3.5 元/次（依 `geometry_quality`/`texture_quality` 上浮）<br>• 后处理/动画：0.3–2.0 元/次（如 `AutoRig` 1.5 元）<br>• ⚠️ `Tripo-ConvertFormat` 启用 `quad=true` 或 `face_limit` 会额外计费 |
| **典型场景** | • 社媒配图、电商主图批量生成<br>• 人像风格迁移、虚拟模特试穿<br>• 局部重绘（擦除/补全）、海报智能排版<br>• 分镜草图生成（Kling 组图） | • 短视频内容创作（文生视频）<br>• 产品演示视频（图生视频+动作迁移）<br>• 数字人口型同步（Audio-to-Lip）<br>• 影视分镜预演（首尾帧控制） | • 游戏资产快速建模（文/图→3D）<br>• 电商商品 3D 展示（自动贴图+重拓扑）<br>• AR 应用素材生成（GLB 导出）<br>• 动画制作管线（绑骨+重定向） |

---

## 适用场景建议（面向开发者）

| 业务目标 | 推荐方案 | 关键理由 | 注意事项 |
|----------|----------|----------|----------|
| **高频、低延迟图文内容生成**（如每日千张营销图） | ✅ `qwen-image-3.0-pro`（同步）或 `z-image-turbo` | 响应快（<2s）、支持中文渲染、分辨率灵活（最高 2048×2048）、地域覆盖广（北京/新加坡/弗吉尼亚） | 避免使用 `wan2.6-t2i`（尺寸受限）或 `wan2.5-i2i-preview`（强制异步+延迟高） |
| **专业级图像编辑与创意应用**（如人像精修、虚拟试穿） | ✅ `wan2.7-image-pro`（I2I+编辑）<br>⚠️ `wanx-style-repaint-v1` / `shoemodel-v1`（仅限 PoC 阶段） | 功能完整、4K 输出支持、多图融合能力成熟 | ❌ **严禁用于生产环境**：创意工具类模型无付费通道，额度耗尽即服务中断，无告警机制 |
| **短视频自动化生产**（带物理真实感/动作控制） | ✅ `happyhorse`（文/图生视频）<br>✅ `wan2.7`（全栈可控）<br>✅ `kling-v4`（关键帧+音频） | HappyHorse 运动自然；Wan2.7 接口统一、文档完善；Kling-v4 支持有声视频与主体库调用 | 避免使用万相2.2等 legacy 模型（接口路径不同：`/image2video/...`），易引发 404 |
| **高质量长时序视频生成**（如 10–15 秒产品演示） | ✅ `vidu/viduq3-pro_text2video` | Vidu 在时序一致性、细节保真度上表现最优，明确支持 15 秒输出 | 注意 `duration` 参数范围（Vidu：3–15s），超限将被截断或报错 |
| **3D 内容从零构建与工业化加工**（游戏/AR/电商） | ✅ `Tripo/Tripo-H3.1`（高精度建模） + `Tripo/Tripo-Texture` + `Tripo/Tripo-AutoRig` | H3.1 支持 200 万面网格与 PBR 材质；后处理链路完整；绑定与重定向已验证落地 | ⚠️ **地域硬约束**：仅支持华北2（北京），且必须使用该地域 API Key；`Tripo-P1.0` 不支持高级几何参数，慎用于精度敏感场景 |
| **轻量级 3D 快速原型**（如设计稿转基础模型） | ✅ `Tripo/Tripo-P1.0`（文/图生3D） | 响应快（平均 45s）、成本低（≈0.8 元/次）、支持常见格式导出 | 不可用于需要精细拓扑或动画绑定的下游流程（因其不支持 `quad`/`smart_low_poly`） |

---

## 技术选型决策指南

作为开发者，在接入前请务必完成以下校验：

1. **地域对齐检查**  
   ✅ 获取业务空间 ID（`WorkspaceId`）与所属地域（控制台「业务空间详情」）  
   ✅ 下载对应地域的 API Key（**不可复用其他地域 Key**）  
   ✅ 构造 Endpoint 时严格匹配 `{WorkspaceId}.{region}.maas.aliyuncs.com`

2. **调用模式确认**  
   • 若需实时响应（如前端即时预览）→ 仅选用标有「同步支持」的模型（`qwen-image-3.0-pro`, `z-image-turbo`）  
   • 若接受 10–120 秒延迟 → 所有视频/3D/部分图像模型均可选，但**必须添加请求头 `X-DashScope-Async: enable`**

3. **生产稳定性红线**  
   ❌ 避免依赖任何标注为「仅提供免费体验」「额度用尽后不可调用且不支持付费」的模型（如 `wanx-style-repaint-v1`, `image-erase-completion`, `facechain-finetune` 以外的 FaceChain 工具）  
   ❌ 避免跨模型混用参数（如向 `Tripo-P1.0` 传 `geometry_quality=ultra`，会被静默忽略）  
   ❌ 避免在非北京地域调用 3D API（全域失败，无 fallback）

4. **成本优化提示**  
   • 图像生成：优先用 `z-image-turbo` 替代 `qwen-image-3.0-pro`（若无需极致细节）  
   • 视频生成：短时长（≤5s）+ 标清（720p）可显著降低单价  
   • 3D 生成：对精度要求不高时，用 `P1.0` 替代 `H3.1`，并关闭 `pbr=true` 与 `texture_quality=extreme`

> 📌 **最后建议**：首次集成请始终使用「业务空间专属域名

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)



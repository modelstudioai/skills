---
source_url: https://help.aliyun.com/zh/model-studio/multimodal-app-creation
---

# 项目创建

可以在控制台创建多个项目，每个项目内自由组合模型和功能，以满足不同场景的开发需求。

<a id="项目创建"></a>

<a id="56524ac4ed6ye"></a>

## 项目创建

1.  在 [Agent Studio for Hardware](https://agent.console.aliyun.com/agent-for-hardware) 中，点击右上角“进入Studio”，找到“对话式开发”切换为“工作流开发”，点击“新建项目”。
2.  可以基于业务需求，选择场景模板直接创建项目，也可以自定义创建项目。项目场景支持全能版、极速版和视觉版。计费方式参见[产品计费](../application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

-   全能版：多节点自由编排的音视频交互链路，支持意图识别和工具调用，可控性强、性价比高。
    
-   极速版：基于音视频双工交互大模型，高速实时响应、拟人生动，适合追求极致体验的产品。
    
    -   模型支持 Qwen-Audio-3.1-Realtime-Plus、Qwen-Audio-3.1-Realtime-Flash 等端到端语音交互模型以及 Qwen3.8-Omni-Flash-Realtime 端到端多模态交互模型。
-   视觉版：默认使用视觉交互链路，适用于视频对话、图文问答等以视觉理解为主的产品。
    
    -   创建项目时，选择“使用模板-视觉版”即可，在配置页面可以选择视觉理解模型。
    -   “推荐模型”支持视觉理解均衡版、高级版；“更多模型”支持 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等多模态模型。
    -   在页面中，点击**从场景模板开始**，选择设备模板（如**AR眼镜**），在弹出的版本选择浮层中选择**视觉版**即可创建项目。

<a id="项目管理"></a>

<a id="eb4e36f948qgz"></a>

## 项目管理

在[我的项目](https://agent.console.aliyun.com/agent-for-hardware/studio#/projects)页面，查看全部已创建的项目。

点击API接入、下载SDK，可以查看对应的开发文档。

支持对项目进行复制、删除操作，删除后无法恢复。

> **重要**
>
> 删除项目后，对应的线上服务将无法正常使用，请谨慎操作。

<a id="数据看板"></a>

<a id="79ff37cf6c1ti"></a>

## 数据看板

可以通过数据看板查看单个项目的对话次数、平均对话延迟、license激活和消耗情况，支持按照时间范围维度查看。

> **说明**
>
> 单轮对话的延迟统计口径为：从语音识别结束到语音合成首字输出。未接入语音模型时，统计口径为从文本输入到文本首字输出。

数据看板页面顶部展示**项目数据概览**，包括项目总量、已发布项目数量、草稿中项目数量及已发布编辑中项目数量。支持按**类型**和**项目ID**筛选具体项目，页面下方以折线图展示所选时间范围内的对话次数趋势。

![数据看板：项目数据概览、用量统计与对话统计](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f94c0.png)

也可以在项目列表中，点击【查看数据】，跳转到数据看板。

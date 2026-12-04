---
source_url: https://help.aliyun.com/zh/model-studio/july-4-2024-official-application-of-lingque-ccai-dialogue-analysis-aio-online-announcement
---

# 2024年7月4日官方应用伶鹊CCAI-对话分析AIO上线通告

本文档介绍伶鹊CCAI-对话分析AIO上线功能。

伶鹊CCAI-对话分析AIO是基于深度调优的对话大模型，为营销服类产品提供智能化升级所需的生成式摘要总结、质检、分析、培训等能力应用。

本期上线支持生成式摘要、质检和分析。

<table><tbody><tr><td><h4><strong>序号</strong></h4></td><td><h4><strong>功能清单</strong></h4></td><td><h4><strong>功能简介</strong></h4></td></tr><tr><td><p>1</p></td><td><p>伶鹊CCAI-对话分析AIO</p></td><td><ul><li><p>在新建弹窗编辑应用名称点击确认完成应用创建。</p></li></ul></td></tr><tr><td><p>2</p></td><td><p>应用调试</p></td><td><ul><li><p>选择模型配置、指令模板，使用预置指令模板，或在预置指令模板基础上自定义模板，点击“测试”对指令进行调试。</p></li></ul><p>页面左栏包含<strong>模型配置</strong>（如选择伶鹊对话大模型-Turbo）、<strong>指令信息</strong>（提示词模板中可通过 <code>$(dialogue)</code> 和 <code>$(fields)</code> 引用对话内容与质检维度）和<strong>对话信息</strong>输入区；右栏<strong>效果测试</strong>区域展示 JSON 格式的多维度质检结果，每个维度包含 <code>is_match</code>（是否命中）和 <code>remarks</code>（说明）字段，底部显示调用次数及输入/输出 token 用量。</p></td></tr><tr><td><p>3</p></td><td><p>自定义指令模板</p></td><td><ul><li><p>可根据实际业务需要，编辑官方预置模板或自定义指令模板。</p></li></ul><p>修改指令后，单击保存时弹出保存方式选择对话框，可选择<strong>新增指令模板</strong>或<strong>覆盖已有指令模板</strong>。若选择新增，需在<strong>指令模板名称</strong>输入框中填写名称（不超过20个字符），然后单击<strong>确定</strong>完成保存。</p></td></tr><tr><td><p>4</p></td><td><p>应用API</p></td><td><ul><li><p>通过API服务输出给客户，方便客户进行集成和使用官方预置模板或自定义模板，客户自定义前端样式。</p></li></ul><p>百炼平台提供应用配置与测试界面：左侧可配置模型（如<strong>伶鹊对话大模型-Turbo</strong>）、编写指令信息（支持通过 <code>${dialogue}</code> 等变量引用对话内容）、设置对话信息和字段信息，单击<strong>测试</strong>按钮后右侧展示 JSON 格式的执行结果。右侧<strong>应用API</strong>面板提供 Python、Java、Curl 代码示例，Python 示例使用 <code>dashscope</code> 库的 <code>Application.call</code> 方法调用应用，便于集成。</p></td></tr><tr><td><p>5</p></td><td><p>管理应用</p></td><td><ul><li><p>进入调试页面，开发者可在本页面进行指令效果等测试。</p></li></ul><p>在阿里云百炼平台的<strong>我的应用</strong>页面，已创建的应用以卡片网格形式展示，每张卡片包含应用名称、应用ID、应用模板信息，以及<strong>管理</strong>、<strong>调用量</strong>、<strong>调用</strong>等操作入口。页面顶部提供<strong>查看我的API-KEY</strong>链接及<strong>新增应用</strong>按钮，可单击目标应用卡片进入应用详情。</p></td></tr><tr><td><p>6</p></td><td><p>调用量</p></td><td><ul><li><p>支持查询某天或某个日期区间调用量数据。</p></li></ul><p>在<strong>我的应用</strong>页面，单击目标应用卡片上的<strong>调用量</strong>按钮，右侧弹出调用量统计面板。面板支持按<strong>所属空间</strong>、<strong>选择模型</strong>、<strong>应用</strong>、<strong>数据来源</strong>进行筛选，时间范围可选<strong>昨天</strong>、<strong>近3天</strong>、<strong>近七天</strong>、<strong>近15天</strong>，下方以折线图展示调用次数统计。</p></td></tr></tbody></table>

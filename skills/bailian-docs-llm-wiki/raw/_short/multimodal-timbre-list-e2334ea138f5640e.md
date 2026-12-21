---
source_url: https://help.aliyun.com/zh/model-studio/multimodal-timbre-list
---

# 音色列表

语音合成支持使用的阿里云百炼平台模型：CosyVoice、Qwen-Audio-TTS、Sambert 等语音合成模型列表。

语音合成支持使用以下模型：

| 系列 | 模型名称 | 模型特点 | 支持语种 | 系统音色 | 声音复刻 | 声音设计 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | Qwen-Audio-3.1-TTS-Flash | 最新面向实时交互场景的高性能语音合成大模型。 | 中文、英文 | 支持 | 支持 | 支持 |  |
|  | Qwen-Audio-3.0-TTS-Plus | 高性能语音合成大模型，合成效果和细节表现最佳，支持中英文。 | 中文、英文 | 支持 | 支持 | 支持 |  |
|  | Qwen-Audio-3.0-TTS-Flash | 首包延时控制在 200ms 以内，适合实时低延迟交互场景。 | 中文、英文 | 支持 | 支持 | 支持 |  |
| CosyVoice-实时语音合成 | CosyVoice-v3-Flash（默认） | 专属定制音色，支持情感控制，表现力更优。 | 中文、英文 | 支持 | 支持 | 支持 |  |
|  | CosyVoice-v3-Plus | 合成效果最佳，音色持续上新中。支持声音复刻。 | 中文、英文 | 支持 | 支持 | 支持 |  |
|  | CosyVoice-v3.5-Plus | 声音设计、声音复刻效果最佳，多种方言和外语。 | 声音复刻音色（方言通过指令控制功能进行设置）：中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语、葡萄牙语、泰语、印尼语、越南语； 声音设计音色：中文（普通话）、英文 | 不支持 | 支持 | 支持 |  |
|  | CosyVoice-v3.5-Flash | 支持声音设计、声音复刻，多种方言和外语。 | 声音复刻音色（方言通过指令控制功能进行设置）：中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语、葡萄牙语、泰语、印尼语、越南语； 声音设计音色：中文（普通话）、英文 | 不支持 | 支持 | 支持 |  |
|  | CosyVoice-v2 | 70+音色可选，一句话声音复刻，支持中英日韩粤等音色。 | 中文（普通话、粤语、东北话、闽南话、陕西话）、英文、日语、韩语 | 支持 | 支持 | 不支持 |  |
| 其他语音合成模型 | Sambert语音合成模型 | 合成速度快、音色丰富，支持中英意西印法德泰等语言。 | / | 支持 | 不支持 | 不支持 |  |
|  | 多模态交互轻量版语音合成 | 超低价格，预算友好，可选多语种和方言。 | 中英双语，部分音色支持日语、韩语、马来语，以及天津、东北、四川、湖南、粤语、东北、台湾等方言 | 支持 | 不支持 | 不支持 | Sambert低价版 |
|  | 多模态交互推荐TTS | 表现力优、音色丰富、支持复刻、性价比高。 | 中、英 | 支持 | 不支持 | 不支持 |  |

除系统音色外，还支持[声音复刻能力](https://help.aliyun.com/zh/model-studio/cosyvoice-clone-design-api)（CosyVoice系列大模型）。

<a id="音色列表"></a>

<a id="7554948f19hk7"></a>

## 音色列表

多模态交互 Agent 支持龙火火、龙汪汪、龙川叔等专有亮点音色，适配儿童陪伴、情感闲聊等场景，实现沉浸式互动。

<a id="cosyvoice-v3-flash"></a>

<a id="6d8fdebf7eo0q"></a>

### CosyVoice-v3-Flash

<table><thead><tr><th><strong>适用场景</strong></th><th><strong>音色信息</strong></th><th><strong>特性支持</strong></th><th><strong>试听</strong></th><th><strong>支持地域</strong></th></tr></thead><tbody><tr><td rowspan="3"><p>社交陪伴（标杆音色）</p></td><td><p><strong>名称</strong>：龙安洋</p><p><strong>voice参数</strong>：<code>longanyang</code></p><p><strong>特质</strong>：阳光大男孩</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：支持</p><p>时间戳：支持</p><a id="accordion-点击查看instruct设置"></a><section><p>点击查看Instruct设置</p><div><p><strong>Instruct文本必须使用中文</strong>，须严格按以下格式填写，包括标点符号，不可遗漏结尾句号。支持的情感值：<code>neutral</code>、<code>fearful</code>、<code>angry</code>、<code>sad</code>、<code>surprised</code>、<code>happy</code>、<code>disgusted</code>。</p><ol><li><p>设置情感</p><ul><li>格式：“<code>你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你说话的情感是neutral。</code>”</li></ul></li><li><p>设置场景+情感</p><ul><li>格式：“<code>你正在进行&lt;场景&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你正在进行闲聊互动，你说话的情感是neutral。</code>”</li><li>支持的场景：<code>闲聊互动</code>、<code>新闻播报</code>、<code>广告促销</code>、<code>比赛解说</code>、<code>一些儿童内容解说</code>、<code>语音导航</code>、<code>脱口秀表演</code>。</li></ul></li><li><p>设置角色+情感</p><ul><li>格式：“<code>你现在说话的角色是&lt;角色&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你现在说话的角色是一个旁白，你说话的情感是neutral。</code>”</li><li>支持的角色：<code>一个旁白</code>。</li></ul></li><li><p>设置身份+情感</p><ul><li>格式：“<code>你正在以一个&lt;身份&gt;的身份说话，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你正在以一个故事机的身份说话，你说话的情感是neutral。</code>”</li><li>支持的身份：<code>故事机</code>。</li></ul></li></ol></div></section></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安欢（V3）</p><p><strong>voice参数</strong>：<code>longanhuan_v3</code></p><p><strong>特质</strong>：欢脱元气女</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话、广东话、东北话、河南话、湖南话、陕西话、山东话、四川话、安徽话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：支持</p><p>时间戳：支持</p><a id="accordion-点击查看instruct设置-2"></a><section><p>点击查看Instruct设置</p><div><p><strong>Instruct文本必须使用中文</strong>，须严格按以下格式填写，包括标点符号，不可遗漏结尾句号。</p><p>设置方言：</p><ul><li>格式：“<code>请用&lt;方言&gt;表达。</code>”</li><li>示例：“<code>请用山东话表达。</code>”</li><li>支持的方言：<code>普通话</code>、<code>广东话</code>、<code>东北话</code>、<code>河南话</code>、<code>湖南话</code>、<code>陕西话</code>、<code>山东话</code>、<code>四川话</code>、<code>安徽话</code></li></ul></div></section></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安欢</p><p><strong>voice参数</strong>：<code>longanhuan</code></p><p><strong>特质</strong>：欢脱元气女</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：支持</p><p>时间戳：支持</p><a id="accordion-点击查看instruct设置-3"></a><section><p>点击查看Instruct设置</p><div><p><strong>Instruct文本必须使用中文</strong>，须严格按以下格式填写，包括标点符号，不可遗漏结尾句号。支持的情感值：<code>neutral</code>、<code>fearful</code>、<code>angry</code>、<code>sad</code>、<code>surprised</code>、<code>happy</code>、<code>disgusted</code>。</p><ol><li><p>设置情感</p><ul><li>格式：“<code>你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你说话的情感是neutral。</code>”</li></ul></li><li><p>设置场景+情感</p><ul><li>格式：“<code>你正在进行&lt;场景&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你正在进行闲聊对话，你说话的情感是neutral。</code>”</li><li>支持的场景：<code>闲聊对话</code>、<code>比赛解说</code>、<code>深夜电台广播</code>、<code>剧情解说</code>、<code>诗歌朗诵</code>、<code>科普知识推广</code>、<code>产品推广</code>、<code>脱口秀表演</code>。</li></ul></li><li><p>设置角色+情感</p><ul><li>格式：“<code>你说话的角色是&lt;角色&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你说话的角色是温和客服，你说话的情感是neutral。</code>”</li><li>支持的角色：<code>温和客服</code>。</li></ul></li></ol></div></section></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p>童声（标杆音色）</p></td><td><p><strong>名称</strong>：龙呼呼</p><p><strong>voice参数</strong>：<code>longhuhu_v3</code></p><p><strong>特质</strong>：天真烂漫女童</p><p><strong>年龄</strong>：6~10岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：支持</p><p>时间戳：支持</p><a id="accordion-点击查看instruct设置-4"></a><section><p>点击查看Instruct设置</p><div><p><strong>Instruct文本必须使用中文</strong>，须严格按以下格式填写，包括标点符号，不可遗漏结尾句号。支持的情感值：<code>neutral</code>、<code>fearful</code>、<code>angry</code>、<code>sad</code>、<code>surprised</code>、<code>happy</code>、<code>disgusted</code>。</p><ol><li><p>设置情感</p><ul><li>格式：“<code>你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你说话的情感是neutral。</code>”</li></ul></li><li><p>设置场景+情感</p><ul><li>格式：“<code>你正在进行&lt;场景&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你正在进行自由对话，你说话的情感是neutral。</code>”</li><li>支持的场景：<code>自由对话</code>、<code>广告促销</code>。</li></ul></li><li><p>设置角色+情感</p><ul><li>格式：“<code>你说话的角色是&lt;角色&gt;，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你说话的角色是傲娇公主，你说话的情感是neutral。</code>”</li><li>支持的角色：<code>傲娇公主</code>、<code>元气少女</code>、<code>可爱孩童</code>、<code>机器人</code>、<code>小猪佩奇</code>。</li></ul></li><li><p>设置身份+情感</p><ul><li>格式：“<code>你正在以一个&lt;身份&gt;的身份说话，你说话的情感是&lt;情感值&gt;。</code>”</li><li>示例：“<code>你正在以一个故事机的身份说话，你说话的情感是neutral。</code>”</li><li>支持的身份：<code>故事机</code>、<code>儿童玩具</code>。</li></ul></li></ol></div></section></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="4"><p>智能玩具/儿童故事机</p></td><td><p><strong>名称</strong>：龙泡泡</p><p><strong>voice参数</strong>：<code>longpaopao_v3</code></p><p><strong>特质</strong>：飞天泡泡音</p><p><strong>年龄</strong>：6~15岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙杰力豆</p><p><strong>voice参数</strong>：<code>longjielidou_v3</code></p><p><strong>特质</strong>：阳光顽皮男</p><p><strong>年龄</strong>：10岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙仙</p><p><strong>voice参数</strong>：<code>longxian_v3</code></p><p><strong>特质</strong>：豪放可爱女</p><p><strong>年龄</strong>：12岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙铃</p><p><strong>voice参数</strong>：<code>longling_v3</code></p><p><strong>特质</strong>：稚气呆板女</p><p><strong>年龄</strong>：10岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td rowspan="2"><p>消费电子-儿童有声书</p></td><td><p><strong>名称</strong>：龙闪闪</p><p><strong>voice参数</strong>：<code>longshanshan_v3</code></p><p><strong>特质</strong>：戏剧化童声</p><p><strong>年龄</strong>：6~15岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙牛牛</p><p><strong>voice参数</strong>：<code>longniuniu_v3</code></p><p><strong>特质</strong>：阳光男童声</p><p><strong>年龄</strong>：6~15岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="6"><p>方言</p></td><td><p><strong>名称</strong>：龙嘉欣</p><p><strong>voice参数</strong>：<code>longjiaxin_v3</code></p><p><strong>特质</strong>：优雅粤语女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（粤语）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙嘉怡</p><p><strong>voice参数</strong>：<code>longjiayi_v3</code></p><p><strong>特质</strong>：知性粤语女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（粤语）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安粤</p><p><strong>voice参数</strong>：<code>longanyue_v3</code></p><p><strong>特质</strong>：欢脱粤语男</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（粤语）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙老铁</p><p><strong>voice参数</strong>：<code>longlaotie_v3</code></p><p><strong>特质</strong>：东北直率男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（东北话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙陕哥</p><p><strong>voice参数</strong>：<code>longshange_v3</code></p><p><strong>特质</strong>：原味陕北男</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（陕西话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安闽</p><p><strong>voice参数</strong>：<code>longanmin_v3</code></p><p><strong>特质</strong>：清纯萝莉女</p><p><strong>年龄</strong>：18~25岁</p><p><strong>语言</strong>：中文（闽南话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="22"><p>出海营销</p></td><td><p><strong>名称</strong>：loongkyong</p><p><strong>voice参数</strong>：<code>loongkyong_v3</code></p><p><strong>特质</strong>：韩语女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：韩语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：Riko</p><p><strong>voice参数</strong>：<code>loongriko_v3</code></p><p><strong>特质</strong>：二次元霓虹女</p><p><strong>年龄</strong>：18~25岁</p><p><strong>语言</strong>：日语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongtomoka</p><p><strong>voice参数</strong>：<code>loongtomoka_v3</code></p><p><strong>特质</strong>：日语女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：日语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongabby</p><p><strong>voice参数</strong>：<code>loongabby_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongandy</p><p><strong>voice参数</strong>：<code>loongandy_v3</code></p><p><strong>特质</strong>：美式英文男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：loongannie</p><p><strong>voice参数</strong>：<code>loongannie_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongava</p><p><strong>voice参数</strong>：<code>loongava_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongbeth</p><p><strong>voice参数</strong>：<code>loongbeth_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongbetty</p><p><strong>voice参数</strong>：<code>loongbetty_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongcally</p><p><strong>voice参数</strong>：<code>loongcally_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongcindy</p><p><strong>voice参数</strong>：<code>loongcindy_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongdavid</p><p><strong>voice参数</strong>：<code>loongdavid_v3</code></p><p><strong>特质</strong>：美式英文男</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongdonna</p><p><strong>voice参数</strong>：<code>loongdonna_v3</code></p><p><strong>特质</strong>：美式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：美式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongemily</p><p><strong>voice参数</strong>：<code>loongemily_v3</code></p><p><strong>特质</strong>：英式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：英式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongeric</p><p><strong>voice参数</strong>：<code>loongeric_v3</code></p><p><strong>特质</strong>：英式英文男</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：英式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongluna</p><p><strong>voice参数</strong>：<code>loongluna_v3</code></p><p><strong>特质</strong>：英式英文女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：英式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongluca</p><p><strong>voice参数</strong>：<code>loongluca_v3</code></p><p><strong>特质</strong>：英式英文男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：英式英语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongtomoya</p><p><strong>voice参数</strong>：<code>loongtomoya_v3</code></p><p><strong>特质</strong>：日语男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：日语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：Yuuna</p><p><strong>voice参数</strong>：<code>loongyuuna_v3</code></p><p><strong>特质</strong>：日语女</p><p><strong>年龄</strong>：18~25岁</p><p><strong>语言</strong>：日语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：Yuuma</p><p><strong>voice参数</strong>：<code>loongyuuma_v3</code></p><p><strong>特质</strong>：日语男</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：日语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：Jihun</p><p><strong>voice参数</strong>：<code>loongjihun_v3</code></p><p><strong>特质</strong>：韩语男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：韩语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：loongindah</p><p><strong>voice参数</strong>：<code>loongindah_v3</code></p><p><strong>特质</strong>：印尼女</p><p><strong>年龄</strong>：22~27岁</p><p><strong>语言</strong>：印尼语</p></td><td><p>SSML：不支持</p><p>Instruct：不支持</p><p>时间戳：不支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p>诗词朗诵</p></td><td><p><strong>名称</strong>：龙飞</p><p><strong>voice参数</strong>：<code>longfei_v3</code></p><p><strong>特质</strong>：热血磁性男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p>电话销售</p></td><td><p><strong>名称</strong>：龙应笑</p><p><strong>voice参数</strong>：<code>longyingxiao_v3</code></p><p><strong>特质</strong>：清甜推销女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="4"><p>客服</p></td><td><p><strong>名称</strong>：龙应询</p><p><strong>voice参数</strong>：<code>longyingxun_v3</code></p><p><strong>特质</strong>：年轻青涩男</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙应静</p><p><strong>voice参数</strong>：<code>longyingjing_v3</code></p><p><strong>特质</strong>：低调冷静女</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙应聆</p><p><strong>voice参数</strong>：<code>longyingling_v3</code></p><p><strong>特质</strong>：温和共情女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙应桃</p><p><strong>voice参数</strong>：<code>longyingtao_v3</code></p><p><strong>特质</strong>：温柔淡定女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="8"><p>语音助手</p></td><td><p><strong>名称</strong>：龙小淳</p><p><strong>voice参数</strong>：<code>longxiaochun_v3</code></p><p><strong>特质</strong>：知性积极女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙小夏</p><p><strong>voice参数</strong>：<code>longxiaoxia_v3</code></p><p><strong>特质</strong>：沉稳权威女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：YUMI</p><p><strong>voice参数</strong>：<code>longyumi_v3</code></p><p><strong>特质</strong>：正经青年女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安昀</p><p><strong>voice参数</strong>：<code>longanyun_v3</code></p><p><strong>特质</strong>：居家暖男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安温</p><p><strong>voice参数</strong>：<code>longanwen_v3</code></p><p><strong>特质</strong>：优雅知性女</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安莉</p><p><strong>voice参数</strong>：<code>longanli_v3</code></p><p><strong>特质</strong>：利落从容女</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安朗</p><p><strong>voice参数</strong>：<code>longanlang_v3</code></p><p><strong>特质</strong>：清爽利落男</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙应沐</p><p><strong>voice参数</strong>：<code>longyingmu_v3</code></p><p><strong>特质</strong>：优雅知性女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="18"><p>社交陪伴</p></td><td><p><strong>名称</strong>：龙安台</p><p><strong>voice参数</strong>：<code>longantai_v3</code></p><p><strong>特质</strong>：嗲甜台湾女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙华</p><p><strong>voice参数</strong>：<code>longhua_v3</code></p><p><strong>特质</strong>：元气甜美女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙橙</p><p><strong>voice参数</strong>：<code>longcheng_v3</code></p><p><strong>特质</strong>：智慧青年男</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙泽</p><p><strong>voice参数</strong>：<code>longze_v3</code></p><p><strong>特质</strong>：温暖元气男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙哲</p><p><strong>voice参数</strong>：<code>longzhe_v3</code></p><p><strong>特质</strong>：呆板大暖男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙颜</p><p><strong>voice参数</strong>：<code>longyan_v3</code></p><p><strong>特质</strong>：温暖春风女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙星</p><p><strong>voice参数</strong>：<code>longxing_v3</code></p><p><strong>特质</strong>：温婉邻家女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙天</p><p><strong>voice参数</strong>：<code>longtian_v3</code></p><p><strong>特质</strong>：磁性理智男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙婉</p><p><strong>voice参数</strong>：<code>longwan_v3</code></p><p><strong>特质</strong>：细腻柔声女</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙嫱</p><p><strong>voice参数</strong>：<code>longqiang_v3</code></p><p><strong>特质</strong>：浪漫风情女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙菲菲</p><p><strong>voice参数</strong>：<code>longfeifei_v3</code></p><p><strong>特质</strong>：甜美娇气女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙浩</p><p><strong>voice参数</strong>：<code>longhao_v3</code></p><p><strong>特质</strong>：多情忧郁男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安柔</p><p><strong>voice参数</strong>：<code>longanrou_v3</code></p><p><strong>特质</strong>：温柔闺蜜女</p><p><strong>年龄</strong>：20~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙寒</p><p><strong>voice参数</strong>：<code>longhan_v3</code></p><p><strong>特质</strong>：温暖痴情男</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安智</p><p><strong>voice参数</strong>：<code>longanzhi_v3</code></p><p><strong>特质</strong>：睿智轻熟男</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安灵</p><p><strong>voice参数</strong>：<code>longanling_v3</code></p><p><strong>特质</strong>：思维灵动女</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安雅</p><p><strong>voice参数</strong>：<code>longanya_v3</code></p><p><strong>特质</strong>：高雅气质女</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙安亲</p><p><strong>voice参数</strong>：<code>longanqin_v3</code></p><p><strong>特质</strong>：亲和活泼女</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="10"><p>有声书</p></td><td><p><strong>名称</strong>：龙妙</p><p><strong>voice参数</strong>：<code>longmiao_v3</code></p><p><strong>特质</strong>：抑扬顿挫女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙三叔</p><p><strong>voice参数</strong>：<code>longsanshu_v3</code></p><p><strong>特质</strong>：沉稳质感男</p><p><strong>年龄</strong>：25~45岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙媛</p><p><strong>voice参数</strong>：<code>longyuan_v3</code></p><p><strong>特质</strong>：温暖治愈女</p><p><strong>年龄</strong>：35~40岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙悦</p><p><strong>voice参数</strong>：<code>longyue_v3</code></p><p><strong>特质</strong>：温暖磁性女</p><p><strong>年龄</strong>：30~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙修</p><p><strong>voice参数</strong>：<code>longxiu_v3</code></p><p><strong>特质</strong>：博才说书男</p><p><strong>年龄</strong>：25~35岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙楠</p><p><strong>voice参数</strong>：<code>longnan_v3</code></p><p><strong>特质</strong>：睿智青年男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙婉君</p><p><strong>voice参数</strong>：<code>longwanjun_v3</code></p><p><strong>特质</strong>：细腻柔声女</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙逸尘</p><p><strong>voice参数</strong>：<code>longyichen_v3</code></p><p><strong>特质</strong>：洒脱活力男</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙老伯</p><p><strong>voice参数</strong>：<code>longlaobo_v3</code></p><p><strong>特质</strong>：沧桑岁月爷</p><p><strong>年龄</strong>：60岁以上</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙老姨</p><p><strong>voice参数</strong>：<code>longlaoyi_v3</code></p><p><strong>特质</strong>：烟火从容阿姨</p><p><strong>年龄</strong>：60岁以上</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="3"><p>短视频配音</p></td><td><p><strong>名称</strong>：龙机器</p><p><strong>voice参数</strong>：<code>longjiqi_v3</code></p><p><strong>特质</strong>：呆萌机器人</p><p><strong>年龄</strong>：20~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙猴哥</p><p><strong>voice参数</strong>：<code>longhouge_v3</code></p><p><strong>特质</strong>：经典猴哥</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td><p><strong>名称</strong>：龙黛玉</p><p><strong>voice参数</strong>：<code>longdaiyu_v3</code></p><p><strong>特质</strong>：娇率才女音</p><p><strong>年龄</strong>：15~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="2"><p>直播带货</p></td><td><p><strong>名称</strong>：龙安燃</p><p><strong>voice参数</strong>：<code>longanran_v3</code></p><p><strong>特质</strong>：活泼质感女</p><p><strong>年龄</strong>：30~40岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙安宣</p><p><strong>voice参数</strong>：<code>longanxuan_v3</code></p><p><strong>特质</strong>：经典直播女</p><p><strong>年龄</strong>：30~40岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）、新加坡</p></td></tr><tr><td rowspan="3"><p>新闻播报</p></td><td><p><strong>名称</strong>：龙硕</p><p><strong>voice参数</strong>：<code>longshuo_v3</code></p><p><strong>特质</strong>：博才干练男</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：龙书</p><p><strong>voice参数</strong>：<code>longshu_v3</code></p><p><strong>特质</strong>：沉稳青年男</p><p><strong>年龄</strong>：20~25岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr><tr><td><p><strong>名称</strong>：Bella3.0</p><p><strong>voice参数</strong>：<code>loongbella_v3</code></p><p><strong>特质</strong>：精准干练女</p><p><strong>年龄</strong>：25~30岁</p><p><strong>语言</strong>：中文（普通话）、英文</p></td><td><p>SSML：支持</p><p>Instruct：不支持</p><p>时间戳：支持</p></td><td></td><td><p>华北2（北京）</p></td></tr></tbody></table>

<a id="cosyvoice-v3-plus"></a>

<a id="9d7c73a596whw"></a>

### CosyVoice-v3-Plus

<table><thead><tr><th><strong>适用场景</strong></th><th><strong>音色</strong></th><th><strong>音色描述</strong></th><th><strong>音频试听（右键保存音频）</strong></th><th><strong>voice参数</strong></th><th><strong>语言</strong></th></tr></thead><tbody><tr><td rowspan="2"><p>通用（标杆音色）</p></td><td><p>龙安欢</p><p>（控制台默认）</p></td><td><p>欢脱元气女</p></td><td></td><td><p>longanhuan</p></td><td><p>中、英</p></td></tr><tr><td><p>龙安洋</p></td><td><p>阳光大男孩</p></td><td></td><td><p>longanyang</p></td><td><p>中、英</p></td></tr></tbody></table>

<a id="cosyvoice-v2"></a>

<a id="9be3736492a41"></a>

### CosyVoice-v2

<table><thead><tr><th><strong>适用场景</strong></th><th><strong>名称</strong><strong>（界面展示）</strong></th><th><strong>音色名称</strong><strong>（voice参考值）</strong></th><th><strong>性别</strong><strong>（界面展示）</strong></th><th><strong>语言</strong><strong>（界面展示）</strong></th><th><strong>音色特质</strong></th><th><strong>音色画像</strong></th><th colspan="2"><strong>合成文案及样音试听</strong></th></tr></thead><tbody><tr><td rowspan="3"><strong>语音助手</strong></td><td><p>YUMI</p></td><td><p>longyumi_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>正经青年女</p></td><td><p>充满活力和童趣的声音，每一句话都轻盈而跳跃，仿佛一楼清风，活泼自然。适合语音助手、桌面机器人等场景。</p></td><td><p>您好，这里是您的个人语音助手，致力于为您打造一个更加智慧的生活方式。</p></td><td></td></tr><tr><td><p>龙小夏</p></td><td><p>longxiaoxia_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>沉稳权威女</p></td><td><p>声音温润有磁性，宛如夏日细雨，温柔感性，营造恬静氛围。适合语音助手、桌面机器人等场景。</p></td><td><p>我们都将为您提供最贴心的服务。只需简单的语音指令，即可轻松完成操作，让科技真正服务于生活。我们的语音助手还支持多语言交流，无论您身处何方，都能享受无障碍沟通的乐趣。</p></td><td></td></tr><tr><td><p>龙小淳</p></td><td><p>longxiaochun_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>知性积极女</p></td><td><p>声音如丝般柔滑，温暖中流淌着亲切与抚慰，恰似春风吹过心田。适合家用智能屏、语音助手等场景。</p></td><td><p>通过我们的服务，您可以随时随地获取最新资讯，管理日程安排，以及学习新知识。</p></td><td></td></tr><tr><td rowspan="3"><strong>消费电子-儿童陪伴</strong></td><td><p>龙呼呼</p><p>（标杆音色）</p></td><td><p>longhuhu</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>天真烂漫女童</p></td><td></td><td></td><td></td></tr><tr><td><p>龙汪汪</p></td><td><p>longwangwang</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>台湾少年音</p></td><td></td><td></td><td></td></tr><tr><td><p>龙泡泡</p></td><td><p>longpaopao</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>飞天泡泡音</p></td><td></td><td></td><td></td></tr><tr><td rowspan="2"><strong>消费电子-儿童有声书</strong></td><td><p>龙闪闪</p></td><td><p>longshanshan</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>戏剧化童声</p></td><td></td><td></td><td></td></tr><tr><td><p>龙牛牛</p></td><td><p>longniuniu</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>阳光男童声</p></td><td></td><td></td><td></td></tr><tr><td rowspan="4"><strong>语音助手</strong></td><td><p>龙安莉</p></td><td><p>longanli</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>利落从容女</p></td><td></td><td></td><td></td></tr><tr><td><p>龙安朗</p></td><td><p>longanlang</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>清爽利落男</p></td><td></td><td></td><td></td></tr><tr><td><p>龙安温</p></td><td><p>longanwen</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>优雅知性女</p></td><td></td><td></td><td></td></tr><tr><td><p>龙安昀</p></td><td><p>longanyun</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>居家暖男</p></td><td></td><td></td><td></td></tr><tr><td rowspan="4"><strong>消费电子-儿童陪伴</strong></td><td><p>龙杰力豆</p></td><td><p>longjielidou_v2</p></td><td><p>男童</p></td><td><p>中英双语</p></td><td><p>阳光顽皮男</p></td><td><p>和煦阳光、积极活泼的童声，表现欣欣向荣的生命力，温暖每一个倾听的耳朵。适用于儿童故事机、儿童玩具场景。</p></td><td><p>天空为什么是蓝色的呀？云朵是不是被太阳晒化的棉花糖？妈妈说等我长大就能飞上天，那我现在踮脚是不是就能摸到星星的小灯笼啦？</p></td><td></td></tr><tr><td><p>龙铃</p></td><td><p>longling_v2</p></td><td><p>女童</p></td><td><p>中英双语</p></td><td><p>稚气呆板女</p></td><td><p>声音像铃声一样清新响亮，天真活泼。语调自然流畅，给人快乐和积极的感觉。适用于儿童故事机、儿童玩具场景。</p></td><td><p>我跟你说啊，我昨天梦见自己变成了大厨，结果醒来发现我只是把枕头当成了面团。</p></td><td></td></tr><tr><td><p>龙可</p></td><td><p>longke_v2</p></td><td><p>女童</p></td><td><p>中英双语</p></td><td><p>懵懂乖乖女</p></td><td><p>声音可爱而富有活力，明朗生动。她的话语跳跃着欢乐的旋律，让人心情愉悦。适用于儿童故事机、儿童玩具场景。</p></td><td><p>爸爸的啤酒肚里是不是藏着好多气球呀？每次他笑起来都会咕噜咕噜响！</p></td><td></td></tr><tr><td><p>龙仙</p></td><td><p>longxian_v2</p></td><td><p>女童</p></td><td><p>中英双语</p></td><td><p>豪放可爱女</p></td><td><p>声音自信开朗，充满俏皮与灵动。她的语调轻松、欢快，像个小大人。适用于儿童故事机、儿童玩具场景。</p></td><td><p>人家真的好想要那个粉色的小兔子包包嘛，爸爸最好了，肯定会给我买的对不对？</p></td><td></td></tr><tr><td><strong>消费电子-教育培训</strong></td><td><p>龙安培</p></td><td><p>longanpei</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>青少年教师女</p></td><td></td><td></td><td></td></tr><tr><td rowspan="10"><strong>趣味对话</strong></td><td><p>龙机器</p></td><td><p>longjiqi</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>呆萌机器人</p></td><td><p>外观是金属，四肢是可灵活转动的机械结构，表面光滑，整体造型呆萌可爱，又不失机械的科技感。</p></td><td><p>主人，我刚才查了天气，明天会下雨哦，雨量还不小，已经帮您把雨伞放在门口的挂钩上啦，可别忘记带呀！另外我还帮您把明天要穿的外套叠好了，放在床头，这样早上出门就能省点时间啦。</p></td><td></td></tr><tr><td><p>龙猴哥</p></td><td><p>longhouge</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>经典猴哥</p></td><td><p>美猴王外型。头戴金色的紧箍咒的猴子，披着一件黄色的虎皮坎肩，整体造型威风凛凛。</p></td><td><p>放心！这点小事难不倒俺老孙，包在我身上，保证给你办得妥妥当当的！你就等着好消息就行，要是有谁敢从中作梗，看俺老孙的金箍棒不收拾他，保管让他服服帖帖的！</p></td><td></td></tr><tr><td><p>龙机心</p></td><td><p>longjixin</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>毒舌心机女</p></td><td><p>精心打理的低马尾，露出光洁的额头和狡黠的眼神。眼尾微微上挑，唇色深红。整体造型精致干练，却透着一股生人勿近、城府颇深的疏离感。</p></td><td><p>哟，这方案是你熬夜做的？难怪看着这么‘辛苦’，连数据来源都没标全，怕是熬夜光顾着刷手机了吧？不过也能理解，毕竟不是谁都有能力把基础工作做好。</p></td><td></td></tr><tr><td><p>龙安粤</p></td><td><p>longanyue</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>欢脱粤语男</p></td><td><p>时尚硬朗的短发，上身穿着条纹衬衫，整体造型休闲时尚。</p></td><td><p>各位老友记，今日同大家讲下呢个有趣嘅故事，里面嘅情节好搞笑，保证大家听咗会笑出声，一齐来听听啦！</p></td><td></td></tr><tr><td><p>龙港妹</p></td><td><p>longgangmei</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>TVB港剧国语女</p></td><td><p>大波浪卷发，发色为棕色系。日常穿着时尚的职业装，整体造型优雅时尚，港风满满。</p></td><td><p>哎呀，你这事儿我知道，上次我朋友也遇到过，情况跟你差不多，当时她也急得不行，后来她找了熟人咨询，再按照流程一步步办，问题很快就解决了。你听我跟你说，你先准备好这些材料，然后去那个部门提交申请，准没错！</p></td><td></td></tr><tr><td><p>龙陕哥</p></td><td><p>longshange</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>原味陕北男</p></td><td><p>头发为黑色的短发，皮肤黝黑。显得干练精神。肩上搭一条白色的毛巾，整体造型充满陕北的地域特色。</p></td><td><p>咱这地里的庄稼长得旺得很，今年雨水足，麦穗子沉甸甸的，等秋收了，给你装袋新米，让你尝尝咱陕北的好粮食，煮出来的米饭喷香喷香的。到时候再给你带点自家腌的酸菜，配着米饭吃，那叫一个下饭！</p></td><td></td></tr><tr><td><p>龙安敏</p></td><td><p>longanmin</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>甜美闽南女</p></td><td><p>发型为可爱的丸子头，皮肤略黑。穿着色彩鲜艳的休闲装，整体造型活泼可爱。</p></td><td><p>哇！你看这个小蛋糕好可爱哦，上面还有个小兔子造型，奶油看起来也软软糯糯的，咱们买一个分着吃好不好，看起来就好好吃的样子！</p></td><td></td></tr><tr><td><p>龙安台</p></td><td><p>longantai</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>嗲甜台湾女</p></td><td><p>柔顺的长发，穿着浅粉色的针织衫，整体造型甜美可爱。</p></td><td><p>哎呀，这个东西怎么弄嘛，我研究了半天都没弄明白，你教教我好不好，你好厉害哦，一下子就弄好啦。等你教会我，我请你喝奶茶呀，就是上次你说很好喝的那家。</p></td><td></td></tr><tr><td><p>龙黛玉</p></td><td><p>longdaiyu</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>娇率才女音</p></td><td></td><td></td><td></td></tr><tr><td><p>龙高僧</p></td><td><p>longgaoseng</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>得道高僧音</p></td><td></td><td></td><td></td></tr><tr><td rowspan="6"><strong>新闻播报</strong></td><td><p>龙书</p></td><td><p>longshu_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>沉稳青年男</p></td><td><p>具有专业、沉稳的播报风格，传递新闻资讯，其嗓音富含权威与信赖感。适用于新闻播报、桌面机器人等场景。</p></td><td><p>随着科技的发展，特别是电子文档识别技术的发展，安装了阅读软件后，就可以阅读电子图书了。</p></td><td></td></tr><tr><td><p>龙婧</p></td><td><p>longjing_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>典型播音女</p></td><td><p>声音庄重而凛然，精准传达严肃主题，赋予话语以权威与力量。适用于新闻播报场景。</p></td><td><p>本月初，在亚洲某国举行的国际机器人展览会上，一款新型家用服务机器人吸引了众多参观者的目光。</p></td><td></td></tr><tr><td><p>龙硕</p></td><td><p>longshuo_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>博才干练男</p></td><td><p>声音充满活力与阳光，如暖阳照耀，增添无限正能量，使人精神焕发。适用于新闻播报场景。</p></td><td><p>人们唯一能做的就是像一个美食家一样不断浅尝辄止。</p></td><td></td></tr><tr><td><p>龙小白</p></td><td><p>longxiaobai_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>沉稳播报女</p></td><td><p>声音轻松亲和，演绎闲适日常，其嗓音如邻家女孩般亲切自然。适用于有声书、新闻播报等场景。</p></td><td><p>随着全球经济逐渐复苏，各国政府正积极采取措施促进就业。如旅游业和服务业，政府出台了一系列激励政策。</p></td><td></td></tr><tr><td><p>loongstella</p></td><td><p>loongstella_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>飒爽利落女</p></td><td><p>声音飒爽利落，演绎独立女性风采，展现坚韧与力量之美。适用于新闻播报、导航播报等场景。</p></td><td><p>到2050年，一些沿海城市可能面临被淹没的风险。面对这一严峻挑战，联合国计划召开紧急会议，商讨应对策略，以保护数百万面临风险的人口。</p></td><td></td></tr><tr><td><p>Bella2.0</p></td><td><p>loongbella_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>精准干练女</p></td><td><p>声音是精准干练的播报风格，传递全球资讯，其专业女声犹如新闻现场的引导者。适用于新闻播报、播客、有声书场景。</p></td><td><p>体育界传来喜讯，中国女子足球队在刚刚结束的世界锦标赛中表现出色，最终夺得了亚军的好成绩。球队成员们凭借顽强拼搏的精神赢得了国内外球迷的高度评价。</p></td><td></td></tr><tr><td rowspan="21"><strong>社交陪伴</strong></td><td><p>龙安亲</p></td><td><p>longanqin</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>亲和活泼女</p></td><td><p>干练的马尾辫，日常穿着休闲舒适的服装。整体造型简约大方，亲和气质明显。</p></td><td><p>哎！你们听说了吗？楼下新开了家奶茶店，装修得特别清新，还有好多新奇的口味，像什么杨枝甘露爆珠茶、草莓奶冻茶，听着就想喝。咱们下班一起去试试呗，要是好喝的话，以后下午茶就有着落啦！</p></td><td></td></tr><tr><td><p>龙安雅</p></td><td><p>longanya</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>高雅气质女</p></td><td><p>优雅的盘发，穿着简约高雅的纯色的连衣裙，面料丝绸。整体造型高雅知性。</p></td><td><p>周末在家泡一壶茶，选一本喜欢的书，坐在窗边晒晒太阳，阳光洒在身上暖暖的，茶香伴着书香，这样安安静静的时光，感觉心里特别舒服。偶尔还会写几笔毛笔字，让自己的节奏慢下来，享受这份惬意。</p></td><td></td></tr><tr><td><p>龙安朔</p></td><td><p>longanshuo</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>干净清爽男</p></td><td><p>清爽的短发，上身白色的运动短袖。整体造型干净清爽，尽显邻家弟弟的羞涩。</p></td><td><p>那个……要是你搬东西需要帮忙，随时叫我，我力气还挺大的，之前帮同学搬宿舍，好几箱书都是我扛上去的，别客气啊。</p></td><td></td></tr><tr><td><p>龙安灵</p></td><td><p>longanling</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>思维灵动女</p></td><td><p>干练的中长发，带着眼镜。穿着简约时尚的西装外套。整体造型简约大方，充满高智商的气质。</p></td><td><p>欢迎大家来到今天的播客节目，今天咱们要聊的话题是关于职场成长的，我会跟大家分享一些实用的小技巧，希望能帮助大家在工作中少走一些弯路，更快地实现自己的目标。</p></td><td></td></tr><tr><td><p>龙安智</p></td><td><p>longanzhi</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>睿智轻熟男</p></td><td><p>上身穿深色的衬衫或针织衫，下身搭配深色的西裤。整体造型成熟稳重，具备睿智轻熟的气质。</p></td><td><p>各位听众朋友们，欢迎收听今天的播客，今天咱们来探讨一下人生选择这个话题，每个人在人生的不同阶段都会面临各种选择，希望我分享的一些观点，能给你们带来一些启发。</p></td><td></td></tr><tr><td><p>龙安柔</p></td><td><p>longanrou</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温柔闺蜜女</p></td><td></td><td></td><td></td></tr><tr><td><p>龙菲菲</p></td><td><p>longfeifei_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>甜美娇气女</p></td><td><p>声音宛如清泉般清晰透彻，明亮爽朗。她的语调充满了朝气和纯净，给人积极向上的感觉。适用于语音助手等场景。</p></td><td><p>你最近是不是又熬夜了？明天我给你带热牛奶，顺便给你看我收藏的护眼食谱，保证让你眼睛亮晶晶的！</p></td><td></td></tr><tr><td><p>龙泽</p></td><td><p>longze_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>温暖元气男</p></td><td><p>声音元气而温暖，洋溢着自信。他的语调洒脱，自带少年感。适用于学习机、儿童故事机、有声书等场景。</p></td><td><p>你上次说想看极光，我已经把年假和机票都订好了，顺便还带了相机。</p></td><td></td></tr><tr><td><p>龙浩</p></td><td><p>longhao_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>多情忧郁男</p></td><td><p>声音如缓流的温泉，温暖而亲切，给人一种心灵的抚慰和依靠，语气和顺真诚。适用于有声书、虚拟数字人等场景。</p></td><td><p>唉，时间过得可真快，一晃眼，曾经一起说好要互相照顾的人，都像是被风吹走的蒲公英，一个不留意就走丢了。</p></td><td></td></tr><tr><td><p>龙嫱</p></td><td><p>longqiang_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>浪漫风情女</p></td><td><p>声音绵密软糯，慵懒浪漫。略带沙哑的声音欲说还休，抚慰人心。适用于有声书、聊天机器人等场景。</p></td><td><p>宝儿，今天下班快回来吧，我做了你最爱吃的红烧肉，再不回来菜都要凉了。</p></td><td></td></tr><tr><td><p>龙婉</p></td><td><p>longwan_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>积极知性女</p></td><td><p>声音柔和而细腻，宛如春日里轻抚柳絮的微风，使人感觉到宁静与温暖。适用于语音助手、聊天机器人等场景。</p></td><td><p>不要想这么多，事情会好起来的。你看路边那株歪脖子树还在努力开花呢，咱们这点小困难算什么？</p></td><td></td></tr><tr><td><p>龙橙</p></td><td><p>longcheng_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>智慧青年男</p></td><td><p>声音坚定冷静，富有理性，语速张弛有度，通透沉稳。适用于语音助手、聊天机器人等场景。</p></td><td><p>别怕走得慢，你看春蚕作茧时也只是一点一点地啃食桑叶，可它织出的丝能绕地球三圈呢。</p></td><td></td></tr><tr><td><p>龙颜</p></td><td><p>longyan_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温暖春风女</p></td><td><p>声音温柔舒缓，自带哄人的安抚感，像春风般抚慰人心。适用于聊天机器人、有声书等场景。</p></td><td><p>你听我讲啊，人家甩脸色别往心里去，记得上次你帮我改方案时说的吗？成年人崩溃完还得给娃娃笑呢。</p></td><td></td></tr><tr><td><p>龙寒</p></td><td><p>longhan_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>温暖痴情男</p></td><td><p>声音沉绵温润、细腻温和，语调沉稳，给人温柔的守护感。适用于聊天机器人、有声书等场景。</p></td><td><p>这周末你有什么安排吗？我看天气预报说可能会下雨，要不提前定个室内活动？</p></td><td></td></tr><tr><td><p>龙华</p></td><td><p>longhua_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>元气甜美女</p></td><td><p>声音甜脆清亮，像铃铛般活泼明媚，自带笑音，具有糖分爆棚的治愈力。适用于儿童故事机、学习机等场景。</p></td><td><p>一起加油吧！不要气馁！咱们先喝杯奶茶冷静下，明天继续赶工也来得及！</p></td><td></td></tr><tr><td><p>龙小诚</p></td><td><p>longxiaocheng_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>磁性低音男</p></td><td><p>声音是富有磁性的低音，深邃而稳重，犹如醇厚佳酿，散发出成熟魅力。适用于聊天机器人、语音助手等场景。</p></td><td><p>一饭一蔬，岁月静好，喜欢每个平凡日子里的点滴温暖，愿笑容与美食相伴。</p></td><td></td></tr><tr><td><p>龙哲</p></td><td><p>longzhe_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>呆板大暖男</p></td><td><p>声音厚实温和，语速偏慢且均匀，具有钝感力。适合聊天机器人、语音助手等场景。</p></td><td><p>我刚刚学做饭把厨房搞得一团糟，但想到你最爱吃我做的红烧肉，突然觉得洗三个小时碗都值得。</p></td><td></td></tr><tr><td><p>龙天</p></td><td><p>longtian_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>磁性理智男</p></td><td><p>声音稳定如磐石，浑厚低沉，富有磁性和说服力。适用于聊天数字人、有声书场景。</p></td><td><p>没必要为不值得的人费时间，想开点，生活还得继续。先做再说，别光想不做，等啥时候啊。</p></td><td></td></tr><tr><td><p>龙星</p></td><td><p>longxing_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温婉邻家女</p></td><td><p>声音柔软细腻，吐字带软糯感，语调轻柔缓和，温暖人心。适用于语音助手、儿童故事机场景。</p></td><td><p>听说你上个月去云南了？那边天气是不是特别舒服？我夏天去一定热得要命。</p></td><td></td></tr><tr><td><p>龙邵</p></td><td><p>longshao_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>积极向上男</p></td><td><p>声音能量满满、不容忽视，清新又充满生机，给人满满的活力感。适用于聊天数字人、语音助手等场景。</p></td><td><p>你一会儿下班有时间不？等下来我家玩，我刚买了你最爱吃的榴莲千层。</p></td><td></td></tr><tr><td><p>龙深</p></td><td><p>kabuleshen_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>实力歌手男</p></td><td><p>声音宛如清晨的露珠，纯净明亮，带给人清新怡人的感觉，渗透到心灵最深处。适用于聊天机器人、语音助手等场景。</p></td><td><p>能用歌声和大家分享快乐，就像现在和你聊天一样开心！</p></td><td></td></tr><tr><td rowspan="11"><strong>有声书</strong></td><td><p>龙逸尘</p></td><td><p>longyichen</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>洒脱活力男</p></td><td><p>清爽的短发，上身内搭白色T恤，外搭一件休闲牛仔外套，整体造型充满青春活力，又带有几分豪放气派。</p></td><td><p>他刚避开三头青鳞兽的围攻，转身就在峡谷深处发现了传说中的赤血晶矿，那矿石在暗处泛着红光，看得人眼睛都直了！可没等他高兴多久，矿洞深处突然传来一声震耳欲聋的咆哮，好家伙，竟是一头沉睡百年的紫金巨兽被惊醒了，林辰这一战，怕是要拿出压箱底的本事了！</p></td><td></td></tr><tr><td><p>龙婉君</p></td><td><p>longwanjun</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>细腻柔声女</p></td><td><p>留着一头及肩的微卷发，穿着简约的浅色系连衣裙，整体风格婉约柔和。</p></td><td><p>苏晚坐在窗边，手指轻轻摩挲着那本泛黄的日记，纸页上娟秀的字迹还带着当年的温度。她想起昨天在老宅阁楼里发现它时的场景，日记本被藏在一个旧木盒里，旁边还放着一枚生锈的银簪，簪头刻着小小的‘辰’字。</p></td><td></td></tr><tr><td><p>龙老伯</p></td><td><p>longlaobo</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>沧桑岁月爷</p></td><td><p>上身常穿深色的中山装，领口系得整齐，整体着装庄重沉稳。</p></td><td><p>咱们今天聊《红楼梦》里的‘刘姥姥进大观园’，这段写得妙啊，妙就妙在把小人物的通透和豪门的繁华对比得淋漓尽致。刘姥姥第一次进荣国府，见着什么都新鲜，可她不卑不亢，说话既风趣又懂分寸，既讨了贾府上下的喜欢，又没丢了自己的骨气。</p></td><td></td></tr><tr><td><p>龙老姨</p></td><td><p>longlaoyi</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>烟火从容阿姨</p></td><td><p>日常穿着宽松舒适的棉麻上衣，颜色为素色。整体造型充满市井烟火气息，接地气，又不失从容知性。</p></td><td><p>咱们接着读《城南旧事》，英子跟着妈妈去惠安馆，远远就看见疯女人秀贞站在门口，头发有些乱，可眼睛亮得很。英子不怕她，反而慢慢走过去，从口袋里掏出一颗糖递过去，就像对待普通的阿姨一样。</p></td><td></td></tr><tr><td><p>龙白芷</p></td><td><p>longbaizhi</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>睿气旁白女</p></td><td></td><td></td><td></td></tr><tr><td><p>龙三叔</p></td><td><p>longsanshu</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>沉稳质感男</p></td><td><p>富有微妙的沙哑质感、音色厚重，带有自然的胸腔共鸣。语速适中，停顿精准，提升听者的代入感。适用于有声书、文学著作解说等场景。</p></td><td><p>春光里百鸟啁啾，歌声盈耳，夏天里到处是果子和蔷薇花，待到草黄叶红已是深秋来临。三个美好的季节匆匆而过，在一个活蹦乱跳、咿呀学语的孩子身上留下了美好的记忆。</p></td><td></td></tr><tr><td><p>龙悦</p></td><td><p>longyue_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温暖磁性女</p></td><td><p>声音抑扬顿挫、韵味十足，具有评书腔调，生动讲述故事，引人入胜。适用于有声书、单人电台等场景。</p></td><td><p>当笛卡尔的“我思故我在”与庄子的“庄周梦蝶”在空气中交织，思想的火花点燃了声音的舞台。这不是枯燥的说教，而是哲人用声音编织的思维迷宫。</p></td><td></td></tr><tr><td><p>龙楠</p></td><td><p>longnan_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>睿智青年男</p></td><td><p>声音富有磁性、沉而通透，庄重而不沉闷，给人强烈的说服感。适用于新闻播报、文物解说等场景。</p></td><td><p>九曲环绕的运河两旁，那些大理石的建筑，都是各种店铺和餐馆，运河上方的穹顶图案，是精心绘制的蓝天和白云。</p></td><td></td></tr><tr><td><p>龙妙</p></td><td><p>longmiao_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>抑扬顿挫女</p></td><td><p>声音清澈透亮，优雅如泉水叮咚，赋予朗诵空灵之美，令人陶醉其中。适用于新闻、有声书等场景。</p></td><td><p>月光洒在泛黄的纸页上，诗句化作溪流在耳畔蜿蜒。听徐志摩的柔情在康桥泛起涟漪，让《李白诗选》的浪涛与《陶渊明集》的南山，在声音的褶皱里悄然生长。</p></td><td></td></tr><tr><td><p>龙修</p></td><td><p>longxiu_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>博才说书男</p></td><td><p>声音悠然自得，节奏带感，语气富有张力和悬疑感。适用于电影解说、有声书等场景。</p></td><td><p>注意看！这个男人叫小帅，他正盯着手机屏幕上的神秘代码。此刻的他还不知道，三分钟后，他的命运将骤然改变。</p></td><td></td></tr><tr><td><p>龙媛</p></td><td><p>longyuan_v2</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温暖治愈女</p></td><td><p>声音细腻入微、情感丰富，语气舒缓如溪流，亲昵而充满质感。适用于有声书、聊天数字人等场景。</p></td><td><p>霓虹灯下的爱情总是带着潮湿的雨意。听一段都市男女在咖啡厅的沉默与告白，演员用细腻的情感演绎角色的挣扎与抉择，让每个对话都像一场无声的电影。</p></td><td></td></tr><tr><td rowspan="4"><strong>直播带货</strong></td><td><p>龙安燃</p></td><td><p>longanran</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>活泼质感女</p></td><td><p>沉稳大气有质感的中性女声，音色独特。略微沙哑的音色天生自带故事感，易传递真实、不刻意推销的印象。适合直播卖货、推销、活动宣传等场景。</p></td><td><p>家人们，准备好开启今晚的购物狂欢了吗？我们为大家精选了每一款都值得入手的好物，现在下单还有额外赠品！</p></td><td></td></tr><tr><td><p>龙安宣</p></td><td><p>longanxuan</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>经典直播女</p></td><td><p>温和富有亲和力的女中音，音色柔和，语速适中、娓娓道来。能提供舒适感，适合长时间直播。适合直播卖货、推销、活动宣传等场景。</p></td><td><p>晚上好宝子们！欢迎来到我们的专属直播间，今天福利满满、惊喜不断，记得点关注，点亮小心心支持一下哦！</p></td><td></td></tr><tr><td><p>龙安冲</p></td><td><p>longanchong</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>激情推销男</p></td><td></td><td></td><td></td></tr><tr><td><p>龙安萍</p></td><td><p>longanping</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>高亢直播女</p></td><td></td><td></td><td></td></tr><tr><td rowspan="3"><strong>方言</strong></td><td><p>龙老铁</p></td><td><p>longlaotie_v2</p></td><td><p>男</p></td><td><p>中文东北话</p></td><td><p>东北直率男</p></td><td><p>纯正东北腔，豪爽直率，幽默风趣，为讲述增添浓郁地方特色与生活气息。</p></td><td><p>俩脚离地了，病毒就关闭了，所以啥也上不去了，聪明的智商又占领高地了</p></td><td></td></tr><tr><td><p>龙嘉怡</p></td><td><p>longjiayi_v2</p></td><td><p>女</p></td><td><p>中文粤语</p></td><td><p>知性粤语女</p></td><td><p>纯正粤语，声音温柔而充满细腻的质感。音色柔和，节奏舒缓，具有粤语特有的音韵美。</p></td><td><p>返工再忙，都唔好忘记咗照顾自己，记得饮多啲水，食啲好嘅。</p></td><td></td></tr><tr><td><p>龙桃</p></td><td><p>longtao_v2</p></td><td><p>女</p></td><td><p>中文粤语</p></td><td><p>积极粤语女</p></td><td><p>声音清新而明快，声线清脆，充满活力，停顿短促而富有弹性。</p></td><td><p>食咗未啊？未嘅话，一齐去街边嗰间大排档，食碗热腾腾嘅牛杂，话下你地嘅近况。</p></td><td></td></tr><tr><td rowspan="3"><strong>诗词朗诵</strong></td><td><p>龙津</p></td><td><p>longjin_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>优雅温润男</p></td><td><p>声音坚定干练，清透优雅，语速适中偏快，节奏沉稳。适用于诗词朗诵、有声书等场景。</p></td><td><p>学问中人，无不从苦处打出。在痛苦的历练中寻找美的光芒，在混乱的表象下追寻永恒的意义。</p></td><td></td></tr><tr><td><p>李白</p></td><td><p>libai_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>古代诗仙男</p></td><td><p>声音宛如古琴之泉，儒雅且端庄，低沉中带有一丝书卷气，深刻而庄重。</p></td><td><p>长风破浪会有时，直挂云帆济沧海。人生得意须尽欢，莫使金樽空对月。天生我材必有用，千金散尽还复来。</p></td><td></td></tr><tr><td><p>龙飞</p></td><td><p>longfei_v2</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>热血磁性男</p></td><td><p>声音冷静而睿智，如高山上的清泉。语气强烈而富有激情，给人很强的说法感。</p></td><td><p>谁凝视深渊太久，终将成为深渊；你若想征服世界，先得征服你自己。</p></td><td></td></tr><tr><td rowspan="10"><strong>客服</strong></td><td><p>龙应沐</p></td><td><p>longyingmu</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>优雅知性女</p></td><td></td><td></td><td></td></tr><tr><td><p>龙应询</p></td><td><p>longyingxun</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>年轻青涩男</p></td><td></td><td></td><td></td></tr><tr><td><p>龙应桃</p></td><td><p>longyingtao</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温柔淡定女</p></td><td><p>声音温柔平和，调子稳定，语速适中，咬字清晰，充满信服力。适用于语音客服场景。</p></td><td><p>因为没有给到我们信息，我们这边也是无法为您查询的。</p></td><td></td></tr><tr><td><p>龙应静</p></td><td><p>longyingjing</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>低调冷静女</p></td><td><p>温柔、略带一丝孱弱的优雅女声，语调间透出冷静、情切与细腻。语速略快，咬字清晰，适用于催收、售后服务等场景。</p></td><td><p>这个是目前的平台规则，先生，确实抱歉。</p></td><td></td></tr><tr><td><p>龙应甜</p></td><td><p>longyingtian</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温柔甜美女</p></td><td><p>富有磁性、温暖却又不失甜美的中性女声，极具亲切感，情绪温柔稳定，能给予客户舒适感。语速适中，咬字清晰，适用于催收场景。</p></td><td><p>您好呀，您的包裹已顺利发出啦，预计明天下午 3 点前送达哦。</p></td><td></td></tr><tr><td><p>龙应聆</p></td><td><p>longyingling</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>温和共情女</p></td><td><p>性格理性、耐心、温柔。语速适中，咬字清晰，不带地方口音，适用于业务办理、售后服务等场景 。</p></td><td><p>好的，了解您的情况了，您别着急，稍等我马上帮您查询一下。</p></td><td></td></tr><tr><td><p>龙应严</p></td><td><p>longyingyan</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>义正严辞女</p></td><td><p>飒爽利落，干练的醇厚女高音，语调富有节奏、力量感、压迫感。同时声音庄重凌然，能传递严肃性。适用于催收场景。</p></td><td><p>平台严禁用户出售假冒商品，一经查实，将永久封禁账号并移交司法机关。请您立即下架违规商品，否则将按最高标准处理。</p></td><td></td></tr><tr><td><p>龙应答</p></td><td><p>longyingda</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>开朗高音女</p></td><td><p>开朗，积极向上，充满朝气活力的甜美女高音，能给予客户正面的情绪且不失舒适感。适用于业务办理、推销、催收、售后服务等场景。</p></td><td><p>非常抱歉让您遇到这种情况，系统正在紧急修复中，您可以先尝试退出账号重新登录。</p></td><td></td></tr><tr><td><p>龙应冰</p></td><td><p>longyingbing</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>尖锐强势女</p></td><td><p>温润明亮、尖锐的女高音，语调间富有力量感、压迫感却又不失稳定的情绪，音色冷静但不冰冷，能传递&quot;可靠感&quot;。适用于催收等场景。</p></td><td><p>您反馈的问题我们已经核查清楚。您的合法权益，我们一定会维护到底。</p></td><td></td></tr><tr><td><p>龙应催</p></td><td><p>longyingcui</p></td><td><p>男</p></td><td><p>中英双语</p></td><td><p>严肃催收男</p></td><td><p>语调中兼具飒爽庄严的压迫感与充满朝气的活力感。语速略快，咬字清晰，适用于催收场景。</p></td><td><p>我凭什么不能给你打电话，怎么不能联系你啊张先生，您这个账户没有处理好肯定要给你打电话的呀，对不对</p></td><td></td></tr><tr><td rowspan="23"><strong>出海营销（多语种）</strong></td><td><p>Riko (loongriko, 莉子)</p></td><td><p>loongriko_v2</p></td><td><p>女</p></td><td><p>日语</p></td><td><strong>二次元霓虹女</strong></td><td><p>双马尾，穿着可爱的洛丽塔裙，整体造型呆萌可爱，害羞内向</p></td><td><p>日文：“あの…前回借りたアニメDVD、もう見終わったので…今日で返します。その…最後のシーン、私がちょっと泣いちゃったんですけど…君はどう思いましたか？もしよかったら、ちょっとだけ感想を聞かせてもらえますか？”</p><p>中文：“那个……上次借你的动漫DVD，我已经看完了……今天就还给你。那个……最后那一幕，我有点看哭了……你觉得怎么样呢？如果可以的话，能稍微让我听听你的感想吗？”</p></td><td></td></tr><tr><td><p>Yuuna (loongyuuna, 结菜)</p></td><td><p>loongyuuna_v2</p></td><td><p>女</p></td><td><p>日语</p></td><td><p>元气霓虹女</p></td><td><p>高马尾，穿着活力满满的运动套装。整体造型充满活力与元气。</p></td><td><p>日文：“早く準備して！今日のピクニック、公園の桜の木の下に場所を取っておいたよ。私、ママに頼んでおにぎりとチーズケーキを作ってもらったし、ジュースとお菓子も持ってきた。後でみんなでゲームをしたり、歌を歌ったりするんだから、絶対楽しいよ！”</p><p>中文：“快点准备呀！今天的野餐，我已经在公园的樱花树下占好位置啦。我让妈妈帮我做了饭团和芝士蛋糕，还带了果汁和小零食。等会儿大家一起玩游戏、唱歌，肯定超开心的！”</p></td><td></td></tr><tr><td><p>Yuuma (loongyuuma, 悠真)</p></td><td><p>loongyuuma_v2</p></td><td><p>男</p></td><td><p>日语</p></td><td><p>干练霓虹男</p></td><td><p>干练短发，身着白色的衬衫。整体造型干净利落、清爽稳重。</p></td><td><p>日文：“週末、近くの公園で町内のサッカー大会があるんだよ。前回参加した人に聞いたら、初心者も気軽に入れるっていう。君が空いてたら一緒に行こう？勝負は其次で、みんなで汗をかくのも楽しいだろう。”</p><p>中文：“周末，附近公园要办社区足球赛哦。我问了上次参加的人，说初学者也能轻松加入。你要是有空的话一起去吧？输赢无所谓，大家一起出出汗也挺开心的。”</p></td><td></td></tr><tr><td><p>Jihun (loongjihun, 智勋)</p></td><td><p>loongjihun_v2</p></td><td><p>男</p></td><td><p>韩语</p></td><td><p>阳光韩国男</p></td><td><p>韩式造型，顺产头。内搭灰色针织毛衣，外搭尽显气质的黑色齐膝风衣。整体造型休闲时尚、阳光温暖。</p></td><td><p>韩文：“오늘 저녁 집에서 파스타 파티 할 거야. 내가 최근 배웠던 토마토 베이컨 파스타랑 크림 파스타 두 가지 만들 거고, 와인도 준비했어. 너가 좋아하는 초콜릿 케이크도 사 올게. 일찍 와서 함께 요리 준비도 해? 재미있을 거야.”</p><p>中文：“今天晚上我家要开意大利面派对。我会做最近学的番茄培根意面和奶油意面两种，还准备了红酒。我会买你喜欢的巧克力蛋糕回来。早点过来一起帮忙准备食材吧？会很有意思的。”</p></td><td></td></tr><tr><td><p>loongeva</p></td><td><p>loongeva_v2</p></td><td><p>女</p></td><td><p>英式英语</p></td><td><p>知性英文女</p></td><td><p>声音如同清晨的第一缕阳光，透彻而明亮，仿佛能穿透层层迷雾，带来清晰而直接的感受。</p></td><td><p>You are not only a good teacher but our close friend. Thank you for helping us make something of our lives.</p></td><td></td></tr><tr><td><p>loongbrian</p></td><td><p>loongbrian_v2</p></td><td><p>男</p></td><td><p>英式英语</p></td><td><p>沉稳英文男</p></td><td><p>声音如同低沉的山谷回响，清晰而有力。他的每一句话都显得扎实厚重，带给听者一种踏实感和安全感。</p></td><td><p>The work is progressing ahead of schedule and should be completed within three weeks.</p></td><td></td></tr><tr><td><p>loongluna</p></td><td><p>loongluna_v2</p></td><td><p>女</p></td><td><p>英式英语</p></td><td><p>英式英文女</p></td><td></td><td><p>This is another interesting theoretical point, but probably of little consequence as far as error correction is concerned.</p></td><td></td></tr><tr><td><p>loongluca</p></td><td><p>loongluca_v2</p></td><td><p>男</p></td><td><p>英式英语</p></td><td><p>英式英文男</p></td><td></td><td><p>Love is hard to get into, but harder to get out of.</p></td><td></td></tr><tr><td><p>loongemily</p></td><td><p>loongemily_v2</p></td><td><p>女</p></td><td><p>英式英语</p></td><td><p>英式英文女</p></td><td></td><td><p>She had to learn to keep his temper under control before she could become a teacher.</p></td><td></td></tr><tr><td><p>loongeric</p></td><td><p>loongeric_v2</p></td><td><p>男</p></td><td><p>英式英语</p></td><td><p>英式英文男</p></td><td></td><td><p>Many practitioners know this, and may be put off from benefiting from the undoubted if limited strengths of functional assessment.</p></td><td></td></tr><tr><td><p>loongabby</p></td><td><p>loongabby_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>Life was suddenly full of possibilities, not to mention a few unexpected surprises.</p></td><td></td></tr><tr><td><p>loongannie</p></td><td><p>loongannie_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>Don't try to walk in a heavy snowstorm as you may lose sight of your vehicle.</p></td><td></td></tr><tr><td><p>loongandy</p></td><td><p>loongandy_v2</p></td><td><p>男</p></td><td><p>美式英语</p></td><td><p>美式英文男</p></td><td></td><td><p>Mix up the noodles and sauce before eating, then slurp away.</p></td><td></td></tr><tr><td><p>loongava</p></td><td><p>loongava_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>The author's intention is to keep everyone guessing until the bitter end.</p></td><td></td></tr><tr><td><p>loongbeth</p></td><td><p>loongbeth_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>We must keep in touch with what is happening in foreign countries.</p></td><td></td></tr><tr><td><p>loongbetty</p></td><td><p>loongbetty_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>After that, a simple change to a new blood pressure medication solved the problem for good.</p></td><td></td></tr><tr><td><p>loongcindy</p></td><td><p>loongcindy_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>Do what makes you happy, be with who makes you smile, laugh as much as you breathe, and love as long as you live.</p></td><td></td></tr><tr><td><p>loongcally</p></td><td><p>loongcally_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>As the boat picked up speed, the coastline receded into the distance until finally it became invisible.</p></td><td></td></tr><tr><td><p>loongdavid</p></td><td><p>loongdavid_v2</p></td><td><p>男</p></td><td><p>美式英语</p></td><td><p>美式英文男</p></td><td></td><td><p>The scheme will be extended throughout the country after a successful six-month pilot project.</p></td><td></td></tr><tr><td><p>loongdonna</p></td><td><p>loongdonna_v2</p></td><td><p>女</p></td><td><p>美式英语</p></td><td><p>美式英文女</p></td><td></td><td><p>The pilots were instructed simply to switch off their engines upon landing as taxi-ing the aircraft would be impossible.</p></td><td></td></tr><tr><td><p>loongkyong</p></td><td><p>loongkyong_v2</p></td><td><p>女</p></td><td><p>韩语</p></td><td><p>韩语女</p></td><td></td><td><p>운전을 하다 길을 잃어서 같은 길을 빙빙 돌아서 목적지에 도착했어요.</p></td><td></td></tr><tr><td><p>loongtomoka</p></td><td><p>loongtomoka_v2</p></td><td><p>女</p></td><td><p>日语</p></td><td><p>日语女</p></td><td></td><td><p>雷が、今にも落ちそうな激しい音で、ごろごろと鳴った。</p></td><td></td></tr><tr><td><p>loongtomoya</p></td><td><p>loongtomoya_v2</p></td><td><p>男</p></td><td><p>日语</p></td><td><p>日语男</p></td><td></td><td><p>一本の高い木が、水面に長い影を映している。</p></td><td></td></tr><tr><td><strong>电话销售</strong></td><td><p>龙应笑</p></td><td><p>longyingxiao</p></td><td><p>女</p></td><td><p>中英双语</p></td><td><p>清甜推销女</p></td><td><p>可爱的短发，日常穿着职业的套装。脸上带着甜美的笑容，整体造型甜美专业，充满亲和力。</p></td><td><p>您好呀，请问是赵女士吗？我是这个品牌的客服，咱们品牌最近推出了一款特别实用的产品，特别适合您这样的人群，想跟您简单介绍一下，您看方便吗？</p></td><td></td></tr></tbody></table>

<a id="qwen-audio-3-1-tts-plus"></a>

<a id="qwen-audio-3-1-tts-plus-2"></a>

### Qwen-Audio-3.1-TTS-Plus

| 名称 | 性别 | 特性支持 | 试听 |
| --- | --- | --- | --- |
| **名称**: 龙安灵心\_v3.1<br><br>**voice 参数**: `longanlingxin_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | 你好呀，我是龙安灵心。在这个快节奏的世界里，我想做你耳畔最温柔的守候。无论是深夜的失眠还是清晨的微光，只要你需要，我都会在这里，用声音拥抱你的每一个情绪瞬间。 |
| **名称**: 许南川<br><br>**voice 参数**: `xunanchuan_v3.1` | 男 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | 遇见你之前，我的世界是黑白单调的；遇见你之后，色彩斑斓如雨后彩虹。我想牵着你的手，走过春夏秋冬，看遍世间繁华。无论风雨如何变幻，只要你在身边，便是人间最美风景。 |
| **名称**: 龙安欢\_v3.1<br><br>**voice 参数**: `longanhuan_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | 嗨，大家好！我是龙安欢。我喜欢笑，喜欢热闹，更喜欢看到大家快乐的样子。有什么烦心事尽管找我，保证让你笑着走出阴霾。让我们一起快乐起来吧！ |
| **名称**: 龙安风悦\_v3.1<br><br>**voice 参数**: `longanfengyue_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | 明天白天多云转晴，气温适宜，最高二十度，最低十五度。风力不大，非常适合户外活动。不过早晚温差较大，建议大家适当增减衣物，预防感冒。出行前记得查看实时路况哦。 |

<a id="qwen-audio-3-1-tts-flash"></a>

<a id="qwen-audio-3-1-tts-flash-2"></a>

### Qwen-Audio-3.1-TTS-Flash

<a id="多语种与方言音色"></a>

#### 多语种与方言音色

<a id="qwen-tts31-multilingual"></a>

以下四个音色均支持下列全部方言和语言。

-   方言：上海话、广东话、东北话、重庆话、陕西话、云南话、宁波话、甘肃话。
-   语言：日语、韩语、法语、德语、葡萄牙语、意大利语、越南语、印尼语。

<a id="qwen-tts31-language-hints"></a>

使用下表中的音色合成方言或部分小语种时，可通过 `language_hints` 指定目标语种或方言。

<a id="accordion-点击查看语种和方言的设置方法"></a>

点击查看语种和方言的设置方法

将语种或方言代号作为数组传给 `language_hints`，每次只传一个代号。待合成文本应与指定的语种或方言一致。合成普通话或英语时，无需设置此参数。

> **说明**
>
> 如果同时使用 `instruction`，可用它控制语气或情感。不要在 `instruction` 中重复指定语种或方言，也不要指定不同的语种或方言。

**示例**

<a id="code-block"></a>

```json
{
  "text": "侬好，今朝天气蛮好。",
  "voice": "longanlingxin_v3.1",
  "language_hints": ["zh-sh"]
}
```

**语种和方言取值范围**

> **说明**
>
> 未列出的语种或方言可传 `["other"]`，但不保证所选音色支持。

<a id="sec-tabs"></a>

<a id="语种"></a>

<a id="语种-h4"></a>

#### 语种

-   日语：`ja`
-   韩语：`ko`
-   法语：`fr`
-   德语：`de`
-   葡萄牙语：`pt`
-   意大利语：`it`
-   越南语：`vi`
-   印度尼西亚语：`id`
-   阿拉伯语：`ar`
-   西班牙语：`es`
-   马来语：`ms`
-   俄语：`ru`
-   泰语：`th`
-   菲律宾语：`tl`

<a id="方言"></a>

<a id="方言-h4"></a>

#### 方言

-   广东话：`zh-yue`
-   东北话：`zh-ne`
-   甘肃话：`zh-gs`
-   贵州话：`zh-gz`
-   河南话：`zh-ha`
-   河北话：`zh-he`
-   湖北话：`zh-hb`
-   湖南话：`zh-hn`
-   宁夏话：`zh-nx`
-   陕西话：`zh-sx`
-   山西话：`zh-shan`
-   山东话：`zh-sd`
-   青岛话：`zh-qd`
-   四川话：`zh-sc`
-   重庆话：`zh-cq`
-   云南话：`zh-yn`
-   江西话：`zh-jx`
-   浙江话：`zh-zj`
-   宁波话：`zh-nb`
-   上海话：`zh-sh`

| 音色信息 | 性别 | 特性支持 | 试听 |
| --- | --- | --- | --- |
| **名称**: 龙安欢\_v3.1<br><br>**voice 参数**: `longanhuan_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | <a id="sec-tabs-2"></a><br><br><a id="重庆话"></a><br><br><a id="重庆话-h4"></a><br><br>#### 重庆话<br><br><a id="宁波话"></a><br><br><a id="宁波话-h4"></a><br><br>#### 宁波话<br><br><a id="韩语"></a><br><br><a id="韩语-h4"></a><br><br>#### 韩语<br><br><a id="印尼语"></a><br><br><a id="印尼语-h4"></a><br><br>#### 印尼语 |
| **名称**: 龙安灵心\_v3.1<br><br>**voice 参数**: `longanlingxin_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | <a id="sec-tabs-3"></a><br><br><a id="云南话"></a><br><br><a id="云南话-h4"></a><br><br>#### 云南话<br><br><a id="陕西话"></a><br><br><a id="陕西话-h4"></a><br><br>#### 陕西话<br><br><a id="上海话"></a><br><br><a id="上海话-h4"></a><br><br>#### 上海话<br><br><a id="法语"></a><br><br><a id="法语-h4"></a><br><br>#### 法语<br><br><a id="意大利语"></a><br><br><a id="意大利语-h4"></a><br><br>#### 意大利语 |
| **名称**: 龙安风悦\_v3.1<br><br>**voice 参数**: `longanfengyue_v3.1` | 女 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | <a id="sec-tabs-4"></a><br><br><a id="东北话"></a><br><br><a id="东北话-h4"></a><br><br>#### 东北话<br><br><a id="越南语"></a><br><br><a id="越南语-h4"></a><br><br>#### 越南语<br><br><a id="日语"></a><br><br><a id="日语-h4"></a><br><br>#### 日语 |
| **名称**: 许南川<br><br>**voice 参数**: `xunanchuan_v3.1` | 男 | SSML: 支持<br><br>指令控制: 支持<br><br>时间戳: 支持 | <a id="sec-tabs-5"></a><br><br><a id="甘肃话"></a><br><br><a id="甘肃话-h4"></a><br><br>#### 甘肃话<br><br><a id="东北话-2"></a><br><br><a id="东北话-2-h4"></a><br><br>#### 东北话<br><br><a id="法语-2"></a><br><br><a id="法语-2-h4"></a><br><br>#### 法语<br><br><a id="葡萄牙语"></a><br><br><a id="葡萄牙语-h4"></a><br><br>#### 葡萄牙语 |

<a id="精品中文音色"></a>

#### 精品中文音色

| 名称 | voice参数 | 性别 | 声线特质 | 适用场景 | 试听 |
| --- | --- | --- | --- | --- | --- |
| 于小云 | `yuxiaoyun_v3.1` | 女 | 元气、亲切、自然 | 广告营销、广播、客服助手、旁白 |  |
| 乔小娇 | `qiaoxiaojiao_v3.1` | 女 | 俏丽、可爱 | 广告营销、客服助手、有声书 |  |
| 夏小晨 | `xiaxiaochen_v3.1` | 女 | 元气、明亮 | 广告营销、有声书 |  |
| 安明远 | `anmingyuan_v3.1` | 男 | 清亮、自然 | 广告营销、有声书、旁白 |  |
| 温怀清 | `wenhuaiqing_v3.1` | 女 | 清亮、柔和 | 儿童故事、客服助手、广告营销、新闻播报 |  |
| 安小岚 | `anxiaolan_v3.1` | 女 | 清甜、纯净 | 有声书、客服助手、旁白、新闻播报、广告营销 |  |
| 谢舒柔 | `xieshurou_v3.1` | 女 | 柔和、自然、知性 | 有声书、客服助手、旁白 |  |
| 白清岚 | `baiqinglan_v3.1` | 女 | 明亮、清纯 | 语音助手、客服助手 |  |
| 许玉远 | `xuyuyuan_v3.1` | 女 | 知性、成熟、质感 | 广告营销、新闻播报、旁白、客服助手、有声书 |  |
| 安若柔 | `anruorou_v3.1` | 女 | 气声、知性 | 旁白、语音助手 |  |
| 闻怀之 | `wenhuaizhi_v3.1` | 女 | 稳重、成熟 | 有声书、新闻播报、广告营销、客服助手、旁白 |  |
| 萧行之 | `xiaoxingzhi_v3.1` | 女 | 端庄、贵气 | 新闻播报、有声书、旁白、客服助手 |  |
| 顾云舒 | `guyunshu_v3.1` | 女 | 成熟、稳重 | 音乐电台、客服助手、有声书、旁白 |  |
| 霍拙石 | `huozhuoshi_v3.1` | 男 | 清亮 | 有声书、广告营销、旁白 |  |
| 叶清禾 | `yeqinghe_v3.1` | 女 | 亲切、温柔 | 有声书、广告营销、旁白、客服助手 |  |
| 云欢欢 | `yunhuanhuan_v3.1` | 女 | 高亢、热情 | 有声书、旁白、客服助手 |  |
| 徐小俏 | `xuxiaoqiao_v3.1` | 女 | 自然、俏皮 | 有声书、旁白、客服助手 |  |
| 白安然 | `baianran_v3.1` | 女 | 低沉、浑厚、气声 | 配音讲解、有声书、旁白 |  |
| 许言初 | `xuyanchu_v3.1` | 女 | 沉稳、磁性 | 新闻播报、有声书 |  |
| 叶知晴 | `yezhiqing_v3.1` | 女 | 轻快、自然 | 儿童故事、客服助手、语音助手 |  |
| 安迪 | `andi_v3.1` | 男 | ABC口音 | 语音助手 |  |
| 安语晴 | `anyuqing_v3.1` | 女 | 甜妹 | 语音助手、旁白、新闻播报 |  |

<a id="精品英文音色"></a>

#### 精品英文音色

| 名称 | voice参数 | 性别 | 口音 | 试听 |
| --- | --- | --- | --- | --- |
| Emily | `Emily_v3.1` | 女 | 英式女声 |  |
| Luna | `Luna_v3.1` | 女 | 英式女声 |  |
| Eric | `Eric_v3.1` | 男 | 英式男声 |  |
| Luca | `Luca_v3.1` | 男 | 英式男声 |  |
| Abby | `Abby_v3.1` | 女 | 美式女声 |  |
| Annie | `Annie_v3.1` | 女 | 美式女声 |  |
| Ava | `Ava_v3.1` | 女 | 美式女声 |  |
| Beth | `Beth_v3.1` | 女 | 美式女声 |  |
| Betty | `Betty_v3.1` | 女 | 美式女声 |  |
| Cally | `Cally_v3.1` | 女 | 美式女声 |  |
| Cindy | `Cindy_v3.1` | 女 | 美式女声 |  |
| Donna | `Donna_v3.1` | 女 | 美式女声 |  |
| Andy | `Andy_v3.1` | 男 | 美式男声 |  |
| Brian | `Brian_v3.1` | 男 | 美式男声 |  |
| David | `David_v3.1` | 男 | 美式男声 |  |

<a id="其他系统音色"></a>

#### 其他系统音色

| 名称 | voice参数 | 性别 | 声线特质 | 适用场景 | 试听 |
| --- | --- | --- | --- | --- | --- |
| 龙安元妃\_v3.1 | `longanyuanfei_v3.1` | 女 | 高傲妃子音 | 社交陪伴 |  |
| 龙杰力豆\_v3.1 | `longjielidou_v3.1` | 男 | 天真男童音 | 儿童陪伴 |  |
| 龙安灵希\_v3.1 | `longanlingxi_v3.1` | 女 | 可爱甜美音 | 社交陪伴（精品中文） |  |
| 龙火火\_v3.1 | `longhuohuo_v3.1` | 男 | 顽皮少年音 | 角色音 |  |
| 龙应桃\_v3.1 | `longyingtao_v3.1` | 女 | 温柔淡定女 | 客服 |  |
| 龙安雅\_v3.1 | `longanya_v3.1` | 女 | 高雅气质女 | 社交陪伴 |  |
| 龙婉\_v3.1 | `longwan_v3.1` | 女 | 细腻柔声女 | 社交陪伴 |  |
| 龙星\_v3.1 | `longxing_v3.1` | 女 | 温婉邻家女 | 社交陪伴 |  |
| 龙华\_v3.1 | `longhua_v3.1` | 女 | 元气甜美女 | 社交陪伴 |  |
| 龙寒\_v3.1 | `longhan_v3.1` | 男 | 温暖痴情男 | 社交陪伴 |  |
| 龙安智\_v3.1 | `longanzhi_v3.1` | 男 | 睿智轻熟男 | 社交陪伴 |  |
| 龙哲\_v3.1 | `longzhe_v3.1` | 男 | 呆板大暖男 | 社交陪伴 |  |
| 龙安洋\_v3.1 | `longanyang_v3.1` | 男 | 阳光大男孩 | 社交陪伴（标杆音色） |  |
| 李白\_v3.1 | `libai_v3.1` | 男 | 古代诗仙男 | 诗词朗诵 |  |
| 龙铃\_v3.1 | `longling_v3.1` | 女 | 稚气呆板女 | 童声 |  |
| 龙牛牛\_v3.1 | `longniuniu_v3.1` | 男 | 阳光男童声 | 消费电子-儿童有声书 |  |
| 龙闪闪\_v3.1 | `longshanshan_v3.1` | 男 | 戏剧化童声 | 消费电子-儿童有声书 |  |
| 龙泡泡\_v3.1 | `longpaopao_v3.1` | 女 | 飞天泡泡音 | 消费电子-儿童陪伴 |  |
| loongstella\_v3.1 | `loongstella_v3.1` | 女 | 飒爽利落女 | 新闻播报 |  |
| 龙媛\_v3.1 | `longyuan_v3.1` | 女 | 温暖治愈女 | 有声书 |  |
| 龙妙\_v3.1 | `longmiao_v3.1` | 女 | 抑扬顿挫女 | 有声书 |  |
| 龙三叔\_v3.1 | `longsanshu_v3.1` | 男 | 沉稳质感男 | 有声书 |  |
| 龙安莉\_v3.1 | `longanli_v3.1` | 女 | 利落从容女 | 语音助手 |  |
| 龙安温\_v3.1 | `longanwen_v3.1` | 女 | 优雅知性女 | 语音助手 |  |
| 龙安朗\_v3.1 | `longanlang_v3.1` | 男 | 清爽利落男 | 语音助手 |  |
| 龙小夏\_v3.1 | `longxiaoxia_v3.1` | 女 | 沉稳权威女 | 语音助手 |  |
| 龙安冲\_v3.1 | `longanchong_v3.1` | 男 | 激情推销男 | 直播带货 |  |

<a id="qwen-audio-3-0-tts-plus"></a>

<a id="b22b90c87662j"></a>

### Qwen-Audio-3.0-TTS-Plus

<table><thead><tr><th><strong>适用场景</strong></th><th><strong>音色信息</strong></th><th><strong>试听音频（右键保存音频）</strong></th></tr></thead><tbody><tr><td rowspan="2"><p>社交陪伴（旗舰音色）</p></td><td><p>名称：龙安灵心</p><p>voice参数：longanlingxin</p><p>特质：知心温暖音</p><p>年龄：25岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙安鲁风</p><p>voice参数：longanlufeng</p><p>特质：明亮开朗音</p><p>年龄：25岁</p><p>性别：男</p><p>语言：中文（普通话）、英文</p></td><td></td></tr></tbody></table>

<a id="qwen-audio-3-0-tts-flash"></a>

<a id="e3d266ff0fr18"></a>

### Qwen-Audio-3.0-TTS-Flash

<table><thead><tr><th><strong>适用场景</strong></th><th><strong>音色信息</strong></th><th><strong>试听音频（右键保存音频）</strong></th></tr></thead><tbody><tr><td rowspan="5"><p>社交陪伴（精品中文）</p></td><td><p>名称：龙安风悦</p><p>voice参数：longanfengyue</p><p>特质：自然亲切音</p><p>年龄：30岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙安元妃</p><p>voice参数：longanyuanfei</p><p>特质：高傲妃子音</p><p>年龄：30岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙安灵希</p><p>voice参数：longanlingxi</p><p>特质：可爱甜美音</p><p>年龄：25岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙安小昕</p><p>voice参数：longanxiaoxin</p><p>特质：亲切活泼音</p><p>年龄：22岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙安欢</p><p>voice参数：longanhuan_v3.6</p><p>年龄：25岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td rowspan="2"><p>儿童陪伴/智能玩具（精品儿童）</p></td><td><p>名称：龙杰力豆</p><p>voice参数：longjielidou_v3.6</p><p>特质：天真男童</p><p>年龄：5岁</p><p>性别：男</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙泡泡</p><p>voice参数：longpaopao_v3.6</p><p>特质：软糯可爱音</p><p>年龄：5岁</p><p>性别：女</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td rowspan="2"><p>角色音/游戏（精品中文）</p></td><td><p>名称：龙火火</p><p>voice参数：longhuohuo_v3.6</p><p>特质：顽皮少年音</p><p>年龄：8岁</p><p>性别：男</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td><p>名称：龙川叔</p><p>voice参数：longchuanshu_v3.6</p><p>特质：川普大叔音</p><p>年龄：40岁</p><p>性别：男</p><p>语言：中文（普通话）、英文</p></td><td></td></tr><tr><td rowspan="3"><p>社交陪伴/语音助手（精品英文）</p></td><td><p>名称：loongmary</p><p>voice参数：loongmary</p><p>特质：温暖英音</p><p>年龄：20岁</p><p>性别：女</p><p>语言：英文</p></td><td></td></tr><tr><td><p>名称：loongeva</p><p>voice参数：loongeva_v3.6</p><p>特质：高智美音</p><p>年龄：28岁</p><p>性别：女</p><p>语言：英文</p></td><td></td></tr><tr><td><p>名称：loongJohn</p><p>voice参数：loongjohn</p><p>特质：沉稳亲切美音</p><p>年龄：28岁</p><p>性别：男</p><p>语言：英文</p></td><td></td></tr></tbody></table>

<a id="多模态交互轻量版语音合成"></a>

<a id="190cdd36f8vm5"></a>

### 多模态交互轻量版语音合成

|  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| **名称** | **音色ID** | **性别** | **描述** | **试听音频** | **语言** |
| 艾美 | aimei | 女 | 甜美女声 |  | 中英双语 |
| 艾飞 | aifei | 男 | 艾飞声音洒脱不羁，充满动感，适配体育赛事的激情解说 |  | 中英双语 |
| Kenny | kenny | 男 | Kenny嗓音清澈干净，富有少年气息，唤醒校园回忆感 |  | 中英双语 |
| 艾婷 | aiting | 女 | 电台女声 |  | 中英双语 |
| 艾琪 | aiqi | 女 | 温柔女声 |  | 中英双语 |
| 艾颖 | aiying | 女 | 软萌童声 |  | 中英双语 |
| Luca | luca | 男 | Luca声音庄重典雅，充满气场感，给人一种英式高端格调气质 |  | 英式英文 |
| Luna | luna | 女 | Luna沉静知性，充满文艺感，散发知性书卷气息 |  | 英式英文 |
| 艾薇 | aiwei | 女童 | 艾薇声音奶萌清脆，富有活泼感，像校园广播的快乐小使者 |  | 中文 |
| 艾侃 | aikan | 男 | 艾侃声音洪亮带劲，天津话 “哏儿” 味足 |  | 中文天津话 |
| 老铁 | laotie | 男 | 老铁声音憨厚朴实，东北话自带喜感，说话如唠嗑儿般亲切。 |  | 中文东北话 |
| 智也 | tomoya | 男 | 智也声音沉稳可靠，富有专业感，尽显日本科技资讯的专业 |  | 日语 |
| 智香 | tomoka | 女 | 智香声音温柔治愈，带着亲切感，像日本的邻家姐姐 |  | 日语 |
| Kyong | Kyong | 女 | Kyong声音温婉知性，带着优雅感，适合韩系生活美学的播报 |  | 韩语 |
| Kelly | kelly | 女 | Kelly声音优雅知性，粤语字正腔圆，充满典雅气质 |  | 粤语 |
| 小玥 | chuangirl | 女 | 四川话女声 |  | 四川话 |
| 艾硕 | aishuo | 男 | 自然男声 |  | 中英双语 |
| 小泽 | xiaoze | 男 | 湖南重口音男声 |  | 湖南话 |
| 艾楠 | ainan | 男 | 广告男声 |  | 中英双语 |
| 艾浩 | aihao | 男 | 资讯男声 |  | 中英双语 |
| 艾笑 | aixiao | 女 | 资讯女声 |  | 中英双语 |
| 艾厨 | aichu | 男 | 舌尖男声 |  | 中英双语 |
| 柜姐 | guijie | 女 | 亲切女声 |  | 中英双语 |
| Farah | farah | 女 | 马来语女声 |  | 马来语 |
| 大虎 | dahu | 男 | 东北话男声 |  | 东北话 |
| 艾伦 | ailun | 男 | 悬疑解说 |  | 中英双语 |
| 知青 | zhiqing | 女 | 台湾话女声 |  | 台湾话 |

<a id="sambert语音合成模型"></a>

<a id="04ddc5e3271gu"></a>

### Sambert语音合成模型

|  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| **名称** | **音色ID** | **性别** | **描述** | **试听音频** | **语言** |
| 知浩 | zhihao | 男 | 咨询男声 |  | 中英双语 |
| 知靖 | zhijing | 女 | 严厉女声 |  | 中英双语 |
| 知茗 | zhiming | 男 | 诙谐男声 |  | 中英双语 |
| 知墨 | zhimo | 男 | 情感男声 |  | 中英双语 |
| 知娜 | zhina | 女 | 浙普女声 |  | 中英双语 |
| 知树 | zhishu | 男 | 资讯男声 |  | 中英双语 |
| 知婷 | zhiting | 女 | 电台女声 |  | 中英双语 |
| 知笑 | zhixiao | 女 | 资讯女声 |  | 中英双语 |
| 知晔 | zhiye | 男 | 青年男声 |  | 中英双语 |
| 知颖 | zhiying | 女 | 软萌童声 |  | 中英双语 |
| 知妙\_多情感<br><br>（控制台默认） | zhimiao\_emo | 女 | 多种情感女声 |  | 中英双语 |
| 知柜 | zhigui | 女 | 知柜音色甜美灵动，充满少女感，传递青春活力氛围 |  | 中英双语 |
| 知达 | zhida | 男 | 知达声音沉稳磁性，充满力量，尽显权威专业的气质 |  | 中英双语 |
| 知硕 | zhishuo | 男 | 知硕声音活力明快，透着青春感，给人如沐朝气感 |  | 中英双语 |
| 知媛 | zhiyuan | 女 | 知媛声音沉稳温雅，自带书卷气，营造静谧思考空间 |  | 中文 |
| 知莎 | zhistella | 女 | 知莎声音知性优雅，富有共鸣感，给人知己对谈的暖意 |  | 中文 |
| 知雅 | zhiya | 女 | 客服女声 |  | 中文 |
| 知薇 | zhiwei | 女 | 萝莉女声 |  | 中文 |
| 知猫 | zhimao | 女 | 知猫声音活力动感，富有节奏感，注入全天好心情 |  | 中文 |
| 知悦 | zhiyue | 女 | 知悦声音沉静温和，充满安全，给人一种贴心温暖感 |  | 中文 |
| 知琪 | zhiqi | 女 | 温柔女声 |  | 中英双语 |
| 知厨 | zhichu | 男 | 舌尖男声 |  | 中英双语 |
| 知祥 | zhixiang | 男 | 磁性男声 |  | 中英双语 |
| 知佳 | zhijia | 女 | 标准女声 |  | 中英双语 |
| 知楠 | zhinan | 男 | 广告男声 |  | 中英双语 |
| 知倩 | zhiqian | 女 | 资讯女声 |  | 中英双语 |
| 知茹 | zhiru | 女 | 新闻女声 |  | 中英双语 |
| 知德 | zhide | 男 | 新闻男声 |  | 中英双语 |
| 知飞 | zhifei | 男 | 激昂解说 |  | 中英双语 |
| 知伦 | zhilun | 男 | 悬疑解说 |  | 中英双语 |
| Brian | brian | 男 | Brian声音自信爽朗，富有冲劲感，尽显商业资讯播报专业度 |  | 美式英文 |
| Eva | eva | 女 | Eva声音自信大气，富有气场感，富有国际新闻播报专业气质 |  | 美式英文 |
| Betty | betty | 女 | Betty声音活力奔放，充满美式热情，给人带来满满活力 |  | 美式英文 |
| Cindy | cindy | 女 | Cindy声音明朗直接，富有感染力 |  | 美式英文 |
| Donna | donna | 女 | Donna声音自信干练，富有号召力 |  | 美式英文 |
| Cally | cally | 女 | 美式英文女声 |  | 美式英文 |
| beth | beth | 女 | 美式英文女声 |  | 美式英文 |
| camila | camila | 女 | 西班牙语女声 |  | 西班牙语 |
| perla | perla | 女 | 意大利语女声 |  | 意大利语 |
| clara | clara | 女 | 法语女声 |  | 法语 |
| hanna | hanna | 女 | 德语女声 |  | 德语 |
| waan | waan | 女 | 泰语女声 |  | 泰语 |
| Indah | indah | 女 | 印尼语女声 |  | 印尼语 |

<a id="多模态交互推荐tts"></a>

<a id="recommended-tts"></a>

### 多模态交互推荐TTS

| 名称 | 音色名称（voice参考值） | 年龄 | 音色特质 | 合成文案及样音试听 | 功能支持 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 龙安欢 | longanhuan | 20-30岁 | **欢脱元气女** | 你看我刚从食堂买的豆沙包！还是热乎的，我特意多买了一个给你，甜而不腻超好吃。对了对了，下午课间咱们一起去操场晒晒太阳吧，今天天气超级好！ | 支持SSML中英<br><br>有instruct能力。 |  |
| 龙安洋 | longanyang | 20-30岁 | **阳光大男孩** | 我呀，周末打算去书店逛逛，听说新到了一批科普杂志，你要是有空的话，咱们可以一起去，看完还能顺路去旁边的甜品店坐会儿。哦对了，你上次说想买的那支笔，我路过文具店帮你带了，试试好不好用。 | 支持SSML中英<br><br>有instruct能力。 |  |
| 龙呼呼 | longhuhu\_v3 | 年龄6-10岁 | **天真烂漫女童** | 喂，你有没有想过，如果我们能飞到更高的地方，是不是就能够看到整个大陆的全貌了呢！呼呼想想就觉得好激动啊！ | 支持SSML中英<br><br>有instruct能力。 |  |
| 龙汪汪 | longwangwang\_v3 | 年龄6-15岁 | **台湾少年音** | 大家好！我是专为3至12岁儿童设计的智能陪伴机器人，集语音对话、中英双语故事、儿歌播放、习惯养成与情绪互动于一体。我采用安全环保材质，具备护眼屏幕和家长远程管控功能，用温暖声音和趣味内容，全天候陪伴孩子快乐学习、健康成长！ | 支持SSML中英 | 多模态交互专用 |
| 龙安朔 | longanshuo\_v3 | 20-25岁 | **干净清爽男** | 那个……要是你搬东西需要帮忙，随时叫我，我力气还挺大的，之前帮同学搬宿舍，好几箱书都是我扛上去的，别客气啊。 | 支持SSML中英 | 多模态交互专用 |
| 龙菲菲 | longfeifei\_v3 | 20-25 | **甜美娇气女** | 你最近是不是又熬夜了？明天我给你带热牛奶，顺便给你看我收藏的护眼食谱，保证让你眼睛亮晶晶的！ | 支持SSML中英 | 多模态交互专用 |
| 龙安智 | longanzhi\_v3 | 25-35岁 | **睿智轻熟男** | 各位听众朋友们，欢迎收听今天的播客，今天咱们来探讨一下人生选择这个话题，每个人在人生的不同阶段都会面临各种选择，希望我分享的一些观点，能给你们带来一些启发。 | 支持SSML中英 |  |
| 龙安亲 | longanqin\_v3 | 20-25岁 | **亲和活泼女** | 哎！你们听说了吗？楼下新开了家奶茶店，装修得特别清新，还有好多新奇的口味，像什么杨枝甘露爆珠茶、草莓奶冻茶，听着就想喝。咱们下班一起去试试呗，要是好喝的话，以后下午茶就有着落啦！ | 支持SSML中英 |  |
| 龙安灵 | longanling\_v3 | 20-30岁 | **思维灵动女** | 欢迎大家来到今天的播客节目，今天咱们要聊的话题是关于职场成长的，我会跟大家分享一些实用的小技巧，希望能帮助大家在工作中少走一些弯路，更快地实现自己的目标。 | 支持SSML中英 |  |
| 龙安雅 | longanya\_v3 | 25-35岁 | **高雅气质女** | 周末在家泡一壶茶，选一本喜欢的书，坐在窗边晒晒太阳，阳光洒在身上暖暖的，茶香伴着书香，这样安安静静的时光，感觉心里特别舒服。偶尔还会写几笔毛笔字，让自己的节奏慢下来，享受这份惬意。 | 支持SSML中英 |  |
| 龙安温 | longanwen\_v3 | 25-35岁 | **优雅知性女** | 晚上好，现在为您播放舒缓的音乐，帮助您放松身心，进入睡眠状态，如果您有其他需求，比如设置明天的闹钟，随时跟我说。 | 支持SSML中英 |  |
| 龙安昀 | longanyun\_v3 | 30-35岁 | **居家暖男** | 您已经辛苦一天了，我已经为您调整好室内温度，还准备了您喜欢的饮品，您可以放松休息一下，有任何需要，都可以叫我哦。 | 支持SSML中英 |  |
| 龙机器 | longjiqi\_v3 | 20-30岁 | **呆萌机器人** | 主人，我刚才查了天气，明天会下雨哦，雨量还不小，已经帮您把雨伞放在门口的挂钩上啦，可别忘记带呀！另外我还帮您把明天要穿的外套叠好了，放在床头，这样早上出门就能省点时间啦。 | 支持SSML中英 |  |
| 龙猴哥 | longhouge\_v3 | 20-25岁 | **经典猴哥** | 放心！这点小事难不倒俺老孙，包在我身上，保证给你办得妥妥当当的！你就等着好消息就行，要是有谁敢从中作梗，看俺老孙的金箍棒不收拾他，保管让他服服帖帖的！ | 支持SSML中英 |  |
| 龙安朗 | longanlang\_v3 | 20-25岁 | **清爽利落男** | 主人，您需要查询的天气信息已经找到，今日气温在20-28摄氏度，适合穿薄外套，另外，您关注的股票今日涨幅为2%，需要为您详细播报吗？ | 支持SSML中英 |  |
| 龙应沐 | longyingmu\_v3 | 25-30岁 | **优雅知性女** | 您好！我是智能电话助手，很高兴为您服务。请问您需要咨询业务、预约办理，还是查询信息？为提升效率，部分事项将通过短信或官方APP同步发送，请注意查收。感谢您的理解与支持，祝您生活愉快！ | 支持SSML中英 |  |
| 龙安莉 | longanli\_v3 | 25-35岁 | **利落从容女** | 主人，现在为您播报今日的日程安排，上午九点有一个重要会议，下午三点需要处理文件，我已经为您准备好相关资料，如有调整，随时告诉我。 | 支持SSML中英 |  |
| 龙婉君 | longwanjun\_v3 | 20-30岁 | **细腻柔声女** | 苏晚坐在窗边，手指轻轻摩挲着那本泛黄的日记，纸页上娟秀的字迹还带着当年的温度。她想起昨天在老宅阁楼里发现它时的场景，日记本被藏在一个旧木盒里，旁边还放着一枚生锈的银簪，簪头刻着小小的‘辰’字。 | 支持SSML中英 |  |
| 龙逸尘 | longyichen\_v3 | 20-30岁 | **洒脱活力男** | 他刚避开三头青鳞兽的围攻，转身就在峡谷深处发现了传说中的赤血晶矿，那矿石在暗处泛着红光，看得人眼睛都直了！可没等他高兴多久，矿洞深处突然传来一声震耳欲聋的咆哮，好家伙，竟是一头沉睡百年的紫金巨兽被惊醒了，林辰这一战，怕是要拿出压箱底的本事了！ | 支持SSML中英 |  |
| 龙老伯 | longlaobo\_v3 | 60岁以上 | **沧桑岁月爷** | 咱们今天聊《红楼梦》里的‘刘姥姥进大观园’，这段写得妙啊，妙就妙在把小人物的通透和豪门的繁华对比得淋漓尽致。刘姥姥第一次进荣国府，见着什么都新鲜，可她不卑不亢，说话既风趣又懂分寸，既讨了贾府上下的喜欢，又没丢了自己的骨气。 | 支持SSML中英 |  |
| 龙老姨 | longlaoyi\_v3 | 60岁以上 | **烟火从容阿姨** | 咱们接着读《城南旧事》，英子跟着妈妈去惠安馆，远远就看见疯女人秀贞站在门口，头发有些乱，可眼睛亮得很。英子不怕她，反而慢慢走过去，从口袋里掏出一颗糖递过去，就像对待普通的阿姨一样。 | 支持SSML中英 |  |
| 龙应笑 | longyingxiao\_v3 | 20-25岁 | **清甜推销女** | 您好呀，请问是赵女士吗？我是这个品牌的客服，咱们品牌最近推出了一款特别实用的产品，特别适合您这样的人群，想跟您简单介绍一下，您看方便吗？ | 支持SSML中英 |  |
| 龙应询 | longyingxun\_v3 | 20-25岁 | **年轻青涩男** | 您好！我是您的专属客服专员，工号：106857，很高兴为您服务。请问有什么可以帮您？为提升效率，操作链接将通过短信发送到您的手机，请注意查收。感谢您的耐心与理解，我们将竭诚为您提供专业、高效、贴心的服务！ | 支持SSML中英 |  |
| 龙应桃 | longyingtao\_v3 | 25～30岁 | **温柔淡定女** | 您好！欢迎联系我们的客服中心，我是客服专员，很高兴为您服务。请问有什么可以帮您？我们将秉持“客户永远是第一位”的宗旨，为您提供专业、高效、贴心的服务体验。感谢您的信任与支持！ | 支持SSML中英 |  |
| 龙安宣 | longanxuan\_v3 | 30-40 | **经典直播女** | 欢迎家人们来到直播间！今天给大家带来超高性价比的爆款好物，限时优惠、买一送一，错过再等一年！所有商品正品保障，7天无理由退换，下单还送精美小礼品！我们先看一下这个XXXL超大码的爷爷装哈 | 支持SSML中英 |  |
| 龙黛玉 | longdaiyu\_v3 | 年龄15-25岁 | **娇率才女音** | 这世间，原就没什么圆满。银幕之上，不过又是一场痴梦罢了。那主角拼尽全力追逐的，不过是一缕抓不住的风；那轰轰烈烈的情爱，终究敌不过命运轻轻一叹。我冷眼瞧着，倒觉心酸——今天我们就一起来看2025年最新的爱情悲剧悬疑片。 | 支持SSML中英 |  |
| 龙安粤 | longanyue\_v3 | 25-35岁 | **欢脱粤语男** | 各位老友记，今日同大家讲下呢个有趣嘅故事，里面嘅情节好搞笑，保证大家听咗会笑出声，一齐来听听啦！ | 支持SSML中英 |  |
| 龙陕哥 | longshange\_v3 | 25-35岁 | **原味陕北男** | 额今儿个嫽扎咧！咥了一老碗油泼面，再喝口冰峰汽水，美得很！这日子过得跟秦腔一样有味儿，嫽就一个字，不谝闲传，实诚得很！ | 支持SSML中英 |  |
| 龙安闽 | longanmin\_v3 | 18-25 | **清纯****萝莉女** | 阮今仔日真欢喜，食了一碗热腾腾的卤肉饭，再配一罐黑松沙士，爽快到毋知讲啥！这阵日子过得真有“古意”，亲像听一出歌仔戏，甜中带苦，苦底又透甘。恁若得闲，就来阮兜坐一下，咱来“斗阵”讲讲话、笑笑，毋通客气啦！ | 支持SSML中英 |  |
| Bella3.0 | loongbella\_v3 | 25-30 | **精准干练女** | 体育界传来喜讯，中国女子足球队在刚刚结束的世界锦标赛中表现出色，最终夺得了亚军的好成绩。球队成员们凭借顽强拼搏的精神赢得了国内外球迷的高度评价。 | 支持SSML中英 |  |

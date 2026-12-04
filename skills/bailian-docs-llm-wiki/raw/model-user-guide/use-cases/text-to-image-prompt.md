---
source_url: https://help.aliyun.com/zh/model-studio/text-to-image-prompt
---

# 文生图Prompt指南

本文介绍文生图的提示词使用技巧，包含提示词公式、提示词词典，以帮助您快速上手图像创作，将创意转化为图像。

适用范围：

-   [万相-文生图V2](../../model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
-   [万相-文生图V1](../../model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)

<a id="提示词参数"></a>

<a id="f6e7424212st1"></a>

## 提示词参数

文生图模型有两个参数跟提示词有关：

-   **prompt**：正向提示词，支持中英文。您需要用一段文字描述所需生成的图片。本文的提示词技巧指的是 **prompt** 的撰写技巧。
-   **negative\_prompt**：反向提示词，描述不希望在图像中看到的内容。

文生图V2还支持使用大模型智能改写prompt。

-   **prompt\_extend**：是否开启prompt智能改写。默认为true，即开启大模型智能改写。推荐您使用默认配置。

<a id="fig-code-group"></a>

<a id="fig-code-group-文生图v2-tab"></a>

文生图V2

<a id="code-code-group-文生图v2"></a>

```json
{
    "input": {
        "prompt": "一间有着精致窗户的花店，漂亮的木质门，摆放着花朵",
        "negative_prompt": "人物"
    },
    "parameters": {
        "prompt_extend": true
    }
}
```

<a id="fig-code-group-文生图v1-tab"></a>

文生图V1

<a id="code-code-group-文生图v1"></a>

```json
{
    "input": {
        "prompt": "一间有着精致窗户的花店，漂亮的木质门，摆放着花朵",
        "negative_prompt": "人物"
    }
}
```

您可能已经了解到，撰写有效的提示词并非易事。本文总结了两大类提示词技巧，您可以循序渐进地学习提示词的撰写方法。

-   **提示词公式**：针对不同的使用需求，提供了两种提示词的使用公式。
-   **提示词词典**：通过图像的五大要素表现图片内容，包含景别、视角、镜头拍摄类型、风格和光线。

<a id="提示词公式"></a>

<a id="aa320dcbd05v2"></a>

## 提示词公式

提示词用来描述图像中所包含的内容，它是控制画面内容与效果的关键因素。提示词描述越完整、精确和丰富，生成的图像的品质越高，且越贴近期望生成的内容。为了帮助您更快上手，我们针对不同的使用需求提供了两种提示词使用公式。

<a id="基础公式"></a>

<a id="b0b159faa4k3u"></a>

### 基础公式

**面向用户**：适用于初次尝试AI创作的新用户，及将AI作为灵感启发的用户，简单自由的提示词可生成更具有想象力的图像。

<table><tbody><tr><td colspan="3"><p><strong>提示词 = 主体 + 场景 + 风格</strong></p><ul><li><p><strong>主体：</strong>主体是图片内容的主要表现对象，可以是人、动物、植物、物品或非物理真实存在的想象之物。</p></li><li><p><strong>场景：</strong>场景是主体所处的环境，包括室内或室外、季节、天气、光线等可以是物理存在的真实空间或想象出来的虚构场景。</p></li><li><p><strong>风格：</strong>选择或定义图像的艺术风格，如写实，抽象等，有助于模型生成具有特定视觉效果的图像。</p></li></ul></td></tr></tbody></table>

| 提示词示例 | 图像效果 |
| --- | --- |
| 25岁中国女孩，圆脸，看着镜头，优雅的民族服装，**商业摄影**，**室外**，**电影级光照**，**半身特写**，精致的淡妆，锐利的边缘。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902465.png) |

<a id="进阶公式"></a>

<a id="9799378330amh"></a>

### 进阶公式

**面向用户**：适用于有一定AI生图使用经验的用户，在基础公式之上添加更丰富细致的描述可有效提升画面质感、细节丰富度与表现力。

<table><tbody><tr><td colspan="3"><p><strong>提示词 = 主体（主体描述）+ 场景（场景描述）+ 风格（定义风格）+ 镜头语言 + 氛围词 + 细节修饰</strong></p><ul><li><p><strong>主体描述：</strong>确定主体清晰地描述图像中的主体，包括其特征、动作等。例如，“一个可爱的10岁中国小女孩，穿着红色衣服”。</p></li><li><p><strong>场景描述：</strong>场景描述是对主体所处环境特征细节的描述，可通过形容词或短句列举。</p></li><li><p><strong>定义风格：</strong>定义风格是明确地描述图像所应具有的特定艺术风格、表现手法或视觉特征。例如，“水彩风格”、“漫画风格”常见风格化详见下方提示词词典。</p></li><li><p><strong>镜头语言：</strong>镜头语言包含景别、视角等，常见镜头语言详见<a href="text-to-image-prompt.md#f5ca17bc46vw0">提示词词典</a>。</p></li><li><p><strong>氛围词：</strong>氛围词是对预期画面氛围的描述，例如“梦幻”、“孤独”、“宏伟”，常见氛围词详见<a href="text-to-image-prompt.md#f5ca17bc46vw0">提示词词典</a>。</p></li><li><p><strong>细节修饰：</strong>细节修饰是对画面进一步的精细化和优化，以增强图像的细节表现力、丰富度和美感。例如“光源的位置”、“道具搭配”、“环境细节”，“高分辨率”等。</p></li></ul></td></tr></tbody></table>

| 提示词示例 | 图像效果 |
| --- | --- |
| **由羊毛毡制成的大熊猫**，头戴大檐帽，穿着蓝色警服马甲，扎着腰带，携带警械装备，戴着蓝色手套，穿着皮鞋，大步奔跑姿态，毛毡效果，**周围是动物王国城市街道商户**，高级滤镜，路灯，动物王国，奇妙童趣，憨态可掬，夜晚，明亮，自然，可爱，4K，毛毡材质，**摄影镜头**，居中构图，**毛毡风格**，**皮克斯风格**，**逆光**。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902591.png) |

<a id="提示词词典"></a>

<a id="f5ca17bc46vw0"></a>

## 提示词词典

通过撰写不同维度的提示词，决定了生成图像的内容、风格、细节等多个方面的表现力。我们精心准备了常用维度及提示词示例作为参考，同时也欢迎大家挖掘更多使用技巧。

<a id="1-景别"></a>

<a id="d130bb0805mf3"></a>

### 1\. 景别

景别是指由于相机与被拍摄体的距离不同，而造成被摄体在图像画面中所呈现出的范围大小的区别，一般可分为远景、全景、中景、近景、特写等。以下是部分景别示例：

<table><thead><tr><th><p><strong>景别类型</strong></p></th><th><p><strong>提示词示例</strong></p></th><th><p><strong>图像效果</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p><strong>特写</strong></p></td><td rowspan="2"><p><strong>特写镜头 |</strong>高清相机，情绪大片，日落，<strong>特写人像。</strong></p></td><td rowspan="2"><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902496.jpeg" alt="image.jpeg"></p></td></tr><tr><td><p><strong>近景</strong></p></td><td><p><strong>近景镜头 | 近景镜头</strong>，18岁的中国女孩，古代服饰，圆脸，看着镜头，民族优雅的服装，商业摄影，室外，电影级光照，半身特写，精致的淡妆，锐利的边缘。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902497.png" alt="image.png"></p></td></tr><tr><td><p><strong>中景</strong></p></td><td><p><strong>中景镜头 |</strong>电影时尚魅力摄影，年轻亚洲女子，中国苗族女孩，圆脸，看着镜头，民族深色优雅的服装，<strong>中广角镜头</strong>，阳光明媚，乌托邦式，由高清相机拍摄。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902498.png" alt="image.png"></p></td></tr><tr><td><p><strong>远景</strong></p></td><td><p><strong>远景镜头 |</strong>展示了<strong>远景镜头</strong>，在壮丽的雪山背景下，两个小小的人影站在远处山顶，背对着镜头，静静地观赏着日落的美景。夕阳的余晖洒在雪山上，呈现出一片金黄色的光辉，与蔚蓝的天空形成鲜明对比。两人仿佛被这壮观的自然景象所吸引，整个画面充满了宁静与和谐。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902495.png" alt="image.png"></p></td></tr></tbody></table>

<a id="2-视角"></a>

<a id="08b25be9e70ir"></a>

### 2\. 视角

镜头视角，即相机拍摄画面时所选取的视角。以下是部分视角示例：

<table><thead><tr><th><p><strong>视角类型</strong></p></th><th><p><strong>提示词示例</strong></p></th><th><p><strong>图像效果</strong></p></th></tr></thead><tbody><tr><td><p><strong>平视</strong></p></td><td><p><strong>平视视角 |</strong>图像展示了从<strong>平视视角</strong>捕捉到的草地景象，一群羊悠闲地在绿茵茵的草地上低头觅食，它们的羊毛在早晨微弱的阳光照耀下呈现出温暖的金色光泽，形成美丽的光影效果。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902548.png" alt="image.png"></p></td></tr><tr><td rowspan="2"><p><strong>俯视</strong></p></td><td rowspan="2"><p><strong>俯视视角 |</strong>我从空中<strong>俯瞰</strong>冰湖，中心有一艘小船，周围环绕着漩涡图案和充满活力的蓝色海水。螺旋深渊，该<strong>场景是从上方以自上而下的视角</strong>拍摄的，展示了复杂的细节，例如表面的波纹和积雪覆盖的地面下的层。眺望冰冷的广阔天地。营造出一种令人敬畏的宁静感。</p></td><td rowspan="2"><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902550.png" alt="image.png"></p></td></tr><tr><td><p><strong>仰视</strong></p></td><td><p><strong>仰视视角 |</strong> 展示了热带地区的壮观景象，高大的椰子树如同参天巨人般耸立，枝叶茂盛，直指蓝天。镜头采用<strong>仰视视角</strong>，让观众仿佛置身树下，感受大自然的雄伟与生机。阳光透过树叶间隙洒落，形成斑驳光影，增添了几分神秘与浪漫。整个画面充满了热带风情，让人仿佛能闻到椰香，感受到微风拂面的惬意。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902549.png" alt="image.png"></p></td></tr><tr><td><p><strong>航拍</strong></p></td><td><p><strong>航拍视角 |</strong> 展示了大雪，村庄，道路，灯火，树木。<strong>航拍视角</strong>，逼真效果。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902547.png" alt="image.png"></p></td></tr></tbody></table>

<a id="3-镜头拍摄类型"></a>

<a id="09c1b03f44n8v"></a>

### 3\. 镜头拍摄类型

镜头拍摄类型是指相机镜头根据不同的焦距、功能、应用场景等所划分的不同种类。以下是部分镜头拍摄类型示例：

<table><thead><tr><th><p><strong>镜头类型</strong></p></th><th><p><strong>提示词示例</strong></p></th><th><p><strong>图像效果</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p><strong>微距</strong></p></td><td rowspan="2"><p><strong>微距镜头 |</strong>樱桃，气泡水，微距，专业级调色，焦点清晰锐利，商业级高品质，杂志封面级别，超写实，超高清，8K</p></td><td rowspan="2"><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902553.png" alt="image.png"></p></td></tr><tr><td><p><strong>超广角</strong></p></td><td><p><strong>超广角镜头 | 超广角镜头</strong>，碧海蓝天下的海岛，阳光透过树叶缝隙，洒下斑驳光影。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902556.png" alt="image.png"></p></td></tr><tr><td><p><strong>长焦</strong></p></td><td><p><strong>长焦镜头 |</strong>展示了<strong>长焦镜头</strong>下，一只猎豹在郁郁葱葱的森林中站立，面对镜头，背景被巧妙地虚化，猎豹的面部成为画面的绝对焦点。阳光透过树叶的缝隙，洒在猎豹身上，形成斑驳的光影效果，增强了视觉冲击力。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902555.png" alt="image.png"></p></td></tr><tr><td><p><strong>鱼眼</strong></p></td><td><p><strong>鱼眼镜头 |</strong>展示了在<strong>鱼眼镜头</strong>的特殊视角下，一位女性站立着并直视镜头的场景。她的形象在画面中心被夸张地放大，四周则呈现出强烈的扭曲效果，营造出一种独特的视觉冲击力。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902554.png" alt="image.png"></p></td></tr></tbody></table>

<a id="4-风格"></a>

<a id="5ab6c73ef6gb8"></a>

### 4\. 风格

定义风格是明确地描述图像所应具有的特定艺术风格、表现手法或视觉特征。以下是部分风格类型示例：

| 风格类型 | 提示词示例 | 图像效果 |
| --- | --- | --- |
| **3D卡通** | 网球女运动员，短发，白色网球服，黑色短裤，侧身回球，**3D卡通风格**。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902559.png) |
| **废土风** | 火星上的城市，**废土风格**。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902561.png) |
| **点彩画** | 一座白色的可爱的小房子，茅草房，一片被雪覆盖的草原，大胆使用**点彩色画**，莫奈感，清晰的笔触，边缘模糊，原始的边缘纹理，低饱和度的颜色，低对比度，莫兰迪色。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902564.png) |
| **超现实** | 深灰色大海中一条粉红色的发光河流，具有极简、美丽和审美的氛围，**具有超现实风格**的电影灯光。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902562.png) |
| **水彩** | **浅水彩**，咖啡馆外，明亮的白色背景，更少细节，梦幻，吉卜力工作室。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902563.png) |
| **粘土** | **粘土风格**，蓝色毛衣的小男孩，棕色卷发，深蓝色贝雷帽，画板，户外，海边，半身照。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902560.png) |
| **写实** | 篮子，葡萄，野餐布，超**写实**静物摄影，微距镜头，丁达尔效应。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902570.png) |
| **陶瓷** | 展示了高细节的**瓷器小狗**，它静静地躺在桌上，脖子上系着一个精致的铃铛。小狗的每一根毛发都被细腻地刻画出来，眼睛、鼻子和嘴巴的细节栩栩如生。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902568.png) |
| **3D** | 中国龙，可爱的中国龙睡在白云上，迷人的花园，在晨雾中，特写，正面，**3D立体**，C4D渲染，32k超高清，32k UHD，中国朋克，32k UHD，动物雕像，辛烷值渲染，超高清晰度。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902567.png) |
| **水墨** | 兰花，**水墨画**，留白，意境，吴冠中风格，细腻的笔触，宣纸的纹理。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902565.png) |
| **折纸** | **折纸杰作**，牛皮纸材质的熊猫，森林背景，中景，极简主义，背光，最佳品质。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902566.png) |
| **工笔** | 晨曦中，一枝寒梅傲立雪中，花瓣细腻如丝，露珠轻挂，展现**工笔画**之精致美 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902571.png) |
| 国风水墨 | **国风水墨风格**，一个长长黑发的男人，金色的发簪，飞舞着金色的蝴蝶，白色的服装，高细节，高质量，深蓝色背景，背景中有若隐若现的**水墨竹林**。 | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902569.png) |

<a id="5-光线"></a>

<a id="3fefd77471vgu"></a>

### 5\. 光线

不同的光线类型可以创造出各种不同的氛围和效果，满足不同的创作需求。以下是部分光线类型示例：

<table><thead><tr><th><p><strong>光线类型</strong></p></th><th><p><strong>提示词示例</strong></p></th><th><p><strong>图像效果</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p><strong>自然光</strong></p></td><td rowspan="2"><p><strong>太阳光、月光、星光 |</strong>图像展示了<strong>早晨的阳光</strong>洒在一片茂密森林的地面上，银白色的光芒穿透树梢，形成斑驳陆离的光影，营造出一种写实而静谧的氛围。</p></td><td rowspan="2"><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902574.png" alt="image.png"></p></td></tr><tr><td><p><strong>逆光</strong></p></td><td><p><strong>逆光 |</strong>展示了在<strong>逆光环境</strong>下，模特轮廓线条更加分明，金色的光线以及丝绸环绕在模特周围，形成梦幻般的光环效果。整个场景充满艺术气息，展现了高水准的摄影技术和创意。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902575.png" alt="image.png"></p></td></tr><tr><td><p><strong>霓虹灯</strong></p></td><td><p><strong>霓虹灯 |</strong>雨后的城市街景，<strong>霓虹灯光</strong>在湿润的地面上反射出绚丽多彩的光芒。行人撑伞匆匆走过，车辆在光怪陆离的街道上缓缓行驶，留下一道道彩色的尾迹。整个画面充满了都市夜晚的神秘与浪漫，仿佛每一滴雨水都在讲述着城市的故事。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902576.png" alt="image.png"></p></td></tr><tr><td><p><strong>氛围光</strong></p></td><td><p><strong>氛围光 |</strong>夜晚河边的浪漫艺术景象，<strong>氛围灯</strong>温柔地照亮了水面，一群莲花灯缓缓飘向河心，灯光与水面波光粼粼相互辉映，营造出梦幻般的视觉效果。</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5838246371/p902577.png" alt="image.png"></p></td></tr></tbody></table>

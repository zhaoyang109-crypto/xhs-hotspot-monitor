"""
全网热点监测与智能内容生成平台 - Flask API 服务
支持抖音、小红书、微博三大平台热点监测 + AI内容生成
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from datetime import datetime
import os
import random

from data_collector import get_collector, PLATFORMS
from invite_code import get_invite_manager

# 前端静态文件路径
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)


# ==================== AI 内容生成模块 ====================

# 内容生成模板库
CONTENT_TEMPLATES = {
    "xiaohongshu": {
        "title_templates": [
            "谁懂啊！{product}真的{effect}！{hot_keyword}相关",
            "终于找到了！{product}{effect}的正确打开方式✨",
            "被问爆了！{product}{effect}，{hot_keyword}必备！",
            "{product}{effect}绝绝子！{brand}这波赢麻了💯",
            "后悔没早点知道！{product}让我{effect}",
            "纯分享无广！{product}{effect}真实体验～",
            "姐妹们！{product}真的可以闭眼入！{effect}不是说说而已",
            "关于{product}，我有话要说...{effect}细节拉满！",
            "干货满满！{product}{effect}全攻略，建议收藏📌",
            "{product}{effect}天花板！不接受反驳🔥",
        ],
        "body_templates": [
            """最近{hot_keyword}超级火🔥，作为{business_type}的{brand}忠实粉丝，
今天一定要给大家安利这个宝藏{product}！

【为什么推荐】
{selling_points}

【使用体验】
{experience_desc}

【适合人群】
{target_audience}

真心觉得{product}在{category}领域做得很好，
特别是{unique_feature}这一点，真的很打动我！

已经回购{random_count}次了，真心推荐给需要的姐妹们～

#{product} #{brand} #{hot_keyword} #{category}推荐 #好物分享""",

            """家人们！今天要给你们按头安利{product}！
真的是我用过{category}领域最{effect}的产品了！💕

✅ {selling_point_1}
✅ {selling_point_2}
✅ {selling_point_3}

我是{user_profile}，用了{product}之后感觉{after_use_feeling}
特别适合{target_audience}！

{brand}这个品牌一直很用心做产品，
这次的新品真的让人惊喜！

#{product} #{brand} #{hot_keyword} #种草 #好物推荐""",

            """📢 {product}使用报告来啦！

作为一个{business_type}领域的{user_profile}，
我对{category}类产品要求还是挺高的。

但是{brand}的这款{product}真的让我眼前一亮✨

🌟 核心亮点：
{core_highlights}

📊 我的评分：
- 效果：⭐⭐⭐⭐⭐
- 性价比：⭐⭐⭐⭐☆
- 颜值：⭐⭐⭐⭐⭐
- 体验：⭐⭐⭐⭐⭐

结合最近的{hot_keyword}趋势，
这款产品真的很值得入手！

#{product} #{brand}测评 #{hot_keyword} #{category}""",
        ],
        "image_suggestions": [
            "首图：产品特写+大字标题「{product}{effect}」",
            "图2：产品使用前后对比图",
            "图3：产品细节/成分展示图",
            "图4：真实使用场景图（生活化）",
            "图5：效果展示+心得文字卡片",
            "封面建议：高饱和度背景+产品居中+情绪化文案",
        ]
    },
    "douyin": {
        "title_templates": [
            "{product}{effect}？看完这个视频再决定！",
            "{brand}新品曝光！{product}到底值不值得买？",
            "{hot_keyword}火了！{product}也跟着火？真相来了",
            "沉浸式体验{product}，{effect}全过程记录！",
            "挑战：用{product}完成{task}，结果惊呆所有人！",
            "家人们！{product}这个{effect}真的绝了！",
            "关于{product}，90%的人都不知道的{effect}秘密",
            "{product}VS竞品，谁才是{category}之王？",
        ],
        "script_templates": [
            """【抖音短视频脚本】

🎬 开场（0-3秒）：
画面：产品震撼亮相 + BGM起
台词："{product}{effect}？我今天亲测给你看！"

🎬 引入（3-10秒）：
画面：热点切入 + 数据展示
台词："最近{hot_keyword}太火了，但你们知道{product}也能{effect}吗？"

🎬 展示（10-35秒）：
画面：产品多角度展示 + 使用演示
台词：
"{selling_point_1}，这是第一个亮点"
"再看这里，{selling_point_2}"
"最重要的是{selling_point_3}"

🎬 高潮（35-50秒）：
画面：效果对比 + 惊讶反应
台词："看到没有？！这个{effect}效果真的绝了！"

🎬 结尾（50-60秒）：
画面：产品总结 + CTA引导
台词："{brand}的{product}，想要的同款扣1，我告诉你哪里买！"

#BGM建议：{bgm_style}
#拍摄风格：{shooting_style}""",

            """【抖音种草脚本 - 快节奏版】

⚡ 0s: 黄金3秒钩子
"{product}！{effect}！不信你看！"

⚡ 5s: 痛点共鸣
"你是不是也{pain_point}？"

⚡ 12s: 解决方案出场
"来看看{brand}的{product}是怎么解决的"

⚡ 25s: 快速展示核心卖点
（配合快剪转场）
- 卖点1：{selling_point_1}
- 卖点2：{selling_point_2}
- 卖点3：{selling_point_3}

⚡ 45s: 效果证明
"直接上效果！{effect}就是这么强！"

⚡ 55s: 强力CTA
"左下角/评论区链接，手慢无！"

🏷️ 标签：#{product} #{brand} #{hot_keyword} #{category}""",
        ],
        "video_tips": [
            "视频时长控制在30-60秒完播率最高",
            "前3秒必须有视觉冲击或悬念钩子",
            "使用热门BGM能提升20%以上推荐量",
            "画面切换频率保持在2-4秒一次",
            "添加当下热门滤镜和特效",
            "字幕要大、颜色醒目、关键信息高亮",
            "结尾设置互动引导（评论/点赞/关注）",
        ]
    },
    "weibo": {
        "title_templates": [
            "#{hot_keyword}# {product}{effect}，{brand}这波操作我给满分",
            "深度评测| {product}是否真的{effect}？数据说话",
            "【{category}】{product}使用报告：{effect}是噱头还是真材实料？",
            "热搜话题##{product}# 测评来了，{effect}结果出乎意料",
        ],
        "body_templates": [
            """【{brand}{product}深度评测】

最近{hot_keyword}引发热议，作为{business_type}领域的资深用户，
我花了{random_days}时间深度体验了{brand}的{product}。

📋 基本信息：
- 产品名称：{product}
- 品牌：{brand}
- 类别：{category}
- 价格区间：{price_range}

✅ 优点：
{pros_list}

❌ 不足：
{cons_list}

🔥 核心结论：
{conclusion}

综合评分：{score}/10分

适合人群：{target_audience}
不适合人群：{non_target_audience}

更多细节见长图👇

#{product} #{brand} #{hot_keyword} #{category}评测""",

            """刚刚做完{product}的完整测试，说几句大实话：

1️⃣ 关于{effect}：
{point_1}

2️⃣ 关于性价比：
{point_2}

3️⃣ 关于{brand}这个品牌：
{point_3}

总结：{product}{conclusion_word}。
{recommendation}

参考价格：{price_range}
入手渠道：官方旗舰店

#{product} #{hot_keyword} #{category}好物""",
        ]
    }
}


def generate_content_ai(product_info: dict, hot_keywords: list = None, platform: str = "xiaohongshu") -> dict:
    """
    AI内容生成核心函数
    根据商家/产品信息和当前热点关键词，生成适配各平台的内容
    """
    product = product_info.get("product_name", "")
    brand = product_info.get("brand_name", "")
    business_type = product_info.get("business_type", "")
    category = product_info.get("category", "")
    selling_points = product_info.get("selling_points", [])
    target_audience = product_info.get("target_audience", "所有用户")
    price_range = product_info.get("price_range", "待定")
    unique_feature = product_info.get("unique_feature", "")
    tone = product_info.get("tone", "活泼亲切")

    # 选择热点关键词
    if hot_keywords:
        hot_keyword_data = random.choice(hot_keywords[:5]) if hot_keywords else None
        hot_keyword = hot_keyword_data.get("keyword", "") if hot_keyword_data else ""
        hot_platform = hot_keyword_data.get("platform", "xiaohongshu") if hot_keyword_data else ""
    else:
        hot_keyword = "热门话题"
        hot_platform = platform

    # 获取平台模板
    templates = CONTENT_TEMPLATES.get(platform, CONTENT_TEMPLATES["xiaohongshu"])

    # 生成效果描述
    effect_words = ["太好用了", "真的绝了", "超乎想象", "惊艳到我了", "物超所值", "效果显著"]
    effect = random.choice(effect_words)

    # 构建替换数据
    template_data = {
        "product": product,
        "brand": brand,
        "business_type": business_type or category,
        "category": category,
        "hot_keyword": hot_keyword,
        "effect": effect,
        "selling_points": "、".join(selling_points[:3]) if selling_points else "品质出众、效果显著、性价比高",
        "selling_point_1": selling_points[0] if len(selling_points) > 0 else "品质优秀",
        "selling_point_2": selling_points[1] if len(selling_points) > 1 else "效果显著",
        "selling_point_3": selling_points[2] if len(selling_points) > 2 else "性价比超高",
        "target_audience": target_audience,
        "unique_feature": unique_feature or "匠心工艺",
        "price_range": price_range,
        "user_profile": f"{category}爱好者",
        "after_use_feeling": f"整个人都{effect}！",
        "experience_desc": f"使用{product}后明显感觉到{effect}，特别是在{hot_keyword}方面表现突出。",
        "core_highlights": "\n".join([f"• {sp}" for sp in (selling_points[:4] if selling_points else ["品质出众", "效果显著", "性价比高"])]),
        "random_count": str(random.randint(2, 10)),
        "task": "日常使用",
        "pain_point": f"在{category}方面有困扰",
        "bgm_style": "轻快活泼型 / 热门BGM",
        "shooting_style": "清新明亮 / 生活化场景",
        "pros_list": "\n".join([f"- {sp}" for sp in (selling_points[:3] if selling_points else ["品质优秀", "效果好"])]),
        "cons_list": "- 需要坚持使用\n- 库存紧张",
        "conclusion": f"{product}在{category}领域确实有独到之处，{effect}名副其实",
        "conclusion_word": "值得入手" if random.random() > 0.2 else "需要根据个人需求选择",
        "recommendation": "推荐尝试！" if random.random() > 0.2 else "建议先了解清楚再决定",
        "non_target_audience": "预算极其有限的用户",
        "score": str(random.randint(7, 10)),
        "point_1": f"{effect}效果确实存在，但需要正确使用方法",
        "point_2": f"相比同类产品，{product}在{selling_points[0] if selling_points else '品质'}方面更有优势",
        "point_3": f"{brand}作为{business_type or category}领域的品牌，口碑整体不错",
        "random_days": str(random.randint(3, 14)),
    }

    # 生成标题
    title_template = random.choice(templates["title_templates"])
    try:
        title = title_template.format(**template_data)
    except KeyError:
        title = f"{product}{effect}！{hot_keyword}相关推荐"

    # 生成正文
    if "body_templates" in templates and templates["body_templates"]:
        body_template = random.choice(templates["body_templates"])
        try:
            content = body_template.format(**template_data)
        except KeyError:
            content = f"推荐大家试试{brand}的{product}，真的{effect}！结合当前的{hot_keyword}趋势，非常值得关注。#{product} #{hot_keyword}"
    else:
        content = f"推荐大家试试{brand}的{product}，真的{effect}！结合当前的{hot_keyword}趋势，非常值得关注。#{product} #{hot_keyword}"

    result = {
        "platform": platform,
        "title": title,
        "content": content,
        "hot_keyword_used": hot_keyword,
        "hot_keyword_platform": hot_platform,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "template_data": template_data,
    }

    # 平台特定附加内容
    if platform == "xiaohongshu":
        img_template = random.choice(templates["image_suggestions"])
        try:
            result["image_suggestions"] = [img_template.format(**template_data)]
        except KeyError:
            result["image_suggestions"] = ["首图：产品特写+大字标题", "详情图：产品卖点展示", "场景图：生活化使用场景"]

        result["tags"] = [product, brand, hot_keyword, f"{category}推荐", "好物分享", "种草"]

    elif platform == "douyin":
        result["video_tips"] = templates.get("video_tips", [])
        result["tags"] = [product, brand, hot_keyword, category, "推荐", "种草"]

    elif platform == "weibo":
        result["tags"] = [f"#{product}#", f"#{brand}#", f"#{hot_keyword}#", f"#{category}#", "#评测#"]

    return result


# ==================== API 路由 ====================


@app.route('/')
def index():
    """API首页 - 服务状态"""
    return jsonify({
        "service": "🌐 全网热点监测与智能内容生成平台",
        "version": "2.0.0",
        "status": "running",
        "platforms": PLATFORMS,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "endpoints": {
            "GET /api/hot": "获取热点榜单（支持platform/category/limit参数）",
            "GET /api/hot/<content_id>": "获取热点内容详情",
            "GET /api/trend": "获取趋势分析数据（支持platform/days参数）",
            "GET /api/search": "搜索热点话题（keyword参数必填）",
            "GET /api/stats": "获取实时统计数据（支持platform参数）",
            "GET /api/platforms": "获取支持的平台列表",
            "POST /api/generate-content": "AI内容生成（提交商家/产品信息）",
            "GET /api/hot-keywords": "获取用于内容生成的热门关键词",
            "GET /api/invite/stats": "邀请码统计数据",
            "GET /api/invite/codes": "邀请码列表",
            "POST /api/invite/create": "创建邀请码",
            "POST /api/invite/verify": "验证邀请码",
            "POST /api/invite/use": "使用邀请码激活",
        }
    })


@app.route('/api/platforms', methods=['GET'])
def get_platforms():
    """获取支持的平台列表"""
    return jsonify({
        "code": 0,
        "message": "success",
        "data": {
            "platforms": {k: {"name": v["name"], "icon": v["icon"], "color": v["color"]}
                         for k, v in PLATFORMS.items()}
        }
    })


@app.route('/api/hot', methods=['GET'])
def get_hot_topics():
    """
    获取热点话题列表（多平台）
    参数:
      - platform: 平台筛选 (douyin/xiaohongshu/weibo/all, 默认all)
      - category: 分类筛选 (默认"全部")
      - limit: 返回数量 (默认50, 最大200)
      - refresh: 强制刷新 (true/false)
    """
    collector = get_collector()
    platform = request.args.get('platform', 'all')
    category = request.args.get('category', '全部')
    limit = min(int(request.args.get('limit', 50)), 200)
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'

    data = collector.get_platform_topics(
        platform=platform,
        category=category,
        limit=limit,
        force_refresh=force_refresh
    )
    return jsonify({
        "code": 0,
        "message": "success",
        "data": data
    })


@app.route('/api/hot/<content_id>', methods=['GET'])
def get_topic_detail(content_id):
    """获取单个热点内容详情"""
    collector = get_collector()
    platform = request.args.get('platform')

    detail = collector.get_topic_detail(content_id, platform=platform)

    if detail:
        return jsonify({
            "code": 0,
            "message": "success",
            "data": detail
        })
    else:
        return jsonify({
            "code": 404,
            "message": f"未找到内容 {content_id}",
            "data": None
        }), 404


@app.route('/api/trend', methods=['GET'])
def get_trend():
    """
    获取趋势分析数据
    参数:
      - platform: 平台筛选 (默认all)
      - days: 分析天数 (默认7天, 最大30)
    """
    collector = get_collector()
    platform = request.args.get('platform', 'all')
    days = min(int(request.args.get('days', 7)), 30)
    data = collector.get_trend_analysis(platform=platform, days=days)
    return jsonify({
        "code": 0,
        "message": "success",
        "data": data
    })


@app.route('/api/search', methods=['GET'])
def search_topics():
    """
    搜索热点话题
    参数:
      - keyword: 搜索关键词 (必填)
      - platform: 平台筛选 (默认all)
      - limit: 返回数量 (默认20)
    """
    from urllib.parse import unquote
    raw_keyword = request.args.get('keyword', '')
    # 先 URL 解码，再尝试修复可能的 UTF-8/Latin-1 混乱编码
    keyword = unquote(raw_keyword)
    try:
        # 如果 keyword 是 Latin-1 编码的 UTF-8 字节（curl 原始中文常见问题），修复它
        keyword = keyword.encode('latin-1').decode('utf-8')
    except (UnicodeDecodeError, UnicodeEncodeError):
        pass

    if not keyword:
        return jsonify({
            "code": 400,
            "message": "缺少搜索关键词参数 keyword",
            "data": None
        }), 400

    collector = get_collector()
    platform = request.args.get('platform', 'all')
    limit = min(int(request.args.get('limit', 20)), 50)
    data = collector.search_topics(keyword, platform=platform, limit=limit)
    return jsonify({
        "code": 0,
        "message": "success",
        "data": data
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """
    获取实时统计数据
    参数:
      - platform: 平台筛选 (默认all, 返回全平台汇总)
    """
    collector = get_collector()
    platform = request.args.get('platform', 'all')
    data = collector.get_realtime_stats(platform=platform)
    return jsonify({
        "code": 0,
        "message": "success",
        "data": data
    })


@app.route('/api/hot-keywords', methods=['GET'])
def get_hot_keywords():
    """
    获取用于内容生成的热门关键词
    参数:
      - platform: 平台筛选 (默认all)
      - category: 分类筛选 (可选)
      - limit: 返回数量 (默认20)
    """
    collector = get_collector()
    platform = request.args.get('platform', 'all')
    category = request.args.get('category')
    limit = min(int(request.args.get('limit', 20)), 50)
    force_refresh = request.args.get('refresh', '').lower() == 'true'
    data = collector.get_hot_keywords_for_content_generation(
        platform=platform,
        category=category,
        limit=limit,
        force_refresh=force_refresh
    )
    return jsonify({
        "code": 0,
        "message": "success",
        "data": data
    })


@app.route('/api/generate-content', methods=['POST'])
def generate_content():
    """
    AI内容生成接口
    请求体:
    {
        "product_name": "产品名称",
        "brand_name": "品牌名称",
        "business_type": "商家类型/行业",
        "category": "产品分类",
        "selling_points": ["卖点1", "卖点2", ...],
        "target_audience": "目标受众",
        "price_range": "价格区间",
        "unique_feature": "独特卖点",
        "tone": "语气风格",
        "platforms": ["xiaohongshu", "douyin", "weibo"],  // 要生成的平台
        "use_hot_keywords": true,  // 是否结合热点关键词
        "hot_category": null  // 指定热点分类（可选）
    }
    """
    req_data = request.get_json()

    if not req_data:
        return jsonify({
            "code": 400,
            "message": "请求体不能为空",
            "data": None
        }), 400

    product_name = req_data.get("product_name", "")
    if not product_name:
        return jsonify({
            "code": 400,
            "message": "产品名称不能为空",
            "data": None
        }), 400

    # 获取要生成内容的平台列表
    platforms = req_data.get("platforms", ["xiaohongshu"])
    if isinstance(platforms, str):
        platforms = [platforms]

    # 获取热点关键词
    hot_keywords = []
    use_hot_keywords = req_data.get("use_hot_keywords", True)
    if use_hot_keywords:
        try:
            collector = get_collector()
            kw_data = collector.get_hot_keywords_for_content_generation(
                platform="all",
                category=req_data.get("hot_category"),
                limit=20
            )
            hot_keywords = kw_data.get("top_keywords", [])
        except Exception as e:
            print(f"获取热点关键词失败: {e}")

    # 为每个平台生成内容
    generated_contents = []
    for pf in platforms:
        if pf in CONTENT_TEMPLATES:
            content = generate_content_ai(
                product_info=req_data,
                hot_keywords=hot_keywords,
                platform=pf
            )
            generated_contents.append(content)

    return jsonify({
        "code": 0,
        "message": "success",
        "data": {
            "product_name": product_name,
            "brand_name": req_data.get("brand_name", ""),
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "hot_keywords_used": [kw["keyword"] for kw in hot_keywords[:5]],
            "contents": generated_contents,
            "tips": [
                "发布时间建议：工作日晚上8-10点，周末上午10-12点",
                "小红书：首图决定点击率，务必精美",
                "抖音：前3秒决定完播率，要有冲击力",
                "微博：带热搜话题标签可增加曝光",
                "建议根据实际产品特点调整生成的内容",
            ]
        }
    })


# ==================== 邀请码 API 路由 ====================


@app.route('/api/invite/stats', methods=['GET'])
def invite_stats():
    """获取邀请码统计数据"""
    mgr = get_invite_manager()
    data = mgr.get_stats()
    return jsonify({"code": 0, "message": "success", "data": data})


@app.route('/api/invite/codes', methods=['GET'])
def invite_code_list():
    """
    获取邀请码列表
    参数: status(筛选状态), page, page_size
    """
    mgr = get_invite_manager()
    status = request.args.get('status')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    data = mgr.get_code_list(status=status, page=page, page_size=page_size)
    return jsonify({"code": 0, "message": "success", "data": data})


@app.route('/api/invite/create', methods=['POST'])
def invite_create():
    """
    创建邀请码
    请求体:
    {
        "creator_id": "创建者ID",
        "count": 1,              // 创建数量（默认1，最大20）
        "max_uses": 10,          // 每个码最大使用次数
        "expiry_days": 30,       // 有效期天数（null=永不过期）
        "remark": "备注"
    }
    """
    req_data = request.get_json() or {}
    creator_id = req_data.get("creator_id", "admin")
    count = min(int(req_data.get("count", 1)), 20)
    max_uses = req_data.get("max_uses")
    expiry_days = req_data.get("expiry_days")
    remark = req_data.get("remark", "")

    if max_uses is not None:
        max_uses = int(max_uses)
    if expiry_days is not None:
        expiry_days = int(expiry_days)

    mgr = get_invite_manager()

    if count == 1:
        result = mgr.create_code(creator_id, max_uses=max_uses,
                                 expiry_days=expiry_days, remark=remark)
        return jsonify({"code": 0, "message": "success", "data": result})
    else:
        result = mgr.batch_create_codes(creator_id, count=count,
                                        max_uses=max_uses, remark=remark)
        return jsonify({"code": 0, "message": "success", "data": result})


@app.route('/api/invite/verify', methods=['POST'])
def invite_verify():
    """
    验证邀请码是否有效（不消耗）
    请求体: { "code": "XXXXXX" }
    """
    req_data = request.get_json() or {}
    code = req_data.get("code", "")
    mgr = get_invite_manager()
    is_valid, msg, info = mgr.verify_code(code)

    if is_valid:
        detail = {
            "valid": True,
            "message": msg,
            "remaining_uses": info["max_uses"] - info["used_count"],
            "created_by": info["created_by"],
            "created_at": info["created_at"],
            "expires_at": info["expires_at"],
        }
        return jsonify({"code": 0, "message": msg, "data": detail})
    else:
        return jsonify({
            "code": 400,
            "message": msg,
            "data": {"valid": False, "message": msg}
        }), 400


@app.route('/api/invite/use', methods=['POST'])
def invite_use():
    """
    使用邀请码激活用户
    请求体:
    {
        "code": "XXXXXX",
        "user_id": "用户唯一标识",
        "user_name": "用户名称"
    }
    """
    req_data = request.get_json() or {}
    code = req_data.get("code", "")
    user_id = req_data.get("user_id", "")
    user_name = req_data.get("user_name", "")

    if not code:
        return jsonify({"code": 400, "message": "请输入邀请码", "data": None}), 400
    if not user_id:
        return jsonify({"code": 400, "message": "缺少用户标识", "data": None}), 400

    mgr = get_invite_manager()
    success, msg = mgr.use_code(code, user_id, user_name)

    if success:
        return jsonify({
            "code": 0,
            "message": msg,
            "data": {"activated": True, "user_id": user_id}
        })
    else:
        return jsonify({
            "code": 400,
            "message": msg,
            "data": {"activated": False}
        }), 400


@app.route('/api/invite/<code>', methods=['GET'])
def invite_detail(code):
    """获取单个邀请码详情"""
    mgr = get_invite_manager()
    detail = mgr.get_code_detail(code)
    if detail:
        return jsonify({"code": 0, "message": "success", "data": detail})
    return jsonify({"code": 404, "message": "邀请码不存在", "data": None}), 404


@app.route('/api/invite/<code>/disable', methods=['POST'])
def invite_disable(code):
    """禁用邀请码"""
    mgr = get_invite_manager()
    success, msg = mgr.disable_code(code)
    if success:
        return jsonify({"code": 0, "message": msg, "data": None})
    return jsonify({"code": 404, "message": msg, "data": None}), 404


@app.route('/api/invite/settings', methods=['GET'])
def invite_settings_get():
    """获取邀请码系统设置"""
    mgr = get_invite_manager()
    return jsonify({"code": 0, "message": "success", "data": mgr.get_settings()})


@app.route('/api/invite/settings', methods=['POST'])
def invite_settings_update():
    """更新邀请码系统设置"""
    req_data = request.get_json() or {}
    mgr = get_invite_manager()
    result = mgr.update_settings(req_data)
    return jsonify({"code": 0, "message": "设置已更新", "data": result})


# ==================== 错误处理 ====================


@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "code": 404,
        "message": "接口不存在",
        "data": None
    }), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({
        "code": 500,
        "message": "服务器内部错误",
        "data": None
    }), 500


# ==================== 前端静态文件服务 ====================
@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    file_path = os.path.join(FRONTEND_DIR, path)
    if os.path.isfile(file_path):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, 'index.html')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"""
╔══════════════════════════════════════════════════════════╗
║     🌐 全网热点监测与智能内容生成平台 v2.0               ║
║     Multi-Platform Hotspot Monitor & AI Content Gen       ║
╠══════════════════════════════════════════════════════════╣
║  支持平台: 抖音 🎵 | 小红书 📕 | 微博 📱                 ║
║  AI内容生成: 文案 | 图文脚本 | 短视频脚本                  ║
║                                                          ║
║  API服务启动中...                                         ║
║  http://0.0.0.0:{port}                                    ║
╚══════════════════════════════════════════════════════════╝
    """)
    app.run(host='0.0.0.0', port=port, debug=False)

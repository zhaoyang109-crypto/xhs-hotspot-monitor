"""
全网热点数据采集模块
支持抖音、小红书、微博三大平台的热点数据采集
模拟采集各平台热搜榜、热门话题、趋势数据等
"""

import random
import json
import time
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import threading

# ==================== 平台定义 ====================
PLATFORMS = {
    "douyin": {"name": "抖音", "icon": "🎵", "color": "#fe2c55", "lightColor": "rgba(254,44,85,0.15)"},
    "xiaohongshu": {"name": "小红书", "icon": "📕", "color": "#ff2442", "lightColor": "rgba(255,36,66,0.15)"},
    "weibo": {"name": "微博", "icon": "📱", "color": "#ff8200", "lightColor": "rgba(255,130,0,0.15)"},
}

# ==================== 抖音热门关键词池 ====================
DOUYIN_HOT_KEYWORDS = {
    "音乐舞蹈": [
        "卡点视频", "手势舞", "变装挑战", "热门BGM", "舞蹈翻跳",
        "唱歌翻唱", "乐器演奏", "DJ混音", "古风舞蹈", "街舞battle",
        "民族舞", "芭蕾舞", "拉丁舞", "爵士舞", "广场舞神曲"
    ],
    "影视娱乐": [
        "电影解说", "综艺片段", "明星同款", "剧集推荐", "幕后花絮",
        "动漫剪辑", "游戏CG", "短剧推荐", "影评吐槽", "追星日常",
        "演唱会现场", "红毯造型", "演员演技", "导演访谈", "票房预测"
    ],
    "生活记录": [
        "vlog日常", "独居生活", "情侣日常", "萌娃日常", "宠物搞笑",
        "美食制作", "家居好物", "开箱测评", "旅行vlog", "农村生活",
        "宿舍日常", "打工日常", "考研日常", "健身打卡", "减肥日记"
    ],
    "知识科普": [
        "冷知识科普", "历史故事", "科学实验", "法律常识", "医学健康",
        "心理学知识", "财经知识", "编程教程", "语言学习", "技能教学",
        "读书分享", "思维提升", "效率工具", "学习方法", "职业规划"
    ],
    "美食探店": [
        "网红餐厅", "路边摊美食", "自制甜品", "夜宵测评", "早餐打卡",
        "减脂餐", "咖啡拉花", "烘焙教程", "零食测评", "火锅攻略",
        "日料推荐", "西餐制作", "地方特色", "饮品特调", "野餐攻略"
    ],
    "时尚穿搭": [
        "夏季穿搭", "平价穿搭", "显瘦穿搭", "约会穿搭", "通勤穿搭",
        "学生党穿搭", "复古穿搭", "韩系穿搭", "日系穿搭", "法式风格",
        "鞋控分享", "包包种草", "首饰搭配", "美甲款式", "发型教程"
    ],
    "游戏电竞": [
        "王者荣耀操作", "和平精英吃鸡", "原神攻略", "蛋仔派对", "手游推荐",
        "Steam游戏", "Switch游戏", "独立游戏", "电竞比赛", "游戏剧情",
        "开箱视频", "游戏MOD", "游戏直播", "游戏周边", "怀旧游戏"
    ],
    "搞笑段子": [
        "沙雕视频", "反转剧情", "配音秀", "模仿秀", "整蛊视频",
        "萌宠搞笑", "宝宝搞笑", "情侣互怼", "同事趣事", "家庭搞笑",
        "方言搞笑", "情景喜剧", "恶搞视频", "反应视频", "挑战失败"
    ]
}

# ==================== 小红书热门关键词池 ====================
XHS_HOT_KEYWORDS = {
    "美食": [
        "减脂餐", "自制奶茶", "空气炸锅食谱", "便利店调酒", "夜宵",
        "早餐打卡", "糖醋排骨", "螺蛳粉", "火锅底料新吃法", "低卡甜品",
        "韩式拌饭", "日式咖喱", "家庭烘焙", "网红零食测评", "夏日饮品"
    ],
    "旅行": [
        "小众旅行地", "周末去哪儿", "Citywalk路线", "古镇攻略",
        "海边日落", "露营装备", "穷游攻略", "签证攻略", "酒店测评",
        "自驾游路线", "出国自由行", "避暑胜地", "赏花地图", "温泉推荐"
    ],
    "时尚": [
        "夏季穿搭", "平价好物", "小众品牌", "复古风", "极简穿搭",
        "配色公式", "鞋控日常", "包包分享", "首饰叠戴", "OOTD",
        "通勤穿搭", "约会穿搭", "显瘦穿搭", "学生党穿搭", "法式风格"
    ],
    "美妆": [
        "底妆教程", "眼妆分享", "口红试色", "护肤步骤", "祛痘方法",
        "防晒测评", "平价彩妆", "化妆刷用法", "素颜霜", "定妆喷雾",
        "修容教程", "染发推荐", "面膜测评", "抗老精华", "国货美妆"
    ],
    "健身": [
        "瘦腿训练", "马甲线养成", "居家健身", "拉伸放松", "增肌计划",
        "跑步打卡", "瑜伽入门", "HIIT训练", "体态矫正", "减肥食谱",
        "核心训练", "臀腿训练", "跳绳燃脂", "健身房攻略", "运动补剂"
    ],
    "家居": [
        "租房改造", "收纳整理", "卧室布置", "厨房神器", "绿植养护",
        "宜家好物", "软装搭配", "智能家居", "阳台改造", "书桌布置",
        "卫生间收纳", "客厅灵感", "窗帘选择", "灯具推荐", "地毯选购"
    ],
    "数码": [
        "手机推荐", "电脑配置", "耳机测评", "相机选购", "APP推荐",
        "桌面搭建", "键盘鼠标", "平板对比", "智能手表", "充电头推荐",
        "手机壳推荐", "数据线选购", "显示器推荐", "路由器选购", "摄影配件"
    ],
    "职场": [
        "面试技巧", "简历模板", "职场沟通", "升职加薪", "副业赚钱",
        "办公软件技巧", "时间管理", "远程办公", "转行经验", "谈薪技巧",
        "PPT制作", "Excel技巧", "职场穿搭", "同事关系", "工作复盘"
    ],
    "情感": [
        "恋爱技巧", "挽回前任", "相亲经历", "异地恋", "分手疗愈",
        "脱单攻略", "星座配对", "恋爱心理学", "婚姻经营", "单身生活",
        "暧昧期", "表白方式", "吵架处理", "信任危机", "感情成长"
    ]
}

# ==================== 微博热搜关键词池 ====================
WEIBO_HOT_KEYWORDS = {
    "社会热点": [
        "民生政策", "教育改革", "医疗健康", "房价走势", "就业形势",
        "社会保障", "交通出行", "环境保护", "食品安全", "网络安全",
        "法律法规", "社会治安", "公共服务", "城市规划", "乡村振兴"
    ],
    "娱乐八卦": [
        "明星动态", "综艺热播", "新剧上映", "演唱会", "颁奖典礼",
        "绯闻恋情", "粉丝撕逼", "艺人塌房", "影视口碑", "综艺名场面",
        "明星穿搭", "偶像练习生", "选秀节目", "真人秀", "脱口秀"
    ],
    "体育赛事": [
        "NBA赛事", "足球联赛", "网球公开赛", "F1赛车", "奥运会",
        "CBA比赛", "乒乓球", "羽毛球", "电竞比赛", "马拉松",
        "世界杯", "欧洲杯", "NBA季后赛", "中超联赛", "亚运会"
    ],
    "科技数码": [
        "新品发布", "AI技术", "芯片突破", "新能源车", "手机评测",
        "电脑硬件", "软件更新", "互联网大厂", "创业公司", "科技政策",
        "元宇宙", "区块链", "量子计算", "6G通信", "卫星互联网"
    ],
    "财经商业": [
        "股市行情", "基金理财", "房价涨跌", "油价调整", "汇率变动",
        "企业财报", "IPO上市", "并购重组", "行业分析", "经济数据",
        "消费趋势", "外贸出口", "内需刺激", "数字经济", "碳中和"
    ],
    "国际新闻": [
        "国际关系", "地缘政治", "外交动态", "国际贸易", "全球气候",
        "疫情动态", "大选结果", "国际组织", "跨国合作", "文化交流",
        "战争冲突", "制裁措施", "外交访问", "国际峰会", "人道主义"
    ],
    "文娱热点": [
        "热播剧", "电影票房", "音乐榜单", "网红事件", "直播带货",
        "短视频平台", "游戏热度", "动漫新作", "图书畅销", "艺术展览",
        "综艺节目", "纪录片", "相声小品", "话剧演出", "音乐节"
    ],
    "生活百科": [
        "健康养生", "育儿经验", "美食菜谱", "旅行攻略", "装修设计",
        "穿搭指南", "美容护肤", "健身方法", "心理疏导", "法律咨询",
        "汽车保养", "宠物养护", "数码使用", "理财建议", "学习技巧"
    ]
}

# 模拟博主/用户名称
DOUYIN_CREATORS = [
    ("抖音小助手", "🎵"), ("音乐达人", "🎤"), ("舞蹈精灵", "💃"),
    ("搞笑担当", "😂"), ("美食家老王", "👨‍🍳"), ("旅行者阿飞", "✈️"),
    ("科技测评", "📱"), ("游戏主播", "🎮"), ("生活记录", "📹"),
    ("知识分享官", "📚"), ("颜值博主", "✨"), ("萌宠乐园", "🐶"),
]

XHS_BLOGGERS = [
    ("小红薯6A1B2C", "🌸"), ("吃货小分队", "🍜"), ("旅行笔记", "✈️"),
    ("穿搭日记", "👗"), ("美妆达人", "💄"), ("健身女孩", "💪"),
    ("家居改造家", "🏠"), ("数码测评君", "📱"), ("职场加油站", "💼"),
    ("情感树洞", "💕"), ("育儿百科", "👶"), ("萌宠日记", "🐱"),
]

WEIBO_USERS = [
    ("微博大V", "🔥"), ("时事评论员", "📰"), ("娱乐播报", "🎬"),
    ("体育解说", "⚽"), ("科技观察", "💻"), ("财经分析师", "📊"),
    ("情感博主", "💕"), ("美食探店", "🍜"), ("旅游达人", "🌍"),
    ("法律顾问", "⚖️"), ("健康专家", "🏥"), ("教育达人", "🎓"),
]


class MultiPlatformDataCollector:
    """多平台热点数据采集器"""

    def __init__(self):
        self.cache: Dict[str, any] = {}
        self.cache_time: Dict[str, datetime] = {}
        self.cache_duration = timedelta(minutes=30)
        self.history_data: Dict[str, List[Dict]] = {p: [] for p in PLATFORMS}
        self._lock = threading.Lock()
        self._init_history_data()

    def _init_history_data(self):
        """初始化各平台的历史数据"""
        for platform in PLATFORMS:
            for days_ago in range(7, 0, -1):
                date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
                if platform == "douyin":
                    topics = self._generate_douyin_topics(date)
                elif platform == "xiaohongshu":
                    topics = self._generate_xhs_topics(date)
                else:
                    topics = self._generate_weibo_topics(date)
                self.history_data[platform].append({
                    "date": date,
                    "topics": topics[:10]
                })

    def _generate_note_id(self, title: str, platform: str) -> str:
        """生成模拟的内容ID"""
        raw = f"{platform}_{title}_{datetime.now().timestamp()}"
        return hashlib.md5(raw.encode()).hexdigest()[:12].upper()

    @staticmethod
    def _fmt(n):
        """格式化数字为可读形式"""
        if n >= 100000000: return f"{n/100000000:.1f}亿"
        if n >= 10000: return f"{n/10000:.1f}w"
        return str(n)

    def _calculate_hot_score(self, likes: int, comments: int, collects: int, shares: int, reposts: int = 0) -> float:
        """计算综合热度分数（不同平台权重不同）"""
        return round(likes * 1.0 + comments * 5.0 + collects * 3.0 + shares * 8.0 + reposts * 4.0, 1)

    # ==================== 抖音数据生成 ====================
    def _generate_douyin_topics(self, date_str: str = None) -> List[Dict]:
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        topics = []
        all_items = []
        for category, keywords in DOUYIN_HOT_KEYWORDS.items():
            for kw in keywords:
                all_items.append((category, kw))

        # 使用独立的 Random 实例，避免多线程/并发请求间随机状态污染
        rng = random.Random(hash(f"douyin_{date_str}") % (2**32))
        selected = rng.sample(all_items, min(50, len(all_items)))

        for rank, (category, keyword) in enumerate(selected, 1):
            creator_name, creator_avatar = rng.choice(DOUYIN_CREATORS)
            base_likes = max(50000 - rank * 800 + rng.randint(-5000, 15000), 1000)
            base_comments = max(base_likes // 50 + rng.randint(-20, 80), 10)
            base_collects = max(base_likes // 30 + rng.randint(-30, 60), 20)
            base_shares = max(base_likes // 40 + rng.randint(-10, 40), 5)

            trend = []
            for h in range(12, 0, -1):
                fluctuation = rng.uniform(0.8, 1.3)
                trend.append({
                    "time": f"-{h}h",
                    "likes": int(base_likes * fluctuation),
                    "comments": int(base_comments * fluctuation),
                    "collects": int(base_collects * fluctuation),
                })

            topic = {
                "rank": rank,
                "title": keyword,
                "category": category,
                "content_id": self._generate_note_id(keyword, "douyin"),
                "platform": "douyin",
                "author": creator_name,
                "author_avatar": creator_avatar,
                "likes": base_likes,
                "comments": base_comments,
                "collects": base_collects,
                "shares": base_shares,
                "hot_score": self._calculate_hot_score(base_likes, base_comments, base_collects, base_shares),
                "trend": "up" if rng.random() > 0.35 else ("down" if rng.random() > 0.5 else "stable"),
                "trend_change": rng.randint(-20, 35),
                "trend_data": trend,
                "play_count": base_likes * rng.randint(8, 15),  # 抖音播放量
                "tags": rng.sample([keyword, category, f"{category}推荐", "抖音"], k=rng.randint(2, 4)),
                "publish_time": f"{date_str} {rng.randint(0,23):02d}:{rng.randint(0,59):02d}",
                "is_video": True,
                "video_duration": f"{rng.randint(15,180)}s",
                "description": self._generate_douyin_description(keyword, category),
                "url": f"https://www.douyin.com/search/{keyword}",
                "url_display": f"douyin.com → {keyword}",
                # 嵌入式预览数据（模拟从平台抓取的真实帖子信息）
                "embed_preview": {
                    "cover_url": f"https://picsum.photos/seed/dy{rank}/720/1280",
                    "author_avatar": f"https://api.dicebear.com/7.x/avataaars?seed={creator_name}",
                    "author_name": creator_name,
                    "author_fans": self._fmt(rng.randint(10000, 5000000)),
                    "platform_verified": rng.random() > 0.3,
                    "preview_text": self._generate_douyin_description(keyword, category)[:80],
                    "video_duration": f"{rng.randint(15,180)}s",
                    "music_label": rng.choice(["原声", "热门BGM", "抖音神曲", "翻唱"]),
                    "location": rng.choice(["北京", "上海", "广州", "深圳", "成都", "杭州", "武汉"]),
                    "hashtag_count": rng.randint(3, 12),
                },
            }
            topics.append(topic)

        topics.sort(key=lambda x: x["hot_score"], reverse=True)
        for i, t in enumerate(topics):
            t["rank"] = i + 1
        return topics

    def _generate_douyin_description(self, keyword: str, category: str) -> str:
        templates = [
            f"家人们！今天这个{keyword}真的绝了！一定要看到最后！",
            f"谁还没看过这个{keyword}？我刷了十遍！",
            f"{keyword}挑战来了！你能坚持几秒？",
            f"沉浸式体验{keyword}，这也太解压了吧！",
            f"关于{keyword}，我有话要说...评论区见！",
            f"这个{keyword}火遍全网不是没有原因的！",
            f"答应我！一定要试试这个{keyword}！不好用你打我！",
            f"全程高能！{keyword}的正确打开方式！",
            f"被问爆了！你们要的{keyword}教程来了！",
            f"这才是{keyword}的天花板！不接受反驳！",
        ]
        return random.choice(templates)

    # ==================== 小红书数据生成 ====================
    def _generate_xhs_topics(self, date_str: str = None) -> List[Dict]:
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        topics = []
        all_items = []
        for category, keywords in XHS_HOT_KEYWORDS.items():
            for kw in keywords:
                all_items.append((category, kw))

        rng = random.Random(hash(f"xhs_{date_str}") % (2**32))
        selected = rng.sample(all_items, min(45, len(all_items)))

        for rank, (category, keyword) in enumerate(selected, 1):
            blogger_name, blogger_avatar = rng.choice(XHS_BLOGGERS)
            base_likes = max(10000 - rank * 150 + rng.randint(-2000, 3000), 500)
            base_comments = max(base_likes // 20 + rng.randint(-10, 30), 5)
            base_collects = max(base_likes // 8 + rng.randint(-20, 50), 10)
            base_shares = max(base_likes // 25 + rng.randint(-5, 15), 2)

            trend = []
            for h in range(12, 0, -1):
                fluctuation = rng.uniform(0.85, 1.25)
                trend.append({
                    "time": f"-{h}h",
                    "likes": int(base_likes * fluctuation),
                    "comments": int(base_comments * fluctuation),
                    "collects": int(base_collects * fluctuation),
                })

            topic = {
                "rank": rank,
                "title": keyword,
                "category": category,
                "note_id": self._generate_note_id(keyword, "xiaohongshu"),
                "platform": "xiaohongshu",
                "author": blogger_name,
                "author_avatar": blogger_avatar,
                "likes": base_likes,
                "comments": base_comments,
                "collects": base_collects,
                "shares": base_shares,
                "hot_score": self._calculate_hot_score(base_likes, base_comments, base_collects, base_shares),
                "trend": "up" if rng.random() > 0.4 else ("down" if rng.random() > 0.5 else "stable"),
                "trend_change": rng.randint(-15, 25),
                "trend_data": trend,
                "tags": rng.sample([keyword, category, f"{category}推荐", "小红书"], k=rng.randint(2, 4)),
                "publish_time": f"{date_str} {rng.randint(0,23):02d}:{rng.randint(0,59):02d}",
                "is_video": rng.random() > 0.7,
                "description": self._generate_xhs_description(keyword, category),
                "url": f"https://www.xiaohongshu.com/search_result?keyword={keyword}&source=web_search_result_notes",
                "url_display": f"xiaohongshu.com → {keyword}",
                # 嵌入式预览数据
                "embed_preview": {
                    "cover_url": f"https://picsum.photos/seed/xhs{rank}/1080/1080",
                    "author_avatar": f"https://api.dicebear.com/7.x/avataaars?seed={blogger_name}",
                    "author_name": blogger_name,
                    "author_fans": self._fmt(rng.randint(5000, 2000000)),
                    "author_following": self._fmt(rng.randint(100, 10000)),
                    "author_notes": rng.choice(["美食博主", "旅行达人", "穿搭博主", "美妆护肤", "健身教练", "数码测评", "职场干货", "生活记录"]),
                    "platform_verified": rng.random() > 0.4,
                    "preview_text": self._generate_xhs_description(keyword, category)[:100],
                    "image_count": rng.randint(3, 9),
                    "product_tag": rng.choice(["好物推荐", "真实体验", "纯分享", "自用", "亲测有效", "无限回购"]),
                    "location": rng.choice(["上海", "北京", "杭州", "成都", "深圳", "广州", "南京"]),
                },
            }
            topics.append(topic)

        topics.sort(key=lambda x: x["hot_score"], reverse=True)
        for i, t in enumerate(topics):
            t["rank"] = i + 1
        return topics

    def _generate_xhs_description(self, keyword: str, category: str) -> str:
        templates = [
            f"姐妹们！今天给大家分享{keyword}，真的绝绝子！",
            f"谁懂啊！{keyword}太好用了吧！强烈安利给大家～",
            f"终于找到了！{keyword}的正确打开方式，亲测有效！",
            f"关于{category}领域的{keyword}，我有话要说...",
            f"干货满满！{keyword}全攻略，建议收藏慢慢看！",
            f"被问爆了！你们要的{keyword}教程来了！",
            f"{keyword}真的可以闭眼入！不踩雷系列～",
            f"新手友好！{keyword}保姆级教程，手把手教你！",
            f"后悔没早点知道！{keyword}改变了我对{category}的认知",
            f"纯分享无广！{keyword}真实体验，供参考～",
        ]
        return random.choice(templates)

    # ==================== 微博数据生成 ====================
    def _generate_weibo_topics(self, date_str: str = None) -> List[Dict]:
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        topics = []
        all_items = []
        for category, keywords in WEIBO_HOT_KEYWORDS.items():
            for kw in keywords:
                all_items.append((category, kw))

        rng = random.Random(hash(f"weibo_{date_str}") % (2**32))
        selected = rng.sample(all_items, min(50, len(all_items)))

        for rank, (category, keyword) in enumerate(selected, 1):
            user_name, user_avatar = rng.choice(WEIBO_USERS)
            base_likes = max(30000 - rank * 400 + rng.randint(-3000, 8000), 800)
            base_comments = max(base_likes // 30 + rng.randint(-15, 50), 8)
            base_reposts = max(base_likes // 15 + rng.randint(-20, 60), 15)  # 微博转发量特殊

            trend = []
            for h in range(12, 0, -1):
                fluctuation = rng.uniform(0.82, 1.28)
                trend.append({
                    "time": f"-{h}h",
                    "likes": int(base_likes * fluctuation),
                    "comments": int(base_comments * fluctuation),
                    "reposts": int(base_reposts * fluctuation),
                })

            # 微博热搜等级
            if rank <= 3:
                hot_level = "爆"
                hot_tag = "热"
            elif rank <= 10:
                hot_level = "沸"
                hot_tag = "热"
            elif rank <= 30:
                hot_level = "热"
                hot_tag = "荐"
            else:
                hot_level = "新"
                hot_tag = "新"

            topic = {
                "rank": rank,
                "title": keyword,
                "category": category,
                "topic_id": self._generate_note_id(keyword, "weibo"),
                "platform": "weibo",
                "author": user_name,
                "author_avatar": user_avatar,
                "likes": base_likes,
                "comments": base_comments,
                "reposts": base_reposts,
                "hot_score": self._calculate_hot_score(base_likes, base_comments, 0, 0, base_reposts),
                "trend": "up" if rng.random() > 0.38 else ("down" if rng.random() > 0.5 else "stable"),
                "trend_change": rng.randint(-18, 30),
                "trend_data": trend,
                "hot_level": hot_level,
                "hot_tag": hot_tag,
                "reading_count": base_likes * rng.randint(20, 50),  # 微博阅读量
                "tags": rng.sample([keyword, category, f"#{keyword}#", "微博热搜"], k=rng.randint(2, 4)),
                "publish_time": f"{date_str} {rng.randint(0,23):02d}:{rng.randint(0,59):02d}",
                "is_video": rng.random() > 0.75,
                "description": self._generate_weibo_description(keyword, category),
                "url": f"https://s.weibo.com/weibo?q={keyword}",
                "url_display": f"weibo.com → {keyword}",
                # 嵌入式预览数据
                "embed_preview": {
                    "cover_url": f"https://picsum.photos/seed/wb{rank}/800/450",
                    "author_avatar": f"https://api.dicebear.com/7.x/avataaars?seed={user_name}",
                    "author_name": user_name,
                    "author_fans": self._fmt(rng.randint(50000, 20000000)),
                    "author_verified": rng.choice(["黄V", "蓝V", "橙V"]),
                    "author_is_vip": rng.random() > 0.5,
                    "preview_text": self._generate_weibo_description(keyword, category)[:120],
                    "repost_source": rng.choice(["@央视新闻", "@人民日报", "@新浪娱乐", "@微博热点", "@搞笑日和"]),
                    "hashtag": f"#{keyword}",
                    "device": rng.choice(["来自 iPhone 16 Pro Max", "来自 HUAWEI Mate 70", "来自 Xiaomi 15", "来自 OPPO Find X8"]),
                },
            }
            topics.append(topic)

        topics.sort(key=lambda x: x["hot_score"], reverse=True)
        for i, t in enumerate(topics):
            t["rank"] = i + 1
            # 重新计算热搜等级
            if t["rank"] <= 3:
                t["hot_level"], t["hot_tag"] = "爆", "热"
            elif t["rank"] <= 10:
                t["hot_level"], t["hot_tag"] = "沸", "热"
            elif t["rank"] <= 30:
                t["hot_level"], t["hot_tag"] = "热", "荐"
            else:
                t["hot_level"], t["hot_tag"] = "新", "新"
        return topics

    def _generate_weibo_description(self, keyword: str, category: str) -> str:
        templates = [
            f"【{category}】{keyword}最新进展，持续关注中...",
            f"##{keyword}# 话题阅读量破亿！大家怎么看？",
            f"刚刚！{keyword}又有新消息了，速看！",
            f"关于{keyword}，官方回应来了！",
            f"热搜第一！{keyword}引发全网讨论",
            f"深度解析：{keyword}背后的真相",
            f"重磅！{keyword}迎来重大转折",
            f"网友炸锅了！{keyword}冲上热搜",
            f"紧急通知！{keyword}相关情况说明",
            f"独家| {keyword}内幕曝光，细节惊人",
        ]
        return random.choice(templates)

    # ==================== 公共接口方法 ====================

    def get_platform_topics(self, platform: str = "all", category: str = "全部", limit: int = 50, force_refresh: bool = False) -> Dict:
        """
        获取平台热点话题
        :param platform: 平台 (douyin/xiaohongshu/weibo/all)
        :param category: 分类筛选
        :param limit: 返回数量限制
        :param force_refresh: 是否强制刷新缓存
        """
        cache_key = f"topics_{platform}_{category}_{limit}"

        with self._lock:
            if not force_refresh and cache_key in self.cache:
                cached_time = self.cache_time.get(cache_key)
                if cached_time and datetime.now() - cached_time < self.cache_duration:
                    return self.cache[cache_key]

            result_data = {}
            platforms_to_fetch = [platform] if platform != "all" else list(PLATFORMS.keys())

            for pf in platforms_to_fetch:
                if pf == "douyin":
                    all_topics = self._generate_douyin_topics()
                elif pf == "xiaohongshu":
                    all_topics = self._generate_xhs_topics()
                else:
                    all_topics = self._generate_weibo_topics()

                if category and category != "全部":
                    all_topics = [t for t in all_topics if t["category"] == category]

                result_data[pf] = {
                    "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "total": len(all_topics),
                    "topics": all_topics[:limit],
                }

            # 如果是单平台请求，直接返回该平台数据
            if platform != "all":
                result = result_data[platform]
                result["categories"] = list(DOUYIN_HOT_KEYWORDS.keys()) if platform == "douyin" else \
                                       list(XHS_HOT_KEYWORDS.keys()) if platform == "xiaohongshu" else \
                                       list(WEIBO_HOT_KEYWORDS.keys())
            else:
                # 全平台汇总 - 使用加权交叉排名算法
                # 每个平台内部排序后，按比例交错混合，确保三平台均匀展示
                all_platform_topics = []
                platform_quota = {
                    "douyin": 0.40,   # 抖音占40%
                    "xiaohongshu": 0.35,  # 小红书占35%
                    "weibo": 0.25,     # 微博占25%
                }
                take_count = {
                    "douyin": max(8, int(limit * platform_quota["douyin"])),
                    "xiaohongshu": max(7, int(limit * platform_quota["xiaohongshu"])),
                    "weibo": max(5, int(limit * platform_quota["weibo"])),
                }

                for pf, data in result_data.items():
                    pf_topics = sorted(data["topics"], key=lambda x: x["hot_score"], reverse=True)
                    selected = pf_topics[:take_count[pf]]
                    for t in selected:
                        t["cross_rank"] = len(all_platform_topics) + 1
                        all_platform_topics.append(t)

                # 最终按 cross_rank 排序输出
                all_platform_topics.sort(key=lambda x: x["cross_rank"])

                all_categories = set()
                for pf in platforms_to_fetch:
                    if pf == "douyin":
                        all_categories.update(DOUYIN_HOT_KEYWORDS.keys())
                    elif pf == "xiaohongshu":
                        all_categories.update(XHS_HOT_KEYWORDS.keys())
                    else:
                        all_categories.update(WEIBO_HOT_KEYWORDS.keys())

                result = {
                    "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "total": len(all_platform_topics),
                    "categories": sorted(list(all_categories)),
                    "platforms_data": result_data,
                    "topics": all_platform_topics[:limit],
                }

            self.cache[cache_key] = result
            self.cache_time[cache_key] = datetime.now()
            return result

    def get_topic_detail(self, content_id: str, platform: str = None) -> Optional[Dict]:
        """获取单个内容详情"""
        # 在所有平台中搜索
        search_platforms = [platform] if platform else list(PLATFORMS.keys())
        for pf in search_platforms:
            data = self.get_platform_topics(platform=pf, limit=200)
            for topic in data.get("topics", []):
                tid = topic.get("content_id") or topic.get("note_id") or topic.get("topic_id")
                if tid == content_id:
                    detail = dict(topic)
                    detail.update({
                        "related_topics": random.sample(
                            [t for t in data["topics"] if (t.get("content_id") or t.get("note_id") or t.get("topic_id")) != content_id],
                            min(5, len(data["topics"]) - 1)
                        ),
                        "comment_preview": [
                            {"user": f"用户{i}", "avatar": ["😊", "🥰", "😍", "🤩", "😎"][i % 5],
                             "content": random.choice([
                                 "太有用了！收藏了！", "已点赞+收藏", "求更多这样的内容！",
                                 "终于找到我需要的了！", "博主太厉害了吧！", "马上去试试！",
                                 "这个真的绝绝子！", "感谢分享！", "已关注期待更新～",
                                 "亲测有效！安利给所有人！", "宝藏博主！",
                                 "转发到朋友圈了", "已截图保存", "学到了学到了！",
                             ]), "likes": random.randint(10, 500)}
                            for i in range(random.randint(5, 10))
                        ]
                    })
                    return detail
        return None

    def get_trend_analysis(self, platform: str = "all", days: int = 7) -> Dict:
        """获取趋势分析数据"""
        recent_history = {}
        platforms_to_analyze = [platform] if platform != "all" else list(PLATFORMS.keys())

        for pf in platforms_to_analyze:
            recent_history[pf] = self.history_data[pf][-days:] if self.history_data[pf] else []

        category_trends = {}

        for pf in platforms_to_analyze:
            keywords_map = DOUYIN_HOT_KEYWORDS if pf == "douyin" else \
                          XHS_HOT_KEYWORDS if pf == "xiaohongshu" else \
                          WEIBO_HOT_KEYWORDS

            for cat in keywords_map:
                scores = []
                for day_data in recent_history.get(pf, []):
                    cat_topics = [t for t in day_data["topics"] if t["category"] == cat]
                    if cat_topics:
                        avg_score = sum(t["hot_score"] for t in cat_topics) / len(cat_topics)
                        scores.append(avg_score)
                    else:
                        scores.append(0)

                key = f"{pf}_{cat}"
                if scores:
                    category_trends[key] = {
                        "platform": pf,
                        "category": cat,
                        "scores": scores,
                        "trend": "up" if scores[-1] > scores[0] else ("down" if scores[-1] < scores[0] else "stable"),
                        "change_percent": round((scores[-1] - scores[0]) / max(scores[0], 1) * 100, 1) if scores[0] > 0 else 0
                    }

        dates = []
        if recent_history:
            for pf_key, hist in recent_history.items():
                if hist:
                    dates = [d["date"] for d in hist]
                    break

        sorted_by_change = sorted(category_trends.items(), key=lambda x: x[1]["change_percent"], reverse=True)

        return {
            "period": f"近{days}天",
            "platform": platform,
            "dates": dates,
            "category_trends": category_trends,
            "rising_categories": sorted_by_change[:8] if sorted_by_change else [],
            "falling_categories": sorted_by_change[-8:] if sorted_by_change else [],
        }

    def search_topics(self, keyword: str, platform: str = "all", limit: int = 20) -> Dict:
        """搜索热点话题 - 基于已缓存的热点数据搜索，避免重复生成不一致的数据"""
        results = []
        platforms_to_search = [platform] if platform != "all" else list(PLATFORMS.keys())
        keyword_lower = keyword.lower()

        for pf in platforms_to_search:
            # 使用较大的 limit 确保有足够多的数据可搜索，同时复用缓存
            data = self.get_platform_topics(platform=pf, category="全部", limit=200)

            topics = data.get("topics", [])
            if not topics:
                continue

            # 精确匹配：标题/分类/标签中包含关键词
            for topic in topics:
                title = str(topic.get("title", ""))
                category = str(topic.get("category", ""))
                tags = topic.get("tags", [])

                if (keyword_lower in title.lower() or
                    keyword_lower in category.lower() or
                    any(keyword_lower in str(tag).lower() for tag in tags)):
                    results.append(topic)

            # 模糊匹配补充：当精确结果太少时，按字符重叠度推荐相关内容
            if len(results) < 5:
                seen_ids = set()
                for r in results:
                    tid = r.get("content_id") or r.get("note_id") or r.get("topic_id")
                    if tid: seen_ids.add(tid)

                for topic in topics:
                    tid = topic.get("content_id") or topic.get("note_id") or topic.get("topic_id")
                    if tid and tid in seen_ids:
                        continue
                    title_str = str(topic.get("title", ""))
                    # 计算关键词字符在标题中的出现比例
                    relevance = sum(1 for ch in keyword_lower if ch in title_str.lower())
                    min_threshold = max(len(keyword_lower) * 0.3, 1)
                    if relevance >= min_threshold:
                        results.append(topic)
                        if tid: seen_ids.add(tid)

        results.sort(key=lambda x: x.get("hot_score", 0), reverse=True)

        return {
            "keyword": keyword,
            "total": len(results),
            "results": results[:limit]
        }

    def get_realtime_stats(self, platform: str = "all") -> Dict:
        """获取实时统计数据"""
        stats_result = {}
        platforms_to_stat = [platform] if platform != "all" else list(PLATFORMS.keys())

        total_all = {"likes": 0, "comments": 0, "collects": 0, "shares": 0, "reposts": 0, "topics": 0}

        for pf in platforms_to_stat:
            data = self.get_platform_topics(platform=pf, limit=200)
            topics = data.get("topics", [])

            total_likes = sum(t["likes"] for t in topics)
            total_comments = sum(t["comments"] for t in topics)
            total_collects = sum(t.get("collects", 0) for t in topics)
            total_shares = sum(t.get("shares", 0) for t in topics)
            total_reposts = sum(t.get("reposts", 0) for t in topics)

            trending_up = [t for t in topics if t["trend"] == "up"]

            stats_result[pf] = {
                "update_time": data.get("update_time", ""),
                "total_topics": len(topics),
                "total_interactions": {
                    "likes": total_likes,
                    "comments": total_comments,
                    "collects": total_collects,
                    "shares": total_shares,
                    "reposts": total_reposts,
                },
                "trending_summary": {
                    "rising_count": len(trending_up),
                    "fastest_rising": sorted(trending_up, key=lambda x: x["trend_change"], reverse=True)[:5],
                }
            }

            total_all["likes"] += total_likes
            total_all["comments"] += total_comments
            total_all["collects"] += total_collects
            total_all["shares"] += total_shares
            total_all["reposts"] += total_reposts
            total_all["topics"] += len(topics)

        # 汇总统计
        all_trending = []
        for pf, stat in stats_result.items():
            all_trending.extend(stat["trending_summary"]["fastest_rising"])

        return {
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "platform": platform,
            "platform_stats": stats_result,
            "total_summary": {
                "total_topics": total_all["topics"],
                "total_interactions": total_all,
                "rising_count": len(all_trending),
                "fastest_rising_cross_platform": sorted(all_trending, key=lambda x: x["trend_change"], reverse=True)[:10],
            }
        }

    def get_hot_keywords_for_content_generation(self, platform: str = "all", category: str = None, limit: int = 20) -> Dict:
        """
        获取用于内容生成的热门关键词
        结合当前热点趋势，返回适合做内容借势的关键词
        """
        data = self.get_platform_topics(platform=platform, limit=100)
        topics = data.get("topics", [])

        # 筛选条件：上升趋势 + 高互动
        rising_hot = [t for t in topics if t["trend"] == "up" and t["trend_change"] > 5]
        rising_hot.sort(key=lambda x: x["hot_score"], reverse=True)

        if category:
            rising_hot = [t for t in rising_hot if t["category"] == category]

        # 按分类聚合
        by_category = {}
        for t in rising_hot[:limit]:
            cat = t["category"]
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append({
                "keyword": t["title"],
                "hot_score": t["hot_score"],
                "trend_change": t["trend_change"],
                "platform": t["platform"],
                "likes": t["likes"],
                "category": cat,
            })

        return {
            "rising_keywords": rising_hot[:limit],
            "by_category": by_category,
            "top_keywords": [
                {"keyword": t["title"], "platform": t["platform"], "category": t["category"],
                 "hot_score": t["hot_score"], "likes": t["likes"]}
                for t in rising_hot[:15]
            ],
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }


# 全局单例
collector_instance = MultiPlatformDataCollector()


def get_collector() -> MultiPlatformDataCollector:
    """获取数据采集器单例"""
    return collector_instance

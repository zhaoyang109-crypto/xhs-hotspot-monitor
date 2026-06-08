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

# ==================== 抖音热门关键词池（升级版：更具体/有爆款潜力） ====================
DOUYIN_HOT_KEYWORDS = {
    "音乐舞蹈": [
        "2025最火卡点BGM合集", "零基础手势舞30秒学会", "变装前后反差感炸裂", "这首歌一响全场DNA动了", "街舞battle神仙打架现场",
        "古风舞《只此青绿》翻跳挑战", "拉丁舞初学者也能跳出高级感", "广场舞大妈教年轻人跳舞", "Kpop随机舞蹈挑战全程高能", "用身体打出节奏感太绝了",
        "芭蕾舞者下班后的真实状态", "民族舞惊艳外国网友", "爵士舞卡点精准到毫秒", "DJ混音版《科目三》火遍全球", "唱歌翻唱被原唱本人点赞了",
    ],
    "影视娱乐": [
        "《狂飙》同款西装穿搭解析", "综艺名场面笑到肚子疼", "电影解说3分钟看完一部片", "明星生图vs精修差距有多大", "短剧逆袭爽文越看越上头",
        "动漫新番2025必追清单", "演唱会抢票攻略亲测有效", "红毯造型谁赢了谁输了", "演员演技炸裂瞬间混剪", "幕后花絮比正片还精彩",
        "票房预测又被打脸了", "追星日常|终于见到本人了", "导演访谈揭露行业内幕", "影评吐槽|这钱花得太冤了", "剧集推荐|熬夜也要追完的神作",
    ],
    "生活记录": [
        "独居女生的精致一天vlog", "情侣同居100天真实记录", "萌娃第一次叫妈妈感动哭了", "宠物趁主人不在家干坏事", "打工人下班后的治愈时刻",
        "农村生活|自给自足的日子有多爽", "考研上岸后我哭了一整晚", "健身打卡第90天身材变化惊人", "减肥日记|从140斤到98斤我做了什么", "宿舍改造|50块让出租屋变身ins风",
        "旅行vlog|一个人去大理流浪7天", "开箱测评|拼多多9.9包邮能买啥", "美食制作|复刻海底捞秘制底料", "打工日常|00后在职场有多勇", "周末宅家24小时都在干什么",
    ],
    "知识科普": [
        "冷知识|为什么蚊子总咬你", "历史故事|秦始皇其实没统一文字", "科学实验|在家就能做的物理魔法", "法律常识|租房遇到黑中介怎么办", "医学健康|每天一个养生小技巧",
        "心理学知识|为什么你总是拖延", "财经知识|普通人如何存下第一个10万", "编程教程|7天从零做出一个网站", "语言学习|英语口语速成秘诀", "技能教学|手机摄影拍出大片感",
        "读书分享|这5本书改变了我的人生观", "思维提升|富人思维和穷人思维的区别", "效率工具|这10个APP让你的效率翻倍", "学习方法|我是怎么考上清华的", "职业规划|35岁之前必须想清楚的3件事",
    ],
    "美食探店": [
        "网红餐厅排队3小时值不值", "路边摊10块钱吃饱的快乐", "自制甜品|零失败芒果千层", "夜宵测评|凌晨2点的烧烤摊有多野", "减脂餐好吃不胖的秘密配方",
        "咖啡拉花新手第一天就成功", "烘焙教程|手撕面包松软到离谱", "零食测评|网红零食避坑指南", "火锅攻略|老饕才知道的隐藏吃法", "日料推荐|人均80吃到扶墙出",
        "西餐制作|在家做出米其林水准", "地方特色|每个省都有一种灵魂美食", "饮品特调|便利店调酒火了", "野餐攻略|春日出游必备美食清单", "早餐打卡|一周不重样的快手早餐",
    ],
    "时尚穿搭": [
        "梨形身材这样穿直接瘦10斤", "平价穿搭|1688同款只要几十块", "约会穿搭|直男看了都说好看", "通勤穿搭|职场新人第一套战袍", "学生党穿搭|生活费800也能穿出质感",
        "复古穿搭|90年代港风回潮", "韩系穿搭|首尔街头路人抓拍灵感", "日系穿搭|森系女孩的衣橱秘密", "法式风格|毫不费力的优雅感", "鞋控分享|这双鞋我能穿一辈子",
        "包包种草|小众品牌不撞款", "首饰搭配|叠戴才是高级感的精髓", "美甲款式|2025春夏流行色提前看", "发型教程|根据脸型选发型准没错", "换季穿搭|春秋过渡期怎么穿不尴尬",
    ],
    "游戏电竞": [
        "王者荣耀|国服最强操作集锦", "和平精英|1V4丝血反杀全过程", "原神攻略|0氪玩家也能满星深渊", "蛋仔派对|搞笑bug合集笑喷了", "Steam游戏|2025必玩大作TOP10",
        "Switch游戏|马里奥新作评测", "独立游戏|一个人做出的神作", "电竞比赛|决赛第五局窒息操作", "游戏剧情|这个结局我看哭了", "开箱视频|限量版手办到底值多少钱",
        "游戏MOD|玩家自制内容比官方还好玩", "游戏直播|主播高光时刻混剪", "游戏周边|官方周边vs山寨对比", "怀旧游戏|小时候玩的经典现在什么样", "手游推荐|近期上线的黑马游戏",
    ],
    "搞笑段子": [
        "沙雕视频|笑到邻居敲门投诉", "反转剧情|猜不到结局系列", "配音秀|用方言配音笑翻全网", "模仿秀|明星说话方式太像了吧", "整蛊视频|男朋友被整哭了",
        "萌宠搞笑|狗子趁主人不在家开派对", "宝宝搞笑|人类幼崽能有多离谱", "情侣互怼|日常互损笑死个人", "同事趣事|公司群里的社死瞬间", "家庭搞笑|过年回家亲戚的灵魂拷问",
        "方言搞笑|各地方言说同一句话", "情景喜剧|办公室里的戏精同事", "恶搞视频|恶搞朋友结果自己先笑了", "反应视频|第一次看这些是什么体验", "挑战失败|flag立得太早被打脸",
    ]
}

# ==================== 小红书热门关键词池（升级版：更具种草力/情绪价值） ====================
XHS_HOT_KEYWORDS = {
    "美食": [
        "减脂餐|一周掉5斤不挨饿的食谱", "自制奶茶|比喜茶好喝还健康", "空气炸锅|万物皆可炸的神器", "便利店调酒|9.9元调出鸡尾酒", "深夜食堂|一个人的治愈料理",
        "早餐打卡|上班族10分钟搞定", "糖醋排骨|我妈做了20年的配方", "螺蛳粉|臭到邻居报警但真香", "火锅底料|不止能涮肉的N种用法", "低卡甜品|减脂期也能放心吃的解馋神器",
        "韩式拌饭|韩料店同款酱汁配方", "日式咖喱|懒人福音电饭煲一键完成", "家庭烘焙|新手零失败的戚风蛋糕", "网红零食测评|哪些值得无限回购", "夏日饮品|冰镇水果茶好喝到飞起",
    ],
    "旅行": [
        "小众旅行地|人少景美还没商业化", "周末去哪儿|上海周边一日游攻略", "Citywalk|北京胡同漫步路线指南", "古镇攻略|不是乌镇！这座古镇免费还美哭",
        "海边日落|国内最美日落观赏地盘点", "露营装备|新手入门全套清单", "穷游攻略|5000块环游中国是真的吗", "签证攻略|说走就走免签国家汇总", "酒店测评|300块和3000块的酒店差在哪",
        "自驾游路线|川西小环线自驾全记录", "出国自由行|第一次出国必看的保姆级攻略", "避暑胜地|夏天只有20度的清凉秘境", "赏花地图|2025春季赏花时间表", "温泉推荐|私汤民宿泡汤指南",
    ],
    "时尚": [
        "夏季穿搭|微胖女生显瘦穿搭公式", "平价好物|淘宝均价30块的宝藏店铺", "小众品牌|穿出去绝对不会撞款", "复古风|中古vintage淘货经验分享", "极简穿搭|胶囊衣橱打造指南",
        "配色公式|穿衣配色小白也能学会", "鞋控日常|今年最值得入手的5双鞋", "包包分享|千元以内质感包包推荐", "首饰叠戴|廉价饰品戴出高级感", "OOTD|今日穿搭记录第365天",
        "通勤穿搭|职场新人第一套战袍", "约会穿搭|直男看了都说好看", "显瘦穿搭|梨形身材救星来了", "学生党穿搭|生活费800也能穿出质感", "法式风格|毫不费力的优雅感",
    ],
    "美妆": [
        "底妆教程|混油皮持妆一整天不脱妆", "眼妆分享|肿眼泡消肿放大术", "口红试色|2025春夏最火的5支口红", "护肤步骤|精简护肤才是王道", "祛痘方法|亲测有效的一周消痘法",
        "防晒测评|热门防晒真实使用感受", "平价彩妆|学生党闭眼入的彩妆清单", "化妆刷用法|新手一看就会的上妆手法", "素颜霜|伪素颜神器还是智商税", "定妆喷雾|让妆容焊在脸上的秘密",
        "修容教程|五官立体感的保姆级教学", "染发推荐|2025最显白的发色合集", "面膜测评|网红面膜到底哪些好用", "抗老精华|20岁+就要开始抗老了", "国货美妆|这些国货真的崛起了",
    ],
    "健身": [
        "瘦腿训练|两周告别大象腿", "马甲线养成|居家版核心训练", "居家健身|一张瑜伽垫就能练全身", "拉伸放松|运动后必做的拉伸动作", "增肌计划|瘦子增肌饮食+训练",
        "跑步打卡|从跑不了1公里到半马", "瑜伽入门|零基础柔韧性提升计划", "HIIT训练|20分钟燃脂500大卡", "体态矫正|圆肩驼背改善指南", "减肥食谱|月瘦8斤的吃法",
        "核心训练|平板支撑进阶挑战", "臀腿训练|蜜桃臀养成计划", "跳绳燃脂|每天15分钟暴汗", "健身房攻略|新手第一次去健身房指南", "运动补剂|健身补剂避坑指南",
    ],
    "家居": [
        "租房改造|月租2000住出5000的感觉", "收纳整理|断舍离后我家大了10平米", "卧室布置|ins风卧室改造全过程", "厨房神器|让下厨效率翻倍的好物", "绿植养护|养不死植物清单",
        "宜家好物|宜家最值得买的10件单品", "软装搭配|低成本软装改造技巧", "智能家居|全屋智能改造经验分享", "阳台改造|把阳台变成小花园", "书桌布置|高效学习工作区打造",
        "卫生间收纳|小卫生间收纳最大化", "客厅灵感|极简风客厅设计参考", "窗帘选择|选对窗帘房间颜值翻倍", "灯具推荐|氛围感灯光搭配指南", "地毯选购|地毯材质和尺寸怎么选",
    ],
    "数码": [
        "手机推荐|2025年各价位手机选购指南", "电脑配置|程序员推荐的高性价比配置", "耳机测评|降噪耳机横评对比", "相机选购|vlog相机怎么选不踩雷", "APP推荐|这10个APP改变了我的生活",
        "桌面搭建|极简桌面搭建灵感", "键盘鼠标|机械键盘入门选购指南", "平板对比|iPad vs Android平板怎么选", "智能手表|智能手表到底有没有必要", "充电头推荐|氮化镓充电头选购指南",
        "手机壳推荐|好看又实用的手机壳", "数据线选购|快充数据线避坑指南", "显示器推荐|办公显示器选购要点", "路由器选购|全屋WiFi覆盖方案", "摄影配件|手机摄影必备配件",
    ],
    "职场": [
        "面试技巧|HR透露的面试加分项", "简历模板|让人眼前一亮的简历写法", "职场沟通|高情商沟通话术大全", "升职加薪|谈涨薪的正确姿势", "副业赚钱|上班族靠谱副业盘点",
        "办公软件技巧|Excel函数效率翻倍", "时间管理|番茄工作法实践心得", "远程办公|在家办公如何保持高效", "转行经验|30岁转行完全来得及", "谈薪技巧|面试时如何谈薪资",
        "PPT制作|PPT排版设计速成指南", "Excel技巧|数据透视表从入门到精通", "职场穿搭|不同场合的穿衣法则", "同事关系|职场人际关系处理之道", "工作复盘|周报月报怎么写才出彩",
    ],
    "情感": [
        "恋爱技巧|让男生越来越上头的方法", "挽回前任|分手后复合的真实案例", "相亲经历|奇葩相亲对象大盘点", "异地恋|3年异地恋修成正果的经验", "分手疗愈|走出失恋的30天计划",
        "脱单攻略|扩大社交圈的有效方法", "星座配对|12星座最佳配对排行榜", "恋爱心理学|男女思维差异解读", "婚姻经营|结婚5年依然甜蜜的秘诀", "单身生活|一个人也可以过得很精彩",
        "暧昧期|如何判断对方喜不喜欢你", "表白方式|成功率最高的表白策略", "吵架处理|情侣吵架后如何快速和好", "信任危机|伴侣出轨后的处理方式", "感情成长|好的爱情让你成为更好的人",
    ]
}

# ==================== 微博热搜关键词池（升级版：更具话题性/讨论度） ====================
WEIBO_HOT_KEYWORDS = {
    "社会热点": [
        "最新民生政策解读|这些变化与你息息相关", "教育改革|2025年中考新规来了", "医疗健康|医保报销范围又扩大了", "房价走势|一线城市房价最新动态", "就业形势|2025春招数据出炉",
        "社会保障|养老金上调方案公布", "交通出行|新能源车牌新政引热议", "环境保护|碳中和目标进展如何", "食品安全|最新抽检结果曝光", "网络安全|个人信息保护法实施效果",
        "法律法规|新修订法律要点速览", "社会治安|反诈APP又立功了", "公共服务|办事流程再简化", "城市规划|未来5年城市发展方向", "乡村振兴|农村电商助力农民增收",
    ],
    "娱乐八卦": [
        "明星动态|某顶流被曝隐婚生子", "综艺热播|这档节目收视率破3了", "新剧上映|开播即霸榜的神剧来了", "演唱会|门票秒罄的黄牛有多疯狂", "颁奖典礼|今年最大赢家是谁",
        "绯闻恋情|官宣CP粉丝炸锅了", "粉丝撕逼|两家粉圈大战始末", "艺人塌房|又一位明星人设崩塌", "影视口碑|豆瓣评分9.0的良心之作", "综艺名场面|这段视频播放量破亿",
        "明星穿搭|红毯造型谁赢了", "偶像练习生|新一季练习生颜值天花板", "选秀节目|出道位预测引发热议", "真人秀|明星私下真实性格暴露", "脱口秀|段子手爆笑金句合集",
    ],
    "体育赛事": [
        "NBA赛事|湖人vs勇士G7天王山", "足球联赛|欧冠决赛前瞻分析", "网球公开赛|郑钦文晋级半决赛", "F1赛车|维斯塔潘夺冠创纪录", "奥运会|2028洛杉矶新增项目公布",
        "CBA比赛|广东队豪取10连胜", "乒乓球|国乒包揽全部金牌", "羽毛球|苏迪曼杯中国队卫冕", "电竞比赛|EDG夺冠全网沸腾", "马拉松|北马破3人数创新高",
        "世界杯|亚洲区预选赛最新战况", "欧洲杯|24强名单全部出炉", "NBA季后赛|黑八奇迹能否上演", "中超联赛|归化球员表现如何", "亚运会|中国代表团金牌数预测",
    ],
    "科技数码": [
        "新品发布|苹果WWDC25看点汇总", "AI技术|GPT-5能力再次突破", "芯片突破|国产7nm芯片量产成功", "新能源车|小米汽车交付量破万", "手机评测|安卓机皇对决iPhone",
        "电脑硬件|RTX5090性能实测", "软件更新|Windows12界面大改版", "互联网大厂|新一轮裁员潮来袭", "创业公司|AI赛道融资破纪录", "科技政策|算力基础设施建设规划",
        "元宇宙|Apple Vision Pro 2曝光", "区块链|Web3.0应用落地案例", "量子计算|中国量子计算机新突破", "6G通信|6G标准制定进展", "卫星互联网|星链国内替代方案",
    ],
    "财经商业": [
        "股市行情|A股站上4000点", "基金理财|债基收益跑赢股基", "房价涨跌|二手房成交量连续下跌", "油价调整|今晚油价迎来大幅下调", "汇率变动|人民币汇率重回7以内",
        "企业财报|阿里腾讯财报超预期", "IPO上市|今年最大规模IPO来了", "并购重组|行业整合加速进行中", "行业分析|AI产业链投资机会", "经济数据|一季度GDP增长超预期",
        "消费趋势|年轻人消费降级还是升级", "外贸出口|跨境电商新机遇", "内需刺激|以旧换新政策细则出台", "数字经济|数据要素入表指南", "碳中和|ESG投资成主流",
    ],
    "国际新闻": [
        "国际关系|中美高层会晤成果解读", "地缘政治|中东局势最新走向", "外交动态|王毅外长出访东南亚", "国际贸易|关税政策调整影响分析", "全球气候|COP30大会关键议题",
        "疫情动态|新型变异株全球传播情况", "大选结果|韩国政局变天震动东亚", "国际组织|联合国改革方案提出", "跨国合作|一带一路十周年成果展", "文化交流|中国文化出海爆款案例",
        "战争冲突|俄乌局势最新进展", "制裁措施|新一轮科技制裁清单", "外交访问|法国总统访华达成协议", "国际峰会|G20峰会联合声明发布", "人道主义|全球难民危机加剧",
    ],
    "文娱热点": [
        "热播剧|《繁花》之后最期待的剧", "电影票房|春节档票房破100亿", "音乐榜单|周杰伦新歌霸榜", "网红事件|头部主播翻车始末", "直播带货|李佳琦直播间GMV创新高",
        "短视频平台|抖音日活突破8亿", "游戏热度|《黑神话：悟空》DLC上线", "动漫新作|《鬼灭之刃》最终季定档", "图书畅销|董宇辉推荐书单卖断货", "艺术展览|故宫特展一票难求",
        "综艺节目|《歌手2025》歌王之争", "纪录片|《舌尖上的中国4》开播", "相声小品|德云社跨年专场", "话剧演出|人艺新版《茶馆》开票", "音乐节|草莓音乐节阵容公布",
    ],
    "生活百科": [
        "健康养生|中医推荐的四季养生法", "育儿经验|0-3岁宝宝发育里程碑", "美食菜谱|年夜饭硬菜大全", "旅行攻略|免签国家旅游路线推荐", "装修设计|2025年装修风格趋势",
        "穿搭指南|不同场合的穿衣法则", "美容护肤|换季护肤注意事项", "健身方法|办公室拉伸动作合集", "心理疏导|缓解焦虑的5个方法", "法律咨询|租房合同避坑指南",
        "汽车保养|春季用车保养全攻略", "宠物养护|猫咪常见病预防指南", "数码使用|手机省电技巧汇总", "理财建议|月薪5000如何存下钱", "学习技巧|高效记忆法训练",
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

    def get_hot_keywords_for_content_generation(self, platform: str = "all", category: str = None, limit: int = 20, force_refresh: bool = False) -> Dict:
        """
        获取用于内容生成的热门关键词
        结合当前热点趋势，返回适合做内容借势的关键词
        """
        data = self.get_platform_topics(platform=platform, limit=100, force_refresh=force_refresh)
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

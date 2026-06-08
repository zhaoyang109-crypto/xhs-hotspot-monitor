/**
 * 全网热点监测与智能内容生成平台 - 前端主逻辑
 * Multi-Platform Hotspot Monitor & AI Content Generator
 */

// ==================== 全局配置 ====================
const CONFIG = {
    API_BASE: window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
        ? 'http://localhost:5001'
        : '',
    REFRESH_INTERVAL: 30 * 60 * 1000,
    INITIAL_LOAD: 20,
    LOAD_MORE_STEP: 15,
    MAX_DISPLAY: 100,
};

// 平台配置
const PLATFORM_CONFIG = {
    douyin: { name: "抖音", icon: "🎵", color: "#fe2c55", lightColor: "rgba(254,44,85,0.15)" },
    xiaohongshu: { name: "小红书", icon: "📕", color: "#ff2442", lightColor: "rgba(255,36,66,0.15)" },
    weibo: { name: "微博", icon: "📱", color: "#ff8200", lightColor: "rgba(255,130,0,0.15)" },
    all: { name: "全平台", icon: "🌍", color: "#8b5cf6", lightColor: "rgba(139,92,246,0.15)" },
};

// ==================== 状态管理 ====================
const state = {
    currentPlatform: 'all',
    currentCategory: '全部',
    allTopics: [],
    displayedCount: 0,
    allCategories: [],
    trendChart: null,
    compareChart: null,
    distChart: null,
    detailTrendChart: null,
    isLoading: false,
    currentView: 'monitor',
    generatedContents: [],
    selectedTone: '活泼亲切',
};

// ==================== 工具函数 ====================
function formatNumber(num) {
    if (!num) return '0';
    if (num >= 100000000) return (num / 100000000).toFixed(2) + '亿';
    if (num >= 10000) return (num / 10000).toFixed(1) + 'w';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'k';
    return num.toString();
}

function formatNumberFull(num) {
    if (!num) return '0';
    return num.toLocaleString('zh-CN');
}

function getTrendIcon(trend) {
    if (trend === 'up') return '<i class="fas fa-arrow-trend-up"></i>';
    if (trend === 'down') return '<i class="fas fa-arrow-trend-down"></i>';
    return '<i class="fas fa-minus"></i>';
}

function getRankClass(rank) {
    if (rank === 1) return 'top1';
    if (rank === 2) return 'top2';
    if (rank === 3) return 'top3';
    return 'normal';
}

function getPlatformBadge(platform) {
    const cfg = PLATFORM_CONFIG[platform] || {};
    return `<span class="platform-badge" style="background:${cfg.lightColor};color:${cfg.color}">${cfg.icon} ${cfg.name}</span>`;
}

function getHotLevelBadge(level) {
    const map = { '爆': 'level-bao', '沸': 'level-fei', '热': 'level-re', '新': 'level-xin' };
    return `<span class="hot-level ${map[level] || 'level-xin'}">${level}</span>`;
}

function debounce(fn, delay = 300) {
    let timer;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), delay);
    };
}

// ==================== 视图切换（同一页面内切换） ====================
function switchView(view) {
    state.currentView = view;

    // 更新导航标签
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.view === view);
    });

    // 切换视图显示
    document.getElementById('viewMonitor').style.display = view === 'monitor' ? '' : 'none';
    document.getElementById('viewCreate').style.display = view === 'create' ? '' : 'none';

    // 切换到创作视图时加载热点关键词
    if (view === 'create') {
        loadHotKeywords();
    }
}

// ==================== 内置 Mock 数据（线上无后端时使用） ====================
const MOCK_DATA = {
    '/api/hot': () => ({
        topics: [
            {rank:1, title:"打工人下班后的治愈时刻", hot_score:71338, likes:50692, comments:1076, platform:"douyin", category:"生活记录", trend:"up", trend_change:28, is_video:true, video_duration:"43s", author:"萌宠乐园", author_fans:"69.3w", publish_time:"2026-06-05 05:55", url:"#", tags:["抖音","生活记录"]},
            {rank:2, title:"独立游戏|一个人做出的神作", hot_score:69337, likes:49072, comments:1061, platform:"douyin", category:"游戏电竞", trend:"up", trend_change:6, is_video:true, video_duration:"146s", author:"颜值博主", author_fans:"152.7w", publish_time:"2026-06-05 02:27", url:"#", tags:["独立游戏","游戏电竞"]},
            {rank:3, title:"综艺名场面笑到肚子疼", hot_score:64464, likes:45847, comments:941, platform:"douyin", category:"影视娱乐", trend:"up", trend_change:22, is_video:true, video_duration:"93s", author:"颜值博主", author_fans:"464.7w", publish_time:"2026-06-05 00:37", url:"#", tags:["影视娱乐"]},
            {rank:4, title:"游戏直播|主播高光时刻混剪", hot_score:62817, likes:44782, comments:914, platform:"douyin", category:"游戏电竞", trend:"up", trend_change:34, is_video:true, video_duration:"68s", author:"美食家老王", author_fans:"29.4w", publish_time:"2026-06-05 00:39", url:"#", tags:["游戏电竞"]},
            {rank:5, title:"科学实验|在家就能做的物理魔法", hot_score:60107, likes:42499, comments:891, platform:"douyin", category:"知识科普", trend:"up", trend_change:26, is_video:true, video_duration:"105s", author:"美食家老王", author_fans:"46.1w", publish_time:"2026-06-05 17:07", url:"#", tags:["知识科普"]},
            {rank:6, title:"西餐制作|在家做出米其林水准", hot_score:54761, likes:39054, comments:823, platform:"douyin", category:"美食探店", trend:"up", trend_change:15, is_video:true, video_duration:"120s", author:"美食家老王", author_fans:"38.2w", publish_time:"2026-06-04 22:10", url:"#", tags:["美食探店"]},
            {rank:7, title:"学生党穿搭|生活费800也能穿出质感", hot_score:51435, likes:36225, comments:756, platform:"douyin", category:"时尚穿搭", trend:"up", trend_change:19, is_video:true, video_duration:"88s", author:"穿搭达人小美", author_fans:"85.3w", publish_time:"2026-06-04 20:30", url:"#", tags:["时尚穿搭"]},
            {rank:8, title:"纪录片《舌尖上的中国4》开播", hot_score:50125, likes:34993, comments:1205, platform:"weibo", category:"文娱热点", trend:"up", trend_change:42, is_video:false, author:"央视新闻", author_fans:"1.2亿", publish_time:"2026-06-05 08:00", url:"#", tags:["文娱热点","纪录片"]},
            {rank:9, title:"法律咨询|租房合同避坑指南", hot_score:49823, likes:34690, comments:892, platform:"weibo", category:"生活百科", trend:"up", trend_change:12, is_video:false, author:"法律博主老张", author_fans:"230w", publish_time:"2026-06-04 15:20", url:"#", tags:["生活百科","法律"]},
            {rank:10, title:"房价涨跌|二手房成交量连续下跌", hot_score:47263, likes:32868, comments:1567, platform:"weibo", category:"财经商业", trend:"down", trend_change:-8, is_video:false, author:"财经观察", author_fans:"560w", publish_time:"2026-06-05 09:00", url:"#", tags:["财经商业","房产"]},
            {rank:11, title:"选秀节目|出道位预测引发热议", hot_score:43485, likes:30111, comments:2340, platform:"weibo", category:"娱乐八卦", trend:"up", trend_change:56, is_video:false, author:"娱乐圈爆料", author_fans:"890w", publish_time:"2026-06-05 10:30", url:"#", tags:["娱乐八卦"]},
            {rank:12, title:"恶搞视频|恶搞朋友结果自己先笑了", hot_score:43101, likes:30541, comments:678, platform:"douyin", category:"搞笑段子", trend:"up", trend_change:31, is_video:true, video_duration:"35s", author:"搞笑日常", author_fans:"125w", publish_time:"2026-06-04 18:45", url:"#", tags:["搞笑段子"]},
            {rank:13, title:"外交动态|王毅外长出访东南亚", hot_score:41631, likes:28978, comments:945, platform:"weibo", category:"国际新闻", trend:"stable", trend_change:2, is_video:false, author:"人民日报", author_fans:"1.5亿", publish_time:"2026-06-05 07:00", url:"#", tags:["国际新闻"]},
            {rank:14, title:"真人秀|明星私下真实性格暴露", hot_score:40447, likes:28056, comments:1890, platform:"weibo", category:"娱乐八卦", trend:"up", trend_change:18, is_video:false, author:"娱乐扒皮", author_fans:"670w", publish_time:"2026-06-04 21:00", url:"#", tags:["娱乐八卦"]},
            {rank:15, title:"汇率变动|人民币汇率重回7以内", hot_score:39472, likes:27448, comments:756, platform:"weibo", category:"财经商业", trend:"up", trend_change:5, is_video:false, author:"金融视界", author_fans:"340w", publish_time:"2026-06-05 11:00", url:"#", tags:["财经商业","汇率"]},
        ]
    }),
    '/api/stats': () => ({
        total_topics: 145, douyin_count: 50, xhs_count: 45, weibo_count: 50,
        avg_hot_score: 52380, top_category: "生活记录",
        update_time: new Date().toLocaleString('zh-CN'),
        platforms: {douyin: {count:50, avg_score:65000, top_keyword:"打工人下班后的治愈时刻"}, xiaohongshu:{count:45,avg_score:52000,top_keyword:"独居女生的精致晚餐"}, weibo:{count:50,avg_score:43000,top_keyword:"纪录片舌尖上的中国4开播"}}
    }),
    '/api/trend': () => ({
        dates: ['05-29','05-30','05-31','06-01','06-02','06-03','06-04'],
        category_trends: {
            'douyin_生活记录':{platform:'douyin',category:'生活记录',scores:[62000,68000,64000,71000,69000,72000,71338],trend:'up',change_percent:15.1},
            'douyin_游戏电竞':{platform:'douyin',category:'游戏电竞',scores:[58000,63000,67000,64000,68000,70000,69337],trend:'up',change_percent:19.5},
            'xiaohongshu_美食探店':{platform:'xiaohongshu',category:'美食探店',scores:[42000,45000,43000,48000,50000,51000,52500],trend:'up',change_percent:25.0},
            'weibo_文娱热点':{platform:'weibo',category:'文娱热点',scores:[38000,40000,42000,45000,48000,49000,50125],trend:'up',change_percent:31.9},
            'weibo_财经商业':{platform:'weibo',category:'财经商业',scores:[40000,42000,41000,45000,46000,48000,47263],trend:'up',change_percent:18.2},
            'douyin_知识科普':{platform:'douyin',category:'知识科普',scores:[50000,52000,54000,56000,58000,59000,60107],trend:'up',change_percent:20.2}
        }
    }),
    '/api/search': () => ({results:[
        {title:"美食制作|复刻海底捞秘制底料",hot_score:77706,platform:"douyin",category:"美食探店"},
        {title:"咖啡拉花新手第一天就成功",hot_score:51200,platform:"xiaohongshu",category:"美食探店"},
        {title:"饮品特调|便利店调酒火了",hot_score:48900,platform:"douyin",category:"美食探店"}
    ]}),
    '/api/hot-keywords': () => ({
        by_category:{"影视娱乐":[{keyword:"综艺名场面笑到肚子疼",hot_score:64464,likes:45847,platform:"douyin",category:"影视娱乐",trend_change:22}],"游戏电竞":[{keyword:"独立游戏|一个人做出的神作",hot_score:69337,likes:49072,platform:"douyin",category:"游戏电竞",trend_change:6}],"生活记录":[{keyword:"打工人下班后的治愈时刻",hot_score:71338,likes:50692,platform:"douyin",category:"生活记录",trend_change:28}],"知识科普":[{keyword:"科学实验|在家就能做的物理魔法",hot_score:60107,likes:42499,platform:"douyin",category:"知识科普",trend_change:26}],"美食探店":[{keyword:"西餐制作|在家做出米其林水准",hot_score:54761,likes:39054,platform:"douyin",category:"美食探店",trend_change:15}],"时尚穿搭":[{keyword:"学生党穿搭|生活费800也能穿出质感",hot_score:51435,likes:36225,platform:"douyin",category:"时尚穿搭",trend_change:19}]},
        rising_keywords:[],
        top_keywords:[
            {keyword:"打工人下班后的治愈时刻",hot_score:71338,likes:50692,platform:"douyin",category:"生活记录"},
            {keyword:"独立游戏|一个人做出的神作",hot_score:69337,likes:49072,platform:"douyin",category:"游戏电竞"},
            {keyword:"综艺名场面笑到肚子疼",hot_score:64464,likes:45847,platform:"douyin",category:"影视娱乐"},
            {keyword:"游戏直播|主播高光时刻混剪",hot_score:62817,likes:44782,platform:"douyin",category:"游戏电竞"},
            {keyword:"科学实验|在家就能做的物理魔法",hot_score:60107,likes:42499,platform:"douyin",category:"知识科普"},
            {keyword:"西餐制作|在家做出米其林水准",hot_score:54761,likes:39054,platform:"douyin",category:"美食探店"},
            {keyword:"学生党穿搭|生活费800也能穿出质感",hot_score:51435,likes:36225,platform:"douyin",category:"时尚穿搭"},
            {keyword:"纪录片|《舌尖上的中国4》开播",hot_score:50125,likes:34993,platform:"weibo",category:"文娱热点"},
            {keyword:"法律咨询|租房合同避坑指南",hot_score:49823,likes:34690,platform:"weibo",category:"生活百科"},
            {keyword:"房价涨跌|二手房成交量连续下跌",hot_score:47263,likes:32868,platform:"weibo",category:"财经商业"},
            {keyword:"选秀节目|出道位预测引发热议",hot_score:43485,likes:30111,platform:"weibo",category:"娱乐八卦"},
            {keyword:"恶搞视频|恶搞朋友结果自己先笑了",hot_score:43101,likes:30541,platform:"douyin",category:"搞笑段子"},
            {keyword:"外交动态|王毅外长出访东南亚",hot_score:41631,likes:28978,platform:"weibo",category:"国际新闻"},
            {keyword:"真人秀|明星私下真实性格暴露",hot_score:40447,likes:28056,platform:"weibo",category:"娱乐八卦"},
            {keyword:"汇率变动|人民币汇率重回7以内",hot_score:39472,likes:27448,platform:"weibo",category:"财经商业"}
        ],
        update_time: new Date().toLocaleString('zh-CN')
    }),
    '/api/generate-content': () => ({
        contents:[
            {platform:"xiaohongshu",title:"小美果园新疆阿克苏苹果汁超乎想象天花板！不接受反驳\ud83d\udd25",content:"\ud83d\ude4c 小美果园新疆阿克苏苹果汁使用报告来啦！\n\n作为一个食品饮料爱好者，我对产品要求还是挺高的。但是这款真的让我眼前一亮\u2728\n\n\ud83c\udf1f 核心亮点：\n\u2022 100%纯天然果汁 0添加无防腐剂\n\u2022 来自新疆阿克苏优质苹果 每一颗精挑细选\n\u2022 原产地直供 新鲜榨取\n\u2022 29.9元超高性价比 入股不亏！\n\n\ud83d\udcb0 价格：29.9-49.9元 \u2013 真的比超市便宜太多\n\ud83e\dd1d 目标人群：25-35岁注重健康的都市白领\n\n真心推荐给大家！越喝越爱上\u2764\ufe0f\n\n#好物推荐 #纯分享 #亲测有效 #无限回购 #新疆阿克苏",tags:["小红书","借势热点"],hot_keyword:"考研上岸后我哭了一整晚"},
            {platform:"douyin",title:"挑战：用小美果园新疆阿克苏苹果汁完成日常使用，结果惊呆所有人！",content:"\ud83c\udf7f 家人们！今天挑战用小美果园新疆阿克苏苹果汁做一日三餐搭配，结果真的被惊艳到了！\n\n\ud83d\udcaa 第一杯早餐搭配：空腹一杯 清爽解腻\n\ud83c\udf74 第二杯午餐搭配：解辣神器 火锅必备\n\ud83c\udf06 第三杯晚餐搭配：健康代餐 零负担\n\n\ud83d\udce6 重点来了！100%纯天然 0添加 新疆阿克苏原产地直供 只要29.9元！！这性价比真的绝了\n\n打工人 学生党 健康党都给我冲！\n\n#小美果园 #苹果汁 #新疆阿克苏 #健康饮品 #平价好物 #美食测评",tags:["抖音","挑战","测评"],hot_keyword:"打工人下班后的治愈时刻"}
        ]
    })
};

// API调用 - 支持后端优先 + Mock降级
function _getMockData(endpoint) {
    for (const key of Object.keys(MOCK_DATA)) {
        if (endpoint.includes(key.replace('/api/', ''))) {
            return MOCK_DATA[key]();
        }
    }
    return null;
}

async function apiFetch(endpoint, params = {}) {
    // 如果没有后端地址，直接返回 mock 数据
    if (!CONFIG.API_BASE) {
        console.log('[Mock]', endpoint, '-> using built-in data');
        return Promise.resolve(_getMockData(endpoint));
    }
    const url = new URL(`${CONFIG.API_BASE}${endpoint}`);
    Object.entries(params).forEach(([k, v]) => url.searchParams.append(k, v));
    try {
        const res = await fetch(url.toString());
        const json = await res.json();
        if (json.code === 0) return json.data;
        throw new Error(json.message || '请求失败');
    } catch (err) {
        console.warn('[API Failed]', endpoint, '-> falling back to mock data');
        return _getMockData(endpoint);
    }
}

async function apiPost(endpoint, body) {
    // 如果没有后端地址，直接返回 mock 数据
    if (!CONFIG.API_BASE) {
        console.log('[Mock POST]', endpoint, '-> using built-in data');
        return Promise.resolve(_getMockData(endpoint));
    }
    try {
        const res = await fetch(`${CONFIG.API_BASE}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const json = await res.json();
        if (json.code === 0) return json.data;
        throw new Error(json.message || '请求失败');
    } catch (err) {
        console.warn('[API POST Failed]', endpoint, '-> falling back to mock data');
        return _getMockData(endpoint);
    }
}

// ==================== 平台切换 ====================
function switchPlatform(platform) {
    state.currentPlatform = platform;
    state.displayedCount = CONFIG.INITIAL_LOAD;

    // 更新UI
    document.querySelectorAll('.plat-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.platform === platform);
    });

    const label = PLATFORM_CONFIG[platform]?.name || '全平台';
    document.getElementById('currentPlatformLabel').textContent = label;

    // 重新加载数据
    loadAllData();
}

// ==================== 统计数据渲染 ====================
async function loadStats() {
    try {
        const data = await apiFetch('/api/stats', { platform: state.currentPlatform });

        // 根据当前平台选择数据源
        let stats;
        if (state.currentPlatform === 'all' && data.total_summary) {
            stats = data.total_summary;
        } else if (data.platform_stats && data.platform_stats[state.currentPlatform]) {
            stats = data.platform_stats[state.currentPlatform];
        } else if (data.total_summary) {
            stats = data.total_summary;
        } else {
            stats = data;
        }

        const interactions = stats.total_interactions || {};

        animateNumber('totalLikes', interactions.likes || 0);
        animateNumber('totalComments', interactions.comments || 0);
        animateNumber('totalCollects', interactions.collects || 0);
        animateNumber('totalTopics', stats.total_topics || 0);
        animateNumber('risingCount', stats.rising_count || data.rising_count || 0);

        // 更新时间
        const updateTime = data.update_time || stats.update_time || '';
        document.getElementById('updateTime').textContent =
            `更新于 ${updateTime.split(' ')[1] || '--:--:--'}`;

        // 渲染飙升榜
        const risingList = stats.fastest_rising ||
                          data.fastest_rising_cross_platform ||
                          [];
        renderRisingList(risingList);

        // 渲染平台对比图
        if (state.currentPlatform === 'all') {
            renderCompareChart(data.platform_stats || {});
        }

    } catch (err) {
        console.error('加载统计数据失败:', err);
    }
}

function animateNumber(elementId, targetValue) {
    const el = document.getElementById(elementId);
    if (!el) return;

    const start = 0;
    const duration = 1200;
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
        const current = Math.floor(start + (targetValue - start) * eased);

        el.textContent = formatNumber(current);

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}

// ==================== 热点榜单渲染 ====================
async function loadHotTopics(refresh = false) {
    if (state.isLoading) return;
    state.isLoading = true;

    try {
        const data = await apiFetch('/api/hot', {
            platform: state.currentPlatform,
            category: state.currentCategory,
            limit: 200,
            refresh: refresh ? 'true' : 'false'
        });

        state.allTopics = data.topics || [];
        state.allCategories = data.categories || [];
        state.displayedCount = Math.min(state.displayedCount || CONFIG.INITIAL_LOAD, state.allTopics.length);

        // 渲染分类标签
        renderCategoryTabs(state.allCategories, state.currentCategory);

        // 渲染热点列表
        renderHotList();

        // 更新时间
        if (data.update_time) {
            document.getElementById('updateTime').textContent =
                `更新于 ${data.update_time.split(' ')[1]}`;
        }

        // 更新平台计数
        updatePlatformCounts(data);

    } catch (err) {
        console.error('加载热点失败:', err);
        const listEl = document.getElementById('hotList');
        const isNetworkError = err.message.includes('Failed to fetch') || err.message.includes('NetworkError');
        listEl.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-${isNetworkError ? 'wifi-slash' : 'exclamation-triangle'}"></i>
                <p>${isNetworkError ? '无法连接到后端服务' : '数据加载失败'}</p>
                <p style="font-size:12px;margin-top:8px;color:var(--text-muted)">
                    ${isNetworkError ? '请确认后端已启动: cd backend && python3 app.py' : '错误信息: ' + err.message}
                </p>
                <button onclick="loadHotTopics(true)" style="margin-top:16px;padding:8px 24px;border-radius:20px;background:var(--primary);color:white;border:none;cursor:pointer;font-size:13px;">
                    <i class="fas fa-redo"></i> 重新加载
                </button>
            </div>`;
    } finally {
        state.isLoading = false;
    }
}

function updatePlatformCounts(data) {
    // 如果有分平台数据，更新各平台计数
    if (data.platforms_data) {
        for (const [pf, pfData] of Object.entries(data.platforms_data)) {
            const elId = pf === 'douyin' ? 'countDouyin' :
                         pf === 'xiaohongshu' ? 'countXhs' :
                         pf === 'weibo' ? 'countWeibo' : '';
            if (elId) {
                const el = document.getElementById(elId);
                if (el) el.textContent = pfData.total || 0;
            }
        }
    }

    // 全平台总数
    const allEl = document.getElementById('countAll');
    if (allEl) allEl.textContent = data.total || state.allTopics.length;
}

function renderHotList() {
    const container = document.getElementById('hotList');
    const topics = state.allTopics.slice(0, state.displayedCount);
    const sortBy = document.getElementById('sortSelect').value;

    let sorted = [...topics];
    switch (sortBy) {
        case 'likes': sorted.sort((a, b) => b.likes - a.likes); break;
        case 'comments': sorted.sort((a, b) => b.comments - a.comments); break;
        case 'collects': sorted.sort((a, b) => (b.collects || 0) - (a.collects || 0)); break;
        case 'hot_score': sorted.sort((a, b) => b.hot_score - a.hot_score); break;
        default:
            if (state.currentPlatform === 'all') {
                sorted.sort((a, b) => (a.cross_rank || a.rank) - (b.cross_rank || b.rank));
            } else {
                sorted.sort((a, b) => a.rank - b.rank);
            }
    }

    container.innerHTML = sorted.map((topic, idx) => {
        // 嵌入式预览数据
        const ep = topic.embed_preview || {};
        const platCfg = PLATFORM_CONFIG[topic.platform] || {};
        const coverImg = ep.cover_url || 'https://via.placeholder.com/120x80?text=Preview';
        const authorAvatar = ep.author_avatar || '';
        const authorName = ep.author_name || topic.author || '';

        return `
        <div class="hot-item fade-in" style="animation-delay: ${Math.min(idx * 40, 400)}ms"
             onclick="showDetail('${topic.content_id || topic.note_id || topic.topic_id}')">
            <div class="rank-badge ${getRankClass(topic.rank)}">${topic.rank}</div>
            <!-- 内嵌预览缩略图 -->
            ${ep.cover_url ? `
            <div class="hot-item-thumb">
                <img src="${coverImg}" alt="" class="thumb-img" onerror="this.style.display='none'">
                <div class="thumb-overlay">
                    <span class="thumb-platform-tag">${platCfg.icon || ''} ${topic.platform === 'douyin' ? '抖音' : topic.platform === 'xiaohongshu' ? '小红书' : '微博'}</span>
                    ${topic.is_video ? '<span class="thumb-video-icon"><i class="fas fa-play"></i></span>' : ''}
                </div>
            </div>
            ` : ''}
            <div class="hot-item-content">
                <div class="hot-item-title">
                    ${topic.title}
                    ${topic.hot_level ? getHotLevelBadge(topic.hot_level) : ''}
                    ${topic.is_video ? '<span class="video-tag">视频</span>' : ''}
                    ${state.currentPlatform === 'all' ? getPlatformBadge(topic.platform) : ''}
                </div>
                <div class="hot-item-desc">${(topic.description || '').substring(0, 80)}${(topic.description||'').length > 80 ? '...' : ''}</div>
                <div class="hot-item-meta">
                    <span class="category-tag">${topic.category}</span>
                    <span class="meta-item likes"><i class="fas fa-heart"></i>${formatNumber(topic.likes)}</span>
                    <span class="meta-item comments"><i class="fas fa-comment"></i>${formatNumber(topic.comments)}</span>
                    ${topic.collects !== undefined ? `<span class="meta-item collects"><i class="fas fa-bookmark"></i>${formatNumber(topic.collects)}</span>` : ''}
                    ${topic.reposts !== undefined ? `<span class="meta-item reposts"><i class="fas fa-retweet"></i>${formatNumber(topic.reposts)}</span>` : ''}
                    ${topic.play_count ? `<span class="meta-item plays"><i class="fas fa-play"></i>${formatNumber(topic.play_count)}</span>` : ''}
                    ${topic.reading_count ? `<span class="meta-item reads"><i class="fas fa-eye"></i>${formatNumber(topic.reading_count)}</span>` : ''}
                    ${authorName ? `<span class="meta-item author-inline"><img src="${authorAvatar}" class="author-tiny-avatar" onerror="this.src='https://api.dicebear.com/7.x/avataaars?seed=default'">${authorName}</span>` : ''}
                </div>
            </div>
            <div class="trend-indicator">
                <span class="trend-arrow ${topic.trend}">${getTrendIcon(topic.trend)}</span>
                <span class="trend-value ${topic.trend}">
                    ${topic.trend_change > 0 ? '+' : ''}${topic.trend_change}%
                </span>
            </div>
        </div>`;
    }).join('');

    const loadMoreBtn = document.getElementById('loadMoreBtn');
    if (state.displayedCount >= state.allTopics.length) {
        loadMoreBtn.style.display = 'none';
    } else {
        loadMoreBtn.style.display = 'inline-flex';
    }
}

// ==================== 分类标签 ====================
function renderCategoryTabs(categories, activeCategory) {
    const container = document.getElementById('categoryTabs');

    const icons = {
        '音乐舞蹈': 'fa-music', '影视娱乐': 'fa-film', '生活记录': 'fa-camera',
        '知识科普': 'fa-graduation-cap', '美食探店': 'fa-utensils', '时尚穿搭': 'fa-shirt',
        '游戏电竞': 'fa-gamepad', '搞笑段子': 'fa-face-laugh-squint',
        '美食': 'fa-utensils', '旅行': 'fa-plane', '时尚': 'fa-shirt',
        '美妆': 'fa-spa', '健身': 'fa-dumbbell', '家居': 'fa-house',
        '数码': 'fa-mobile-screen', '职场': 'fa-briefcase', '情感': 'fa-heart',
        '母婴': 'fa-baby', '宠物': 'fa-paw', '游戏': 'fa-gamepad',
        '社会热点': 'fa-globe', '娱乐八卦': 'fa-star', '体育赛事': 'fa-futbol',
        '科技数码': 'fa-microchip', '财经商业': 'fa-chart-pie', '国际新闻': 'fa-earth-asia',
        '文娱热点': 'fa-clapperboard', '生活百科': 'fa-book-open',
    };

    container.innerHTML = categories.map(cat =>
        `<button class="cat-tab ${cat === activeCategory ? 'active' : ''}" data-category="${cat}"
                 onclick="switchCategory('${cat}')">
            <i class="fas ${icons[cat] || 'fa-tag'}"></i> ${cat}
        </button>`
    ).join('');
}

function switchCategory(category) {
    state.currentCategory = category;
    state.displayedCount = CONFIG.INITIAL_LOAD;
    loadHotTopics();
}

// ==================== 飙升榜 ====================
function renderRisingList(risingTopics) {
    const container = document.getElementById('risingList');
    if (!risingTopics || risingTopics.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>暂无数据</p></div>';
        return;
    }

    container.innerHTML = risingTopics.slice(0, 8).map((item, idx) => `
        <div class="rising-item" onclick="showDetail('${item.content_id || item.note_id || item.topic_id}')">
            <div class="rising-rank">${idx + 1}</div>
            <div class="rising-info">
                <div class="rising-title">${item.title}</div>
                ${state.currentPlatform === 'all' ? `<small>${PLATFORM_CONFIG[item.platform]?.icon || ''} ${PLATFORM_CONFIG[item.platform]?.name || ''}</small>` : ''}
            </div>
            <div class="rising-change">
                <span class="change-prefix">${item.trend_change > 0 ? '+' : ''}</span>${item.trend_change}%
            </div>
        </div>
    `).join('');
}

// ==================== 趋势图表 ====================
async function loadTrendData(days = 7) {
    try {
        const data = await apiFetch('/api/trend', {
            platform: state.currentPlatform,
            days
        });
        renderTrendChart(data);
    } catch (err) {
        console.error('加载趋势数据失败:', err);
    }
}

function renderTrendChart(trendData) {
    const ctx = document.getElementById('trendChart')?.getContext('2d');
    if (!ctx) return;

    if (state.trendChart) state.trendChart.destroy();

    const entries = Object.entries(trendData.category_trends || {})
        .sort((a, b) => Math.abs(b[1].change_percent) - Math.abs(a[1].change_percent))
        .slice(0, 6);

    const colors = [
        '#ff2442', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899'
    ];

    state.trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trendData.dates || [],
            datasets: entries.map(([key, data], i) => ({
                label: key.split('_').slice(1).join('_') || key,
                data: data.scores || [],
                borderColor: colors[i],
                backgroundColor: colors[i] + '15',
                borderWidth: 2.5,
                pointRadius: 3,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: true,
            }))
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { intersect: false, mode: 'index' },
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', usePointStyle: true, pointStyle: 'circle', padding: 16, font: { size: 11 } }
                },
                tooltip: {
                    backgroundColor: '#1a2235',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#2a3548',
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                }
            },
            scales: {
                x: { grid: { color: 'rgba(42,53,72,0.4)', drawBorder: false }, ticks: { color: '#64748b', font: { size: 11 }, maxRotation: 45 } },
                y: { grid: { color: 'rgba(42,53,72,0.4)', drawBorder: false }, ticks: { color: '#64748b', font: { size: 11 } } },
            }
        }
    });
}

// ==================== 平台对比图表 ====================
function renderCompareChart(platformStats) {
    const ctx = document.getElementById('compareChart')?.getContext('2d');
    if (!ctx) return;

    if (state.compareChart) state.compareChart.destroy();

    const platforms = ['douyin', 'xiaohongshu', 'weibo'];
    const labels = platforms.map(p => PLATFORM_CONFIG[p]?.name || p);
    const likeData = platforms.map(p => platformStats[p]?.total_interactions?.likes || 0);
    const commentData = platforms.map(p => platformStats[p]?.total_interactions?.comments || 0);

    state.compareChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: '点赞量',
                    data: likeData,
                    backgroundColor: ['rgba(254,44,85,0.7)', 'rgba(255,36,66,0.7)', 'rgba(255,130,0,0.7)'],
                    borderRadius: 6,
                    barThickness: 16,
                },
                {
                    label: '评论数',
                    data: commentData,
                    backgroundColor: ['rgba(254,44,85,0.3)', 'rgba(255,36,66,0.3)', 'rgba(255,130,0,0.3)'],
                    borderRadius: 6,
                    barThickness: 16,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#94a3b8', usePointStyle: true, padding: 12, font: { size: 11 } } }
            },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#94a3b8', font: { size: 11 } } },
                y: { grid: { color: 'rgba(42,53,72,0.4)' }, ticks: { color: '#64748b', font: { size: 10 } } }
            }
        }
    });
}

// ==================== 详情弹窗 ====================
async function showDetail(contentId) {
    const modal = document.getElementById('detailModal');
    const body = document.getElementById('modalBody');

    body.innerHTML = `
        <div style="text-align:center;padding:40px;">
            <i class="fas fa-spinner fa-spin" style="font-size:24px;color:var(--primary);"></i>
            <p style="margin-top:12px;color:var(--text-muted);">加载中...</p>
        </div>`;
    modal.classList.add('show');

    try {
        const data = await apiFetch(`/api/hot/${contentId}`, {
            platform: state.currentPlatform
        });
        renderDetailModal(data);
    } catch (err) {
        body.innerHTML = `<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>加载详情失败</p><p style="font-size:12px;color:var(--text-muted);margin-top:8px">${err.message || ''}</p></div>`;
    }
}

function renderDetailModal(data) {
    const body = document.getElementById('modalBody');
    const platform = data.platform || state.currentPlatform;
    const cfg = PLATFORM_CONFIG[platform] || {};

    body.innerHTML = `
        <div class="detail-header">
            <div class="detail-rank" style="background: linear-gradient(135deg, ${cfg.color} 0%, ${cfg.color}99 100%);">
                <i class="fas fa-ranking-star"></i> 热度排名 #${data.cross_rank || data.rank}
            </div>
            <h2 class="detail-title">${data.title}</h2>
            <div style="display:flex;gap:8px;align-items:center;margin-bottom:12px;flex-wrap:wrap;">
                ${getPlatformBadge(platform)}
                <span class="detail-category category-tag">${data.category}</span>
                ${data.hot_level ? getHotLevelBadge(data.hot_level) : ''}
                ${data.is_video ? '<span class="video-tag">视频内容</span>' : '<span class="video-tag" style="background:#3b82f6;">图文内容</span>'}
            </div>
            <p class="detail-desc">${data.description || ''}</p>
        </div>

        <div class="detail-stats-grid">
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:var(--danger)">${formatNumberFull(data.likes)}</span>
                <span class="detail-stat-label"><i class="fas fa-heart"></i> 点赞</span>
            </div>
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:var(--info)">${formatNumberFull(data.comments)}</span>
                <span class="detail-stat-label"><i class="fas fa-comment"></i> 评论</span>
            </div>
            ${data.collects !== undefined ? `
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:var(--warning)">${formatNumberFull(data.collects)}</span>
                <span class="detail-stat-label"><i class="fas fa-bookmark"></i> 收藏</span>
            </div>` : ''}
            ${data.reposts !== undefined ? `
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:#8b5cf6">${formatNumberFull(data.reposts)}</span>
                <span class="detail-stat-label"><i class="fas fa-retweet"></i> 转发</span>
            </div>` : ''}
            ${data.play_count ? `
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:${cfg.color}">${formatNumberFull(data.play_count)}</span>
                <span class="detail-stat-label"><i class="fas fa-play"></i> 播放</span>
            </div>` : ''}
            ${data.reading_count ? `
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:${cfg.color}">${formatNumberFull(data.reading_count)}</span>
                <span class="detail-stat-label"><i class="fas fa-eye"></i> 阅读</span>
            </div>` : ''}
            <div class="detail-stat">
                <span class="detail-stat-value" style="color:var(--primary)">${data.hot_score}</span>
                <span class="detail-stat-label"><i class="fas fa-fire"></i> 热度分</span>
            </div>
        </div>

        <!-- 嵌入式帖子预览卡片 -->
        ${data.embed_preview ? `
        <div class="detail-section-title" style="margin-top:20px;">
            <i class="fas fa-mobile-alt"></i> 平台原帖预览
        </div>
        <div class="embed-preview-card" style="border-color:${cfg.color}22;box-shadow:0 0 20px ${cfg.color}15;">
            <!-- 封面图 -->
            <div class="embed-cover-wrap">
                <img src="${data.embed_preview.cover_url}" alt="${data.title}" class="embed-cover-img"
                     onerror="this.src='https://via.placeholder.com/720x400?text=Cover'">
                <div class="embed-cover-overlay">
                    <span class="embed-platform-tag" style="background:${cfg.color}">${cfg.icon} ${PLATFORM_CONFIG[platform]?.name || platform}</span>
                    ${data.is_video ? '<span class="embed-video-badge"><i class="fas fa-play-circle"></i> 视频</span>' : '<span class="embed-video-badge" style="background:#3b82f6"><i class="fas fa-image"></i> 图文</span>'}
                </div>
            </div>
            <!-- 内容区 -->
            <div class="embed-body">
                <div class="embed-author-row">
                    <img src="${data.embed_preview.author_avatar}" class="embed-avatar"
                         onerror="this.src='https://api.dicebear.com/7.x/avataaars?seed=default'" alt="">
                    <div class="embed-author-info">
                        <div class="embed-author-name">
                            ${data.embed_preview.author_name}
                            ${data.embed_preview.platform_verified ? '<i class="fas fa-check-circle" style="color:#10b981;font-size:12px;margin-left:4px;" title="认证用户"></i>' : ''}
                            ${data.embed_preview.author_verified ? `<span class="embed-verified-badge" style="background:${cfg.color};font-size:10px;color:#000;padding:1px 6px;border-radius:8px;font-weight:700;margin-left:4px;">${data.embed_preview.author_verified}</span>` : ''}
                        </div>
                        <div class="embed-author-meta">
                            <span><i class="fas fa-users"></i> ${data.embed_preview.author_fans || ''} 粉丝</span>
                            ${data.embed_preview.author_following ? `<span style="margin-left:12px;"><i class="fas fa-user-plus"></i> ${data.embed_preview.author_following} 关注</span>` : ''}
                            <span class="embed-location"><i class="fas fa-map-marker-alt"></i> ${data.embed_preview.location || ''}</span>
                        </div>
                    </div>
                    <a href="${data.url}" target="_blank" class="embed-follow-btn" style="background:${cfg.color};">
                        <i class="fas fa-external-link-alt"></i> 查看原帖
                    </a>
                </div>
                <div class="embed-text">${data.embed_preview.preview_text || data.description || ''}</div>
                <div class="embed-tags-row">
                    ${data.embed_preview.product_tag ? `<span class="embed-product-tag">${data.embed_preview.product_tag}</span>` : ''}
                    ${data.embed_preview.music_label ? `<span class="embed-music-tag"><i class="fas fa-music"></i> ${data.embed_preview.music_label}</span>` : ''}
                    ${data.embed_preview.image_count ? `<span class="embed-count-tag"><i class="fas fa-images"></i> ${data.embed_preview.image_count}张图片</span>` : ''}
                    ${data.embed_preview.hashtag_count ? `<span class="embed-hashtag-tag">#话题 x${data.embed_preview.hashtag_count}</span>` : ''}
                    ${data.embed_preview.repost_source ? `<span class="embed-repost-tag">转发自 ${data.embed_preview.repost_source}</span>` : ''}
                    ${data.embed_preview.device ? `<span class="embed-device-tag"><i class="fas fa-mobile-alt"></i> ${data.embed_preview.device}</span>` : ''}
                </div>
            </div>
        </div>
        ` : ''}

        <!-- 趋势迷你图 -->
        <div class="detail-section-title"><i class="fas fa-chart-line"></i> 近12小时互动趋势</div>
        <div class="mini-trend-chart">
            <canvas id="detailTrendCanvas"></canvas>
        </div>

        <!-- 评论预览 -->
        <div class="detail-section-title" style="margin-top:20px;">
            <i class="fas fa-comments"></i> 热门评论 (${(data.comment_preview || []).length})
        </div>
        <div class="comment-preview-list">
            ${(data.comment_preview || []).map(c => `
                <div class="comment-item">
                    <div class="comment-avatar">${c.avatar}</div>
                    <div class="comment-body">
                        <div class="comment-user">${c.user}</div>
                        <div class="comment-text">${c.content}</div>
                        <div class="comment-likes"><i class="fas fa-heart"></i> ${c.likes}</div>
                    </div>
                </div>
            `).join('')}
        </div>

        <!-- 相关推荐 -->
        <div class="detail-section-title" style="margin-top:20px;">
            <i class="fas fa-wand-magic-sparkles"></i> 相关热门话题
        </div>
        <div class="related-topics">
            ${(data.related_topics || []).map(t => `
                <span class="related-tag" onclick="closeModal(); showDetail('${t.content_id || t.note_id || t.topic_id}')">
                    #${t.title} <small style="opacity:0.6">(${formatNumber(t.hot_score)})</small>
                </span>
            `).join('')}
        </div>

        <!-- 查看原帖 -->
        <div style="margin-top:20px;">
            <a href="${data.url || '#'}" target="_blank"
               style="display:flex;align-items:center;justify-content:center;gap:10px;
                      padding:14px 24px;border-radius:12px;font-size:15px;font-weight:700;
                      text-decoration:none;transition:all 0.25s;cursor:pointer;
                      ${data.url ? `background:${cfg.color};color:white;` : 'background:var(--bg-secondary);color:var(--text-muted);pointer-events:none;'}"
               onmouseover="this.style.transform='translateY(-2px)';this.style.boxShadow='0 6px 20px rgba(0,0,0,0.3)'"
               onmouseout="this.style.transform='';this.style.boxShadow=''">
                <i class="fas fa-external-link-alt"></i>
                ${data.url ? `在${PLATFORM_CONFIG[platform]?.name || platform}中查看「${data.title}」原帖` : '暂无外部链接'}
            </a>
            ${data.url ? `<div style="text-align:center;margin-top:8px;"><span style="font-size:11px;color:var(--text-muted);">
                <i class="fas fa-link"></i> ${data.url_display || data.url}</span></div>` : ''}
        </div>

        <div style="margin-top:16px;padding-top:16px;border-top:1px solid var(--border-color);
                    display:flex;justify-content:space-between;align-items:center;font-size:12px;color:var(--text-muted);flex-wrap:wrap;gap:8px;">
            <span><i class="fas fa-user"></i> ${data.author} ${data.author_avatar || ''}</span>
            <span><i class="fas fa-clock"></i> ${data.publish_time}</span>
            ${data.video_duration ? `<span><i class="fas fa-video"></i> 时长${data.video_duration}</span>` : ''}
        </div>
    `;

    renderDetailTrendChart(data.trend_data || []);
}

function renderDetailTrendChart(trendData) {
    const ctx = document.getElementById('detailTrendCanvas')?.getContext('2d');
    if (!ctx || !trendData.length) return;

    if (state.detailTrendChart) state.detailTrendChart.destroy();

    state.detailTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trendData.map(d => d.time),
            datasets: [
                { label: '点赞', data: trendData.map(d => d.likes), borderColor: '#ef4444', backgroundColor: 'rgba(239,68,68,0.1)', borderWidth: 2, tension: 0.4, fill: true },
                { label: '评论', data: trendData.map(d => d.comments), borderColor: '#3b82f6', backgroundColor: 'rgba(59,130,246,0.1)', borderWidth: 2, tension: 0.4, fill: true },
                ...(trendData[0].collects !== undefined ? [{ label: '收藏', data: trendData.map(d => d.collects), borderColor: '#f59e0b', backgroundColor: 'rgba(245,158,11,0.1)', borderWidth: 2, tension: 0.4, fill: true }] : []),
                ...(trendData[0].reposts !== undefined ? [{ label: '转发', data: trendData.map(d => d.reposts), borderColor: '#8b5cf6', backgroundColor: 'rgba(139,92,246,0.1)', borderWidth: 2, tension: 0.4, fill: true }] : []),
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'top', labels: { color: '#94a3b8', usePointStyle: true, font: { size: 11 }, padding: 12 } } },
            scales: {
                x: { grid: { color: 'rgba(42,53,72,0.3)', drawBorder: false }, ticks: { color: '#64748b', font: { size: 10 } } },
                y: { grid: { color: 'rgba(42,53,72,0.3)', drawBorder: false }, ticks: { color: '#64748b', font: { size: 10 } } }
            }
        }
    });
}

function closeModal() {
    document.getElementById('detailModal').classList.remove('show');
}

// ==================== 搜索功能 ====================
const handleSearch = debounce(async () => {
    const keyword = document.getElementById('searchInput').value.trim();
    if (!keyword) return;

    const panel = document.getElementById('searchResultsPanel');
    const body = document.getElementById('searchResultsBody');

    panel.classList.add('show');
    body.innerHTML = `
        <div style="text-align:center;padding:40px;">
            <i class="fas fa-spinner fa-spin" style="font-size:24px;color:var(--primary);"></i>
            <p style="margin-top:12px;color:var(--text-muted);">搜索中...</p>
        </div>`;

    try {
        const data = await apiFetch('/api/search', {
            keyword,
            platform: state.currentPlatform,
            limit: 50
        });

        body.innerHTML = `
            <div class="search-result-count">
                搜索 "<strong>${keyword}</strong>" 共找到 <strong>${data.total}</strong> 个相关结果
            </div>
            <div class="hot-list" style="max-height:none; padding:0;">
                ${(data.results || []).map(topic => `
                    <div class="hot-item fade-in" onclick="closeSearchPanel(); showDetail('${topic.content_id || topic.note_id || topic.topic_id}')">
                        <div class="rank-badge ${getRankClass(topic.rank)}">${topic.rank}</div>
                        <div class="hot-item-content">
                            <div class="hot-item-title">
                                ${topic.title}
                                ${state.currentPlatform === 'all' ? getPlatformBadge(topic.platform) : ''}
                            </div>
                            <div class="hot-item-meta">
                                <span class="category-tag">${topic.category}</span>
                                <span class="meta-item likes"><i class="fas fa-heart"></i>${formatNumber(topic.likes)}</span>
                                <span class="meta-item comments"><i class="fas fa-comment"></i>${formatNumber(topic.comments)}</span>
                            </div>
                        </div>
                    </div>
                `).join('') || '<div class="empty-state"><p>未找到相关结果</p></div>'}
            </div>`;
    } catch (err) {
        body.innerHTML = `<div class="empty-state"><i class="fas fa-exclamation-triangle"></i><p>搜索失败</p></div>`;
    }
}, 300);

function closeSearchPanel() {
    document.getElementById('searchResultsPanel').classList.remove('show');
}

// ==================== 加载更多 ====================
function loadMore() {
    state.displayedCount = Math.min(
        state.displayedCount + CONFIG.LOAD_MORE_STEP,
        state.allTopics.length,
        CONFIG.MAX_DISPLAY
    );
    renderHotList();
}

// ==================== 刷新数据 ====================
async function refreshAll() {
    const btn = document.getElementById('refreshBtn');
    btn.classList.add('spinning');

    await Promise.all([
        loadHotTopics(true),
        loadStats(),
        loadTrendData(parseInt(document.getElementById('trendDaysSelect').value)),
    ]);

    setTimeout(() => btn.classList.remove('spinning'), 800);
}

async function loadAllData() {
    await Promise.all([
        loadHotTopics(),
        loadStats(),
        loadTrendData(parseInt(document.getElementById('trendDaysSelect').value)),
    ]);
}

// ==================== 回到顶部 ====================
function handleScroll() {
    const btn = document.getElementById('backToTop');
    if (window.scrollY > 400) {
        btn.classList.add('show');
    } else {
        btn.classList.remove('show');
    }
}

function scrollToTop() {
    window.scrollTo({ top: 0, behavior: 'smooth' });
}


// ================================================================
//                      内容生成工作台相关
// ================================================================

// 加载热点关键词推荐
async function loadHotKeywords() {
    const container = document.getElementById('hotKeywordsGrid');
    if (!container) return;
    try {
        const data = await apiFetch('/api/hot-keywords', { limit: 18 });
        const keywords = data.top_keywords || [];

        if (keywords.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>暂无热点关键词</p></div>';
            return;
        }

        container.innerHTML = keywords.map(kw => `
            <div class="hot-kw-card" data-keyword="${kw.keyword}">
                <div class="hot-kw-platform">${PLATFORM_CONFIG[kw.platform]?.icon || ''} ${PLATFORM_CONFIG[kw.platform]?.name || ''}</div>
                <div class="hot-kw-word">${kw.keyword}</div>
                <div class="hot-kw-meta">
                    <span><i class="fas fa-fire"></i> ${formatNumber(kw.hot_score)}</span>
                    <span><i class="fas fa-heart"></i> ${formatNumber(kw.likes)}</span>
                </div>
                <div class="hot-kw-cat">${kw.category}</div>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = '<div class="empty-state"><i class="fas fa-exclamation-triangle"></i><p>加载热点关键词失败</p><p style="font-size:11px;color:var(--text-muted)">' + (err.message || '') + '</p></div>';
    }
}

function refreshHotKeywords() {
    loadHotKeywords();
}

// 生成内容
async function generateContent() {
    const productName = document.getElementById('productName').value.trim();
    if (!productName) {
        alert('请输入产品名称！');
        document.getElementById('productName').focus();
        return;
    }

    const btn = document.getElementById('generateBtn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 正在生成...';

    // 收集选中的平台
    const selectedPlatforms = [];
    document.querySelectorAll('#platformCheckboxes input[type="checkbox"]:checked').forEach(cb => {
        selectedPlatforms.push(cb.value);
    });

    if (selectedPlatforms.length === 0) {
        alert('请至少选择一个内容生成平台！');
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-wand-magic-sparkles"></i> 一键生成内容';
        return;
    }

    const requestBody = {
        product_name: productName,
        brand_name: document.getElementById('brandName').value.trim(),
        business_type: document.getElementById('businessType').value,
        category: document.getElementById('businessType').value,
        selling_points: document.getElementById('sellingPoints').value.trim().split('\n').filter(s => s.trim()),
        target_audience: document.getElementById('targetAudience').value.trim(),
        price_range: document.getElementById('priceRange').value.trim(),
        unique_feature: document.getElementById('uniqueFeature').value.trim(),
        tone: state.selectedTone,
        platforms: selectedPlatforms,
        use_hot_keywords: document.getElementById('useHotKeywords').checked,
    };

    try {
        const result = await apiPost('/api/generate-content', requestBody);
        state.generatedContents = result.contents || [];

        renderGeneratedResult(result);

        // 显示结果面板
        document.getElementById('resultPanel').style.display = '';
        document.getElementById('emptyStudioState').style.display = 'none';

    } catch (err) {
        alert('内容生成失败：' + (err.message || '未知错误'));
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-wand-magic-sparkles"></i> 一键生成内容';
    }
}

// 渲染生成结果
function renderGeneratedResult(result) {
    const contents = result.contents || [];

    // 渲染Tab
    const tabsContainer = document.getElementById('resultTabs');
    tabsContainer.innerHTML = contents.map((c, i) => {
        const cfg = PLATFORM_CONFIG[c.platform] || {};
        return `
            <button class="result-tab ${i === 0 ? 'active' : ''}"
                    style="--tab-color:${cfg.color}"
                    onclick="switchResultTab(${i})">
                ${cfg.icon} ${cfg.name}
            </button>
        `;
    }).join('');

    // 默认显示第一个
    renderResultContent(contents[0], 0);
}

let currentResultIndex = 0;

function switchResultTab(index) {
    currentResultIndex = index;

    document.querySelectorAll('.result-tab').forEach((tab, i) => {
        tab.classList.toggle('active', i === index);
    });

    renderResultContent(state.generatedContents[index], index);
}

function renderResultContent(content, index) {
    const body = document.getElementById('resultBody');
    const cfg = PLATFORM_CONFIG[content.platform] || {};

    let extraHtml = '';

    if (content.platform === 'xiaohongshu') {
        extraHtml = `
            <div class="result-section">
                <h4><i class="fas fa-images"></i> 配图建议</h4>
                <div class="image-suggestions">
                    ${(content.image_suggestions || []).map(img => `
                        <div class="img-suggestion-item">${img}</div>
                    `).join('')}
                </div>
            </div>
            <div class="result-section">
                <h4><i class="fas fa-hashtag"></i> 推荐标签</h4>
                <div class="tags-display">
                    ${(content.tags || []).map(tag => `<span class="gen-tag">#${tag}</span>`).join('')}
                </div>
            </div>
        `;
    } else if (content.platform === 'douyin') {
        extraHtml = `
            <div class="result-section">
                <h4><i class="fas fa-video"></i> 拍摄建议</h4>
                <ul class="tips-list">
                    ${(content.video_tips || []).map(tip => `<li>${tip}</li>`).join('')}
                </ul>
            </div>
            <div class="result-section">
                <h4><i class="fas fa-hashtag"></i> 推荐标签</h4>
                <div class="tags-display">
                    ${(content.tags || []).map(tag => `<span class="gen-tag">#${tag}</span>`).join('')}
                </div>
            </div>
        `;
    } else if (content.platform === 'weibo') {
        extraHtml = `
            <div class="result-section">
                <h4><i class="fas fa-hashtag"></i> 推荐话题标签</h4>
                <div class="tags-display">
                    ${(content.tags || []).map(tag => `<span class="gen-tag">${tag}</span>`).join('')}
                </div>
            </div>
        `;
    }

    body.innerHTML = `
        <div class="result-header-row">
            <div class="result-platform-badge" style="background:${cfg.lightColor};color:${cfg.color}">
                ${cfg.icon} ${cfg.name}内容
            </div>
            <div class="result-hot-kw">
                借势热点：<strong style="color:${cfg.color}">${content.hot_keyword_used || '无'}</strong>
                <small>（来自${PLATFORM_CONFIG[content.hot_keyword_platform]?.name || content.hot_keyword_platform || '全网'}）</small>
            </div>
        </div>

        <div class="result-section">
            <h4><i class="fas-heading" style="margin-right:6px;"></i>标题/封面文案</h4>
            <div class="result-title-box">${content.title}</div>
            <button class="copy-inline-btn" onclick="copyText('${escapeHtml(content.title)}')">复制</button>
        </div>

        <div class="result-section">
            <h4><i class="fas fa-align-left" style="margin-right:6px;"></i>正文内容</h4>
            <div class="result-content-box">${content.content.replace(/\n/g, '<br>')}</div>
            <button class="copy-inline-btn" onclick="copyText(\`${escapeJs(content.content)}\`)">复制正文</button>
        </div>

        ${extraHtml}

        <div class="result-meta">
            <span><i class="fas fa-clock"></i> 生成时间：${content.generated_at}</span>
        </div>
    `;
}

function escapeHtml(text) {
    return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function escapeJs(text) {
    return text.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$/g, '\\$');
}

function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('已复制到剪贴板！');
    }).catch(err => {
        // fallback
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast('已复制到剪贴板！');
    });
}

function copyAllContent() {
    let allText = '';
    state.generatedContents.forEach(c => {
        const cfg = PLATFORM_CONFIG[c.platform] || {};
        allText += `\n${'='.repeat(40)}\n`;
        allText += `【${cfg.name}】\n`;
        allText += `${'='.repeat(40)}\n\n`;
        allText += `标题：${c.title}\n\n`;
        allText += `${c.content}\n\n`;
        if (c.tags) allText += `标签：${c.tags.join(' ')}\n`;
        allText += '\n';
    });

    copyText(allText);
}

function showToast(msg) {
    const toast = document.createElement('div');
    toast.className = 'toast-notification';
    toast.textContent = msg;
    toast.style.cssText = `
        position: fixed; top: 80px; left: 50%; transform: translateX(-50%);
        background: #10b981; color: white; padding: 10px 24px; border-radius: 8px;
        font-size: 14px; z-index: 9999; animation: fadeInUp 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 2500);
}

// ==================== 页面初始化入口 ====================
document.addEventListener('DOMContentLoaded', () => {
    // 加载所有数据
    Promise.all([
        loadHotTopics(),
        loadStats(),
        loadTrendData(7),
        loadHotKeywords()
    ]);

    // 搜索事件
    document.getElementById('searchBtn').addEventListener('click', handleSearch);
    document.getElementById('searchInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') handleSearch();
    });

    // 排序切换
    document.getElementById('sortSelect').addEventListener('change', () => renderHotList());

    // 加载更多
    document.getElementById('loadMoreBtn').addEventListener('click', loadMore);

    // 刷新按钮
    document.getElementById('refreshBtn').addEventListener('click', refreshAll);

    // 弹窗关闭
    document.getElementById('modalClose').addEventListener('click', closeModal);
    document.getElementById('detailModal').addEventListener('click', (e) => {
        if (e.target.id === 'detailModal') closeModal();
    });

    // 搜索面板关闭
    document.getElementById('closeSearch').addEventListener('click', closeSearchPanel);

    // 趋势天数选择
    document.getElementById('trendDaysSelect').addEventListener('change', (e) => {
        loadTrendData(parseInt(e.target.value));
    });

    // 回到顶部
    window.addEventListener('scroll', handleScroll);
    document.getElementById('backToTop').addEventListener('click', scrollToTop);

    // ESC 关闭弹窗/搜索面板
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeModal();
            closeSearchPanel();
        }
    });

    // 定时自动刷新（每30分钟）
    setInterval(() => {
        refreshAll();
    }, CONFIG.REFRESH_INTERVAL);
});

// 文案风格选择 + 复选框样式切换
document.addEventListener('click', (e) => {
    // 风格按钮
    if (e.target.closest('.tone-btn')) {
        document.querySelectorAll('.tone-btn').forEach(b => b.classList.remove('active'));
        e.target.closest('.tone-btn').classList.add('active');
        state.selectedTone = e.target.closest('.tone-btn').dataset.tone;
    }

    // 平台复选框（支持两种尺寸：checkbox-label 和 checkbox-label-sm）
    const checkboxLabel = e.target.closest('.checkbox-label, .checkbox-label-sm');
    if (checkboxLabel) {
        const cb = checkboxLabel.querySelector('input[type="checkbox"]');
        if (cb) {
            cb.checked = !cb.checked;
            checkboxLabel.classList.toggle('checked', cb.checked);
        }
    }
});

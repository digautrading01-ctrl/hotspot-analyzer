"""
Seed the database with realistic mock data for offline/no-network development.
Run:  python worker/seed_mock.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from datetime import datetime, timezone
from app import create_app
from db import db
from models import TrendingSnapshot

MOCK: dict[str, list[dict]] = {
    "weibo": [
        {"rank": 1, "title": "2024年春节晚会节目单公布", "url": "https://weibo.com", "heat": "2456万"},
        {"rank": 2, "title": "全国多地迎来降雪天气", "url": "https://weibo.com", "heat": "1893万"},
        {"rank": 3, "title": "某明星宣布结婚", "url": "https://weibo.com", "heat": "1654万"},
        {"rank": 4, "title": "中国队亚运会金牌", "url": "https://weibo.com", "heat": "1432万"},
        {"rank": 5, "title": "新款手机发布会亮点", "url": "https://weibo.com", "heat": "1287万"},
        {"rank": 6, "title": "热门电视剧收视率新高", "url": "https://weibo.com", "heat": "987万"},
        {"rank": 7, "title": "北京气温骤降注意保暖", "url": "https://weibo.com", "heat": "876万"},
        {"rank": 8, "title": "国际足球赛事精彩回顾", "url": "https://weibo.com", "heat": "765万"},
        {"rank": 9, "title": "科技公司发布AI新产品", "url": "https://weibo.com", "heat": "654万"},
        {"rank": 10, "title": "高考改革新政策解读", "url": "https://weibo.com", "heat": "543万"},
    ],
    "zhihu": [
        {"rank": 1, "title": "为什么年轻人越来越不愿意996？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 2, "title": "AI大模型会取代程序员吗？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 3, "title": "如何看待当前楼市调控政策？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 4, "title": "新能源汽车和燃油车该怎么选？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 5, "title": "大学生创业成功率为什么那么低？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 6, "title": "如何培养孩子的学习习惯？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 7, "title": "怎样看待国内短剧行业的爆发？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 8, "title": "量子计算机距离实用化还有多远？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 9, "title": "在当前经济环境下如何理财？", "url": "https://zhihu.com", "heat": ""},
        {"rank": 10, "title": "心理健康教育为什么被忽视？", "url": "https://zhihu.com", "heat": ""},
    ],
    "bilibili": [
        {"rank": 1, "title": "【4K修复】1980年代经典影片回顾", "url": "https://bilibili.com", "heat": "234万"},
        {"rank": 2, "title": "从零开始学Python——最新教程2024", "url": "https://bilibili.com", "heat": "198万"},
        {"rank": 3, "title": "史上最难五子棋对局解析", "url": "https://bilibili.com", "heat": "176万"},
        {"rank": 4, "title": "做了100道家常菜的合集", "url": "https://bilibili.com", "heat": "165万"},
        {"rank": 5, "title": "Minecraft极限生存第100天", "url": "https://bilibili.com", "heat": "154万"},
        {"rank": 6, "title": "当代年轻人的睡眠问题调查", "url": "https://bilibili.com", "heat": "143万"},
        {"rank": 7, "title": "2024年最值得购买的数码产品", "url": "https://bilibili.com", "heat": "132万"},
        {"rank": 8, "title": "西藏旅行Vlog全程记录", "url": "https://bilibili.com", "heat": "121万"},
        {"rank": 9, "title": "用AI生成一首完整的歌曲", "url": "https://bilibili.com", "heat": "109万"},
        {"rank": 10, "title": "健身一年前后对比，真实记录", "url": "https://bilibili.com", "heat": "98万"},
    ],
    "douyin": [
        {"rank": 1, "title": "冬天必学的5道暖心汤", "url": "https://douyin.com", "heat": "5.2亿"},
        {"rank": 2, "title": "小孩子学英语的方法分享", "url": "https://douyin.com", "heat": "4.8亿"},
        {"rank": 3, "title": "职场人的一天真实记录", "url": "https://douyin.com", "heat": "4.3亿"},
        {"rank": 4, "title": "宠物狗学才艺超可爱", "url": "https://douyin.com", "heat": "3.9亿"},
        {"rank": 5, "title": "3分钟学会这个健身动作", "url": "https://douyin.com", "heat": "3.5亿"},
        {"rank": 6, "title": "大学宿舍改造计划", "url": "https://douyin.com", "heat": "3.1亿"},
        {"rank": 7, "title": "这个景点真的太美了", "url": "https://douyin.com", "heat": "2.8亿"},
        {"rank": 8, "title": "程序员下班后的生活", "url": "https://douyin.com", "heat": "2.4亿"},
        {"rank": 9, "title": "月薪5000如何存下2000", "url": "https://douyin.com", "heat": "2.1亿"},
        {"rank": 10, "title": "古风汉服妆容教程", "url": "https://douyin.com", "heat": "1.8亿"},
    ],
    "toutiao": [
        {"rank": 1, "title": "多地发布大雪蓝色预警", "url": "https://toutiao.com", "heat": ""},
        {"rank": 2, "title": "国内CPI数据出炉", "url": "https://toutiao.com", "heat": ""},
        {"rank": 3, "title": "科技巨头裁员最新进展", "url": "https://toutiao.com", "heat": ""},
        {"rank": 4, "title": "新冠变种病毒最新研究", "url": "https://toutiao.com", "heat": ""},
        {"rank": 5, "title": "2024年楼市政策重大调整", "url": "https://toutiao.com", "heat": ""},
        {"rank": 6, "title": "国际原油价格波动分析", "url": "https://toutiao.com", "heat": ""},
        {"rank": 7, "title": "某上市公司发布年报", "url": "https://toutiao.com", "heat": ""},
        {"rank": 8, "title": "农业部发布最新粮价数据", "url": "https://toutiao.com", "heat": ""},
        {"rank": 9, "title": "国产芯片技术新突破", "url": "https://toutiao.com", "heat": ""},
        {"rank": 10, "title": "教育部关于双减政策执行情况报告", "url": "https://toutiao.com", "heat": ""},
    ],
    "youtube": [
        {"rank": 1, "title": "World's Most Satisfying Video Compilation", "url": "https://youtube.com", "heat": "12M views", "channel": "Satisfying World"},
        {"rank": 2, "title": "I Spent 100 Days in a Minecraft World", "url": "https://youtube.com", "heat": "8.5M views", "channel": "Forge Labs"},
        {"rank": 3, "title": "Building an AI Startup from Scratch in 2024", "url": "https://youtube.com", "heat": "6.2M views", "channel": "TechWithTim"},
        {"rank": 4, "title": "Easy 5-Ingredient Dinner Recipes", "url": "https://youtube.com", "heat": "5.9M views", "channel": "Joshua Weissman"},
        {"rank": 5, "title": "Why You're Always Tired (and what to do)", "url": "https://youtube.com", "heat": "5.1M views", "channel": "Kurzgesagt"},
        {"rank": 6, "title": "GPT-5 Review: Is It Actually Better?", "url": "https://youtube.com", "heat": "4.8M views", "channel": "AI Explained"},
        {"rank": 7, "title": "Hiking the Most Dangerous Trail in Japan", "url": "https://youtube.com", "heat": "4.3M views", "channel": "Yes Theory"},
        {"rank": 8, "title": "How I Learn 3 Languages Simultaneously", "url": "https://youtube.com", "heat": "3.9M views", "channel": "Nathaniel Drew"},
        {"rank": 9, "title": "2024 Electric Cars Ranked: Best to Worst", "url": "https://youtube.com", "heat": "3.5M views", "channel": "Marques Brownlee"},
        {"rank": 10, "title": "The Real Reason Countries Are Going Broke", "url": "https://youtube.com", "heat": "3.2M views", "channel": "Economics Explained"},
    ],
}


def seed() -> None:
    flask_app = create_app()
    now = datetime.now(timezone.utc)
    with flask_app.app_context():
        for platform, items in MOCK.items():
            snap = TrendingSnapshot(platform=platform, fetched_at=now)
            snap.items = items
            db.session.add(snap)
        db.session.commit()
        print(f"[seed] Inserted mock data for {len(MOCK)} platforms.")


if __name__ == "__main__":
    seed()

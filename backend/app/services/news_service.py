"""
新闻服务 - 使用 akshare 获取实时财经新闻

数据源：
- 国家政策：news_cctv（新闻联播文字稿）
- 新闻快讯：stock_info_global_cls（财联社电报）
"""
import asyncio
from datetime import datetime, date, timedelta
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class NewsAggregatorService:
    """新闻聚合服务"""

    def __init__(self):
        logger.info("新闻聚合服务初始化完成")

    def _clean_title(self, title: str) -> str:
        """清理新闻标题"""
        if not title:
            return title
        # 去除前后空白和多余换行
        title = ' '.join(title.split())
        return title.strip()

    # ==================== 国家政策：新闻联播 ====================

    def _fetch_cctv_news(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取新闻联播内容（news_cctv）
        返回字段：date, title, content
        """
        news_list = []
        try:
            import akshare as ak

            # 获取今天和昨天的新闻联播
            today = date.today()
            dates_to_fetch = [
                today.strftime('%Y%m%d'),
                (today - timedelta(days=1)).strftime('%Y%m%d'),
                (today - timedelta(days=2)).strftime('%Y%m%d'),
            ]

            for date_str in dates_to_fetch:
                try:
                    df = ak.news_cctv(date=date_str)
                    if df is None or df.empty:
                        continue

                    for _, row in df.iterrows():
                        title = str(row.get('title', '')) if row.get('title') is not None else ''
                        title = self._clean_title(title)
                        if not title or len(title) < 5:
                            continue

                        content = str(row.get('content', '')) if row.get('content') is not None else ''
                        content = ' '.join(content.split())  # 清理多余空白

                        # 解析日期
                        raw_date = row.get('date', date_str)
                        try:
                            pub_date = datetime.strptime(str(raw_date), '%Y%m%d')
                        except:
                            pub_date = datetime.strptime(date_str, '%Y%m%d')

                        news_list.append({
                            'title': title[:200],
                            'content': content,
                            'source': '新闻联播',
                            'url': '',
                            'published_at': pub_date,
                            'category': 'policy',
                            'tags': []
                        })

                except Exception as e:
                    logger.warning(f"获取新闻联播({date_str})失败: {e}")
                    continue

                if len(news_list) >= limit:
                    break

        except ImportError:
            logger.error("akshare 未安装")
        except Exception as e:
            logger.error(f"获取新闻联播失败: {e}")

        return news_list[:limit]

    # ==================== 新闻快讯：财联社电报 ====================

    def _fetch_cls_telegraph(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取财联社电报（stock_info_global_cls）
        返回字段：标题, 内容, 发布日期, 发布时间
        """
        news_list = []
        try:
            import akshare as ak

            df = ak.stock_info_global_cls()
            if df is None or df.empty:
                return []

            for _, row in df.head(limit * 2).iterrows():
                title = str(row.get('标题', '')) if row.get('标题') is not None else ''
                title = self._clean_title(title)
                if not title or len(title) < 5:
                    continue

                content = str(row.get('内容', '')) if row.get('内容') is not None else ''
                content = ' '.join(content.split())

                # 解析发布时间
                pub_date_str = str(row.get('发布日期', ''))
                pub_time_str = str(row.get('发布时间', ''))

                try:
                    if pub_date_str and pub_time_str:
                        pub_datetime = datetime.strptime(
                            f"{pub_date_str} {pub_time_str}",
                            '%Y-%m-%d %H:%M:%S'
                        )
                    elif pub_date_str:
                        pub_datetime = datetime.strptime(pub_date_str, '%Y-%m-%d')
                    else:
                        pub_datetime = datetime.now()
                except:
                    pub_datetime = datetime.now()

                news_list.append({
                    'title': title[:200],
                    'content': content,
                    'source': '财联社',
                    'url': '',
                    'published_at': pub_datetime,
                    'category': 'telegraph',
                    'tags': []
                })

                if len(news_list) >= limit:
                    break

        except ImportError:
            logger.error("akshare 未安装")
        except Exception as e:
            logger.error(f"获取财联社电报失败: {e}")

        return news_list

    # ==================== 公共接口 ====================

    async def get_policy_news(self, limit: int = 20) -> List[Dict[str, Any]]:
        """获取国家政策新闻（新闻联播）"""
        news_list = await asyncio.to_thread(self._fetch_cctv_news, limit)
        news_list.sort(key=lambda x: x['published_at'], reverse=True)
        return news_list[:limit]

    async def get_news_telegraph(self, limit: int = 20) -> List[Dict[str, Any]]:
        """获取新闻快讯（财联社电报）"""
        news_list = await asyncio.to_thread(self._fetch_cls_telegraph, limit)
        news_list.sort(key=lambda x: x['published_at'], reverse=True)
        return news_list[:limit]

    async def search_news(self, query: str, category: str = "all", limit: int = 10) -> List[Dict[str, Any]]:
        """搜索新闻"""
        if category == "policy":
            all_news = await self.get_policy_news(50)
        elif category == "telegraph":
            all_news = await self.get_news_telegraph(50)
        else:
            policy_news = await self.get_policy_news(25)
            telegraph_news = await self.get_news_telegraph(25)
            all_news = policy_news + telegraph_news

        query_lower = query.lower()
        search_results = []
        for news in all_news:
            title_content = (news.get('title', '') + ' ' + news.get('content', '')).lower()
            if query_lower in title_content:
                search_results.append(news)
        return search_results[:limit]


# 全局新闻聚合服务实例
news_aggregator = NewsAggregatorService()

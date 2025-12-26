"""
Chrome Web Store 爬虫核心模块
负责页面加载、滚动、数据解析等核心功能
"""

import asyncio
from typing import List, Dict, Optional, Tuple
from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeout
from tqdm import tqdm
import logging
import re

from .utils import RandomDelay, UserAgentRotator, format_number


def classify_extension(name: str, description: str) -> str:
    """
    根据名称和描述粗略分类
    """
    text = f"{name} {description}".lower()

    rules = [
        ("电商运营工具", ["shop", "listing", "order", "inventory", "seller", "fulfill"]),
        ("数据分析", ["analytics", "insight", "stats", "metric", "analysis"]),
        ("SEO优化", ["seo", "keyword", "rank", "ranking"]),
        ("设计辅助", ["design", "image", "mockup", "template", "photo"]),
        ("买家助手", ["buyer", "shopping", "wishlist", "price", "deal"]),
        ("通知提醒", ["notify", "notification", "alert", "reminder", "price drop"]),
        ("安全防护", ["security", "scam", "protect", "fraud"]),
    ]

    for category, keywords in rules:
        if any(keyword in text for keyword in keywords):
            return category

    return "其他工具"


class ChromeStoreScraper:
    """Chrome 插件商店爬虫类"""
    
    def __init__(self, config: dict, logger: logging.Logger):
        """
        初始化爬虫
        
        参数:
            config: 配置字典（来自 settings.yaml）
            logger: 日志记录器
        """
        self.config = config
        self.logger = logger
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.ua_rotator = UserAgentRotator()
        
        # 从配置中提取参数
        self.base_url = config['target']['base_url']
        self.search_url_template = config['target']['search_url']
        self.headless = config['browser']['headless']
        self.viewport = config['browser']['viewport']
        self.page_timeout = config['scraper']['page_timeout']
        self.max_scrolls = config['scraper']['scroll']['max_scrolls']
        self.scroll_pause_range = config['scraper']['scroll']['pause_time_range']

    @staticmethod
    def _parse_rating_and_reviews(aria_label: str) -> Tuple[str, int]:
        """从 aria-label 中解析评分和评论数"""
        rating_text = "N/A"
        review_count = 0

        if not aria_label:
            return rating_text, review_count

        # 评分
        m = re.search(r'([0-5](?:\\.\\d)?)', aria_label)
        if m:
            rating_text = m.group(1)

        # 评论数
        review_match = re.search(r'([\\d,.]+)\\s*(条评价|reviews|ratings)', aria_label, re.IGNORECASE)
        if review_match:
            review_count = format_number(review_match.group(1))

        return rating_text, review_count

    @staticmethod
    def _parse_desc_text(desc_text: str) -> Dict[str, str]:
        """将搜索卡片的描述文本拆分出站点、评分、简述"""
        parts = [p.strip() for p in desc_text.split('|') if p.strip()]
        site = parts[0] if parts else ""
        rating = ""
        brief = ""
        if len(parts) >= 2:
            rating = parts[1]
        if len(parts) >= 3:
            brief = parts[2]
        elif len(parts) == 2:
            brief = parts[1]
        return {"site": site, "rating_raw": rating, "brief": brief}
    
    async def start(self):
        """启动浏览器"""
        self.logger.info("正在启动浏览器...")
        playwright = await async_playwright().start()
        
        # 配置浏览器启动参数
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=['--disable-blink-features=AutomationControlled']  # 反检测
        )
        
        # 创建浏览器上下文（设置 User-Agent）
        context = await self.browser.new_context(
            viewport=self.viewport,
            user_agent=self.ua_rotator.get_random_agent(),
            locale=self.config['browser']['locale']
        )
        
        # 反检测：移除 webdriver 标识
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        self.page = await context.new_page()
        self.page.set_default_timeout(self.page_timeout)
        self.logger.info("浏览器启动成功")
    
    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
            self.logger.info("浏览器已关闭")
    
    async def search_extensions(self, keyword: str, max_items: int) -> List[Dict]:
        """
        搜索指定关键词的插件
        
        参数:
            keyword: 搜索关键词
            max_items: 最多抓取的插件数量
        
        返回:
            插件信息列表
        """
        self.logger.info(f"开始搜索关键词: {keyword}")
        
        # 构造搜索 URL
        search_url = self.search_url_template.format(keyword=keyword)
        
        try:
            # 访问搜索页面
            await self.page.goto(search_url, wait_until='networkidle')
            self.logger.info(f"成功加载搜索页面: {search_url}")
            
            # 随机延时（反爬）
            RandomDelay.wait(*self.scroll_pause_range)
            
            # 滚动页面加载更多内容
            await self.scroll_to_load_more(max_items)
            
            # 解析页面数据
            extensions = await self.parse_extensions(max_items)
            
            self.logger.info(f"关键词 '{keyword}' 共抓取到 {len(extensions)} 个插件")
            return extensions
            
        except PlaywrightTimeout:
            self.logger.error(f"页面加载超时: {search_url}")
            return []
        except Exception as e:
            self.logger.error(f"搜索过程出错: {str(e)}", exc_info=True)
            return []
    
    async def scroll_to_load_more(self, target_count: int):
        """
        滚动页面以加载更多插件
        
        参数:
            target_count: 目标插件数量
        """
        self.logger.info("开始滚动加载更多内容...")
        
        scroll_count = 0
        previous_height = 0
        
        with tqdm(total=target_count, desc="加载进度", unit="项") as pbar:
            while scroll_count < self.max_scrolls:
                # 如果有“加载更多”按钮，优先点击
                load_more_btn = self.page.get_by_role("button", name="加载更多")
                if await load_more_btn.count() == 0:
                    load_more_btn = self.page.get_by_text("Show more")

                if await load_more_btn.count() > 0:
                    try:
                        await load_more_btn.first.click()
                        self.logger.info("点击了“加载更多”按钮")
                        RandomDelay.wait(*self.scroll_pause_range)
                    except Exception as e:
                        self.logger.debug(f"点击加载更多失败: {e}")

                # 获取当前页面高度
                current_height = await self.page.evaluate("document.body.scrollHeight")
                
                # 如果高度没有变化，说明已经到底了
                if current_height == previous_height:
                    self.logger.info("已滚动到页面底部")
                    break
                
                # 滚动到页面底部
                await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                
                # 随机等待（模拟人类行为）
                RandomDelay.wait(*self.scroll_pause_range)
                
                # 统计当前加载的插件数量（使用 detail 链接数量评估）
                current_count = await self.page.locator('a[href*="/detail/"]').count()
                pbar.n = min(current_count, target_count)
                pbar.refresh()
                
                # 如果已经达到目标数量，停止滚动
                if current_count >= target_count:
                    self.logger.info(f"已加载 {current_count} 个插件，达到目标数量")
                    break
                
                previous_height = current_height
                scroll_count += 1
        
        self.logger.info(f"滚动完成，共执行 {scroll_count} 次滚动")
    
    async def parse_extensions(self, max_items: int) -> List[Dict]:
        """
        解析搜索结果并进入详情页抓取补充字段
        """
        self.logger.info("开始解析页面数据...")
        extensions: List[Dict] = []

        try:
            search_items = await self.page.evaluate(
                """() => {
                    const anchors = Array.from(document.querySelectorAll('a[href*="/detail/"]'));
                    return anchors.map((a) => {
                        const href = a.getAttribute('href');
                        const ids = (a.getAttribute('aria-labelledby') || '').split(/\\s+/).filter(Boolean);
                        const descs = (a.getAttribute('aria-describedby') || '').split(/\\s+/).filter(Boolean);
                        const labelText = ids.map(id => document.getElementById(id)?.innerText || '').join(' ').trim();
                        const descText = descs.map(id => document.getElementById(id)?.innerText || '').join(' | ').trim();
                        return { href, labelText, descText };
                    });
                }"""
            )

            if not search_items:
                self.logger.warning("未找到搜索结果项")
                return extensions

            total_items = min(len(search_items), max_items)
            self.logger.info(f"找到 {len(search_items)} 个搜索结果，将解析前 {total_items} 个")

            for idx, item in enumerate(search_items[:total_items], 1):
                try:
                    href = item.get("href", "")
                    url = f"{self.base_url}{href.lstrip('.')}" if href and not href.startswith("http") else href
                    name = item.get("labelText", "").strip() or "N/A"
                    desc_text = item.get("descText", "")
                    desc_parts = self._parse_desc_text(desc_text)

                    detail = await self.parse_detail_page(url)
                    description = detail.get("description") or desc_parts.get("brief") or "N/A"

                    extension_info = {
                        "rank": idx,
                        "name": name,
                        "category": classify_extension(name, description),
                        "url": url,
                        "rating": detail.get("rating") or desc_parts.get("rating_raw") or "N/A",
                        "review_count": detail.get("review_count", 0),
                        "user_count": detail.get("user_count", 0),
                        "user_count_raw": detail.get("user_count_raw", ""),
                        "description": description,
                        "last_updated": detail.get("last_updated"),
                        "developer": detail.get("developer"),
                        "site": desc_parts.get("site"),
                    }

                    extensions.append(extension_info)

                except Exception as e:
                    self.logger.warning(f"解析第 {idx} 个插件时出错: {str(e)}", exc_info=True)
                    continue

            return extensions

        except Exception as e:
            self.logger.error(f"解析页面失败: {str(e)}", exc_info=True)
            return extensions

    async def parse_detail_page(self, url: str) -> Dict:
        """
        进入详情页抓取评分、评论数、用户数、更新时间、开发者、描述等信息
        """
        detail_page = await self.page.context.new_page()
        detail_page.set_default_timeout(self.page_timeout)

        result = {
            "rating": "N/A",
            "review_count": 0,
            "user_count": 0,
            "user_count_raw": "",
            "last_updated": None,
            "developer": None,
            "description": None,
        }

        try:
            await detail_page.goto(url, wait_until="networkidle")

            # 元描述作为功能说明
            try:
                meta_desc = await detail_page.get_attribute('meta[name="description"]', 'content')
                if meta_desc:
                    result["description"] = meta_desc.strip()
            except Exception:
                pass

            body_text = await detail_page.inner_text("body")

            # 评分与评论数
            rating_match = re.search(r"([0-5](?:\\.\\d)?)\\s*\\(\\s*[\\d,.]+\\s*个评分", body_text)
            if not rating_match:
                rating_match = re.search(r"([0-5](?:\\.\\d)?)\\s*星", body_text)
            if rating_match:
                result["rating"] = rating_match.group(1)

            reviews_match = re.search(r"([\\d,.]+)\\s*个评分", body_text)
            if reviews_match:
                result["review_count"] = format_number(reviews_match.group(1))

            # 用户数
            users_match = re.search(r"([\\d,.]+)\\s*用户", body_text)
            if users_match:
                raw = users_match.group(1)
                result["user_count_raw"] = raw
                result["user_count"] = format_number(raw)

            # 上次更新日期
            update_match = re.search(r"上次更新日期\\s*([0-9]{4}年[0-9]{1,2}月[0-9]{1,2}日)", body_text)
            if update_match:
                result["last_updated"] = update_match.group(1)

            # 开发者（邮箱或网站信息）
            dev_match = re.search(r"邮箱\\s*([\\w.+-]+@[\\w.-]+)", body_text)
            if dev_match:
                result["developer"] = dev_match.group(1)
            else:
                site_match = re.search(r"开发者\\s*\\n?\\s*(https?://\\S+)", body_text)
                if site_match:
                    result["developer"] = site_match.group(1)

            # 若无 meta 描述，尝试用“概述”后的首句
            if not result["description"]:
                overview_match = re.search(r"概述\\s*\\n+(.+?)\\n", body_text)
                if overview_match:
                    result["description"] = overview_match.group(1).strip()

        except Exception as e:
            self.logger.debug(f"详情页解析失败: {url} | {e}")
        finally:
            await detail_page.close()

        return result

    async def scrape_multiple_keywords(self, keywords: List[str], max_items: int) -> Dict[str, List[Dict]]:
        """
        批量抓取多个关键词
        
        参数:
            keywords: 关键词列表
            max_items: 每个关键词的最大抓取数量
        
        返回:
            {关键词: 插件列表} 的字典
        """
        results = {}
        
        for keyword in keywords:
            self.logger.info(f"\n{'='*50}")
            self.logger.info(f"正在处理关键词: {keyword}")
            self.logger.info(f"{'='*50}\n")
            
            extensions = await self.search_extensions(keyword, max_items)
            results[keyword] = extensions
            
            # 关键词之间随机延时（反爬）
            if keyword != keywords[-1]:  # 不是最后一个关键词
                self.logger.info("等待后继续下一个关键词...")
                RandomDelay.from_config(self.config)
        
        return results

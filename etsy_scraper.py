"""
Etsy Chrome 插件专项爬虫
针对 Project/chrome/etsy20251226/ 任务的定制脚本
"""

import asyncio
import pandas as pd
from pathlib import Path
from datetime import datetime
from playwright.async_api import async_playwright
from typing import List, Dict
import re


class EtsyPluginScraper:
    """Etsy 插件专项爬虫"""
    
    def __init__(self):
        self.base_url = "https://chromewebstore.google.com"
        self.search_url = "https://chromewebstore.google.com/search/etsy?hl=zh-CN"
        self.browser = None
        self.page = None
        self.extensions = []
        
        # 分类关键词映射
        self.category_mapping = {
            '电商运营工具': ['shop', 'management', 'listing', 'order', 'inventory', 'seller', 'store'],
            'SEO优化': ['seo', 'keywords', 'ranking', 'search', 'optimization', 'tags'],
            '数据分析': ['analytics', 'statistics', 'insights', 'data', 'metrics', 'report'],
            '设计辅助': ['design', 'mockup', 'image', 'photo', 'template', 'graphics'],
            '买家助手': ['shopping', 'buyer', 'price', 'wishlist', 'compare', 'deals'],
            '通知提醒': ['notification', 'alert', 'reminder', 'notify', 'updates'],
            '安全防护': ['security', 'protection', 'scam', 'fraud', 'safe'],
        }
    
    async def start(self):
        """启动浏览器"""
        print("🚀 正在启动浏览器...")
        playwright = await async_playwright().start()
        
        self.browser = await playwright.chromium.launch(
            headless=False,  # 显示浏览器便于调试
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            locale='zh-CN'
        )
        
        # 反检测
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        self.page = await context.new_page()
        self.page.set_default_timeout(60000)
        print("✅ 浏览器启动成功")
    
    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
            print("✅ 浏览器已关闭")
    
    def classify_extension(self, name: str, description: str) -> str:
        """
        根据插件名称和描述自动分类
        
        参数:
            name: 插件名称
            description: 插件描述
        
        返回:
            分类名称
        """
        text = f"{name} {description}".lower()
        
        # 统计每个分类的关键词匹配数
        scores = {}
        for category, keywords in self.category_mapping.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scores[category] = score
        
        # 返回得分最高的分类
        if scores:
            return max(scores, key=scores.get)
        else:
            return '其他工具'
    
    def parse_number(self, text: str) -> int:
        """
        解析数字字符串（支持 1K, 1M, 1万 等格式）
        
        参数:
            text: 数字文本
        
        返回:
            整数
        """
        if not text or text == 'N/A':
            return 0
        
        text = text.strip().replace(',', '').replace(' ', '')
        
        # 匹配数字和单位
        match = re.search(r'([\d.]+)([KMB万千百])?', text, re.IGNORECASE)
        if not match:
            return 0
        
        number = float(match.group(1))
        unit = match.group(2)
        
        if unit:
            unit = unit.upper()
            if unit in ['K', '千']:
                number *= 1000
            elif unit in ['M', '百万']:
                number *= 1000000
            elif unit == 'B':
                number *= 1000000000
            elif unit == '万':
                number *= 10000
            elif unit == '百':
                number *= 100
        
        return int(number)
    
    async def scroll_to_load_all(self, target_count: int = 100):
        """
        滚动页面加载所有插件
        
        参数:
            target_count: 目标数量
        """
        print(f"📜 开始滚动加载，目标: {target_count} 个插件")
        
        scroll_count = 0
        max_scrolls = 50
        previous_count = 0
        no_change_count = 0
        
        while scroll_count < max_scrolls:
            # 获取当前插件数量
            current_count = await self.page.locator('div[role="listitem"]').count()
            
            print(f"   当前已加载: {current_count} 个插件", end='\r')
            
            # 如果数量没有变化
            if current_count == previous_count:
                no_change_count += 1
                # 连续3次没变化，说明到底了
                if no_change_count >= 3:
                    print(f"\n✅ 已到达页面底部，共加载 {current_count} 个插件")
                    break
            else:
                no_change_count = 0
            
            # 如果达到目标数量
            if current_count >= target_count:
                print(f"\n✅ 已达到目标数量: {current_count} 个插件")
                break
            
            # 滚动到底部
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            
            # 等待加载
            await asyncio.sleep(2)
            
            previous_count = current_count
            scroll_count += 1
        
        final_count = await self.page.locator('div[role="listitem"]').count()
        print(f"\n📊 最终加载了 {final_count} 个插件")
    
    async def parse_extension_card(self, card, rank: int) -> Dict:
        """
        解析单个插件卡片
        
        参数:
            card: 页面元素
            rank: 排名
        
        返回:
            插件信息字典
        """
        try:
            # 插件名称
            name = "N/A"
            name_locator = card.locator('h3, [role="heading"]').first
            if await name_locator.count() > 0:
                name = await name_locator.text_content()
                name = name.strip() if name else "N/A"
            
            # 插件链接
            url = ""
            link_locator = card.locator('a').first
            if await link_locator.count() > 0:
                href = await link_locator.get_attribute('href')
                if href:
                    url = f"{self.base_url}{href}" if not href.startswith('http') else href
            
            # 评分
            rating = "N/A"
            rating_locator = card.locator('[aria-label*="评分"], [aria-label*="rating"], [aria-label*="星"], [aria-label*="star"]').first
            if await rating_locator.count() > 0:
                aria_label = await rating_locator.get_attribute('aria-label')
                if aria_label:
                    match = re.search(r'([\d.]+)', aria_label)
                    if match:
                        rating = match.group(1)
            
            # 评论数 - 通过多种方式查找
            reviews_count = 0
            
            # 方法1: 查找包含"评论"或"reviews"的元素
            reviews_locator = card.locator('text=/.*评论|.*reviews|.*评价|.*ratings/i').first
            if await reviews_locator.count() > 0:
                reviews_text = await reviews_locator.text_content()
                if reviews_text:
                    reviews_count = self.parse_number(reviews_text)
            
            # 方法2: 如果没找到，尝试在 aria-label 中查找
            if reviews_count == 0:
                all_texts = await card.locator('*').all_text_contents()
                for text in all_texts:
                    if '评论' in text or 'review' in text.lower():
                        reviews_count = self.parse_number(text)
                        if reviews_count > 0:
                            break
            
            # 用户数
            user_count_text = "N/A"
            user_count = 0
            user_locator = card.locator('text=/.*位用户|.*users|.*使用者/i').first
            if await user_locator.count() > 0:
                user_count_text = await user_locator.text_content()
                if user_count_text:
                    user_count = self.parse_number(user_count_text)
            
            # 功能说明/描述
            description = "N/A"
            desc_locator = card.locator('div[jsname], div[class*="desc"], p').first
            if await desc_locator.count() > 0:
                desc = await desc_locator.text_content()
                if desc and len(desc.strip()) > 10:  # 确保不是空描述
                    description = desc.strip()
            
            # 如果描述太短，尝试其他元素
            if description == "N/A" or len(description) < 20:
                all_p = await card.locator('p, div[class*="text"], span').all()
                for elem in all_p:
                    text = await elem.text_content()
                    if text and len(text.strip()) > 20 and '评' not in text and '用户' not in text:
                        description = text.strip()
                        break
            
            # 自动分类
            category = self.classify_extension(name, description)
            
            return {
                '排名': rank,
                '插件名称': name,
                '分类': category,
                '链接': url,
                '评分': rating,
                '评论数': reviews_count,
                '功能说明': description,
                '用户数': user_count_text,
                '用户数(数字)': user_count,
            }
            
        except Exception as e:
            print(f"\n⚠️  解析第 {rank} 个插件时出错: {str(e)}")
            return None
    
    async def scrape(self, max_items: int = 100):
        """
        执行爬取任务
        
        参数:
            max_items: 最大抓取数量
        """
        print(f"\n🎯 开始爬取 Etsy Chrome 插件（目标: {max_items} 个）")
        print("="*70)
        
        # 访问搜索页面
        print(f"📍 正在访问: {self.search_url}")
        await self.page.goto(self.search_url, wait_until='domcontentloaded')
        print("✅ 页面加载完成，等待内容渲染...")
        
        # 等待更长时间让内容渲染
        await asyncio.sleep(5)
        
        # 调试：检查页面内容
        print("🔍 检查页面结构...")
        
        # 尝试多种选择器
        selectors_to_try = [
            'div[role="listitem"]',
            '[role="listitem"]',
            'article',
            'div[jsname]',
            'a[href*="/detail/"]'
        ]
        
        for selector in selectors_to_try:
            count = await self.page.locator(selector).count()
            print(f"   {selector}: {count} 个元素")
            if count > 0:
                print(f"   ✅ 找到了！使用选择器: {selector}")
                break
        
        # 滚动加载更多
        await self.scroll_to_load_all(max_items)
        
        # 获取所有插件卡片
        cards = await self.page.locator('div[role="listitem"]').all()
        total_cards = min(len(cards), max_items)
        
        print(f"\n🔍 开始解析插件信息...")
        print("="*70)
        
        # 解析每个插件
        for i in range(total_cards):
            try:
                card = cards[i]
                rank = i + 1
                
                extension_data = await self.parse_extension_card(card, rank)
                
                if extension_data:
                    self.extensions.append(extension_data)
                    
                    # 每10个显示一次进度
                    if rank % 10 == 0:
                        print(f"✅ 已解析: {rank}/{total_cards}")
                    
                    # 每50个保存一次中间结果
                    if rank % 50 == 0:
                        self.save_intermediate_results()
                
            except Exception as e:
                print(f"⚠️  第 {i+1} 个插件解析失败: {str(e)}")
                continue
        
        print(f"\n✨ 解析完成！共获取 {len(self.extensions)} 个插件信息")
        return self.extensions
    
    def save_intermediate_results(self):
        """保存中间结果到 2_Process result"""
        if not self.extensions:
            return
        
        process_file = Path("/Users/cui/Documents/product_research/Project/chrome/etsy20251226/2_Process result")
        
        # 读取现有内容
        with open(process_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新状态
        current_count = len(self.extensions)
        content = re.sub(
            r'- \*\*已爬取数量\*\*：\d+ / 100',
            f'- **已爬取数量**：{current_count} / 100',
            content
        )
        
        # 更新时间
        now = datetime.now().strftime('%Y-%m-%d %H:%M')
        content = re.sub(
            r'- \*\*最后更新时间\*\*：.*',
            f'- **最后更新时间**：{now}',
            content
        )
        
        # 更新状态
        if current_count > 0:
            content = content.replace('等待爬取', '正在爬取中...')
        
        # 保存
        with open(process_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   💾 已保存中间结果到 2_Process result ({current_count} 条)")
    
    def save_to_excel(self, output_path: str):
        """
        保存为 Excel 文件
        
        参数:
            output_path: 输出文件路径
        """
        if not self.extensions:
            print("⚠️  没有数据可保存")
            return
        
        df = pd.DataFrame(self.extensions)
        
        # 调整列顺序
        columns = ['排名', '插件名称', '分类', '链接', '评分', '评论数', '功能说明', '用户数']
        df = df[columns]
        
        # 保存为 Excel
        df.to_excel(output_path, index=False, sheet_name='Etsy插件Top100', engine='openpyxl')
        print(f"✅ 已保存到: {output_path}")
        
        return output_path
    
    def update_process_result(self):
        """更新 2_Process result 文件中的样本数据"""
        if not self.extensions:
            return
        
        process_file = Path("/Users/cui/Documents/product_research/Project/chrome/etsy20251226/2_Process result")
        
        with open(process_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 找到表格起始位置
        table_start = -1
        for i, line in enumerate(lines):
            if '| 排名 | 插件名称 | 分类 | 评分 | 评论数 | 功能说明 | 链接 |' in line:
                table_start = i + 2  # 跳过分隔线
                break
        
        if table_start == -1:
            print("⚠️  未找到表格位置")
            return
        
        # 生成前10个插件的表格行
        new_rows = []
        for ext in self.extensions[:10]:
            # 截短功能说明
            desc = ext['功能说明'][:30] + '...' if len(ext['功能说明']) > 30 else ext['功能说明']
            row = f"| {ext['排名']} | {ext['插件名称']} | {ext['分类']} | {ext['评分']} | {ext['评论数']} | {desc} | [链接]({ext['链接']}) |\n"
            new_rows.append(row)
        
        # 替换表格内容
        lines[table_start:table_start+10] = new_rows
        
        # 更新统计信息
        current_count = len(self.extensions)
        now = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        content = ''.join(lines)
        content = re.sub(
            r'- \*\*已爬取数量\*\*：\d+ / 100',
            f'- **已爬取数量**：{current_count} / 100',
            content
        )
        content = re.sub(
            r'- \*\*最后更新时间\*\*：.*',
            f'- **最后更新时间**：{now}',
            content
        )
        content = content.replace('- **数据状态**：等待爬取', f'- **数据状态**：已完成 {current_count} 条')
        
        # 添加分类统计
        category_counts = {}
        for ext in self.extensions:
            category = ext['分类']
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # 更新分类统计表格
        for category, count in category_counts.items():
            percentage = (count / current_count * 100) if current_count > 0 else 0
            pattern = rf'\| {re.escape(category)} \| \d+ \| [\d.]+% \|'
            replacement = f'| {category} | {count} | {percentage:.1f}% |'
            content = re.sub(pattern, replacement, content)
        
        # 保存
        with open(process_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 已更新 2_Process result 文件")


async def main():
    """主函数"""
    scraper = EtsyPluginScraper()
    
    try:
        # 启动浏览器
        await scraper.start()
        
        # 执行爬取
        extensions = await scraper.scrape(max_items=100)
        
        # 更新过程结果文件
        scraper.update_process_result()
        
        # 保存为 Excel
        output_path = "/Users/cui/Documents/product_research/Project/chrome/etsy20251226/chrome_etsy_top100_20241226.xlsx"
        scraper.save_to_excel(output_path)
        
        # 关闭浏览器
        await scraper.close()
        
        print("\n" + "="*70)
        print("🎉 任务完成！")
        print("="*70)
        print(f"📊 共抓取: {len(extensions)} 个插件")
        print(f"📁 文件位置: {output_path}")
        print(f"📝 过程记录: Project/chrome/etsy20251226/2_Process result")
        
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())


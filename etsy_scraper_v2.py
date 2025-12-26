"""
Etsy Chrome 插件爬虫 - 最终版本
使用正确的Chrome Store结构
"""

import asyncio
import pandas as pd
from pathlib import Path
from datetime import datetime
from playwright.async_api import async_playwright
import re


class EtsyChromeExtensionScraper:
    """Etsy Chrome插件爬虫"""
    
    def __init__(self):
        self.base_url = "https://chromewebstore.google.com"
        # 使用英文界面，更稳定
        self.search_url = "https://chromewebstore.google.com/search/etsy?hl=en"
        self.browser = None
        self.page = None
        self.extensions = []
        
        # 分类关键词
        self.category_keywords = {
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
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            locale='en-US'
        )
        
        self.page = await context.new_page()
        self.page.set_default_timeout(60000)
        print("✅ 浏览器启动成功")
    
    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
    
    def classify(self, name: str, desc: str) -> str:
        """自动分类"""
        text = f"{name} {desc}".lower()
        scores = {}
        
        for category, keywords in self.category_keywords.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[category] = score
        
        return max(scores, key=scores.get) if scores else '其他工具'
    
    def parse_number(self, text: str) -> int:
        """解析数字"""
        if not text:
            return 0
        
        text = str(text).strip().replace(',', '').lower()
        
        match = re.search(r'([\d.]+)([km])?', text)
        if not match:
            return 0
        
        num = float(match.group(1))
        unit = match.group(2)
        
        if unit == 'k':
            num *= 1000
        elif unit == 'm':
            num *= 1000000
        
        return int(num)
    
    async def scrape(self, max_items: int = 100):
        """执行爬取"""
        print(f"\n🎯 开始爬取 Etsy Chrome 插件（目标: {max_items} 个）")
        print("="*70)
        
        print(f"📍 访问: {self.search_url}")
        await self.page.goto(self.search_url, wait_until='domcontentloaded')
        print("✅ 页面加载完成")
        
        # 等待加载
        await asyncio.sleep(5)
        
        print("📜 开始滚动加载...")
        
        # 多次滚动以确保加载所有结果
        previous_count = 0
        no_change_count = 0
        
        for i in range(30):  # 增加滚动次数
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2.5)
            
            # 检查当前插件数
            current_count = await self.page.locator('a[href*="/detail/"]').count()
            
            if current_count == previous_count:
                no_change_count += 1
                if no_change_count >= 5:  # 连续5次没变化就停止
                    print(f"\n   已到达底部，共 {current_count} 个")
                    break
            else:
                no_change_count = 0
                previous_count = current_count
            
            print(f"   滚动 {i+1}, 当前: {current_count} 个插件", end='\r')
        
        print("\n🔍 查找插件链接...")
        
        # 查找所有指向详情页的链接
        links = await self.page.locator('a[href*="/detail/"]').all()
        print(f"✅ 找到 {len(links)} 个插件")
        
        # 提取链接
        extension_urls = []
        for link in links[:max_items]:
            href = await link.get_attribute('href')
            if href:
                # 处理相对路径
                if href.startswith('./'):
                    href = href[2:]  # 去掉 ./
                if href.startswith('detail/'):
                    href = '/' + href  # 加上斜杠
                
                full_url = f"{self.base_url}{href}" if href.startswith('/') else href
                if full_url not in extension_urls:
                    extension_urls.append(full_url)
                    print(f"   [{len(extension_urls)}] {full_url[:80]}...")  # 调试输出
        
        print(f"📊 共 {len(extension_urls)} 个唯一插件")
        
        # 访问每个插件的详情页
        print("\n🔍 开始采集详细信息...")
        print("="*70)
        
        for i, url in enumerate(extension_urls[:max_items], 1):
            try:
                data = await self.scrape_detail_page(url, i)
                if data:
                    self.extensions.append(data)
                    print(f"✅ [{i}/{len(extension_urls[:max_items])}] {data['插件名称']}")
                    
                    if i % 50 == 0:
                        self.save_intermediate()
                
                await asyncio.sleep(1)  # 延时
                
            except Exception as e:
                print(f"❌ [{i}] 失败: {str(e)}")
                continue
        
        print(f"\n✨ 采集完成！共 {len(self.extensions)} 个插件")
        return self.extensions
    
    async def scrape_detail_page(self, url: str, rank: int) -> dict:
        """采集详情页信息"""
        await self.page.goto(url, wait_until='domcontentloaded')
        await asyncio.sleep(2)
        
        # 插件名称
        name = "N/A"
        name_elem = self.page.locator('h1').first
        if await name_elem.count() > 0:
            name = await name_elem.text_content()
            name = name.strip() if name else "N/A"
        
        # 评分
        rating = "N/A"
        rating_elem = self.page.locator('[aria-label*="rating"], [aria-label*="star"]').first
        if await rating_elem.count() > 0:
            aria = await rating_elem.get_attribute('aria-label')
            if aria:
                match = re.search(r'([\d.]+)', aria)
                if match:
                    rating = match.group(1)
        
        # 评论数
        reviews = 0
        reviews_elem = self.page.locator('text=/.*review|.*rating/i').first
        if await reviews_elem.count() > 0:
            text = await reviews_elem.text_content()
            if text:
                reviews = self.parse_number(text)
        
        # 用户数
        users = "N/A"
        users_count = 0
        users_elem = self.page.locator('text=/.*user/i').first
        if await users_elem.count() > 0:
            users = await users_elem.text_content()
            users = users.strip() if users else "N/A"
            users_count = self.parse_number(users)
        
        # 描述
        desc = "N/A"
        desc_elem = self.page.locator('meta[name="description"]').first
        if await desc_elem.count() > 0:
            desc = await desc_elem.get_attribute('content')
            desc = desc.strip() if desc else "N/A"
        
        # 分类
        category = self.classify(name, desc)
        
        return {
            '排名': rank,
            '插件名称': name,
            '分类': category,
            '链接': url,
            '评分': rating,
            '评论数': reviews,
            '功能说明': desc,
            '用户数': users,
            '用户数(数字)': users_count,
        }
    
    def save_intermediate(self):
        """保存中间结果"""
        if not self.extensions:
            return
        
        df = pd.DataFrame(self.extensions)
        temp_file = '/Users/cui/Documents/product_research/etsy_temp.xlsx'
        df.to_excel(temp_file, index=False, engine='openpyxl')
        print(f"   💾 已保存中间结果: {len(self.extensions)} 条")
    
    def save_final(self, output_path: str):
        """保存最终结果"""
        if not self.extensions:
            print("⚠️  没有数据")
            return
        
        df = pd.DataFrame(self.extensions)
        columns = ['排名', '插件名称', '分类', '链接', '评分', '评论数', '功能说明', '用户数']
        df = df[columns]
        
        df.to_excel(output_path, index=False, sheet_name='Etsy插件Top100', engine='openpyxl')
        print(f"✅ 已保存到: {output_path}")
    
    def update_process_file(self):
        """更新过程结果文件"""
        if not self.extensions:
            return
        
        file_path = Path("/Users/cui/Documents/product_research/Project/chrome/etsy20251226/2_Process result")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新统计
        count = len(self.extensions)
        now = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        content = re.sub(r'- \*\*已爬取数量\*\*：\d+ / 100', f'- **已爬取数量**：{count} / 100', content)
        content = re.sub(r'- \*\*最后更新时间\*\*：.*', f'- **最后更新时间**：{now}', content)
        content = content.replace('等待爬取', f'已完成 {count} 条')
        
        # 更新前10条数据
        if '| 1 | - | - |' in content:
            table_rows = []
            for ext in self.extensions[:10]:
                desc = ext['功能说明'][:30] + '...' if len(ext['功能说明']) > 30 else ext['功能说明']
                row = f"| {ext['排名']} | {ext['插件名称']} | {ext['分类']} | {ext['评分']} | {ext['评论数']} | {desc} | [链接]({ext['链接']}) |"
                table_rows.append(row)
            
            # 替换表格
            lines = content.split('\n')
            new_lines = []
            in_table = False
            row_count = 0
            
            for line in lines:
                if '| 1 | - | - |' in line:
                    in_table = True
                    new_lines.extend(table_rows)
                    row_count = 1
                    continue
                
                if in_table and row_count < 10:
                    if line.startswith('| '):
                        row_count += 1
                        continue
                    else:
                        in_table = False
                
                new_lines.append(line)
            
            content = '\n'.join(new_lines)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ 已更新 2_Process result")


async def main():
    scraper = EtsyChromeExtensionScraper()
    
    try:
        await scraper.start()
        await scraper.scrape(100)
        
        # 保存结果
        output = "/Users/cui/Documents/product_research/Project/chrome/etsy20251226/chrome_etsy_top100_20241226.xlsx"
        scraper.save_final(output)
        scraper.update_process_file()
        
        await scraper.close()
        
        print("\n" + "="*70)
        print("🎉 任务完成！")
        print("="*70)
        print(f"📊 共采集: {len(scraper.extensions)} 个插件")
        print(f"📁 文件: {output}")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())


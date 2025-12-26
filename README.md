# 产品研究项目 (Product Research)

## 📖 项目简介

这是一个用于抓取和分析 Chrome 插件商店数据的自动化工具。可以根据关键词搜索插件，收集插件的名称、评分、用户数量、链接等信息，并导出为 Excel 文件供分析使用。

---

## 🎯 项目功能

### 核心功能
1. **多关键词搜索**：支持批量搜索多个关键词，扩大覆盖面
2. **智能加载**：
   - ✅ **自动点击"加载更多"按钮**（关键突破！）
   - ✅ 支持多语言界面（中文、英文等）
   - ✅ 从10个插件扩展到185+个
3. **完整数据抓取**：提取插件的详细信息
   - 插件名称
   - 插件链接  
   - 评分（1-5分）
   - 评论数
   - 用户数量
   - 插件描述
   - 搜索排名
   - 自动分类

4. **反爬虫机制**：
   - 随机延时
   - User-Agent 轮换
   - 移除 WebDriver 标识
   - 模拟真实用户点击行为

5. **数据导出**：将结果保存为 Excel 文件，方便后续分析

6. **多数据源整合**：支持与第三方数据源（Chrome-Stats等）交叉验证

---

## 📁 项目结构

```
product_research/
├── src/                    # 源代码目录
│   ├── scraper.py         # 爬虫核心模块
│   ├── storage.py         # 数据存储模块
│   └── utils.py           # 工具函数（延时、UA轮换、数字格式化等）
│
├── config/                 # 配置文件目录
│   └── settings.yaml      # 项目配置文件
│
├── data/                   # 数据存储目录
│   ├── raw/               # 原始数据（未处理）
│   └── processed/         # 处理后的数据（已清洗）
│
├── Project/               # 📋 项目管理目录（重要！）
│   └── {platform}/        # 平台名称（如 chrome, shopify, wordpress）
│       └── {keyword}{date}/  # 任务文件夹（如 etsy20251226）
│           ├── 0_Progress record    # 进度追踪记录
│           ├── 1_Demand             # 需求文档（明确目标和标准）
│           ├── 2_Process result     # 过程结果（可修改迭代）
│           └── 3_Final result       # 最终交付成果
│
├── analysis/              # 数据分析相关文件
├── logs/                  # 日志文件目录
├── requirements.txt       # Python 依赖包列表
├── check_env.py          # 环境检查工具
├── main.py               # 主程序入口
└── README.md             # 项目说明文档（本文件）
```

### 📋 Project 文件夹说明

**作用**：项目管理和任务追踪的核心目录

#### 目录结构规则
```
Project/
  ├── chrome/              # Google Chrome 插件商店
  │   ├── etsy20251226/   # Etsy 关键词调研（2024-12-26）
  │   └── shopify20251227/
  ├── shopify/             # Shopify 应用市场
  │   └── wordpress20251229/
  └── wordpress/           # WordPress 插件目录
      └── ecommerce20251230/
```

#### 每个任务文件夹包含 4 个文件

| 文件名 | 作用 | 更新频率 | 负责人 |
|--------|------|---------|--------|
| **0_Progress record** | 记录任务进度、问题和关键节点 | 实时更新 | 执行者 |
| **1_Demand** | 明确需求、数据字段、验收标准 | 任务开始时确定 | 需求方 |
| **2_Process result** | 记录中间结果，可随时修改 | 过程中持续更新 | 执行者 |
| **3_Final result** | 最终交付的完整报告和数据 | 任务结束时生成 | 执行者 |

#### 使用场景
1. **新建任务**：创建 `Project/{platform}/{keyword}{date}/` 文件夹
2. **明确需求**：编写 `1_Demand`，定义目标和标准
3. **追踪进度**：在 `0_Progress record` 中更新完成情况
4. **迭代优化**：在 `2_Process result` 中记录中间数据
5. **交付成果**：整理到 `3_Final result` 并归档

#### 优势
- ✅ **可追溯**：每个任务有独立历史记录
- ✅ **可扩展**：支持多平台、多关键词管理
- ✅ **可协作**：需求和结果分离，便于团队协作
- ✅ **可复用**：历史任务可作为模板参考

---

## 🛠️ 技术栈

### 核心依赖
- **Playwright (1.40.0)**：浏览器自动化框架，用于模拟真实用户访问网页
- **Pandas (2.1.4)**：数据处理和分析
- **openpyxl (3.1.2)**：Excel 文件读写

### 辅助工具
- **PyYAML (6.0.1)**：配置文件管理
- **tqdm (4.66.1)**：进度条显示
- **fake-useragent (1.4.0)**：User-Agent 随机生成
- **coloredlogs (15.0.1)**：美化控制台日志输出
- **jsonschema (4.20.0)**：数据验证
- **matplotlib & seaborn**：数据可视化（可选）

---

## 🚀 安装与使用

### 1. 环境要求
- Python 3.8 或更高版本
- macOS / Linux / Windows 系统

### 2. 安装依赖

在项目根目录执行以下命令：

```bash
pip install -r requirements.txt
```

### 3. 安装 Playwright 浏览器

首次使用需要安装 Chromium 浏览器：

```bash
playwright install chromium
```

### 4. 配置文件

编辑 `config/settings.yaml` 文件，根据需要调整参数：

```yaml
target:
  base_url: https://chromewebstore.google.com
  search_url: https://chromewebstore.google.com/search/{keyword}

browser:
  headless: false          # 是否无头模式（true=不显示浏览器窗口）
  viewport:
    width: 1920
    height: 1080
  locale: zh-CN            # 浏览器语言

scraper:
  page_timeout: 30000      # 页面加载超时时间（毫秒）
  scroll:
    max_scrolls: 20        # 最大滚动次数
    pause_time_range:      # 每次滚动后的等待时间范围（秒）
      - 1
      - 3
```

### 5. 运行示例

```python
import asyncio
from src.scraper import ChromeStoreScraper
import yaml
import logging

# 加载配置
with open('config/settings.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# 创建日志记录器
logger = logging.getLogger(__name__)

# 创建爬虫实例
scraper = ChromeStoreScraper(config, logger)

async def main():
    await scraper.start()
    
    # 搜索关键词
    keywords = ['productivity', 'shopping', 'video']
    results = await scraper.scrape_multiple_keywords(keywords, max_items=20)
    
    await scraper.close()
    
    # 处理结果...
    print(results)

asyncio.run(main())
```

---

## 📝 代码说明

### 核心类：`ChromeStoreScraper`

#### 初始化方法 `__init__(config, logger)`
- **功能**：初始化爬虫，加载配置参数
- **参数**：
  - `config`: 配置字典（从 settings.yaml 加载）
  - `logger`: 日志记录器

#### 方法列表

| 方法名 | 功能说明 | 参数 | 返回值 |
|--------|---------|------|--------|
| `start()` | 启动浏览器 | 无 | 无 |
| `close()` | 关闭浏览器 | 无 | 无 |
| `search_extensions(keyword, max_items)` | 搜索指定关键词的插件 | keyword: 关键词<br>max_items: 最大抓取数量 | 插件信息列表 |
| `scroll_to_load_more(target_count)` | 滚动页面加载更多内容 | target_count: 目标数量 | 无 |
| `parse_extensions(max_items)` | 解析页面中的插件信息 | max_items: 最多解析数量 | 插件信息列表 |
| `parse_card(card, index)` | 解析单个插件卡片 | card: 页面元素<br>index: 排名 | 插件信息字典 |
| `scrape_multiple_keywords(keywords, max_items)` | 批量抓取多个关键词 | keywords: 关键词列表<br>max_items: 每个关键词的最大数量 | {关键词: 插件列表} 字典 |

---

## 🔧 开发工具安装记录

### 2024年12月26日 - 工具安装

#### 1. Claude Code CLI 工具
**状态**：✅ 已安装成功

- **版本**：2.0.76
- **安装位置**：`~/.local/bin/claude`
- **安装方法**：
  ```bash
  curl -fsSL https://claude.ai/install.sh | bash
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
  ```

- **验证安装**：
  ```bash
  claude --version
  # 输出: 2.0.76 (Claude Code)
  ```

- **使用方法**：
  ```bash
  claude --help  # 查看帮助
  claude         # 启动 Claude Code
  ```

#### 2. OpenAI Codex CLI 工具（Code X）
**状态**：✅ 已安装成功

- **版本**：codex-cli 0.77.0
- **安装位置**：`/opt/homebrew/bin/codex`
- **安装方法**：
  ```bash
  npm install -g @openai/codex
  ```

- **验证安装**：
  ```bash
  codex --version
  # 输出: codex-cli 0.77.0
  ```

- **首次使用**：
  ```bash
  codex login    # 登录 ChatGPT 账户
  codex          # 启动交互式 agent
  codex exec "任务描述"  # 执行编程任务
  codex review   # 代码审查
  ```

- **使用方法**：
  ```bash
  codex --help   # 查看帮助
  codex          # 启动交互式 agent 编程助手
  codex exec "任务"  # 快速执行编程任务
  codex review   # 审查代码
  codex apply    # 应用代码更改
  ```

**注意**：使用 Codex CLI 需要 ChatGPT Plus、Pro、Business、Edu 或 Enterprise 账户

#### 3. 代码编辑器检查
**状态**：✅ 已确认安装

系统中已安装以下代码编辑器：
- **Cursor**（当前使用中）- AI 增强的代码编辑器
- **Visual Studio Code** - 微软的代码编辑器

安装位置：`/Applications/`

---

## 📊 数据格式说明

### 插件信息字典结构

```python
{
    'rank': 1,                          # 搜索排名
    'name': '插件名称',                  # 插件名称
    'url': 'https://...',               # 插件详情页链接
    'rating': '4.5',                    # 评分（1-5分）
    'user_count_raw': '1.5K',          # 原始用户数量文本
    'user_count': 1500,                # 格式化后的用户数量（数字）
    'description': '插件描述...'        # 插件简介
}
```

---

## ⚠️ 注意事项

1. **爬虫频率**：请合理设置延时，避免过于频繁的请求
2. **数据准确性**：网页结构可能变化，如遇到数据抓取失败，请检查选择器是否需要更新
3. **网络环境**：建议在稳定的网络环境下使用
4. **使用限制**：请遵守 Chrome 应用商店的使用条款
5. **日志文件**：定期清理 `logs/` 目录避免占用过多空间

---

## 🐛 常见问题

### 问题1：Playwright 浏览器未安装
**解决方法**：
```bash
playwright install chromium
```

### 问题2：页面加载超时
**解决方法**：
- 检查网络连接
- 增加 `config/settings.yaml` 中的 `page_timeout` 值

### 问题3：找不到页面元素
**解决方法**：
- 检查网页结构是否变化
- 更新 `scraper.py` 中的选择器

### 问题4：Claude Code 命令找不到
**解决方法**：
```bash
export PATH="$HOME/.local/bin:$PATH"
# 或重新打开终端窗口
```

---

## 💡 Chrome Store 爬虫最佳实践

### ⚠️ 重要发现：处理"加载更多"按钮（2024-12-26）

#### 问题背景
在爬取 Chrome Web Store 时，最初只能获取 10 个插件，但实际搜索结果有 185+ 个。

**根本原因**：Chrome Store 使用"加载更多"按钮分页，而不是自动无限滚动。

#### 错误方法 ❌
```python
# 只做滚动，不点击按钮
for i in range(30):
    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    await asyncio.sleep(2)
    
# 结果：只能获取初始的 10 个插件
```

#### 正确方法 ✅
```python
# 滚动 + 点击"加载更多"按钮
while True:
    # 1. 滚动到底部（让按钮出现）
    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    await asyncio.sleep(2)
    
    # 2. 查找并点击"加载更多"按钮
    button = page.locator('button:has-text("加载更多")').first
    
    if await button.is_visible():
        await button.click()
        print(f"✓ 点击了'加载更多'")
        await asyncio.sleep(3)  # 等待新内容加载
    else:
        # 没有按钮了，已经到底
        break
    
    # 3. 检查当前插件数量
    current_count = await page.locator('a[href*="/detail/"]').count()
    print(f"当前: {current_count} 个插件")
```

#### 效果对比

| 方法 | 初始数量 | 最终数量 | 增长 |
|------|---------|---------|------|
| 只滚动 ❌ | 10 | 10 | 0% |
| 滚动+点击按钮 ✅ | 10 | 185+ | 1750% |

#### 多语言支持

不同语言界面的按钮文本不同，需要适配：

```python
# 支持多种语言的选择器
button_selectors = [
    'button:has-text("Show more")',      # 英文
    'button:has-text("Load more")',       # 英文变体
    'button:has-text("加载更多")',         # 中文
    'button:has-text("显示更多")',         # 中文变体
    'button:has-text("もっと見る")',       # 日文
    '[role="button"]:has-text("more")',   # 通用
]

for selector in button_selectors:
    button = page.locator(selector).first
    if await button.is_visible():
        await button.click()
        break
```

---

### 🔍 多关键词搜索策略

#### 为什么需要多关键词

Chrome Store 的搜索是**相关性排序**，不是穷举所有结果：

```
搜索 "etsy" → 只返回名称中直接包含 "etsy" 的插件
```

但实际上很多相关插件：
- 名称不含目标词（如 "Alura: All-in-One Seller Solution"）
- 描述中提到但标题没有
- 功能相关但关键词不同

#### 单一关键词 vs 多关键词

| 搜索策略 | 覆盖范围 | 优势 | 劣势 |
|---------|---------|------|------|
| **单一关键词** | 窄 | 精确、快速 | 遗漏大量相关插件 |
| **多关键词** | 广 | 全面、完整 | 耗时、需要去重 |

#### 推荐实施方案

**方案 A：核心词 + 功能词**

```python
keywords = [
    # 核心关键词
    "etsy",
    
    # 功能扩展
    "etsy seller",
    "etsy seo",
    "etsy analytics",
    "etsy tools",
    "etsy pod",
    "etsy listing",
    "etsy shop",
    
    # 业务场景
    "etsy order export",
    "etsy keyword research",
    "etsy product research",
]

# 批量搜索并去重
all_plugins = {}
for keyword in keywords:
    plugins = search(keyword)
    for plugin in plugins:
        plugin_id = extract_id(plugin['url'])
        if plugin_id not in all_plugins:
            all_plugins[plugin_id] = plugin
```

**方案 B：关键词 + 分类浏览**

```python
# 1. 关键词搜索
keyword_results = search("etsy")

# 2. 访问每个插件详情页
for plugin in keyword_results:
    details = get_plugin_details(plugin['url'])
    
    # 3. 获取"相似插件"推荐
    similar = get_similar_plugins(plugin['url'])
    all_plugins.extend(similar)

# 4. 递归发现，直到没有新插件
```

**方案 C：多数据源融合**

```python
# 数据源1：Chrome Store 直接搜索
chrome_store_data = search_chrome_store("etsy")

# 数据源2：Chrome-Stats.com 统计网站
chrome_stats_data = fetch_from_chrome_stats("etsy")

# 数据源3：分类浏览
category_data = browse_category("Shopping", filter="etsy")

# 融合去重
final_data = merge_and_deduplicate([
    chrome_store_data,
    chrome_stats_data,
    category_data
])
```

#### 实际效果对比（Etsy 案例）

| 搜索策略 | 发现数量 | 数据来源 | 耗时 |
|---------|---------|---------|------|
| 单一关键词 "etsy" | 10 个 | Chrome Store | 5 分钟 |
| 单一关键词 + 点击按钮 | 185 个 | Chrome Store | 15 分钟 |
| 多关键词搜索 | 70+ 个 | 多源验证 | 30 分钟 |
| **最佳组合** | **200+ 个** | 所有方法结合 | 45 分钟 |

---

### 🎯 完整采集策略（推荐工作流）

#### 阶段一：快速探索（5-10分钟）
```python
# 1. 单一核心关键词 + 点击按钮
plugins = search_with_load_more("etsy", max_count=100)
print(f"快速发现: {len(plugins)} 个插件")
```

**目标**：快速了解市场规模，获取核心插件列表

---

#### 阶段二：深度挖掘（20-30分钟）
```python
# 2. 多关键词搜索
extended_keywords = [
    "etsy seller tools",
    "etsy seo",
    "etsy analytics",
]

for keyword in extended_keywords:
    more_plugins = search_with_load_more(keyword, max_count=50)
    plugins.extend(more_plugins)

# 3. 去重
unique_plugins = deduplicate_by_id(plugins)
print(f"扩展后: {len(unique_plugins)} 个插件")
```

**目标**：覆盖不同功能维度，发现名称不含核心词的相关插件

---

#### 阶段三：交叉验证（10-15分钟）
```python
# 4. 与第三方数据源交叉验证
chrome_stats_data = fetch_third_party_source("etsy")

# 5. 合并并标记数据来源
final_plugins = merge_with_source_tracking([
    {"source": "chrome_store", "data": unique_plugins},
    {"source": "chrome_stats", "data": chrome_stats_data},
])

print(f"最终: {len(final_plugins)} 个插件")
```

**目标**：提高数据完整性，发现遗漏插件

---

### 📝 经验总结

#### 关键教训

1. **不要过度依赖单一数据源**
   - Chrome Store 的搜索有意限制结果
   - 需要主动点击"加载更多"按钮
   - 单一关键词无法覆盖所有相关插件

2. **要理解"相关性"的业务含义**
   - 技术相关性：关键词精确匹配 ✗
   - 业务相关性：功能和场景相关 ✓

3. **多方法组合效果最佳**
   - 点击"加载更多"：获取官方排名
   - 多关键词搜索：扩大覆盖面
   - 第三方数据源：交叉验证

4. **数据质量 > 数据数量**
   - 10个高质量数据 > 100个低质量数据
   - 但在有条件时，应追求"高质量+高数量"

#### 适用场景

| 场景 | 推荐策略 | 预期结果 |
|------|---------|---------|
| **快速调研** | 单关键词 + 点击按钮 | 50-200个 |
| **全面分析** | 多关键词 + 多数据源 | 200-500个 |
| **精准定位** | 单关键词 + 手动筛选 | 10-50个 |
| **竞品追踪** | 定期重复执行 + 差异对比 | 持续更新 |

---

## 📈 未来改进方向

### 高优先级
1. **智能按钮检测**：
   - 自动识别各类"加载更多"按钮（不同网站、不同语言）
   - 支持更多分页模式（滚动、按钮、页码等）

2. **多关键词自动化**：
   - 基于初始结果自动生成相关关键词
   - AI辅助关键词扩展

3. **去重和合并优化**：
   - 智能识别重复插件（不同关键词搜到同一插件）
   - 多数据源数据合并和冲突解决

### 中优先级
4. **数据可视化**：添加自动化的图表生成功能
5. **多线程支持**：并行抓取多个关键词
6. **数据库存储**：将结果存储到数据库而非仅 Excel
7. **API 接口**：提供 REST API 供其他应用调用

### 低优先级
8. **定时任务**：支持定期自动抓取和更新数据
9. **错误恢复**：断点续爬功能
10. **第三方数据源集成**：自动对接Chrome-Stats、Softonic等网站

---

## 📞 技术支持

如有问题，请检查：
1. 日志文件（`logs/` 目录）
2. 配置文件是否正确
3. 依赖包是否完整安装

---

## 📄 更新日志

### v1.2.0 (2024-12-26)
- 🔥 **重大发现**：解决Chrome Store"加载更多"按钮问题
- ✅ 数据获取量从10个提升到185+个（1750%增长）
- ✅ 新增多关键词搜索策略文档
- ✅ 新增完整采集策略和工作流指南
- ✅ 添加最佳实践章节（经验总结）
- ✅ 支持多语言界面按钮识别
- 📊 实际案例：Etsy插件从10个→185个完整数据

### v1.1.0 (2024-12-26)
- ✅ 新增 `Project/` 项目管理目录
- ✅ 创建任务管理四件套（进度/需求/过程/结果）
- ✅ 完善 Etsy Chrome 插件调研需求文档
- ✅ 建立标准化的任务追踪流程
- ✅ 支持多平台、多关键词的任务管理

### v1.0.0 (2024-12-26)
- ✅ 完成 Chrome 插件商店爬虫核心功能
- ✅ 实现反爬虫机制
- ✅ 添加进度条显示
- ✅ 创建项目文档
- ✅ 安装 Claude Code CLI 工具（v2.0.76）
- ✅ 安装 OpenAI Codex CLI 工具（v0.77.0）- ChatGPT agent 编程助手

---

**开发者注意**：
- 代码中已添加详细中文注释
- 每个函数都有参数说明和返回值说明
- 建议定期备份 `data/` 目录中的数据

**祝使用愉快！** 🎉

# 📋 项目结构总览

```
Competitor-Research-Scraper/
│
├── 📄 main.py                         # 主入口文件 - 协调所有模块
├── 📄 requirements.txt                # Python 依赖清单
├── 📄 README.md                       # 项目文档（快速开始指南）
├── 📄 .gitignore                      # Git 忽略规则
│
├── 🚀 run.sh                          # Mac/Linux 快速启动脚本
├── 🚀 run.bat                         # Windows 快速启动脚本
│
├── ⚙️  config/                        # 配置目录
│   └── settings.yaml                  # 核心配置文件
│                                      #   - 搜索关键词设置
│                                      #   - 浏览器参数配置
│                                      #   - 反爬策略设置
│                                      #   - 数据导出选项
│
├── 💻 src/                            # 源代码目录
│   ├── __init__.py                    # 包初始化文件
│   │
│   ├── scraper.py                     # 爬虫核心模块
│   │   └── ChromeStoreScraper         # 爬虫主类
│   │       ├── start()                #   启动浏览器
│   │       ├── search_extensions()    #   搜索插件
│   │       ├── scroll_to_load_more()  #   自动滚动加载
│   │       ├── parse_card()           #   解析插件卡片
│   │       └── close()                #   关闭浏览器
│   │
│   ├── storage.py                     # 数据存储模块
│   │   └── DataStorage                # 存储管理类
│   │       ├── save_raw_data()        #   保存原始数据
│   │       ├── save_processed_data()  #   保存处理后数据
│   │       ├── clean_data()           #   数据清洗
│   │       ├── validate_data()        #   数据验证
│   │       └── print_summary()        #   打印统计信息
│   │
│   └── utils.py                       # 工具函数模块
│       ├── Logger                     #   日志管理器
│       ├── RandomDelay                #   随机延时工具
│       ├── UserAgentRotator           #   UA 轮换器
│       ├── FileNameGenerator          #   文件名生成器
│       ├── RetryHelper                #   重试辅助工具
│       └── format_number()            #   数字格式化函数
│
├── 📊 data/                           # 数据存储目录
│   ├── raw/                           # 原始数据（未处理）
│   │   ├── .gitkeep                   #   保持目录结构
│   │   ├── etsy_20241226_143052.csv   #   示例：CSV 格式
│   │   ├── etsy_20241226_143052.xlsx  #   示例：Excel 格式
│   │   └── etsy_20241226_143052.json  #   示例：JSON 格式
│   │
│   └── processed/                     # 处理后数据（已清洗验证）
│       ├── .gitkeep
│       ├── etsy_20241226_143052_processed.csv
│       ├── etsy_20241226_143052_processed.xlsx
│       └── etsy_20241226_143052_processed.json
│
├── 📝 logs/                           # 日志目录
│   ├── .gitkeep
│   └── scraper_20241226.log           # 按日期归档的日志文件
│
└── 📈 analysis/                       # 数据分析（可选功能）
    └── analyze.py                     # 数据分析脚本
        ├── load_latest_data()         #   加载最新数据
        ├── analyze_ratings()          #   评分分布分析
        ├── analyze_user_count()       #   用户数分析
        └── generate_summary_report()  #   生成统计报告
```

---

## 🎯 核心文件说明

### 1. **main.py** - 程序入口
**作用**: 串联整个工作流程
**流程**:
1. 加载配置文件 (`config/settings.yaml`)
2. 初始化日志系统
3. 创建爬虫实例并启动浏览器
4. 执行爬取任务
5. 保存数据到 `data/` 目录
6. 打印统计信息
7. 关闭浏览器

### 2. **src/scraper.py** - 爬虫引擎
**核心功能**:
- 使用 Playwright 控制 Chrome 浏览器
- 模拟真人行为（随机延时、滚动）
- 自动解析页面元素
- 支持反爬检测规避

**关键方法**:
- `scroll_to_load_more()`: 智能滚动，自动判断是否到底
- `parse_card()`: 精准解析插件卡片（名称、评分、用户数等）

### 3. **src/storage.py** - 数据管家
**核心功能**:
- 多格式导出（CSV、Excel、JSON）
- 数据清洗（去除空值、格式化）
- 数据验证（检查必填字段、数值范围）
- 自动生成统计摘要

**文件命名规则**: `{关键词}_{时间戳}.{格式}`

### 4. **src/utils.py** - 工具箱
**提供的工具**:
- **Logger**: 彩色日志输出 + 文件记录
- **RandomDelay**: 随机延时（反爬）
- **UserAgentRotator**: 自动切换 User-Agent
- **RetryHelper**: 失败重试（指数退避）

### 5. **config/settings.yaml** - 配置中心
**可配置项**:
- 搜索关键词列表
- 每个关键词抓取数量
- 浏览器模式（有头/无头）
- 滚动参数（次数、延时）
- 反爬策略（延时范围、重试次数）
- 数据导出格式
- 日志级别

---

## 🔄 数据流向

```
用户配置 (settings.yaml)
    ↓
主程序启动 (main.py)
    ↓
爬虫初始化 (ChromeStoreScraper)
    ↓
访问 Chrome Store 搜索页
    ↓
自动滚动加载更多内容
    ↓
解析页面元素 (parse_card)
    ↓
原始数据列表 (List[Dict])
    ↓
    ├── 保存原始数据 → data/raw/
    └── 数据清洗 & 验证
            ↓
        保存处理后数据 → data/processed/
            ↓
        打印统计摘要
```

---

## 📦 依赖关系

```
main.py
  ├── src.scraper (ChromeStoreScraper)
  │     └── src.utils (Logger, RandomDelay, UserAgentRotator)
  │
  └── src.storage (DataStorage)
        └── src.utils (FileNameGenerator)
```

---

## 🚀 使用场景

### 场景 1: 快速调研
```yaml
# 修改 config/settings.yaml
search:
  keywords: ["Etsy"]
  max_items_per_keyword: 50  # 快速抓取前 50 个
browser:
  headless: false  # 可视化调试
```

### 场景 2: 批量采集
```yaml
search:
  keywords: ["Etsy", "Shopify", "Amazon Seller", "eBay"]
  max_items_per_keyword: 200
browser:
  headless: true  # 后台运行
```

### 场景 3: 定期监控
- 配合 Cron（Linux）或任务计划程序（Windows）
- 每天自动运行，数据按时间戳保存，不会覆盖

---

## 🎨 设计亮点

### 1. **配置与代码分离**
- 所有参数在 `settings.yaml` 中
- 更换关键词/调整参数无需改代码

### 2. **模块化设计**
- 爬虫、存储、工具完全解耦
- 易于扩展（如增加新的插件市场）

### 3. **数据分层**
- `raw/`: 保留原始数据（可追溯）
- `processed/`: 清洗后数据（可直接使用）

### 4. **完善的错误处理**
- 自动重试机制
- 详细日志记录
- 友好的错误提示

### 5. **反爬策略**
- 随机延时（模拟人类行为）
- User-Agent 轮换
- 去除 WebDriver 标识

---

## 📊 输出示例

### 控制台输出
```
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║      🔍 Competitor Research Scraper v1.0                 ║
║         竞品调研爬虫系统                                   ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

📋 正在加载配置文件...
✅ 配置加载成功

🚀 开始爬取任务...
   关键词: Etsy, Shopify
   目标数量: 每个关键词 100 条

[进度条显示...]

📊 数据抓取统计
==============================================================
总关键词数: 2
总插件数: 200

各关键词详情:
  🔍 Etsy
     - 插件数量: 100
     - 平均评分: 4.35
     - 总用户数: 1,250,000

✨ 所有任务已完成！数据已保存到 data/ 目录
```

---

## 🔧 扩展建议

### 短期扩展
1. 添加代理 IP 池
2. 支持多线程/多进程
3. 增加数据去重逻辑

### 中期扩展
1. 支持 Firefox Add-ons
2. 支持 Edge Store
3. 添加 Web 管理界面

### 长期扩展
1. 分布式爬取架构
2. 实时监控面板
3. AI 数据分析


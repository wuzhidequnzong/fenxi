"""
Competitor Research Scraper - 竞品调研爬虫
主入口文件，协调各模块完成爬取任务
"""

import asyncio
import yaml
import sys
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.scraper import ChromeStoreScraper
from src.storage import DataStorage
from src.utils import Logger, validate_config


def load_config(config_path: str = 'config/settings.yaml') -> dict:
    """
    加载配置文件
    
    参数:
        config_path: 配置文件路径
    
    返回:
        配置字典
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # 验证配置
    validate_config(config)
    
    return config


async def main():
    """主函数：协调整个爬取流程"""
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║      🔍 Competitor Research Scraper v1.0                 ║
    ║         竞品调研爬虫系统                                   ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    try:
        # 1. 加载配置
        print("📋 正在加载配置文件...")
        config = load_config()
        print("✅ 配置加载成功\n")
        
        # 2. 初始化日志系统
        logger = Logger.setup(config['logging'])
        logger.info("="*70)
        logger.info("竞品调研爬虫启动")
        logger.info("="*70)
        
        # 3. 初始化数据存储模块
        storage = DataStorage(config, logger)
        
        # 4. 初始化爬虫
        scraper = ChromeStoreScraper(config, logger)
        await scraper.start()
        
        # 5. 获取搜索参数
        keywords = config['search']['keywords']
        max_items = config['search']['max_items_per_keyword']
        
        logger.info(f"搜索关键词: {', '.join(keywords)}")
        logger.info(f"每个关键词抓取数量: {max_items}")
        
        # 6. 执行爬取
        print(f"\n🚀 开始爬取任务...")
        print(f"   关键词: {', '.join(keywords)}")
        print(f"   目标数量: 每个关键词 {max_items} 条\n")
        
        results = await scraper.scrape_multiple_keywords(keywords, max_items)
        
        # 7. 保存数据
        print("\n💾 正在保存数据...")
        saved_files = storage.save_all_keywords(results)
        
        # 8. 打印统计信息
        storage.print_summary(results)
        
        # 9. 打印保存的文件路径
        print("\n📁 数据文件保存位置:")
        for keyword, files in saved_files.items():
            print(f"\n  🔍 {keyword}:")
            if files['raw']:
                print(f"     原始数据:")
                for fmt, path in files['raw'].items():
                    print(f"       - {fmt.upper()}: {path}")
            if files['processed']:
                print(f"     处理后数据:")
                for fmt, path in files['processed'].items():
                    print(f"       - {fmt.upper()}: {path}")
        
        # 10. 关闭浏览器
        await scraper.close()
        
        logger.info("="*70)
        logger.info("任务完成！")
        logger.info("="*70)
        
        print("\n✨ 所有任务已完成！数据已保存到 data/ 目录\n")
        
    except FileNotFoundError as e:
        print(f"❌ 错误: {e}")
        print("💡 提示: 请确保 config/settings.yaml 文件存在")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断任务")
        if 'scraper' in locals():
            await scraper.close()
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        if 'logger' in locals():
            logger.error(f"程序异常: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    # 运行异步主函数
    asyncio.run(main())


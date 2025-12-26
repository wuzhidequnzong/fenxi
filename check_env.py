"""
环境检查脚本
用于验证所有依赖是否正确安装
"""

import sys
from pathlib import Path


def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    print(f"🐍 Python 版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("   ✅ Python 版本符合要求（>= 3.8）")
        return True
    else:
        print("   ❌ Python 版本过低，需要 3.8 或更高版本")
        return False


def check_module(module_name, display_name=None):
    """检查 Python 模块是否安装"""
    if display_name is None:
        display_name = module_name
    
    try:
        __import__(module_name)
        print(f"   ✅ {display_name}")
        return True
    except ImportError:
        print(f"   ❌ {display_name} (未安装)")
        return False


def check_dependencies():
    """检查所有依赖"""
    print("\n📦 检查依赖包...")
    
    modules = [
        ('playwright', 'playwright'),
        ('pandas', 'pandas'),
        ('yaml', 'pyyaml'),
        ('tqdm', 'tqdm'),
        ('fake_useragent', 'fake-useragent'),
        ('coloredlogs', 'coloredlogs'),
        ('openpyxl', 'openpyxl'),
        ('matplotlib', 'matplotlib'),
        ('seaborn', 'seaborn'),
    ]
    
    results = []
    for module, display in modules:
        results.append(check_module(module, display))
    
    return all(results)


def check_project_structure():
    """检查项目结构"""
    print("\n📁 检查项目结构...")
    
    required_paths = [
        'config/settings.yaml',
        'src/scraper.py',
        'src/storage.py',
        'src/utils.py',
        'main.py',
        'requirements.txt',
        'data/raw',
        'data/processed',
        'logs',
    ]
    
    all_exist = True
    for path_str in required_paths:
        path = Path(path_str)
        if path.exists():
            print(f"   ✅ {path_str}")
        else:
            print(f"   ❌ {path_str} (不存在)")
            all_exist = False
    
    return all_exist


def check_playwright_browser():
    """检查 Playwright 浏览器是否安装"""
    print("\n🌐 检查 Playwright 浏览器...")
    
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("   ✅ Chromium 浏览器已安装")
                return True
            except Exception as e:
                print(f"   ❌ Chromium 浏览器未安装或损坏")
                print(f"      错误信息: {str(e)}")
                print(f"      请运行: playwright install chromium")
                return False
    except ImportError:
        print("   ❌ playwright 模块未安装")
        return False


def main():
    """主函数"""
    print("="*60)
    print("🔍 Competitor Research Scraper - 环境检查")
    print("="*60)
    
    checks = [
        ("Python 版本", check_python_version()),
        ("依赖包", check_dependencies()),
        ("项目结构", check_project_structure()),
        ("Playwright 浏览器", check_playwright_browser()),
    ]
    
    print("\n" + "="*60)
    print("📊 检查结果汇总")
    print("="*60)
    
    for name, result in checks:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    print("="*60)
    
    if all(result for _, result in checks):
        print("\n🎉 恭喜！所有检查项都通过，环境配置完成！")
        print("\n下一步:")
        print("  1. 编辑 config/settings.yaml 配置关键词")
        print("  2. 运行 python main.py 开始爬取")
        return 0
    else:
        print("\n⚠️  部分检查项未通过，请根据上述提示修复问题。")
        print("\n常见解决方案:")
        print("  - 依赖包缺失: pip install -r requirements.txt")
        print("  - 浏览器缺失: playwright install chromium")
        print("  - 文件缺失: 确保从 Git 完整克隆了项目")
        return 1


if __name__ == "__main__":
    sys.exit(main())


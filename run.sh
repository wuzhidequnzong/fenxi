#!/bin/bash
# 快速启动脚本（Mac/Linux）

echo "🔍 Competitor Research Scraper - 快速启动"
echo "=========================================="

# 检查是否在虚拟环境中
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  未检测到虚拟环境，正在激活..."
    if [ -d "venv" ]; then
        source venv/bin/activate
        echo "✅ 虚拟环境已激活"
    else
        echo "❌ 未找到虚拟环境，请先运行以下命令创建："
        echo "   python3 -m venv venv"
        echo "   source venv/bin/activate"
        echo "   pip install -r requirements.txt"
        exit 1
    fi
fi

# 运行主程序
echo ""
echo "🚀 启动爬虫..."
python main.py

# 退出虚拟环境
deactivate


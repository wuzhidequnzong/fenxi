@echo off
REM 快速启动脚本（Windows）

echo 🔍 Competitor Research Scraper - 快速启动
echo ==========================================

REM 检查虚拟环境
if not exist "venv\" (
    echo ❌ 未找到虚拟环境，请先运行以下命令创建：
    echo    python -m venv venv
    echo    venv\Scripts\activate
    echo    pip install -r requirements.txt
    pause
    exit /b 1
)

REM 激活虚拟环境
call venv\Scripts\activate

REM 运行主程序
echo.
echo 🚀 启动爬虫...
python main.py

REM 退出虚拟环境
deactivate

pause


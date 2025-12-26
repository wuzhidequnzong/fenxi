# ⚡ 快速开始指南

如果你是第一次使用这个项目，请按照以下步骤操作：

---

## 📍 第一台电脑（首次部署）

### Step 1: 安装 Python
确保你的电脑已安装 Python 3.8+

**检查方法**:
```bash
python3 --version  # Mac/Linux
python --version   # Windows
```

如果没有安装，请访问: https://www.python.org/downloads/

---

### Step 2: 克隆项目（或下载代码）
```bash
git clone <你的仓库地址>
cd product_research
```

如果没有 Git，可以直接下载 ZIP 包并解压。

---

### Step 3: 创建虚拟环境
```bash
# Mac/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

**成功标志**: 命令行前出现 `(venv)` 前缀

---

### Step 4: 安装依赖
```bash
pip install -r requirements.txt
```

**等待时间**: 约 1-2 分钟（取决于网速）

---

### Step 5: 安装 Playwright 浏览器
```bash
playwright install chromium
```

**等待时间**: 约 30 秒（下载 Chrome 浏览器）

---

### Step 6: 配置关键词（可选）
编辑 `config/settings.yaml` 文件，修改搜索关键词：

```yaml
search:
  keywords:
    - "Etsy"
    - "你的关键词"
  max_items_per_keyword: 100
```

---

### Step 7: 运行爬虫！
```bash
python main.py
```

或使用快速启动脚本：
```bash
# Mac/Linux
./run.sh

# Windows
run.bat
```

---

## 🔄 第二台电脑（快速部署）

如果你已经在第一台电脑上完成了配置，在第二台电脑上只需 **3 行命令**：

```bash
# 1. 克隆代码
git clone <你的仓库地址>
cd product_research

# 2. 安装环境
python3 -m venv venv && source venv/bin/activate  # Mac/Linux
python -m venv venv && venv\Scripts\activate      # Windows
pip install -r requirements.txt
playwright install chromium

# 3. 运行
python main.py
```

---

## 🎯 验证安装

运行环境检查脚本：
```bash
python check_env.py
```

如果所有检查项都显示 ✅，说明环境配置成功！

---

## ❓ 常见问题

### Q1: `pip install` 很慢怎么办？
**A**: 使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: `playwright install` 失败
**A**: 手动指定镜像：
```bash
PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright/ playwright install chromium
```

### Q3: 提示 "ModuleNotFoundError"
**A**: 确保已激活虚拟环境（命令行前有 `(venv)` 标识）

### Q4: Mac 提示 "权限不足"
**A**: 给启动脚本添加执行权限：
```bash
chmod +x run.sh
```

---

## 📚 下一步

- 阅读 [README.md](README.md) 了解详细功能
- 查看 [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) 了解项目架构
- 修改 `config/settings.yaml` 自定义配置

---

**🎉 祝你使用愉快！如有问题，请查看日志文件或提交 Issue。**


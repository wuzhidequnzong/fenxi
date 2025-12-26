# 开发工具安装指南

## 📋 安装检查结果（2024年12月26日）

### ✅ 已安装的工具

#### 1. Claude Code CLI
- **状态**：已安装并可正常使用
- **版本**：2.0.76
- **安装位置**：`~/.local/bin/claude`
- **功能**：Claude AI 的命令行工具，可以在终端中直接与 Claude 对话

**快速使用**：
```bash
# 启动交互式对话
claude

# 直接提问（非交互模式）
claude -p "你好，请帮我解释一下 Python 的列表推导式"

# 查看帮助
claude --help

# 查看版本
claude --version
```

**常用选项**：
- `-p, --print`：打印响应后退出（适合用于脚本）
- `--output-format <format>`：输出格式（text、json、stream-json）
- `--max-budget-usd <amount>`：设置最大花费金额
- `-d, --debug`：启用调试模式

---

#### 2. OpenAI Codex CLI (Code X)
- **状态**：✅ 已安装并可正常使用
- **版本**：codex-cli 0.77.0
- **安装位置**：`/opt/homebrew/bin/codex`
- **安装方式**：npm (`@openai/codex`)
- **功能**：ChatGPT 的 agent 编程工具，可以自动编写、修改和审查代码

**快速使用**：
```bash
# 启动交互式 agent 会话
codex

# 执行编程任务（非交互模式）
codex exec "添加错误处理"
codex e "优化这个函数"

# 代码审查
codex review

# 应用代码更改
codex apply

# 查看帮助
codex --help

# 查看版本
codex --version
```

**首次使用**：
```bash
# 需要先登录你的 ChatGPT 账户
codex login
```

**注意**：需要 ChatGPT Plus、Pro、Business、Edu 或 Enterprise 账户

---

#### 3. Cursor 编辑器
- **状态**：已安装
- **位置**：`/Applications/Cursor.app`
- **功能**：你当前正在使用的 AI 代码编辑器

---

#### 4. Visual Studio Code
- **状态**：已安装
- **位置**：`/Applications/Visual Studio Code.app`
- **功能**：微软开发的代码编辑器

---

## 🔍 关于 "Code X"

**Code X** 是指 **OpenAI Codex CLI** - ChatGPT 的 agent 编程 CLI 工具。

### 安装状态：

1. **OpenAI Codex CLI** ✅ 已安装
   - 版本：codex-cli 0.77.0
   - 位置：`/opt/homebrew/bin/codex`
   - 安装方式：通过 npm (`@openai/codex`)

2. **VS Code (Visual Studio Code)** ✅ 已安装
   - 微软的代码编辑器
   - 已在你的系统中

3. **Cursor** ✅ 已安装（当前使用中）
   - AI 增强的代码编辑器
   - 已在你的系统中

---

## 💡 使用建议

### OpenAI Codex CLI 的典型使用场景：

#### 1. **启动交互式 Agent 会话**
```bash
codex
# 进入交互式编程助手模式
# Codex 会分析你的项目并帮你编写代码
```

#### 2. **直接执行编程任务**（非交互模式）
```bash
# 让 Codex 执行具体任务
codex exec "添加一个函数来验证邮箱格式"
codex e "重构这个函数使其更易读"
```

#### 3. **代码审查**
```bash
# 对代码进行自动审查
codex review
```

#### 4. **应用 Codex 生成的代码更改**
```bash
# 将 Codex 建议的更改应用到你的代码
codex apply
# 或使用简写
codex a
```

#### 5. **恢复之前的会话**
```bash
# 继续上次的对话
codex resume --last
```

#### 6. **登录/登出**
```bash
# 登录到你的 ChatGPT 账户
codex login

# 登出
codex logout
```

**重要提示**：
- 使用 Codex CLI 需要 ChatGPT Plus、Pro、Business、Edu 或 Enterprise 账户
- 首次使用时需要运行 `codex login` 进行认证

---

### Claude Code 的典型使用场景：

1. **代码审查**
```bash
claude -p "请审查这段代码：$(cat src/scraper.py)"
```

2. **快速问答**
```bash
claude -p "Python 中如何读取 YAML 文件？"
```

3. **生成代码**
```bash
claude -p "请生成一个 Python 函数来验证邮箱地址"
```

4. **交互式编程助手**
```bash
claude
# 然后可以持续对话
```

---

## 🔧 环境变量设置

为了确保每次打开终端都能使用 Claude Code，已将以下内容添加到 `~/.zshrc`：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

如果遇到命令找不到的问题，可以：
1. 重新打开终端窗口，或
2. 执行：`source ~/.zshrc`

---

## 📞 故障排除

### 问题1：Codex 命令找不到
**解决方法**：
```bash
# 检查是否安装
npm list -g @openai/codex

# 如果未安装，重新安装
npm install -g @openai/codex

# 验证安装
codex --version
```

### 问题2：Codex 提示需要登录
**解决方法**：
```bash
# 登录到你的 ChatGPT 账户
codex login
# 按照提示完成登录流程
```

### 问题3：Codex 提示账户权限不足
**原因**：Codex CLI 需要 ChatGPT Plus 或更高级别的订阅
**解决方法**：
- 升级到 ChatGPT Plus、Pro、Business、Edu 或 Enterprise 账户
- 或使用 Claude Code 作为替代

### 问题4：输入 `claude` 命令提示 "command not found"

**解决方法1**：临时设置环境变量
```bash
export PATH="$HOME/.local/bin:$PATH"
claude --version
```

**解决方法2**：重新加载配置
```bash
source ~/.zshrc
claude --version
```

**解决方法3**：使用完整路径
```bash
~/.local/bin/claude --version
```

---

## 📚 更多资源

- Claude Code 官方文档：https://claude.ai/docs
- Cursor 官网：https://cursor.sh
- VS Code 官网：https://code.visualstudio.com

---

**最后更新**：2024年12月26日


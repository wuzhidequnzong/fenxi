# Project 文件夹使用指南

## 📖 概述

`Project/` 是项目管理和任务追踪的核心目录，用于组织和记录所有竞品调研任务。

---

## 🗂️ 目录结构

```
Project/
├── chrome/                    # Google Chrome 插件商店
│   ├── etsy20251226/         # 示例：Etsy 关键词调研
│   │   ├── 0_Progress record
│   │   ├── 1_Demand
│   │   ├── 2_Process result
│   │   └── 3_Final result
│   ├── shopify20251227/
│   └── amazon20251228/
│
├── shopify/                   # Shopify 应用市场
│   └── wordpress20251229/
│
├── wordpress/                 # WordPress 插件目录
│   └── ecommerce20251230/
│
└── README.md                  # 本文件
```

---

## 📋 四件套文件说明

### 0️⃣ Progress record（进度记录）

**作用**：实时追踪任务进度

**内容包括**：
- ✅ 任务基本信息（ID、时间、状态）
- ✅ 分阶段进度追踪（环境准备、代码优化、数据爬取等）
- ✅ 问题记录和解决方案
- ✅ 关键节点时间线
- ✅ 数据统计（成功率、耗时等）

**更新频率**：每完成一个阶段或遇到问题时更新

**适用人群**：执行者、协作者

---

### 1️⃣ Demand（需求文档）

**作用**：明确任务目标和验收标准

**内容包括**：
- 🎯 需求描述（要做什么）
- 📊 数据字段要求（必填/选填）
- 🏷️ 分类规则说明
- 📦 交付格式要求
- ✅ 验收标准
- ⏱️ 时间要求
- 🔗 相关资源链接

**更新频率**：任务开始时创建，中途一般不修改

**适用人群**：需求方、执行者

---

### 2️⃣ Process result（过程结果）

**作用**：记录爬取过程中的中间数据，可随时修改

**内容包括**：
- 📊 当前爬取进度
- 🔍 样本数据（如前 10 名）
- ⚠️ 数据异常记录
- 🏷️ 分类统计（临时）
- 📝 临时笔记和发现
- 🔄 迭代历史

**更新频率**：爬取过程中持续更新

**适用人群**：执行者

---

### 3️⃣ Final result（最终结果）

**作用**：最终交付的完整报告和数据

**内容包括**：
- 📊 执行摘要（完成情况、数据质量）
- 🎯 核心发现（市场规模、分类分布、头部分析）
- 💡 洞察与建议（机会、竞争格局）
- 📋 完整数据表
- ✅ 数据质量报告
- 📝 方法说明
- 📂 附件清单

**更新频率**：任务完成时生成

**适用人群**：需求方、决策者

---

## 🚀 使用流程

### 步骤 1：创建任务文件夹

```bash
# 命名规则：{platform}/{keyword}{YYYYMMDD}/
mkdir -p Project/chrome/etsy20241226
```

### 步骤 2：创建四件套文件

```bash
cd Project/chrome/etsy20241226
touch "0_Progress record"
touch "1_Demand"
touch "2_Process result"
touch "3_Final result"
```

或使用现有模板复制：
```bash
cp -r Project/chrome/etsy20251226/ Project/chrome/new_task/
```

### 步骤 3：编写需求文档

在 `1_Demand` 中明确：
- 搜索关键词
- 目标数量（如 Top 100）
- 需要的数据字段
- 分类规则
- 交付格式

### 步骤 4：执行任务并更新进度

- 在 `0_Progress record` 中勾选完成的阶段
- 在 `2_Process result` 中记录中间数据
- 遇到问题在 `0_Progress record` 的问题记录中登记

### 步骤 5：完成并归档

- 整理数据到 `3_Final result`
- 生成最终 Excel 文件
- 更新 `0_Progress record` 为"已完成"状态

---

## 📝 文件命名规范

### 任务文件夹命名

**格式**：`{keyword}{YYYYMMDD}`

**示例**：
- `etsy20241226` - Etsy 关键词，2024年12月26日
- `shopify20241227` - Shopify 关键词，2024年12月27日
- `wordpress20241228` - WordPress 关键词，2024年12月28日

**规则**：
- 关键词全小写
- 日期8位数字
- 不使用空格和特殊符号

### 平台文件夹命名

**已支持平台**：
- `chrome` - Google Chrome Web Store
- `shopify` - Shopify App Store
- `wordpress` - WordPress Plugin Directory
- `firefox` - Firefox Add-ons（待扩展）
- `edge` - Microsoft Edge Add-ons（待扩展）

---

## 💡 最佳实践

### 1. 及时更新进度
每完成一个阶段就更新 `0_Progress record`，不要等到最后一起更新。

### 2. 记录问题和解决方案
遇到技术问题或数据异常，立即记录在相应文件中，方便后续复盘。

### 3. 中途验证数据
完成前 10-20 个数据后，先在 `2_Process result` 中验证准确性。

### 4. 保留历史任务
完成的任务不要删除，可作为后续任务的参考模板。

### 5. 定期归档
每月可以将旧任务文件夹压缩归档到 `Project/archive/` 目录。

---

## 🔍 示例：Etsy Chrome 插件调研

参考：`Project/chrome/etsy20251226/`

这是一个完整的示例任务，包含：
- ✅ 详细的需求文档（数据字段、分类规则、验收标准）
- ✅ 分阶段的进度追踪（环境准备→代码优化→数据爬取→数据处理→结果交付）
- ✅ 过程结果模板（样本数据、异常记录、分类统计）
- ✅ 最终报告模板（执行摘要、核心发现、数据表）

**建议**：新建任务时可以直接复制这个文件夹作为模板。

---

## 📊 统计和分析

### 查看所有任务

```bash
find Project -type d -depth 2
```

### 统计任务数量

```bash
# 按平台统计
ls -l Project/chrome | wc -l
ls -l Project/shopify | wc -l

# 总任务数
find Project -type d -depth 2 | wc -l
```

### 查看进行中的任务

```bash
grep -r "状态：🟡 进行中" Project/
```

---

## 🎯 未来扩展

### 自动化脚本（计划中）
- [ ] 一键创建任务文件夹和模板
- [ ] 自动生成进度报告
- [ ] 批量归档历史任务
- [ ] 数据统计和可视化

### 模板库（计划中）
- [ ] Chrome Store 标准模板
- [ ] Shopify App Store 模板
- [ ] WordPress Plugin 模板
- [ ] 自定义平台模板

---

## 📞 反馈与建议

如果你有更好的组织方式或发现了问题，欢迎：
1. 在 `0_Progress record` 的"优化建议"中记录
2. 向项目维护者反馈
3. 提交 Issue 或 Pull Request

---

**最后更新**：2024-12-26
**版本**：v1.0
**维护者**：AI Assistant & 用户


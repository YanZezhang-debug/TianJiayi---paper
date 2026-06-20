# 成语标注项目 (Idiom Annotation Project)

本项目用于成语数据的标注和处理工作，支持多人协作标注任务。

---

## 📥 第一步：下载项目到本地

### 方法一：通过Git克隆（推荐）

打开命令行（Windows按 `Win + R`，输入 `cmd`，回车），运行：

```bash
git clone https://github.com/YanZezhang-debug/TianJiayi---paper.git
cd TianJiayi---paper
```

### 方法二：直接下载ZIP

1. 访问 [https://github.com/YanZezhang-debug/TianJiayi---paper](https://github.com/YanZezhang-debug/TianJiayi---paper)
2. 点击绿色的 **Code** 按钮
3. 选择 **Download ZIP**
4. 解压到任意目录

---

## 🔧 第二步：安装依赖库

### 检查Python是否已安装

打开命令行，输入：

```bash
python --version
```

- 如果显示版本号（如 `Python 3.x.x`），说明已安装
- 如果提示"不是内部或外部命令"，需要先安装Python

### 安装Python（如果没有）

1. 访问 [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. 下载并安装Python 3.7或更高版本
3. **重要：** 安装时勾选 "Add Python to PATH"

### 安装项目依赖

本项目的标注工具使用 `tkinter` 图形界面库：

```bash
# tkinter 通常随Python自动安装，无需额外安装
# 如果运行时报错，可以尝试：
pip install tk
```

**说明：** 本项目主要使用Python标准库，**不需要安装复杂的第三方依赖**。

---

## 📝 第三步：运行标注工具

### 启动标注工具

在项目目录下运行：

```bash
python annotation_tool.py
```

### 标注界面说明

启动后会看到一个图形界面窗口，包含以下功能：

| 功能区域 | 说明 |
|---------|------|
| **进度显示** | 显示当前标注进度（如：15 / 1000） |
| **快速导航** | 可跳转到指定编号或搜索成语 |
| **当前成语** | 显示正在标注的成语及拼音 |
| **释义参考** | 显示该成语的释义，供参考 |
| **现有例句** | 显示该成语的例句，供参考 |
| **标注信息** | 填写语境描述、情感极性、适用场景等 |

### 标注操作

| 操作 | 说明 |
|------|------|
| **语境描述** | 描述该成语的使用语境 |
| **情感极性** | 选择：积极 / 中性 / 消极 |
| **适用场景** | 填写该成语适用的场景（多个用逗号分隔） |
| **隐喻关联强度** | 滑动条选择 0.0 - 1.0 |

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + S` | 保存并跳到下一个 |
| `Ctrl + Q` | 保存并退出 |
| `Esc` | 跳过当前成语 |
| `Ctrl + G` | 聚焦跳转输入框 |
| `Ctrl + F` | 聚焦搜索框 |

---

## 💾 第四步：保存和提交标注结果

### 数据存储位置

标注完成后，数据会保存在以下文件中：

| 文件名 | 说明 |
|--------|------|
| `idiom_dictionary_filled.json` | **主要标注数据文件**（这是我们需要协作更新的文件） |
| `idiom_dictionary_filled_backup.json` | 自动备份文件 |

**重要：** Tianjiayi同学只需要关注 `idiom_dictionary_filled.json` 这个文件！

### 提交到GitHub

#### 如果你使用了Git克隆：

```bash
# 1. 查看修改了哪些文件
git status

# 2. 添加标注文件
git add idiom_dictionary_filled.json

# 3. 提交更改（可以写一句描述你做了什么）
git commit -m "标注更新：完成了XX个成语的标注"

# 4. 推送到GitHub
git push
```

#### 如果你下载的是ZIP文件：

由于没有Git历史记录，你需要：

1. 在GitHub网页上直接上传文件：
   - 访问 [https://github.com/YanZezhang-debug/TianJiayi---paper](https://github.com/YanZezhang-debug/TianJiayi---paper)
   - 点击 `idiom_dictionary_filled.json` 文件
   - 点击右上角的铅笔图标 ✏️
   - 粘贴你本地文件的内容
   - 在底部填写提交说明，点击 **Commit changes**

2. 或者重新使用Git克隆方式下载项目

---

## 🤝 协作标注注意事项

### 避免冲突

由于我们可能同时标注同一个文件，建议：

1. **分工标注：** 每个人标注不同范围的成语（例如A负责1-1000号，B负责1001-2000号）
2. **及时同步：** 标注完成后尽快提交推送
3. **开始前更新：** 每次开始标注前，先运行 `git pull` 获取最新数据

### 常用Git命令

```bash
# 开始工作前，先获取最新数据
git pull

# 查看当前状态
git status

# 只添加标注文件
git add idiom_dictionary_filled.json

# 提交
git commit -m "填写你的标注说明"

# 推送到GitHub
git push
```

---

## 📋 文件说明

| 文件名 | 大小 | 说明 | 需要关注 |
|--------|------|------|----------|
| `annotation_tool.py` | 18KB | 标注工具主程序 | ✅ 运行它 |
| `idiom_dictionary_filled.json` | 2.7MB | **标注数据文件** | ✅ 重点 |
| `idiom_dictionary.json` | 1.2MB | 原始成语字典 | ❌ 备份用 |
| `idiom_xinhua.json` | 9.9MB | 新华成语字典 | ❌ 参考用 |
| `filter_to_4options.py` | 8KB | 数据处理脚本 | ❌ 不需要运行 |
| `generate_dictionary.py` | 3KB | 生成字典脚本 | ❌ 不需要运行 |
| `match_idiom_meanings.py` | 3KB | 匹配含义脚本 | ❌ 不需要运行 |

---

## ❓ 常见问题

### Q: 运行 `python annotation_tool.py` 提示找不到模块？
A: 请确保使用Python 3.7+，并检查tkinter是否已安装。

### Q: 标注到一半可以关闭吗？
A: 可以！随时可以关闭，下次打开会从上次的位置继续。记得点击"保存并退出"按钮。

### Q: 推送时提示冲突怎么办？
A: 运行 `git pull`，如果有冲突，请联系协作伙伴解决。

### Q: 我标注了多少成语？
A: 标注工具左上角会显示进度（如：15 / 1000 | 已修改: 5）

---

## 📞 需要帮助？

如果遇到问题，请联系项目协作者或在GitHub上提Issue。

---

## 许可证

本项目仅用于学术研究。

# 成语标注项目 (Idiom Annotation Project)

本项目用于成语数据的标注和处理工作，支持多人协作标注任务。

## 项目结构

```
00.database/
├── annotation_tool.py           # 标注工具主程序
├── filter_to_4options.py        # 过滤生成四选项数据
├── generate_dictionary.py      # 生成成语字典
├── match_idiom_meanings.py      # 匹配成语含义
├── idiom_dictionary.json       # 成语字典文件
├── idiom_dictionary_filled.json # 填充后的成语字典
├── idiom_xinhua.json            # 新华成语字典
├── train_data.txt               # 训练数据文本（大文件）
└── train_data_4options.json     # 四选项训练数据
```

## 环境要求

- Python 3.7+
- 标注工具运行依赖:
  ```bash
  pip install tkinter  # 通常Python自带
  ```

## 快速开始

### 运行标注工具

```bash
python annotation_tool.py
```

### 生成四选项数据

```bash
python filter_to_4options.py
```

### 匹配成语含义

```bash
python match_idiom_meanings.py
```

## 使用说明

1. 克隆此项目到本地
2. 安装Python依赖（如有）
3. 运行相应的脚本进行标注或数据处理

## 协作标注

- 多人协作时请注意文件冲突
- 标注完成后请及时提交更改
- 建议按成语类别或数据范围分工标注

## 注意事项

- `train_data.txt` 文件较大（~365MB），使用Git LFS管理
- 请勿修改已标注的数据格式，以免影响后续处理

## 许可证

本项目仅用于学术研究。

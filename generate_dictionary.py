"""
生成RAG词典模板
包含2,119个高频成语的基础结构
"""

import json
from collections import Counter
from pathlib import Path


def generate_idiom_dictionary():
    """生成成语词典模板"""

    # 读取4选项数据集，提取成语列表
    idiom_list = []

    with open('train_data_4options.json', 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                # 收集正确答案成语
                for idiom in data.get('groundTruth', []):
                    idiom_list.append(idiom)
                # 收集候选成语（去重）
                for candidates in data.get('candidates', []):
                    for idiom in candidates:
                        idiom_list.append(idiom)

    # 去重并排序
    unique_idioms = sorted(set(idiom_list))

    print(f"提取到成语数: {len(unique_idioms)}")

    # 生成词典结构
    dictionary = []

    for idiom in unique_idioms:
        entry = {
            "idiom": idiom,
            "meaning": "",              # 标准释义（待填充）
            "pinyin": "",                # 拼音（可选，待填充）
            "context_desc": "",          # 语境描述（待填充）
            "sentiment": "neutral",      # 情感极性: positive/negative/neutral
            "usage_constraint": {        # 使用约束
                "subject": [],           # 适用主体
                "scenario": [],          # 适用场景
                "taboo": []              # 禁忌场景
            },
            "literal_metaphor_link": 0.5, # 字面义-隐喻义关联强度 (0-1)
            "examples": [],              # 例句列表
            "frequency": 0,              # 在原始数据集中的频率
            "tags": []                   # 标签（可选）
        }
        dictionary.append(entry)

    # 保存为JSON文件
    output_file = "idiom_dictionary.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dictionary, f, ensure_ascii=False, indent=2)

    print(f"词典模板已保存至: {output_file}")
    print(f"包含成语数: {len(dictionary)}")

    # 生成统计信息
    print(f"\n=== 词典模板统计 ===")
    print(f"总条目数: {len(dictionary)}")
    print(f"待填充字段:")
    print(f"  - meaning: {len(dictionary)}")
    print(f"  - context_desc: {len(dictionary)}")
    print(f"  - examples: {sum(1 for e in dictionary if not e['examples'])}")

    return dictionary


if __name__ == "__main__":
    generate_idiom_dictionary()

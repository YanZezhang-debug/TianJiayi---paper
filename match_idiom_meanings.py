"""
将 Chinese-Xinhua 成语数据匹配到我们的词典
"""

import json
from pathlib import Path


def match_and_fill_dictionary():
    """匹配成语释义并填充到词典"""

    # 加载我们的词典
    with open('idiom_dictionary.json', 'r', encoding='utf-8') as f:
        our_dict = json.load(f)

    # 创建索引：成语 -> 在词典中的位置
    idiom_to_index = {entry['idiom']: i for i, entry in enumerate(our_dict)}

    print(f"我们的词典成语数: {len(idiom_to_index):,}")

    # 加载 Chinese-Xinhua 数据
    with open('idiom_xinhua.json', 'r', encoding='utf-8') as f:
        xinhua_data = json.load(f)

    print(f"Chinese-Xinhua 成语数: {len(xinhua_data):,}")

    # 匹配统计
    matched = 0
    unmatched = []

    for xinhua_entry in xinhua_data:
        word = xinhua_entry['word']

        if word in idiom_to_index:
            idx = idiom_to_index[word]
            entry = our_dict[idx]

            # 填充数据
            if not entry['meaning']:
                entry['meaning'] = xinhua_entry.get('explanation', '')

            if not entry['pinyin']:
                entry['pinyin'] = xinhua_entry.get('pinyin', '')

            # 填充例句
            xinhua_example = xinhua_entry.get('example', '')
            if xinhua_example and xinhua_example != '':
                entry['examples'].append({
                    "sentence": xinhua_example,
                    "source": "Chinese-Xinhua"
                })

            # 添加出处信息
            if 'derivation' in xinhua_entry:
                if not entry.get('derivation'):
                    entry['derivation'] = xinhua_entry['derivation']

            matched += 1

    # 统计未匹配的成语
    for entry in our_dict:
        if not entry['meaning']:
            unmatched.append(entry['idiom'])

    # 保存更新后的词典
    output_file = "idiom_dictionary_filled.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(our_dict, f, ensure_ascii=False, indent=2)

    print(f"\n=== 匹配结果 ===")
    print(f"成功匹配: {matched:,}")
    print(f"未匹配: {len(unmatched):,}")
    print(f"匹配率: {matched/len(idiom_to_index)*100:.1f}%")

    if unmatched:
        print(f"\n未匹配的成语（前20个）:")
        for idiom in unmatched[:20]:
            print(f"  - {idiom}")
        print(f"  ... 还有 {len(unmatched)-20} 个")

    print(f"\n更新后的词典已保存至: {output_file}")

    return our_dict


if __name__ == "__main__":
    match_and_fill_dictionary()

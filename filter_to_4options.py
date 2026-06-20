"""
ChID 4选项数据集生成器
策略：高频成语优先 + 智能候选筛选
"""

import json
import random
from collections import Counter
from pathlib import Path


class ChID4OptionFilter:
    def __init__(self, input_file, output_file, min_frequency=100, max_samples=None):
        """
        Args:
            input_file: 输入文件路径 (train_data.txt)
            output_file: 输出文件路径
            min_frequency: 成语最小频率阈值
            max_samples: 最大保留样本数（None表示不限制）
        """
        self.input_file = Path(input_file)
        self.output_file = Path(output_file)
        self.min_frequency = min_frequency
        self.max_samples = max_samples
        self.idiom_freq = Counter()

    def load_and_count_frequency(self):
        """加载数据并统计成语频率"""
        print(f"正在加载 {self.input_file}...")
        samples = []

        with open(self.input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if line.strip():
                    try:
                        data = json.loads(line)
                        samples.append(data)
                        # 统计正确答案的频率
                        for idiom in data.get('groundTruth', []):
                            self.idiom_freq[idiom] += 1
                    except json.JSONDecodeError as e:
                        print(f"警告: 第{line_num}行JSON解析错误: {e}")

        print(f"加载完成: {len(samples):,} 个样本")
        print(f"成语总数: {len(self.idiom_freq):,}")
        return samples

    def get_selected_idioms(self):
        """获取高频成语集合"""
        selected = {idiom for idiom, freq in self.idiom_freq.items()
                    if freq >= self.min_frequency}
        print(f"\n频率 ≥ {self.min_frequency} 的成语: {len(selected):,}")
        return selected

    def reduce_to_4_candidates(self, candidates_list, ground_truth):
        """
        将7个候选缩减为4个

        策略:
        - 保留正确答案
        - 从相似候选（前4个）中选2个
        - 从随机候选（后3个）中选1个
        """
        candidates = candidates_list.copy()

        # 确保正确答案在候选中
        if ground_truth not in candidates:
            # 如果正确答案不在候选中，添加它
            candidates.append(ground_truth)

        # 分离相似候选和随机候选
        # ChID原始格式: 前4个通常包含正确答案+相似成语，后3个是随机成语
        similar_candidates = candidates[:4]
        random_candidates = candidates[4:]

        # 构建新的4个候选
        new_candidates = []

        # 1. 添加正确答案
        new_candidates.append(ground_truth)

        # 2. 从相似候选中选2个（排除正确答案）
        similar_excluding_correct = [c for c in similar_candidates if c != ground_truth]
        if len(similar_excluding_correct) >= 2:
            selected_similar = random.sample(similar_excluding_correct, 2)
        else:
            selected_similar = similar_excluding_correct
        new_candidates.extend(selected_similar)

        # 3. 从随机候选中选1个（排除正确答案）
        random_excluding_correct = [c for c in random_candidates if c != ground_truth]
        if random_excluding_correct:
            selected_random = random.choice(random_excluding_correct)
            new_candidates.append(selected_random)

        # 4. 如果不足4个，补充
        while len(new_candidates) < 4:
            # 从所有候选中补充
            remaining = [c for c in candidates if c not in new_candidates]
            if remaining:
                new_candidates.append(random.choice(remaining))
            else:
                break

        # 打乱顺序（确保正确答案不在固定位置）
        random.shuffle(new_candidates)

        return new_candidates[:4]

    def filter_samples(self, samples, selected_idioms):
        """筛选样本：只保留所有正确答案都在高频成语集合中的样本"""
        filtered = []
        excluded_count = 0

        for sample in samples:
            ground_truths = sample.get('groundTruth', [])

            # 检查所有正确答案是否都在高频集合中
            if all(idiom in selected_idioms for idiom in ground_truths):
                # 缩减候选至4个
                new_candidates = []
                for i, gt in enumerate(ground_truths):
                    orig_candidates = sample['candidates'][i]
                    reduced = self.reduce_to_4_candidates(orig_candidates, gt)
                    new_candidates.append(reduced)

                # 更新样本
                new_sample = sample.copy()
                new_sample['candidates'] = new_candidates
                filtered.append(new_sample)
            else:
                excluded_count += 1

        print(f"\n筛选结果:")
        print(f"保留样本数: {len(filtered):,}")
        print(f"排除样本数: {excluded_count:,}")

        # 如果设置了最大样本数，进行随机抽样
        if self.max_samples and len(filtered) > self.max_samples:
            print(f"\n随机抽样: 从 {len(filtered):,} 个样本中抽取 {self.max_samples:,} 个")
            filtered = random.sample(filtered, self.max_samples)
            print(f"抽样后样本数: {len(filtered):,}")

        return filtered

    def save_results(self, filtered_samples):
        """保存筛选后的数据"""
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_file, 'w', encoding='utf-8') as f:
            for sample in filtered_samples:
                f.write(json.dumps(sample, ensure_ascii=False) + '\n')

        print(f"\n数据已保存至: {self.output_file}")

    def generate_statistics(self, filtered_samples):
        """生成统计信息"""
        total_blanks = sum(s.get('realCount', 0) for s in filtered_samples)
        idioms_in_filtered = Counter()

        for sample in filtered_samples:
            for idiom in sample.get('groundTruth', []):
                idioms_in_filtered[idiom] += 1

        print(f"\n=== 最终数据集统计 ===")
        print(f"总样本数: {len(filtered_samples):,}")
        print(f"总空数: {total_blanks:,}")
        print(f"实际出现的成语数: {len(idioms_in_filtered):,}")
        print(f"符合条件的成语池大小: {len(self.idiom_freq):,}")
        print(f"每空候选数: 4")

        # 空数分布
        blank_dist = Counter(s.get('realCount', 0) for s in filtered_samples)
        print(f"\n空数分布:")
        for blanks in sorted(blank_dist.keys())[:5]:
            print(f"  {blanks}空: {blank_dist[blanks]:,} ({blank_dist[blanks]/len(filtered_samples)*100:.1f}%)")

        # 成语频率分布
        print(f"\n成语频率分布（前10）:")
        for idiom, freq in idioms_in_filtered.most_common(10):
            print(f"  {idiom}: {freq}")

    def run(self):
        """执行完整流程"""
        random.seed(42)  # 设置随机种子以保证可重复性

        # 1. 加载数据并统计频率
        samples = self.load_and_count_frequency()

        # 2. 获取高频成语集合
        selected_idioms = self.get_selected_idioms()

        # 3. 筛选样本
        filtered_samples = self.filter_samples(samples, selected_idioms)

        # 4. 保存结果
        self.save_results(filtered_samples)

        # 5. 生成统计信息
        self.generate_statistics(filtered_samples)


def main():
    """主函数"""
    # 配置参数
    config = {
        'input_file': 'train_data.txt',
        'output_file': 'train_data_4options.json',
        'min_frequency': 100,  # 成语最小频率
        'max_samples': 100000   # 最大保留样本数
    }

    print("=== ChID 4选项数据集生成器 ===")
    print(f"输入文件: {config['input_file']}")
    print(f"输出文件: {config['output_file']}")
    print(f"最小频率阈值: {config['min_frequency']}")
    print(f"最大样本数: {config['max_samples']:,}")
    print()

    # 创建过滤器并执行
    filter_obj = ChID4OptionFilter(
        input_file=config['input_file'],
        output_file=config['output_file'],
        min_frequency=config['min_frequency'],
        max_samples=config['max_samples']
    )
    filter_obj.run()


if __name__ == '__main__':
    main()

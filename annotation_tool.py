"""
成语词典标注工具
为语言学研究者设计的友好标注界面
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path


class IdiomAnnotationTool:
    def __init__(self, dictionary_file):
        self.dictionary_file = Path(dictionary_file)
        self.dictionary = []
        self.current_index = 0
        self.modified_count = 0

        self.load_dictionary()
        self.setup_ui()
        self.load_current_idiom()

    def load_dictionary(self):
        """加载词典数据"""
        with open(self.dictionary_file, 'r', encoding='utf-8') as f:
            self.dictionary = json.load(f)

        # 统计待标注数量
        unannotated = sum(1 for e in self.dictionary
                         if not e.get('context_desc') and
                         not e.get('usage_constraint', {}).get('scenario'))

        print(f"加载词典: {len(self.dictionary)} 个成语")
        print(f"待标注: {unannotated} 个")

    def setup_ui(self):
        """设置用户界面"""
        self.root = tk.Tk()
        self.root.title("成语词典标注工具")
        self.root.geometry("700x850")
        self.root.configure(padx=20, pady=20)

        # 创建主容器和滚动条
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True)

        # 创建Canvas和Scrollbar
        canvas = tk.Canvas(main_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        # 配置滚动
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # 布局
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 绑定鼠标滚轮
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        # Linux系统的鼠标滚轮
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        # 所有内容都添加到scrollable_frame中
        content_frame = self.scrollable_frame

        # 标题
        title = ttk.Label(
            content_frame,
            text="📖 成语词典标注工具",
            font=("Microsoft YaHei", 16, "bold")
        )
        title.pack(pady=(0, 20))

        # 进度显示
        self.progress_label = ttk.Label(
            content_frame,
            text="进度: 0 / 0",
            font=("Microsoft YaHei", 10)
        )
        self.progress_label.pack(pady=(0, 10))

        # 导航栏
        nav_frame = ttk.LabelFrame(content_frame, text="🔍 快速导航", padding=10)
        nav_frame.pack(fill="x", pady=(0, 15))

        # 跳转到指定编号
        jump_frame = ttk.Frame(nav_frame)
        jump_frame.pack(fill="x", pady=5)
        ttk.Label(jump_frame, text="跳转到编号:").pack(side="left", padx=5)
        self.jump_entry = ttk.Entry(jump_frame, width=10)
        self.jump_entry.pack(side="left", padx=5)
        ttk.Button(jump_frame, text="跳转", command=self.jump_to_number, width=8).pack(side="left", padx=5)
        ttk.Label(jump_frame, text=f"(1-{len(self.dictionary)})", foreground="gray").pack(side="left", padx=5)

        # 搜索成语
        search_frame = ttk.Frame(nav_frame)
        search_frame.pack(fill="x", pady=5)
        ttk.Label(search_frame, text="搜索成语:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=20)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        ttk.Button(search_frame, text="搜索", command=self.search_idiom, width=8).pack(side="left", padx=5)
        self.search_result_label = ttk.Label(search_frame, text="", foreground="gray")
        self.search_result_label.pack(side="left", padx=5)

        # 搜索框回车搜索
        self.search_entry.bind('<Return>', lambda e: self.search_idiom())
        self.jump_entry.bind('<Return>', lambda e: self.jump_to_number())

        # 最近查看
        recent_frame = ttk.Frame(nav_frame)
        recent_frame.pack(fill="x", pady=5)
        ttk.Label(recent_frame, text="最近查看:").pack(side="left", padx=5)
        self.recent_buttons = []
        self.recent_idioms = []

        # 绑定搜索框变化
        self.search_entry.bind('<KeyRelease>', self.on_search_change)

        # 成语显示
        self.idiom_frame = ttk.LabelFrame(content_frame, text="当前成语", padding=10)
        self.idiom_frame.pack(fill="x", pady=(0, 15))

        self.idiom_label = ttk.Label(
            self.idiom_frame,
            text="",
            font=("Microsoft YaHei", 24, "bold"),
            foreground="#2c3e50"
        )
        self.idiom_label.pack()

        self.pinyin_label = ttk.Label(
            self.idiom_frame,
            text="",
            font=("Microsoft YaHei", 12),
            foreground="#7f8c8d"
        )
        self.pinyin_label.pack(pady=(5, 0))

        # 释义显示
        self.meaning_frame = ttk.LabelFrame(content_frame, text="释义参考", padding=10)
        self.meaning_frame.pack(fill="x", pady=(0, 15))

        self.meaning_text = tk.Text(
            self.meaning_frame,
            height=3,
            wrap="word",
            font=("Microsoft YaHei", 10)
        )
        self.meaning_text.pack(fill="both")
        self.meaning_text.configure(state="disabled")

        # 现有例句
        self.example_frame = ttk.LabelFrame(content_frame, text="现有例句", padding=10)
        self.example_frame.pack(fill="x", pady=(0, 15))

        self.example_text = tk.Text(
            self.example_frame,
            height=3,
            wrap="word",
            font=("Microsoft YaHei", 9)
        )
        self.example_text.pack(fill="both")
        self.example_text.configure(state="disabled")

        # 标注区域
        self.annotation_frame = ttk.LabelFrame(content_frame, text="📝 标注信息", padding=10)
        self.annotation_frame.pack(fill="both", expand=True, pady=(0, 15))

        # 语境描述
        ttk.Label(self.annotation_frame, text="语境描述:").grid(row=0, column=0, sticky="w", pady=5)
        self.context_desc_entry = ttk.Entry(self.annotation_frame, width=50)
        self.context_desc_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=5)

        # 情感极性
        ttk.Label(self.annotation_frame, text="情感极性:").grid(row=1, column=0, sticky="w", pady=5)
        self.sentiment_var = tk.StringVar(value="neutral")
        sentiment_frame = ttk.Frame(self.annotation_frame)
        sentiment_frame.grid(row=1, column=1, columnspan=2, sticky="w", pady=5)

        ttk.Radiobutton(sentiment_frame, text="积极", variable=self.sentiment_var, value="positive").pack(side="left", padx=5)
        ttk.Radiobutton(sentiment_frame, text="中性", variable=self.sentiment_var, value="neutral").pack(side="left", padx=5)
        ttk.Radiobutton(sentiment_frame, text="消极", variable=self.sentiment_var, value="negative").pack(side="left", padx=5)

        # 使用约束
        ttk.Label(self.annotation_frame, text="适用场景:").grid(row=2, column=0, sticky="nw", pady=5)
        self.scenario_text = tk.Text(self.annotation_frame, height=2, width=40)
        self.scenario_text.grid(row=2, column=1, columnspan=2, sticky="ew", pady=5)
        ttk.Label(self.annotation_frame, text="(多个场景用逗号分隔)", font=("Microsoft YaHei", 8), foreground="gray").grid(row=3, column=1, columnspan=2, sticky="w")

        # 字面义-隐喻义关联强度
        ttk.Label(self.annotation_frame, text="隐喻关联强度:").grid(row=4, column=0, sticky="w", pady=5)
        self.metaphor_link_var = tk.DoubleVar(value=0.5)
        metaphor_scale = ttk.Scale(
            self.annotation_frame,
            from_=0.0,
            to=1.0,
            variable=self.metaphor_link_var,
            orient="horizontal",
            length=300
        )
        metaphor_scale.grid(row=4, column=1, columnspan=2, sticky="ew", pady=5)
        self.metaphor_value_label = ttk.Label(self.annotation_frame, text="0.5")
        self.metaphor_value_label.grid(row=4, column=3, padx=5)
        metaphor_scale.configure(command=lambda v: self.metaphor_value_label.configure(text=f"{float(v):.2f}"))

        # 按钮区域
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill="x", pady=(0, 10))

        ttk.Button(button_frame, text="← 上一个", command=self.prev_idiom).pack(side="left", padx=5)
        ttk.Button(button_frame, text="跳过", command=self.skip_idiom).pack(side="left", padx=5)
        ttk.Button(button_frame, text="保存 → 下一个", command=self.save_and_next).pack(side="right", padx=5)
        ttk.Button(button_frame, text="保存并退出", command=self.save_and_exit).pack(side="right", padx=5)

        # 快捷键
        self.root.bind('<Control-s>', lambda e: self.save_and_next())
        self.root.bind('<Control-q>', lambda e: self.save_and_exit())
        self.root.bind('<Escape>', lambda e: self.skip_idiom())
        self.root.bind('<Control-g>', lambda e: self.jump_entry.focus())  # Ctrl+G 聚焦跳转框
        self.root.bind('<Control-f>', lambda e: self.search_entry.focus())  # Ctrl+F 聚焦搜索框

        # 配置网格权重
        self.annotation_frame.grid_columnconfigure(1, weight=1)

    def load_current_idiom(self):
        """加载当前成语"""
        if not self.dictionary:
            return

        entry = self.dictionary[self.current_index]

        # 更新进度
        self.progress_label.configure(
            text=f"进度: {self.current_index + 1} / {len(self.dictionary)} | 已修改: {self.modified_count}"
        )

        # 显示成语
        self.idiom_label.configure(text=entry.get('idiom', ''))
        self.pinyin_label.configure(text=entry.get('pinyin', ''))

        # 显示释义
        self.meaning_text.configure(state="normal")
        self.meaning_text.delete("1.0", "end")
        self.meaning_text.insert("1.0", entry.get('meaning', ''))
        self.meaning_text.configure(state="disabled")

        # 显示例句
        self.example_text.configure(state="normal")
        self.example_text.delete("1.0", "end")
        examples = entry.get('examples', [])
        for i, ex in enumerate(examples[:3], 1):
            sentence = ex if isinstance(ex, str) else ex.get('sentence', '')
            self.example_text.insert("1.0", f"{i}. {sentence}\n")
        self.example_text.configure(state="disabled")

        # 填充已有标注
        self.context_desc_entry.delete(0, "end")
        self.context_desc_entry.insert(0, entry.get('context_desc', ''))

        self.sentiment_var.set(entry.get('sentiment', 'neutral'))

        self.scenario_text.delete("1.0", "end")
        scenarios = entry.get('usage_constraint', {}).get('scenario', [])
        if isinstance(scenarios, list):
            self.scenario_text.insert("1.0", ', '.join(scenarios))
        elif scenarios:
            self.scenario_text.insert("1.0", str(scenarios))

        self.metaphor_link_var.set(entry.get('literal_metaphor_link', 0.5))
        self.metaphor_value_label.configure(text=f"{entry.get('literal_metaphor_link', 0.5):.2f}")

        # 添加到最近查看
        self.add_to_recent(self.current_index)

    def save_current(self):
        """保存当前标注"""
        if not self.dictionary:
            return

        entry = self.dictionary[self.current_index]

        # 保存标注
        entry['context_desc'] = self.context_desc_entry.get().strip()
        entry['sentiment'] = self.sentiment_var.get()

        scenario_text = self.scenario_text.get("1.0", "end").strip()
        scenarios = [s.strip() for s in scenario_text.split(',') if s.strip()]

        if 'usage_constraint' not in entry:
            entry['usage_constraint'] = {}
        entry['usage_constraint']['scenario'] = scenarios
        entry['literal_metaphor_link'] = round(self.metaphor_link_var.get(), 2)

        self.modified_count += 1

    def add_to_recent(self, index):
        """添加到最近查看"""
        idiom = self.dictionary[index]['idiom']

        # 移除重复项
        self.recent_idioms = [(i, idi) for i, idi in self.recent_idioms if idi != idiom]

        # 添加到前面
        self.recent_idioms.insert(0, (index, idiom))

        # 只保留最近5个
        self.recent_idioms = self.recent_idioms[:5]

        # 只在UI完全构建后才更新按钮
        if hasattr(self, 'scrollable_frame') and self.scrollable_frame.winfo_exists():
            self.update_recent_buttons()

    def update_recent_buttons(self):
        """更新最近查看按钮"""
        try:
            # 找到导航栏中的最近查看框架
            if not hasattr(self, 'scrollable_frame') or not self.scrollable_frame.winfo_exists():
                return

            nav_frame = self.scrollable_frame.winfo_children()[3]  # nav_frame
            recent_frame = nav_frame.winfo_children()[2]  # 最近查看框架

            # 清除旧按钮（跳过前两个Label）
            for widget in recent_frame.winfo_children()[2:]:
                widget.destroy()

            # 添加新按钮
            for index, idiom in self.recent_idioms:
                btn = ttk.Button(
                    recent_frame,
                    text=f"{index+1}. {idiom}",
                    command=lambda i=index: self.jump_to_index(i),
                    width=15
                )
                btn.pack(side="left", padx=2)
        except (IndexError, AttributeError):
            # UI还未完全构建，忽略
            pass

    def jump_to_number(self):
        """跳转到指定编号"""
        try:
            num = int(self.jump_entry.get())
            if 1 <= num <= len(self.dictionary):
                self.jump_to_index(num - 1)
            else:
                messagebox.showwarning("输入错误", f"请输入 1 到 {len(self.dictionary)} 之间的数字")
        except ValueError:
            messagebox.showwarning("输入错误", "请输入有效的数字")

    def jump_to_index(self, index):
        """跳转到指定索引"""
        self.save_current()
        self.current_index = index
        self.add_to_recent(index)
        self.load_current_idiom()

    def search_idiom(self):
        """搜索成语"""
        query = self.search_entry.get().strip()
        if not query:
            return

        # 搜索匹配的成语
        matches = []
        for i, entry in enumerate(self.dictionary):
            if query in entry.get('idiom', ''):
                matches.append((i, entry['idiom']))

        if len(matches) == 1:
            # 只有一个结果，直接跳转
            self.jump_to_index(matches[0][0])
            self.search_result_label.configure(text=f"找到: {matches[0][1]}", foreground="green")
        elif len(matches) > 1:
            # 多个结果，显示第一个
            self.jump_to_index(matches[0][0])
            self.search_result_label.configure(text=f"找到 {len(matches)} 个结果，已跳至第一个", foreground="blue")
        else:
            self.search_result_label.configure(text="未找到匹配的成语", foreground="red")

    def on_search_change(self, event):
        """搜索框内容变化时"""
        self.search_result_label.configure(text="")

    def prev_idiom(self):
        """上一个成语"""
        self.save_current()
        if self.current_index > 0:
            self.current_index -= 1
            self.load_current_idiom()

    def skip_idiom(self):
        """跳过当前成语"""
        if self.current_index < len(self.dictionary) - 1:
            self.current_index += 1
            self.load_current_idiom()

    def save_and_next(self):
        """保存并下一个"""
        self.save_current()
        if self.current_index < len(self.dictionary) - 1:
            self.current_index += 1
            self.load_current_idiom()
        else:
            messagebox.showinfo("完成", "已到达最后一个成语！")

    def save_and_exit(self):
        """保存并退出"""
        self.save_current()

        # 保存到文件
        backup_file = self.dictionary_file.stem + "_backup" + self.dictionary_file.suffix
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(self.dictionary, f, ensure_ascii=False, indent=2)

        with open(self.dictionary_file, 'w', encoding='utf-8') as f:
            json.dump(self.dictionary, f, ensure_ascii=False, indent=2)

        messagebox.showinfo("保存", f"已保存 {self.modified_count} 条修改\n备份文件: {backup_file}")
        self.root.destroy()

    def run(self):
        """运行应用"""
        self.root.mainloop()


def main():
    """主函数"""
    # 获取脚本所在目录
    script_dir = Path(__file__).parent
    dictionary_file = script_dir / "idiom_dictionary_filled.json"

    # 检查文件是否存在
    if not dictionary_file.exists():
        available_files = list(script_dir.glob("idiom_dictionary*.json"))
        if available_files:
            print(f"提示: idiom_dictionary_filled.json 不存在")
            print(f"找到以下词典文件:")
            for f in available_files:
                print(f"  - {f.name}")
            dictionary_file = available_files[0]
            print(f"使用: {dictionary_file.name}")
        else:
            print("错误: 找不到任何词典文件！")
            print(f"请在 {script_dir} 目录下放置词典文件")
            return

    app = IdiomAnnotationTool(str(dictionary_file))
    app.run()


if __name__ == "__main__":
    main()

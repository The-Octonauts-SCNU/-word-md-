# -*- coding: utf-8 -*-
"""
第三步功能模块：交互式地修正 Markdown 文件中非标准的“加粗标题”。

本模块为“双模式”，既可以被 GUI 程序导入，也可以作为独立的命令行工具运行。

如何使用:

1. 作为可导入的 GUI 模块 (推荐):
    主 GUI 脚本 (main_gui.py) 会导入本文件中的 `GuiBoldHeaderCorrector` 类，
    并通过图形化弹窗与用户交互。

2. 作为独立的命令行脚本:
    在终端中直接运行此文件，并提供需要处理的 Markdown 文件路径。
    脚本会通过命令行 `input()` 与用户进行交互。

    用法:
    python markdown_setting.py <输入文件.md>

    示例:
    python markdown_setting.py my_notes.md
"""

import os
import re
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog
from typing import List, Optional, Tuple


# ==============================================================================
#  GUI 版本 - 供 main_gui.py 调用
# ==============================================================================
class HeaderLevelDialog(simpledialog.Dialog):
    """一个自定义对话框，用于选择标题级别。"""

    def __init__(self, parent, title_text, allow_level_one):
        self.title_text = title_text
        self.allow_level_one = allow_level_one
        self.result = None
        super().__init__(parent, title=f"修正标题: 【{self.title_text}】")

    def body(self, master):
        valid_range = "1-6" if self.allow_level_one else "2-6"
        tk.Label(master, text=f"请为上面的标题选择一个级别 ({valid_range})").pack(pady=10)
        button_frame = tk.Frame(master)
        button_frame.pack(pady=5, padx=10)
        start_level = 1 if self.allow_level_one else 2
        for i in range(start_level, 7):
            btn = tk.Button(
                button_frame,
                text=f"H{i}",
                command=lambda level=i: self.set_level_and_close(level))
            btn.pack(side=tk.LEFT, padx=5)
        return button_frame

    def buttonbox(self):
        box = tk.Frame(self)
        tk.Button(box, text="跳过此项", width=10,
                  command=self.skip).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(box, text="取消整个流程", width=15,
                  command=self.cancel_process).pack(side=tk.LEFT,
                                                    padx=5,
                                                    pady=5)
        self.bind("<Escape>", self.skip)
        box.pack()

    def set_level_and_close(self, level):
        self.result = level
        super().ok()

    def skip(self, event=None):
        self.result = "skip"
        self.destroy()

    def cancel_process(self):
        self.result = "cancel_all"
        self.destroy()


class GuiBoldHeaderCorrector:
    """交互式修正 Markdown 文件中“加粗标题”的类 (GUI版本)。"""

    def __init__(self, input_path: str, output_path: str, parent_ui):
        if not os.path.isfile(input_path):
            raise FileNotFoundError(f"错误：找不到文件 '{input_path}'。")
        self.input_path = input_path
        self.output_path = output_path
        self.parent_ui = parent_ui
        self.allow_level_one = True
        self.first_level_one_set = False
        self.user_cancelled = False

    def correct(self) -> None:
        with open(self.input_path, 'r', encoding='utf-8') as f:
            lines: List[str] = f.readlines()
        new_lines: List[str] = []
        for line in lines:
            if self.user_cancelled:
                new_lines.append(line)
                continue
            result = self._get_corrected_line(line)
            if result:
                corrected_line, level = result
                new_lines.append(corrected_line)
                if level == 1 and not self.first_level_one_set:
                    self._ask_to_disable_level_one()
            else:
                new_lines.append(line)
        if self.user_cancelled:
            raise InterruptedError("用户取消了标题修正流程。")
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)

    def _get_corrected_line(self,
                            original_line: str) -> Optional[Tuple[str, int]]:
        match = re.match(r'^\s*\*\*(.*?)\*\*\s*$', original_line)
        # 这个match的匹配格式不对
        if not match:
            return None
        header_text = match.group(1).strip()
        if not header_text:
            return None
        self.parent_ui.log(f"找到潜在标题: 【{header_text}】")
        dialog = HeaderLevelDialog(self.parent_ui, header_text,
                                   self.allow_level_one)
        result = dialog.result
        if result == "skip":
            self.parent_ui.log("--> 已跳过，保留原样。")
            return None
        if result == "cancel_all":
            self.user_cancelled = True
            return None
        if isinstance(result, int):
            level = result
            corrected_header = f"{'#' * level} {header_text}\n"
            self.parent_ui.log(f"--> 已转换为 {level} 级标题。")
            return (corrected_header, level)
        return None

    def _ask_to_disable_level_one(self) -> None:
        self.first_level_one_set = True
        answer = messagebox.askyesnocancel(
            "一级标题设置", "这是第一个一级标题。之后是否还需要设置一级标题？\n"
            "(Yes = 继续允许, No = 禁用, Cancel = 取消整个流程)",
            parent=self.parent_ui)
        if answer is None:
            self.user_cancelled = True
        elif not answer:
            self.allow_level_one = False
            self.parent_ui.log("--> 好的，后续将禁用一级标题的设置。")


# ==============================================================================
#  命令行版本 - 供直接运行时使用
# ==============================================================================
class BoldHeaderCorrector:
    """一个用于在命令行中交互式修正“加粗标题”的类。"""

    def __init__(self, input_path: str):
        if not os.path.isfile(input_path):
            raise FileNotFoundError(f"错误：找不到文件 '{input_path}'。")
        self.input_path = input_path
        self.allow_level_one = True
        self.first_level_one_set = False

    def _get_corrected_line_cli(
            self, original_line: str) -> Optional[Tuple[str, int]]:
        match = re.match(r'^\s*\*\*(.*?)\*\*\s*$', original_line)
        if not match:
            return None
        header_text = match.group(1).strip()
        if not header_text:
            return None
        print("-" * 50)
        print(f"找到潜在标题: 【{header_text}】")
        prompt_range = "1-6" if self.allow_level_one else "2-6"
        valid_levels = range(1, 7) if self.allow_level_one else range(2, 7)
        while True:
            try:
                prompt = f"请输入标题级别 ({prompt_range}), 或直接按 Enter 跳过: "
                level_input = input(prompt)
                if not level_input:
                    print("--> 已跳过，保留原样。")
                    return None
                level = int(level_input)
                if level in valid_levels:
                    corrected_header = f"{'#' * level} {header_text}\n"
                    print(f"--> 已转换为 {level} 级标题。")
                    return (corrected_header, level)
                print(f"无效输入，请输入 {prompt_range} 之间的数字。")
            except ValueError:
                print("无效输入，请输入一个数字。")

    def _ask_to_disable_level_one_cli(self) -> None:
        self.first_level_one_set = True
        while True:
            prompt = ("这是第一个一级标题。之后是否还需要设置一级标题? (y/n): ")
            answer = input(prompt).lower()
            if answer in ['y', 'yes']:
                break
            if answer in ['n', 'no']:
                self.allow_level_one = False
                print("--> 好的，后续将禁用一级标题的设置。")
                break
            print("无效输入，请输入 'y' 或 'n'。")

    def correct(self) -> None:
        with open(self.input_path, 'r', encoding='utf-8') as f:
            lines: List[str] = f.readlines()
        print(f"开始处理文件: {self.input_path}\n")
        new_lines: List[str] = []
        for line in lines:
            result = self._get_corrected_line_cli(line)
            if result:
                corrected_line, level = result
                new_lines.append(corrected_line)
                if level == 1 and not self.first_level_one_set:
                    self._ask_to_disable_level_one_cli()
            else:
                new_lines.append(line)
        base, ext = os.path.splitext(self.input_path)
        output_path = f"{base}_corrected{ext}"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print("-" * 50)
        print("\n处理完成！")
        print(f"修正后的内容已保存到新文件: '{output_path}'")


def main() -> None:
    """脚本作为独立程序运行的主入口点。"""
    if len(sys.argv) != 2:
        print("错误：请提供要处理的 Markdown 文件名。")
        print(f"用法: python {sys.argv[0]} <文件名.md>")
        sys.exit(1)
    input_file = sys.argv[1]
    try:
        # 当直接运行时，使用命令行版本的修正器
        corrector = BoldHeaderCorrector(input_file)
        corrector.correct()
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"处理过程中发生未知错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

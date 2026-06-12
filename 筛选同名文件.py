#!/usr/bin/env python
# -*- coding:utf-8 -*-

import os
import threading
from tkinter import *
from tkinter.filedialog import askdirectory
from tkinter import messagebox
from collections import defaultdict
from shutil import move

class SameNameMover:
    def __init__(self, root):
        self.root = root
        self.root.title("同名文件整理工具")
        self.root.geometry("600x300+50+50")

        self.src_dir = ""
        self.copy_enable = True
        self.same_name_folder = "同名文件夹"  # 要跳过的文件夹名

        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="源文件夹地址").pack()

        self.src_text = Text(self.root, width=50, height=3)
        self.src_text.pack()

        Button(self.root, text="选择文件夹", bg="lightblue", command=self.select_src_dir).pack(pady=10)
        Button(self.root, text="查找并移动同名文件", bg="lightgreen", command=self.start_process).pack(pady=10)

    def select_src_dir(self):
        self.src_text.delete("1.0", END)
        self.src_dir = askdirectory()
        self.src_text.insert(END, self.src_dir)

    def start_process(self):
        if not self.copy_enable:
            return

        if not os.path.isdir(self.src_dir):
            messagebox.showwarning("提示", "请先选择一个有效的源文件夹！")
            return

        self.copy_enable = False
        threading.Thread(target=self.find_and_move_duplicates).start()

    def get_safe_path(self, target_folder, filename):
        base, ext = os.path.splitext(filename)
        count = 1
        target_path = os.path.join(target_folder, filename)
        while os.path.exists(target_path):
            target_path = os.path.join(target_folder, f"{base}_{count}{ext}")
            count += 1
        return target_path

    def find_and_move_duplicates(self):
        file_map = defaultdict(list)
        total_moved = 0
        skip_folder = os.path.join(self.src_dir, self.same_name_folder)

        print(f"\n正在递归扫描目录：{self.src_dir}...\n")

        # 收集所有文件路径（递归）并按文件名归类
        for dirpath, _, filenames in os.walk(self.src_dir):
            # ❗ 跳过“同名文件夹”自身，避免死循环
            if os.path.abspath(skip_folder).startswith(os.path.abspath(dirpath)):
                continue

            for fname in filenames:
                key = fname.lower()
                full_path = os.path.join(dirpath, fname)
                file_map[key].append(full_path)

        # 创建目标文件夹
        os.makedirs(skip_folder, exist_ok=True)

        for key, paths in file_map.items():
            if len(paths) > 1:
                print(f"\n[发现同名文件] {key} → 共 {len(paths)} 个")
                for p in paths:
                    try:
                        basename = os.path.basename(p)
                        safe_path = self.get_safe_path(skip_folder, basename)

                        if os.path.abspath(p) != os.path.abspath(safe_path):
                            move(p, safe_path)
                            total_moved += 1
                            print(f"已移动：{p} → {safe_path}")
                        else:
                            print(f"跳过：源目标相同 → {p}")
                    except Exception as e:
                        print(f"移动失败：{p}，原因：{e}")

        print(f"\n整理完成，共移动同名文件 {total_moved} 个。")
        messagebox.showinfo("完成", f"共移动了 {total_moved} 个同名文件。")
        self.copy_enable = True

def main():
    root = Tk()
    app = SameNameMover(root)
    root.mainloop()

if __name__ == "__main__":
    main()

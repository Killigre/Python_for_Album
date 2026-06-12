#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class FileRenamerApp:
    def __init__(self, master):
        self.master = master
        master.title("文件重命名工具")

        # 变量
        self.folder_path = tk.StringVar()
        self.traverse_subfolders = tk.BooleanVar(value=False)  # 默认不遍历子文件夹
        self.prefix_var = tk.StringVar(value="IMG")  # 默认前缀

        # 界面布局 -----------------------------------------------------

        # 选择文件夹
        tk.Label(master, text="选择文件夹:").grid(row=0, column=0, sticky='w', padx=10, pady=5)
        self.folder_entry = tk.Entry(master, textvariable=self.folder_path, width=50)
        self.folder_entry.grid(row=0, column=1, padx=10, pady=5)
        self.browse_button = tk.Button(master, text="浏览", command=self.select_folder)
        self.browse_button.grid(row=0, column=2, padx=10, pady=5)

        # 递归
        self.checkbox = tk.Checkbutton(master,
                                       text="遍历所有子文件夹 (递归)",
                                       variable=self.traverse_subfolders)
        self.checkbox.grid(row=1, column=0, columnspan=2, sticky='w', padx=10, pady=5)

        # 自定义前缀
        tk.Label(master, text="文件名前缀（默认 IMG）:").grid(row=2, column=0, sticky='w', padx=10, pady=5)
        self.prefix_entry = tk.Entry(master, textvariable=self.prefix_var, width=20)
        self.prefix_entry.grid(row=2, column=1, padx=10, pady=5)

        # 按钮
        self.rename_button = tk.Button(master,
                                       text="开始重命名",
                                       command=self.start_renaming,
                                       bg='lightblue')
        self.rename_button.grid(row=3, column=0, columnspan=3, pady=15)

    # ----------------------------------------------------------------

    def select_folder(self):
        """选择文件夹"""
        folder = filedialog.askdirectory(title="选择包含文件的文件夹")
        if folder:
            self.folder_path.set(folder)

    def start_renaming(self):
        """获取设置并开始重命名"""
        root_folder = self.folder_path.get()
        if not root_folder:
            messagebox.showerror("错误", "请先选择一个文件夹。")
            return

        if not os.path.isdir(root_folder):
            messagebox.showerror("错误", "选择的路径不是一个有效的文件夹。")
            return

        traverse = self.traverse_subfolders.get()

        # 读取前缀，空的话恢复默认 IMG
        prefix = self.prefix_var.get().strip()
        if prefix == "":
            prefix = "IMG"

        self.rename_files(root_folder, traverse, prefix)

    # ----------------------------------------------------------------

    def rename_files(self, root_folder, traverse, prefix):
        """执行文件的重命名逻辑"""
        renamed_count = 0

        # 决定遍历方式
        if traverse:
            iterator = os.walk(root_folder)
        else:
            iterator = [(root_folder, [], os.listdir(root_folder))]

        for root, dirs, files in iterator:
            for fname in files:
                if fname.startswith('.'):
                    continue

                fpath = os.path.join(root, fname)

                if not os.path.isfile(fpath):
                    continue

                try:
                    # 读取修改时间
                    t = os.path.getmtime(fpath)
                    t_struct = time.localtime(t)

                    # 扩展名
                    file_extension = os.path.splitext(fname)[1]

                    # 生成新的文件名：PREFIX_YYYYMMDD_HHMMSS
                    new_base_name = time.strftime(f"{prefix}_%Y%m%d_%H%M%S", t_struct)
                    new_name = new_base_name + file_extension
                    new_path = os.path.join(root, new_name)

                    # 防止重名：加 _1 _2 ...
                    i = 1
                    while os.path.exists(new_path):
                        new_name = new_base_name + f"_{i}" + file_extension
                        new_path = os.path.join(root, new_name)
                        i += 1

                    os.rename(fpath, new_path)
                    renamed_count += 1

                except Exception:
                    pass

        messagebox.showinfo("完成", f"已重命名 {renamed_count} 个文件。")


# --------------------------------------------------------------------

def main():
    root = tk.Tk()
    app = FileRenamerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

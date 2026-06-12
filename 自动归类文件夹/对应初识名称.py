import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

def organize_files_by_filename(directory):
    moved_files = 0

    for filename in os.listdir(directory):
        full_path = os.path.join(directory, filename)

        if not os.path.isfile(full_path):
            continue

        name, ext = os.path.splitext(filename)
        ext = ext.lower()

        # 创建子文件夹路径
        subfolder_path = os.path.join(directory, name)

        if not os.path.exists(subfolder_path):
            os.makedirs(subfolder_path)

        # 移动文件
        target_path = os.path.join(subfolder_path, filename)
        shutil.move(full_path, target_path)
        moved_files += 1

    return moved_files

def choose_folder_and_organize():
    folder_path = filedialog.askdirectory(title="请选择要整理的文件夹")
    if not folder_path:
        return

    count = organize_files_by_filename(folder_path)
    messagebox.showinfo("整理完成", f"共整理了 {count} 个文件。")

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口

    choose_folder_and_organize()

import os
import shutil
import tkinter as tk
from tkinter import filedialog

def choose_directory(title):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=title)

def scan_folders(root_dir):
    """
    扫描目录，返回：
    {
        folder_name: [full_path1, full_path2, ...]
    }
    """
    result = {}
    for current_path, dirnames, _ in os.walk(root_dir):
        for dirname in dirnames:
            full_path = os.path.join(current_path, dirname)
            result.setdefault(dirname, []).append(full_path)
    return result

def safe_move(src, dst_dir):
    """
    移动文件，若重名则自动改名
    """
    filename = os.path.basename(src)
    name, ext = os.path.splitext(filename)
    target = os.path.join(dst_dir, filename)

    index = 1
    while os.path.exists(target):
        target = os.path.join(dst_dir, f"{name}_{index}{ext}")
        index += 1

    shutil.move(src, target)

def merge_same_name_folders(dir_a, dir_b):
    parent = os.path.dirname(dir_a)
    name_a = os.path.basename(dir_a)
    name_b = os.path.basename(dir_b)

    output_root = os.path.join(parent, f"{name_a}_{name_b}")
    os.makedirs(output_root, exist_ok=True)

    folders_a = scan_folders(dir_a)
    folders_b = scan_folders(dir_b)

    common_names = set(folders_a.keys()) & set(folders_b.keys())

    for folder_name in common_names:
        target_folder = os.path.join(output_root, folder_name)
        os.makedirs(target_folder, exist_ok=True)

        for path in folders_a[folder_name] + folders_b[folder_name]:
            for item in os.listdir(path):
                src = os.path.join(path, item)
                if os.path.isfile(src):
                    safe_move(src, target_folder)

    print("合并完成")
    print("输出目录：", output_root)

if __name__ == "__main__":
    dir1 = choose_directory("选择第一个目录")
    dir2 = choose_directory("选择第二个目录")

    if not dir1 or not dir2:
        print("未选择完整目录，程序终止")
    else:
        merge_same_name_folders(dir1, dir2)

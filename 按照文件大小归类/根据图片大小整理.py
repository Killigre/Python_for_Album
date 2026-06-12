import os
import shutil
import tkinter as tk
from tkinter import filedialog, simpledialog

# 支持的图片格式
image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']

# 单位换算：字节转 MB
def bytes_to_mb(size_bytes):
    return size_bytes / (1024 * 1024)

# 文件夹选择
def select_folder(title="选择文件夹"):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=title)

# 获取大小阈值（MB）
def get_size_threshold():
    root = tk.Tk()
    root.withdraw()
    size_str = simpledialog.askstring("文件大小条件", "请输入文件大小（MB）：")
    try:
        return float(size_str)
    except ValueError:
        print("输入无效，默认使用 1MB。")
        return 1.0

# 获取比较类型
def get_comparison_type():
    root = tk.Tk()
    root.withdraw()
    choice = simpledialog.askstring("选择条件", "请选择条件：大于 (输入 '>' ) 或 小于 (输入 '<' )")
    return choice if choice in ['>', '<'] else '<'

# 获取目标文件夹名
def get_target_folder_name():
    root = tk.Tk()
    root.withdraw()
    folder_name = simpledialog.askstring("目标文件夹名称", "请输入要移动到的文件夹名称：")
    return folder_name if folder_name else "sorted_photos"

# 是否递归子目录
def should_scan_subdirs():
    root = tk.Tk()
    root.withdraw()
    choice = simpledialog.askstring("扫描子目录", "是否扫描子目录？输入 'yes' 或 'no'")
    return choice.lower() == 'yes'

# 移动文件
def move_file(file_path, result_folder):
    try:
        os.makedirs(result_folder, exist_ok=True)
        filename = os.path.basename(file_path)
        shutil.move(file_path, os.path.join(result_folder, filename))
        print(f"已移动文件：{filename}")
    except Exception as e:
        print(f"移动失败：{e}")

# 主程序
def main():
    print("请选择源文件夹")
    source_folder = select_folder("选择源文件夹")
    if not source_folder:
        print("未选择文件夹，退出。")
        return

    size_threshold = get_size_threshold()
    comparison_type = get_comparison_type()
    folder_name = get_target_folder_name()
    result_folder = os.path.join(source_folder, folder_name)
    scan_subdirs = should_scan_subdirs()

    print(f"筛选条件：文件大小 {comparison_type} {size_threshold}MB，是否扫描子目录：{'是' if scan_subdirs else '否'}")

    def process_file(file_path):
        if os.path.splitext(file_path)[1].lower() in image_extensions:
            size_mb = bytes_to_mb(os.path.getsize(file_path))
            if (comparison_type == '>' and size_mb > size_threshold) or (comparison_type == '<' and size_mb < size_threshold):
                move_file(file_path, result_folder)

    if scan_subdirs:
        for root_dir, dirs, files in os.walk(source_folder):
            if folder_name in dirs:
                dirs.remove(folder_name)
            for f in files:
                process_file(os.path.join(root_dir, f))
    else:
        for f in os.listdir(source_folder):
            file_path = os.path.join(source_folder, f)
            if os.path.isfile(file_path):
                process_file(file_path)

    print("整理完成！")

if __name__ == "__main__":
    main()

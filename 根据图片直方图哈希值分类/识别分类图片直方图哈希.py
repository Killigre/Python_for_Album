import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

def dissolve_image_subfolders(root_dir):
    image_exts = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.heic'}
    all_files = []

    # 收集所有图片文件
    for dirpath, _, filenames in os.walk(root_dir):
        if dirpath == root_dir:
            continue
        for file in filenames:
            ext = os.path.splitext(file)[1].lower()
            if ext in image_exts:
                full_path = os.path.join(dirpath, file)
                all_files.append(full_path)

    total = len(all_files)
    if total == 0:
        print("未检测到图片文件。")
        return

    print(f"检测到 {total} 张图片，开始移动...\n")

    count = 0
    for src in all_files:
        rel_path = os.path.relpath(src, root_dir)
        file = os.path.basename(src)
        dst = os.path.join(root_dir, file)

        # 若重名则自动编号
        if os.path.exists(dst):
            base, ext = os.path.splitext(file)
            n = 1
            while os.path.exists(dst):
                dst = os.path.join(root_dir, f"{base}_{n}{ext}")
                n += 1

        shutil.move(src, dst)
        count += 1
        print(f"[{count}/{total}] 移动: {rel_path} -> {os.path.basename(dst)}")

    print("\n开始删除空文件夹...")
    empty_deleted = 0
    for dirpath, _, _ in os.walk(root_dir, topdown=False):
        if dirpath == root_dir:
            continue
        if not os.listdir(dirpath):
            os.rmdir(dirpath)
            empty_deleted += 1
            print(f"删除空文件夹: {dirpath}")

    print(f"\n任务完成，共移动 {total} 张图片，删除 {empty_deleted} 个空文件夹。")

def main():
    root = tk.Tk()
    root.withdraw()
    folder = filedialog.askdirectory(title="选择要解散子文件夹的图片目录")
    if not folder:
        print("未选择文件夹。")
        return
    print(f"已选择目录: {folder}\n")
    dissolve_image_subfolders(folder)
    messagebox.showinfo("完成", "图片文件已移动到根目录，详情见控制台输出。")

if __name__ == "__main__":
    main()

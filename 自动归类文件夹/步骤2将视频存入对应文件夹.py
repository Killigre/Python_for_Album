import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

def move_mp4_to_matching_folders(base_dir, mp4_folder):
    moved = 0
    skipped = 0

    for filename in os.listdir(mp4_folder):
        if not filename.lower().endswith(".mp4"):
            continue

        name, ext = os.path.splitext(filename)
        src_path = os.path.join(mp4_folder, filename)
        target_folder = os.path.join(base_dir, name)

        if os.path.isdir(target_folder):
            dst_path = os.path.join(target_folder, filename)
            shutil.move(src_path, dst_path)
            moved += 1
        else:
            skipped += 1
            print(f"⚠️ 没有找到匹配的文件夹：{name}")

    return moved, skipped

def run_gui():
    root = tk.Tk()
    root.withdraw()

    base_dir = filedialog.askdirectory(title="请选择主目录（包含子文件夹）")
    if not base_dir:
        return

    mp4_folder = filedialog.askdirectory(title="请选择存放 mp4 文件的文件夹")
    if not mp4_folder:
        return

    moved, skipped = move_mp4_to_matching_folders(base_dir, mp4_folder)

    msg = f"已成功移动 {moved} 个视频文件。"
    if skipped > 0:
        msg += f"\n有 {skipped} 个文件未找到匹配的文件夹，请检查命名。"
    messagebox.showinfo("完成", msg)

if __name__ == "__main__":
    run_gui()

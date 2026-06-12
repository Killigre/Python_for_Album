import os
import tkinter as tk
from tkinter import filedialog, messagebox

def rename_videos_by_txt(folder):
    changed = 0
    skipped = 0
    failed = 0

    for subfolder_name in os.listdir(folder):
        subfolder_path = os.path.join(folder, subfolder_name)
        if not os.path.isdir(subfolder_path):
            continue

        # 查找 .txt 和 .mp4 文件
        txt_files = [f for f in os.listdir(subfolder_path) if f.lower().endswith(".txt")]
        mp4_files = [f for f in os.listdir(subfolder_path) if f.lower().endswith(".mp4")]

        if len(txt_files) != 1 or len(mp4_files) != 1:
            skipped += 1
            print(f"⚠️ 跳过：{subfolder_name}，需要一个 .txt 和一个 .mp4 文件")
            continue

        txt_name = os.path.splitext(txt_files[0])[0]
        mp4_old_path = os.path.join(subfolder_path, mp4_files[0])
        mp4_new_path = os.path.join(subfolder_path, txt_name + ".mp4")

        try:
            os.rename(mp4_old_path, mp4_new_path)
            print(f"✅ 已重命名：{mp4_files[0]} → {txt_name + '.mp4'}")
            changed += 1
        except Exception as e:
            print(f"❌ 重命名失败：{subfolder_name}，错误：{e}")
            failed += 1

    return changed, skipped, failed

def run_gui():
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(title="请选择包含子文件夹的主目录")
    if not folder:
        return

    changed, skipped, failed = rename_videos_by_txt(folder)
    msg = f"已成功重命名 {changed} 个视频文件。"
    if skipped > 0:
        msg += f"\n跳过了 {skipped} 个文件夹（未满足条件）。"
    if failed > 0:
        msg += f"\n有 {failed} 个重命名失败，请检查权限或文件状态。"

    messagebox.showinfo("完成", msg)

if __name__ == "__main__":
    run_gui()

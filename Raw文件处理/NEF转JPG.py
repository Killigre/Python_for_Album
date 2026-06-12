#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import rawpy
import imageio.v2 as imageio
import tkinter as tk
from tkinter import filedialog, messagebox


def convert_single_file(nef_path, output_folder):
    fname = os.path.basename(nef_path)
    jpg_name = os.path.splitext(fname)[0] + ".jpg"
    jpg_path = os.path.join(output_folder, jpg_name)

    try:
        with rawpy.imread(nef_path) as raw:
            rgb = raw.postprocess()
        imageio.imwrite(jpg_path, rgb, quality=95)
        return True, jpg_path
    except Exception as e:
        return False, str(e)


def batch_convert_folder(folder_path, output_folder):
    nef_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.nef')]
    if not nef_files:
        return 0, []

    converted = []
    for f in nef_files:
        full_path = os.path.join(folder_path, f)
        ok, msg = convert_single_file(full_path, output_folder)
        if ok:
            converted.append(msg)
    return len(converted), converted


def select_and_convert():
    root = tk.Tk()
    root.withdraw()

    choice = messagebox.askyesno("选择方式", "是：选择整个 NEF 文件夹\n否：选择单个 NEF 文件")

    if choice:
        # 选择文件夹
        nef_folder = filedialog.askdirectory(title="选择包含 NEF 的文件夹")
        if not nef_folder:
            return
        output_folder = filedialog.askdirectory(title="选择输出 JPG 的文件夹")
        if not output_folder:
            return
        count, paths = batch_convert_folder(nef_folder, output_folder)
        messagebox.showinfo("完成", f"已转换 {count} 个文件。")
    else:
        # 选择单文件
        nef_file = filedialog.askopenfilename(title="选择 NEF 文件", filetypes=[("NEF 文件", "*.nef")])
        if not nef_file:
            return
        output_folder = filedialog.askdirectory(title="选择输出 JPG 的文件夹")
        if not output_folder:
            return
        ok, msg = convert_single_file(nef_file, output_folder)
        if ok:
            messagebox.showinfo("完成", f"已转换：{msg}")
        else:
            messagebox.showerror("失败", f"转换失败：{msg}")


if __name__ == "__main__":
    select_and_convert()
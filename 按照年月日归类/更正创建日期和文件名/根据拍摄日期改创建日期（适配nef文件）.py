#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from tkinter import Tk, filedialog, messagebox
from PIL import Image
from PIL.ExifTags import TAGS
import time
from datetime import datetime

# 导入 exifread 库用于更可靠地读取 RAW 文件 (如 NEF) 的 EXIF
try:
    import exifread
except ImportError:
    exifread = None
    print("警告：未安装 exifread 库。NEF 文件的 EXIF 读取可能不准确。请运行 'pip install exifread'")


def get_exif_datetime(filepath):
    """
    尝试从文件的EXIF数据中获取原始拍摄时间（DateTimeOriginal）。
    优先使用 exifread 库，然后尝试使用 PIL/Pillow。
    返回格式 "YYYY:MM:DD HH:MM:SS" 或 None。
    """
    fname = os.path.basename(filepath)
    ext = os.path.splitext(fname)[1].lower()

    # ----------------------------------------------------
    # 1. 尝试使用 exifread (对 NEF/RAW 文件友好)
    # ----------------------------------------------------
    if exifread and (ext == '.nef' or ext == '.cr2' or ext == '.arw' or ext == '.raf'):
        try:
            with open(filepath, 'rb') as f:
                tags = exifread.process_file(f, stop_tag='DateTimeOriginal')

                # 'EXIF DateTimeOriginal' 是 exifread 提供的标签名
                if 'EXIF DateTimeOriginal' in tags:
                    dt_str = str(tags['EXIF DateTimeOriginal'])
                    # exifread 返回的格式通常是 'YYYY:MM:DD HH:MM:SS'
                    return dt_str
        except Exception as e:
            print(f"exifread 读取 NEF 文件 {fname} 失败: {e}")

    # ----------------------------------------------------
    # 2. 回退到 PIL/Pillow (对 JPEG/TIFF/部分格式友好)
    # ----------------------------------------------------
    try:
        img = Image.open(filepath)
        exif = img._getexif()
        if not exif:
            return None

        # 查找 DateTimeOriginal 标签
        for tag, value in exif.items():
            decoded = TAGS.get(tag, tag)
            if decoded == "DateTimeOriginal":
                return value  # 格式 "YYYY:MM:DD HH:MM:SS"
    except Exception as e:
        # print(f"Pillow 读取文件 {fname} 失败: {e}")
        return None

    return None


def main():
    # 隐藏主窗口
    Tk().withdraw()

    # 弹出文件夹选择对话框
    folder = filedialog.askdirectory(title="选择包含图片的文件夹")
    if not folder:
        return

    processed_count = 0
    skipped_count = 0

    print(f"开始处理文件夹: {folder}")

    # 遍历文件夹中的所有文件
    for fname in os.listdir(folder):
        fpath = os.path.join(folder, fname)

        # 检查是否为文件
        if not os.path.isfile(fpath):
            continue

        # 获取拍摄时间
        dt_str = get_exif_datetime(fpath)

        if not dt_str:
            skipped_count += 1
            print(f"跳过（无拍摄时间或读取失败）: {fname}")
            continue

        try:
            # 拍摄时间字符串转为 datetime 对象
            dt_object = datetime.strptime(dt_str, "%Y:%m:%d %H:%M:%S")
            # datetime 对象转为时间戳（秒数）
            timestamp = dt_object.timestamp()

            # 使用 os.utime 设置文件的访问时间 (atime) 和修改时间 (mtime)
            # 这会更新您在文件浏览器中看到的“修改日期”
            os.utime(fpath, (timestamp, timestamp))

            processed_count += 1
            print(f"已更新文件时间: {fname} -> {dt_str}")

        except ValueError:
            # 处理时间格式不正确的情况
            skipped_count += 1
            print(f"跳过（时间格式错误: {dt_str}）: {fname}")
        except Exception as e:
            # 处理 utime 或其他操作失败的情况
            skipped_count += 1
            print(f"跳过（更新时间失败: {e}）: {fname}")

    # 弹出完成提示框
    messagebox.showinfo("完成", f"已根据拍摄时间更新 {processed_count} 个文件的日期，跳过 {skipped_count} 个文件")


if __name__ == "__main__":
    main()
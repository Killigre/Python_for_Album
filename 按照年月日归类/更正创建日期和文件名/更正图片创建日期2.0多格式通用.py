#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import time
import ctypes
from ctypes import wintypes
from datetime import datetime
from tkinter import Tk, filedialog, messagebox

def set_ctime_windows(path, timestamp):
    """修改 Windows 文件创建时间"""
    epoch_as_filetime = int((timestamp * 10000000) + 116444736000000000)
    low = epoch_as_filetime & 0xFFFFFFFF
    high = epoch_as_filetime >> 32
    handle = ctypes.windll.kernel32.CreateFileW(
        path, 256, 0, None, 3, 128, None
    )
    if handle == -1:
        return
    ft = wintypes.FILETIME(low, high)
    ctypes.windll.kernel32.SetFileTime(handle, ctypes.byref(ft), None, None)
    ctypes.windll.kernel32.CloseHandle(handle)

def extract_datetime_from_name(name):
    """
    从文件名提取时间戳
    支持多种常见格式
    """
    patterns = [
        # IMG_20120101_120845
        r'(\d{4})(\d{2})(\d{2})[_\-]?(\d{2})(\d{2})(\d{2})',
        # 20210609_120845
        r'(\d{4})(\d{2})(\d{2})[_\-](\d{2})(\d{2})(\d{2})',
        # 2020-06-09 12.06.14 / 2020-06-09_12-06-14
        r'(\d{4})[-_](\d{2})[-_](\d{2})[ _\-](\d{2})[.\-_:](\d{2})[.\-_:](\d{2})',
        # Screenrecorder-2020-06-09-12-06-14
        r'(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})',
        # photo_2021-06-09_12-06-14
        r'(\d{4})-(\d{2})-(\d{2})[_\-](\d{2})-(\d{2})-(\d{2})',
        # 2021_06_09_12_06_14
        r'(\d{4})[_\-](\d{2})[_\-](\d{2})[_\-](\d{2})[_\-](\d{2})[_\-](\d{2})',
    ]

    for p in patterns:
        m = re.search(p, name)
        if m:
            try:
                parts = list(map(int, m.groups()))
                return datetime(*parts[:6])
            except ValueError:
                continue
    return None

def main():
    Tk().withdraw()
    folder = filedialog.askdirectory(title="选择相册文件夹")
    if not folder:
        return

    modified = 0
    skipped = 0
    for fname in os.listdir(folder):
        fpath = os.path.join(folder, fname)
        if not os.path.isfile(fpath):
            continue
        dt = extract_datetime_from_name(fname)
        if not dt:
            skipped += 1
            print(f"跳过（无时间信息）: {fname}")
            continue

        ts = time.mktime(dt.timetuple())
        os.utime(fpath, (ts, ts))
        if os.name == "nt":
            set_ctime_windows(fpath, ts)
        modified += 1
        print(f"已更新: {fname} -> {dt}")

    messagebox.showinfo(
        "完成",
        f"已修改 {modified} 个文件的时间戳。\n跳过 {skipped} 个无时间信息的文件。"
    )

if __name__ == "__main__":
    main()

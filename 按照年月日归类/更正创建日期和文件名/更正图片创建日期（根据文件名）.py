#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from ctypes import wintypes

import os
import re
import time
import ctypes
from datetime import datetime
from tkinter import Tk, filedialog, messagebox

# Windows专用修改ctime
def set_ctime_windows(path, timestamp):
    from ctypes import wintypes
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
    # 例：IMG_20120101_120845468.jpg
    m = re.search(r'(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})', name)
    if not m:
        return None
    y, mo, d, h, mi, s = map(int, m.groups())
    try:
        return datetime(y, mo, d, h, mi, s)
    except ValueError:
        return None

def main():
    Tk().withdraw()
    folder = filedialog.askdirectory(title="选择相册文件夹")
    if not folder:
        return

    modified = 0
    for fname in os.listdir(folder):
        fpath = os.path.join(folder, fname)
        if not os.path.isfile(fpath):
            continue
        dt = extract_datetime_from_name(fname)
        if not dt:
            continue
        ts = time.mktime(dt.timetuple())
        # 修改mtime/atime
        os.utime(fpath, (ts, ts))
        # 修改ctime（仅Windows）
        if os.name == "nt":
            set_ctime_windows(fpath, ts)
        modified += 1
        print(f"已更新: {fname} -> {dt}")

    messagebox.showinfo("完成", f"已修改 {modified} 个文件的时间戳。")

if __name__ == "__main__":
    main()

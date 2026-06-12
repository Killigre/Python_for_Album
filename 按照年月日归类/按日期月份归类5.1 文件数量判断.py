#!/usr/bin/env python
# -*- coding:utf-8 -*-

import os
import time
import threading
import re
from tkinter import *
from tkinter.filedialog import askdirectory
from tkinter import messagebox
from concurrent.futures import ThreadPoolExecutor, wait
from shutil import move

class ResData:
    def __init__(self, res_src, res_dest, res_path, res_name):
        self.res_src = res_src
        self.res_dest = res_dest
        self.res_path = res_path
        self.res_name = res_name

class ClassifyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片视频归类工具")
        self.root.geometry("600x380+10+10")

        self.src_dir = ""
        self.dest_dir = ""
        self.use_filename_time = BooleanVar(value=False)
        self.include_nef = BooleanVar(value=False)  # 是否包括 .nef 文件
        self.copy_enable = True
        self.thread_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="classify_")

        self.file_threshold = IntVar(value=400)  # 文件数量阈值（默认400）

        # 支持的文件类型（全部小写）
        self.supported_exts = {'.jpg', '.jpeg', '.png', '.mp4', '.avi', '.wmv', '.mov'}

        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="源文件夹地址").grid(row=0, column=0)
        Label(self.root, text="目的文件夹地址").grid(row=0, column=20)

        self.src_text = Text(self.root, width=30, height=10)
        self.src_text.grid(row=1, column=0, rowspan=5, columnspan=5)

        self.dest_text = Text(self.root, width=30, height=10)
        self.dest_text.grid(row=1, column=20, rowspan=5, columnspan=5)

        Button(self.root, text="选择源文件夹", bg="lightblue", width=12, command=self.select_src_dir).grid(row=20, column=0)
        Button(self.root, text="选择目标文件夹", bg="lightblue", width=15, command=self.select_dest_dir).grid(row=20, column=20)

        Checkbutton(self.root, text="根据文件名整理", variable=self.use_filename_time).grid(row=23, column=0, columnspan=5, sticky='w')
        Checkbutton(self.root, text="包括 .nef 文件", variable=self.include_nef).grid(row=24, column=0, columnspan=5, sticky='w')

        Label(self.root, text="文件数量阈值").grid(row=25, column=0)
        Entry(self.root, textvariable=self.file_threshold, width=10).grid(row=25, column=1)

        Button(self.root, text="开始归类", bg="lightblue", width=20, command=self.start_classify).grid(row=26, column=0)

    def select_src_dir(self):
        self.src_text.delete("1.0", END)
        self.src_dir = askdirectory()
        self.src_text.insert(END, self.src_dir)

    def select_dest_dir(self):
        self.dest_text.delete("1.0", END)
        self.dest_dir = askdirectory()
        self.dest_text.insert(END, self.dest_dir)

    def start_classify(self):
        if not self.copy_enable:
            return

        if not os.path.isdir(self.src_dir) or not os.path.isdir(self.dest_dir):
            print("请正确选择源文件夹和目标文件夹！")
            return

        self.copy_enable = False

        def task():
            file_list = []
            futures = []

            try:
                for dirpath, _, filenames in os.walk(self.src_dir):
                    for fname in filenames:
                        full_path = os.path.join(dirpath, fname)
                        if os.path.isfile(full_path):
                            file_list.append((dirpath, fname))

                for path, file_name in file_list:
                    ext = os.path.splitext(file_name)[1].lower()

                    if ext not in self.supported_exts:
                        if not (self.include_nef.get() and ext == '.nef'):
                            continue

                    res_data = ResData(self.src_dir, self.dest_dir, path, file_name)
                    future = self.thread_pool.submit(self.move_file_by_date, res_data)
                    futures.append(future)

                wait(futures)
                self.root.after(0, lambda: messagebox.showinfo("提示", "整理完成！"))

            except Exception as e:
                print("处理异常：", e)
            finally:
                self.copy_enable = True

        threading.Thread(target=task).start()

    def move_file_by_date(self, res_data):
        src_path = os.path.join(res_data.res_path, res_data.res_name)

        try:
            if self.use_filename_time.get():
                match = re.search(r'(\d{4})[-_]?(\d{2})[-_]?(\d{2})', res_data.res_name)
                if match:
                    year_month = f"{match.group(1)}-{match.group(2)}"  # 年-月
                    day = f"{match.group(3)}"  # 日
                else:
                    m_time = os.stat(src_path).st_mtime
                    year_month = time.strftime("%Y-%m", time.localtime(m_time))  # 年-月
                    day = time.strftime("%d", time.localtime(m_time))  # 日
            else:
                m_time = os.stat(src_path).st_mtime
                year_month = time.strftime("%Y-%m", time.localtime(m_time))  # 年-月
                day = time.strftime("%d", time.localtime(m_time))  # 日

            # 获取目标目录
            month_folder = os.path.join(res_data.res_dest, year_month)
            os.makedirs(month_folder, exist_ok=True)

            # 检查月份文件夹中的文件数量
            existing_files = os.listdir(month_folder)
            if len(existing_files) > self.file_threshold.get():
                # 如果文件数量超过阈值，按日创建子文件夹
                dest_folder = os.path.join(month_folder, day)
                os.makedirs(dest_folder, exist_ok=True)
            else:
                # 如果文件数量不超过阈值，跳过日文件夹
                dest_folder = month_folder

            # 目标路径
            dest_path = os.path.join(dest_folder, res_data.res_name)
            if not os.path.exists(dest_path):
                move(src_path, dest_path)
                print(f"[{threading.current_thread().name}] 已移动：{res_data.res_name} → {year_month}/{day}")
            else:
                print(f"目标已存在，跳过：{dest_path}")
        except Exception as e:
            print(f"移动文件出错：{res_data.res_name}，原因：{e}")

def main():
    root = Tk()
    app = ClassifyApp(root)
    root.mainloop()
    app.thread_pool.shutdown(wait=True)

if __name__ == "__main__":
    main()

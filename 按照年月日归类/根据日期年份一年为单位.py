#!/usr/bin/env python
# -*- coding:utf-8 -*-

import os
import time
import threading
from tkinter import *
from tkinter.filedialog import askdirectory
from tkinter import messagebox
from concurrent.futures import ThreadPoolExecutor, wait
from shutil import move


class ResData:
    """用于存储资源文件的相关信息"""

    def __init__(self, res_src, res_dest, res_path, res_name):
        self.res_src = res_src
        self.res_dest = res_dest
        self.res_path = res_path
        self.res_name = res_name


class ClassifyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片视频归类工具 (按年份)")
        self.root.geometry("600x340+10+10")

        self.src_dir = ""
        self.dest_dir = ""
        self.recursive = BooleanVar(value=True)  # 默认勾选遍历子目录
        self.copy_enable = True
        self.thread_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="classify_")

        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="源文件夹地址").grid(row=0, column=0)
        Label(self.root, text="目的文件夹地址 (将创建年份子文件夹)").grid(row=0, column=20)

        self.src_text = Text(self.root, width=30, height=10)
        self.src_text.grid(row=1, column=0, rowspan=5, columnspan=5, padx=5, pady=5)

        self.dest_text = Text(self.root, width=30, height=10)
        self.dest_text.grid(row=1, column=20, rowspan=5, columnspan=5, padx=5, pady=5)

        Button(self.root, text="选择源文件夹", bg="#D4EEFF", width=12, command=self.select_src_dir).grid(row=20, column=0,
                                                                                                   pady=5)
        Button(self.root, text="选择目标文件夹", bg="#D4EEFF", width=15, command=self.select_dest_dir).grid(row=20, column=20,
                                                                                                     pady=5)

        Checkbutton(self.root, text="遍历子目录", variable=self.recursive).grid(row=22, column=0, columnspan=5, sticky='w',
                                                                           padx=5)

        Button(self.root, text="开始归类 (按年份移动)", bg="#4CAF50", fg="white", width=25, command=self.start_classify).grid(
            row=26, column=0, columnspan=25, pady=10)

    def select_src_dir(self):
        """选择并显示源文件夹路径"""
        self.src_text.delete("1.0", END)
        self.src_dir = askdirectory()
        self.src_text.insert(END, self.src_dir)

    def select_dest_dir(self):
        """选择并显示目标文件夹路径"""
        self.dest_text.delete("1.0", END)
        self.dest_dir = askdirectory()
        self.dest_text.insert(END, self.dest_dir)

    def start_classify(self):
        """开始文件分类的入口函数"""
        if not self.copy_enable:
            return

        # 检查文件夹路径是否有效
        if not os.path.isdir(self.src_dir) or not os.path.isdir(self.dest_dir):
            messagebox.showerror("错误", "请正确选择源文件夹和目标文件夹！")
            return

        self.copy_enable = False

        def task():
            """在单独线程中执行文件处理任务"""
            file_list = []
            futures = []

            try:
                # 根据是否勾选遍历子目录来获取文件列表
                if self.recursive.get():
                    for dirpath, _, filenames in os.walk(self.src_dir):
                        for fname in filenames:
                            file_list.append((dirpath, fname))
                else:
                    for fname in os.listdir(self.src_dir):
                        full_path = os.path.join(self.src_dir, fname)
                        if os.path.isfile(full_path):
                            file_list.append((self.src_dir, fname))

                # 提交任务到线程池
                for path, file_name in file_list:
                    ext = os.path.splitext(file_name)[1].lower()
                    # 只处理图片和视频文件
                    if ext not in ['.jpg', '.jpeg', '.png', '.mp4', '.avi', '.wmv', '.mov', '.mts', '.heic']:
                        continue

                    res_data = ResData(self.src_dir, self.dest_dir, path, file_name)
                    future = self.thread_pool.submit(self.move_file_by_date, res_data)
                    futures.append(future)

                # 等待所有任务完成
                wait(futures)

                self.root.after(0, lambda: messagebox.showinfo("提示", "整理完成！所有文件已按年份归类。"))
            except Exception as e:
                print("处理异常：", e)
                self.root.after(0, lambda: messagebox.showerror("错误", f"处理过程中发生异常: {e}"))
            finally:
                self.copy_enable = True

        # 启动处理线程
        threading.Thread(target=task).start()

    def move_file_by_date(self, res_data):
        """
        根据文件修改时间，将文件移动到对应的年份文件夹中。
        不再使用“上半年/下半年”子文件夹。
        """
        src_path = os.path.join(res_data.res_path, res_data.res_name)

        try:
            # 获取文件的最后修改时间
            m_time = os.stat(src_path).st_mtime
            tm = time.localtime(m_time)

            year = tm.tm_year

            # 目标路径示例：D:/目标文件夹/2024
            dest_folder = os.path.join(res_data.res_dest, str(year))  # 仅使用年份作为文件夹名
            os.makedirs(dest_folder, exist_ok=True)

            dest_path = os.path.join(dest_folder, res_data.res_name)

            # 检查目标文件是否已存在
            if not os.path.exists(dest_path):
                move(src_path, dest_path)
                print(f"[{threading.current_thread().name}] 已移动：{res_data.res_name} → {year}/")
            else:
                print(f"目标已存在，跳过：{dest_path}")
        except Exception as e:
            print(f"移动文件出错：{res_data.res_name}，原因：{e}")


def main():
    root = Tk()
    app = ClassifyApp(root)
    root.mainloop()
    # 确保在程序退出时关闭线程池
    app.thread_pool.shutdown(wait=True)


if __name__ == "__main__":
    main()

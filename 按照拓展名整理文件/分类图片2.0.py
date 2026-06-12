#!/usr/bin/env python
# -*-coding:utf-8-*-
from tkinter import *
import hashlib
import time
import os
from pathlib import Path
from os.path import abspath
from tkinter.filedialog import (askopenfilename,
                                askopenfilenames,
                                askdirectory,
                                asksaveasfilename)

from concurrent.futures import ThreadPoolExecutor
import threading
import exifread
from shutil import move


class MyGui(object):
    def __init__(self, init_window_name):
        self.init_window_name = init_window_name

    def set_init_window(self):
        self.init_window_name.title("图片视频归类工具")
        self.init_window_name.geometry('540x320+10+10')
        self.init_data_label = Label(self.init_window_name, text="源文件夹地址")
        self.init_data_label.grid(row=0, column=0)
        self.to_label = Label(self.init_window_name, text="分类到")
        self.to_label.grid(row=0, column=12)

        self.result_data_label = Label(self.init_window_name, text="目的文件夹地址")
        self.result_data_label.grid(row=0, column=20)

        # 文本框
        self.init_data_Text = Text(self.init_window_name, width=30, height=10)  # 源文件夹地址
        self.init_data_Text.grid(row=1, column=0, rowspan=5, columnspan=5)
        self.result_data_Text = Text(self.init_window_name, width=30, height=10)  # 目的文件夹地址
        self.result_data_Text.grid(row=1, column=20, rowspan=5, columnspan=5)

        self.select_src_dir_btn = Button(self.init_window_name, text="选择源文件夹", bg="lightblue",
                                         width=10, command=self.select_src_dir_func)  # 调用内部方法  加()为直接调用
        self.select_src_dir_btn.grid(row=20, column=0, rowspan=5)

        self.select_dest_dir_btn = Button(self.init_window_name, text="选择目标文件夹", bg="lightblue",
                                          width=15, command=self.select_dest_dir_func)  # 调用内部方法  加()为直接调用
        self.select_dest_dir_btn.grid(row=20, column=20, rowspan=5)

        self.copy_calculate_btn = Button(self.init_window_name, text="分类到不同文件夹", bg="lightblue",
                                         width=20, command=self.copy_calculate_func)  # 调用内部方法  加()为直接调用
        self.copy_calculate_btn.grid(row=26, column=0, rowspan=5)

        # 设置选择分类精度
        self.classify_label = Label(self.init_window_name, text="选择分类精度")
        self.classify_label.grid(row=28, column=0)

        self.classify_var = StringVar(value="月")
        self.month_radio = Radiobutton(self.init_window_name, text="按月", variable=self.classify_var, value="月")
        self.month_radio.grid(row=28, column=1)
        self.day_radio = Radiobutton(self.init_window_name, text="按日", variable=self.classify_var, value="日")
        self.day_radio.grid(row=28, column=2)

        # 设置是否遍历子目录选项
        self.subdir_var = BooleanVar(value=False)
        self.subdir_check = Checkbutton(self.init_window_name, text="是否遍历子目录", variable=self.subdir_var)
        self.subdir_check.grid(row=29, column=0, columnspan=2)

        self.copy_enable = True

    # 源文件按钮回调函数
    def select_src_dir_func(self):
        self.init_data_Text.delete('0.0', 'end')
        self.src_dir = askdirectory()
        print("src dir is ", self.src_dir)
        self.init_data_Text.insert('end', self.src_dir)

    # 目标文件按钮回调函数
    def select_dest_dir_func(self):
        self.result_data_Text.delete('0.0', 'end')
        self.dest_dir = askdirectory()
        print("dest dir is ", self.dest_dir)
        self.result_data_Text.insert('end', self.dest_dir)

    # 分类回调函数
    def copy_calculate_func(self):
        if self.copy_enable == False:
            return
        self.copy_enable = False
        try:
            for file_name in os.listdir(self.src_dir):
                print("resource name is ", file_name)
                name, ftype = os.path.splitext(file_name)
                ftype = ftype.lower()
                if ftype not in ['.jpg', '.jpeg', '.avi', '.png', '.mp4', '.wmv', '.mov']:
                    print("file type error , ftype is", ftype)
                    continue
                res_data = ResData(res_src=self.src_dir, res_dest=self.dest_dir, res_name=file_name,
                                   classify_type=self.classify_var.get(), subdir=self.subdir_var.get())
                future = threadPool.submit(save_res, res_data)
                print("future res is", future.result())
        except Exception as e:
            print("exception is ", repr(e))
        finally:
            self.copy_enable = True


def gui_start():
    init_window = Tk()  # 实例化出一个父窗口
    ZMJ_PORTAL = MyGui(init_window)
    # 设置根窗口默认属性
    ZMJ_PORTAL.set_init_window()

    init_window.mainloop()  # 父窗口进入事件循环，可以理解为保持窗口运行，否则界面不展示


# 图片或者资源信息
class ResData(object):
    def __init__(self, *, res_src, res_dest, res_name, classify_type, subdir):
        # 源路径
        self.res_src = res_src
        # 目的路径
        self.res_dest = res_dest
        # 资源名称
        self.res_name = res_name
        # 分类类型（按月还是按日）
        self.classify_type = classify_type
        # 是否遍历子目录
        self.subdir = subdir


# res_data ResData
def save_res(res_data):
    print("%s threading is printed %s" % (threading.current_thread().name, res_data.res_name))
    src_path = os.path.join(res_data.res_src, res_data.res_name)

    print(src_path)
    # 获取文件 exif 信息
    fifo = os.stat(src_path)
    m_time = fifo.st_mtime
    time_local = time.localtime(m_time)
    # 转换成新的时间格式
    if res_data.classify_type == "月":
        dt = time.strftime("%Y-%m", time_local)
    else:  # 按日
        dt = time.strftime("%Y-%m-%d", time_local)

    dest_path = os.path.join(res_data.res_dest, dt)
    isExists = os.path.exists(dest_path)
    if not isExists:
        os.makedirs(dest_path)

    dest_path = os.path.join(dest_path, res_data.res_name)

    if os.path.exists(dest_path) == False:
        if res_data.subdir:
            # 遍历子目录
            for root, dirs, files in os.walk(res_data.res_src):
                if res_data.res_name in files:
                    file_path = os.path.join(root, res_data.res_name)
                    move(file_path, dest_path)
                    break
        else:
            # 不遍历子目录
            move(src_path, dest_path)
    return 'finished'


if __name__ == "__main__":
    # 启动线程池
    threadPool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="saveres_")
    # 启动图形库
    gui_start()
    # 关闭线程池
    threadPool.shutdown(wait=True)

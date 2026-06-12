import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np
import time

# 定义颜色系
COLOR_RANGES = {
    'Red': (np.array([150, 0, 0]), np.array([255, 100, 100])),
    'Green': (np.array([0, 150, 0]), np.array([100, 255, 100])),
    'Blue': (np.array([0, 0, 150]), np.array([100, 100, 255])),
    'Yellow': (np.array([150, 150, 0]), np.array([255, 255, 100])),
    'Purple': (np.array([150, 0, 150]), np.array([255, 100, 255])),
    'Orange': (np.array([150, 70, 0]), np.array([255, 180, 100]))
}


# 获取图片中每种颜色的权重
def get_color_weight(image_path):
    img = Image.open(image_path)
    img = img.convert("RGB")
    img_array = np.array(img)

    # 计算各颜色系的匹配度
    color_weights = {color: 0 for color in COLOR_RANGES}

    for color, (lower, upper) in COLOR_RANGES.items():
        # 在颜色范围内的像素点
        mask = np.all(np.logical_and(lower <= img_array, img_array <= upper), axis=-1)
        color_weights[color] = np.sum(mask)  # 统计该颜色范围内的像素数

    return color_weights


# 生成唯一的目标文件名
def generate_unique_filename(file_path):
    base, extension = os.path.splitext(file_path)
    counter = 1
    new_file_path = file_path

    while os.path.exists(new_file_path):
        new_file_path = f"{base}_{counter}{extension}"
        counter += 1

    return new_file_path


# 移动文件到目标文件夹
def move_file(file_path, target_folder):
    if not os.path.exists(target_folder):
        os.makedirs(target_folder)

    target_file_path = os.path.join(target_folder, os.path.basename(file_path))
    target_file_path = generate_unique_filename(target_file_path)  # 确保文件唯一

    shutil.move(file_path, target_file_path)
    print(f"文件 {file_path} 已移动到 {target_file_path}")


# 主程序逻辑
def classify_images(source_folder, target_folder):
    for root_dir, dirs, files in os.walk(source_folder):
        for file in files:
            file_path = os.path.join(root_dir, file)
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif')):
                color_weights = get_color_weight(file_path)
                # 获取权重最大颜色
                dominant_color = max(color_weights, key=color_weights.get)
                color_folder = os.path.join(target_folder, dominant_color)

                # 移动文件
                move_file(file_path, color_folder)

    # 完成分类后弹出提示框
    messagebox.showinfo("分类完成", "图片分类已成功完成！")


# 图形界面
def select_folder(title="选择文件夹"):
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    folder_path = filedialog.askdirectory(title=title)
    return folder_path


# 主界面函数
def main():
    print("请选择源文件夹！")#初始化tk选择器界面
    source_folder = select_folder("选择源文件夹")
    if not source_folder:
        print("未选择源文件夹，程序退出。")
        return

    print("请选择目标文件夹！")
    target_folder = select_folder("选择目标文件夹")
    if not target_folder:
        print("未选择目标文件夹，程序退出。")
        return

    classify_images(source_folder, target_folder)


if __name__ == "__main__":
    main()

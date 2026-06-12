import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np
import time


# 颜色分析函数，分析红、绿、蓝、黄、白、黑的占比
def get_color_weights(image_path):
    img = Image.open(image_path)
    img = img.convert("RGB")
    img_array = np.array(img)

    # 计算各颜色的占比
    red_pixels = np.sum(img_array[:, :, 0] > 150)  # 红色通道大于150的像素点
    green_pixels = np.sum(img_array[:, :, 1] > 150)  # 绿色通道大于150的像素点
    blue_pixels = np.sum(img_array[:, :, 2] > 150)  # 蓝色通道大于150的像素点

    # 黄色是红色和绿色的混合
    yellow_pixels = np.sum((img_array[:, :, 0] > 150) & (img_array[:, :, 1] > 150) & (img_array[:, :, 2] < 100))

    # 白色：三个通道都接近最大值
    white_pixels = np.sum((img_array[:, :, 0] > 200) & (img_array[:, :, 1] > 200) & (img_array[:, :, 2] > 200))

    # 黑色：三个通道都接近最小值
    black_pixels = np.sum((img_array[:, :, 0] < 50) & (img_array[:, :, 1] < 50) & (img_array[:, :, 2] < 50))

    total_pixels = img_array.shape[0] * img_array.shape[1]

    # 计算占比
    red_ratio = red_pixels / total_pixels
    green_ratio = green_pixels / total_pixels
    blue_ratio = blue_pixels / total_pixels
    yellow_ratio = yellow_pixels / total_pixels
    white_ratio = white_pixels / total_pixels
    black_ratio = black_pixels / total_pixels

    return red_ratio, green_ratio, blue_ratio, yellow_ratio, white_ratio, black_ratio, total_pixels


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


# 根据颜色的占比判断颜色
def classify_by_color(image_path, target_folder):
    red_ratio, green_ratio, blue_ratio, yellow_ratio, white_ratio, black_ratio, total_pixels = get_color_weights(
        image_path)

    # 将各个颜色的比例放入字典
    color_ratios = {
        'Red': red_ratio,
        'Green': green_ratio,
        'Blue': blue_ratio,
        'Yellow': yellow_ratio,
        'White': white_ratio,
        'Black': black_ratio
    }

    # 根据占比排序，选择占比最大的一种颜色
    dominant_color = max(color_ratios, key=color_ratios.get)

    # 移动文件到相应的颜色文件夹
    color_folder = os.path.join(target_folder, dominant_color)
    move_file(image_path, color_folder)
    print(f"文件 {image_path} 被分类为 {dominant_color} 文件夹")


# 主程序逻辑
def classify_images(source_folder, target_folder):
    for root_dir, dirs, files in os.walk(source_folder):
        for file in files:
            file_path = os.path.join(root_dir, file)
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif')):
                classify_by_color(file_path, target_folder)

    # 完成分类后弹出提示框
    messagebox.showinfo("整理完成", "图片分类已成功完成！")


# 图形界面
def select_folder(title="选择文件夹"): #仅起到一个选择文件夹的作用
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    folder_path = filedialog.askdirectory(title=title)
    return folder_path


# 主界面函数
def main():
    print("请选择源文件夹！")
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

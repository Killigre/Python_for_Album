import os
import shutil
from pyzbar.pyzbar import decode
from PIL import Image
import tkinter as tk
from tkinter import filedialog
import tkinter.messagebox


# 检查图片是否包含二维码
def has_qrcode(image_path):
    try:
        # 使用Pillow打开图片
        image = Image.open(image_path)
        # 使用pyzbar解码图片中的二维码
        decoded_objects = decode(image)
        return len(decoded_objects) > 0  # 如果解码到二维码，则返回True
    except Exception as e:
        print(f"处理图片时发生错误：{e}")
        return False


# 移动文件到目标文件夹
def move_file(image_path, dest_folder):
    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)

    filename = os.path.basename(image_path)
    dest_path = os.path.join(dest_folder, filename)

    # 如果目标文件夹已有同名文件，避免覆盖
    if not os.path.exists(dest_path):
        shutil.move(image_path, dest_path)
        print(f"已移动文件: {filename} 到 {dest_folder}")
    else:
        print(f"文件 {filename} 已存在于目标文件夹，跳过移动。")


# 遍历文件夹，识别包含二维码的图片并移动
def process_images(src_folder):
    dest_folder = os.path.join(src_folder, "二维码")

    # 打印当前操作的文件夹
    print(f"正在处理文件夹: {src_folder}")

    # 递归遍历文件夹中的所有图片文件
    for root, _, files in os.walk(src_folder):
        for file in files:
            file_path = os.path.join(root, file)

            # 检查文件类型，支持 jpg, jpeg, png, bmp, gif
            if file.lower().endswith(('jpg', 'jpeg', 'png', 'bmp', 'gif')):
                print(f"正在检查文件: {file}")

                # 检查图片是否包含二维码
                if has_qrcode(file_path):
                    print(f"二维码已找到: {file}")
                    move_file(file_path, dest_folder)
                else:
                    print(f"该文件没有二维码: {file}")

    print("所有图片扫描完毕，二维码图片已移动。")
    # 弹出提示框
    tk.messagebox.showinfo("整理完成", "二维码图片整理完成！")
    # 结束脚本
    exit()


# 选择文件夹
def select_folder():
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    folder_selected = filedialog.askdirectory(title="选择源文件夹")
    return folder_selected


if __name__ == "__main__":
    # 弹窗让用户选择源文件夹
    src_folder = select_folder()
    if src_folder:
        process_images(src_folder)
    else:
        print("未选择文件夹，程序退出。")
        exit()

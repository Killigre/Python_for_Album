import cv2
import os
import shutil
import numpy as np
from tkinter import Tk, filedialog

def safe_imread(path):
    """
    兼容中文路径的图像读取
    """
    data = np.fromfile(path, dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def select_folder():
    """
    使用 tkinter 打开选择文件夹窗口
    """
    root = Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择图片所在的文件夹")


def detect_face_and_move():
    folder_path = select_folder()
    if not folder_path:
        print("未选择文件夹")
        return

    # 加载 OpenCV 自带人脸模型
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    # 输出文件夹
    output_folder = os.path.join(folder_path, "Face recognition")
    os.makedirs(output_folder, exist_ok=True)

    # 支持的图像扩展名
    exts = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']

    # 遍历文件夹
    for filename in os.listdir(folder_path):
        src_path = os.path.join(folder_path, filename)

        # 跳过子文件夹
        if os.path.isdir(src_path):
            continue

        # 过滤非图像文件
        if not any(filename.lower().endswith(ext) for ext in exts):
            continue

        # 读取图片（兼容中文路径）
        img = safe_imread(src_path)
        if img is None:
            print(f"无法读取文件（可能损坏或路径问题）：{filename}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 人脸检测
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        # 检测到人脸 → 移动图片
        if len(faces) > 0:
            print(f"检测到人脸：{filename}")
            shutil.move(src_path, os.path.join(output_folder, filename))
        else:
            print(f"无脸：{filename}")

    print("全部处理完成。")


if __name__ == "__main__":
    detect_face_and_move()

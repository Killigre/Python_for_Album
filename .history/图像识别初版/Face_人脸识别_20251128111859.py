import cv2
import os
import shutil
from tkinter import Tk, filedialog

def select_folder():
    """使用 tkinter 选择文件夹"""
    root = Tk()
    root.withdraw()  # 隐藏主窗口
    folder_selected = filedialog.askdirectory(title="选择图片所在的文件夹")
    return folder_selected


def detect_face_and_move():
    folder_path = select_folder()
    if not folder_path:
        print("未选择文件夹")
        return

    # 加载 OpenCV 自带的人脸识别模型
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 
                                         'haarcascade_frontalface_default.xml')

    # 创建输出文件夹
    output_folder = os.path.join(folder_path, "Face recognition")
    os.makedirs(output_folder, exist_ok=True)

    image_exts = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']

    # 遍历文件夹中的文件
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        # 跳过文件夹
        if os.path.isdir(file_path):
            continue

        # 判断是否为图片
        if not any(filename.lower().endswith(ext) for ext in image_exts):
            continue

        # 读取图片
        image = cv2.imread(file_path)
        if image is None:
            continue

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 人脸识别
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        # 有人脸则移动
        if len(faces) > 0:
            print(f"检测到人脸: {filename}")
            shutil.move(file_path, os.path.join(output_folder, filename))
        else:
            print(f"无脸: {filename}")

    print("处理完成！")


if __name__ == "__main__":
    detect_face_and_move()

import cv2
import os
import shutil
import numpy as np
from tkinter import Tk, filedialog

def safe_imread(path):
    data = np.fromfile(path, dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def select_folder():
    root = Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择图片所在的文件夹")


def detect_face_and_move():
    folder_path = select_folder()
    if not folder_path:
        print("未选择文件夹")
        return

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    output_folder = os.path.join(folder_path, "Face recognition")
    os.makedirs(output_folder, exist_ok=True)

    exts = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']

    for filename in os.listdir(folder_path):
        src = os.path.join(folder_path, filename)

        if os.path.isdir(src):
            continue

        if not any(filename.lower().endswith(ext) for ext in exts):
            continue

        image = safe_imread(src)
        if image is None:
            print("无法读取：", filename)
            continue

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))

        if len(faces) > 0:
            print("检测到人脸：", filename)
            shutil.move(src, os.path.join(output_folder, filename))
        else:
            print("无脸：", filename)


if __name__ == "__main__":
    detect_face_and_move()

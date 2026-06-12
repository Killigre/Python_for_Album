import os
import shutil
import numpy as np
from PIL import Image, ImageFilter
from tkinter import Tk, filedialog, messagebox


VALID_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp')


# --- 图像分析 ---
def analyze_image_quality(image):
    gray = image.convert("L")
    hist = np.array(gray.histogram())
    total = np.sum(hist)
    if total == 0:
        return None

    brightness = np.sum(hist * np.arange(256)) / total
    contrast = np.sqrt(np.sum(((np.arange(256) - brightness) ** 2) * hist) / total)

    # --- 模糊检测 ---
    laplacian = np.array(gray.filter(ImageFilter.FIND_EDGES))
    blur_score = np.var(laplacian)

    # --- 更宽松的视觉劣化阈值 ---
    if brightness > 180 and contrast < 70: 
        return "过亮"
    elif brightness < 70 and contrast < 70:
        return "过暗"
    elif 80 < brightness < 180 and contrast < 45:
        return "偏灰"
    elif blur_score < 150:
        return "模糊"
    return None


# --- 移动问题图片 ---
def move_problem_image(path, folder, reason):
    dest = os.path.join(folder, "视觉不佳图片", reason)
    os.makedirs(dest, exist_ok=True)

    filename = os.path.basename(path)
    new_path = os.path.join(dest, filename)
    count = 1
    while os.path.exists(new_path):
        name, ext = os.path.splitext(filename)
        new_path = os.path.join(dest, f"{name}_{count}{ext}")
        count += 1

    shutil.move(path, new_path)
    print(f"⚠️ {reason}: {os.path.basename(path)}")


# --- 扫描文件夹 ---
def find_bad_images(folder):
    print("\n🔍 正在检测视觉不佳图片...\n")
    total = 0
    moved = 0

    for root, _, files in os.walk(folder):
        for file in files:
            if file.lower().endswith(VALID_EXTENSIONS):
                total += 1
                path = os.path.join(root, file)
                try:
                    with Image.open(path) as img:
                        issue = analyze_image_quality(img)
                        if issue:
                            move_problem_image(path, folder, issue)
                            moved += 1
                except Exception as e:
                    print(f"❌ 无法处理 {path}: {e}")

    print(f"\n✅ 检测完成，共扫描 {total} 张图片。")
    print(f"⚠️ 移动 {moved} 张视觉不佳图片。")


# --- 主程序 ---
def main():
    root = Tk()
    root.withdraw()

    folder = filedialog.askdirectory(title="选择要检测的图片文件夹")
    if not folder:
        messagebox.showinfo("提示", "未选择文件夹，程序结束。")
        return

    print(f"\n📂 开始分析文件夹: {folder}\n")
    find_bad_images(folder)
    messagebox.showinfo("完成", "检测完成，视觉不佳的图片已分类到“视觉不佳图片”文件夹中。")


if __name__ == "__main__":
    main()

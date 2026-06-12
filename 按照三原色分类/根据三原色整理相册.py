import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np

# 主色调阈值
COLOR_CATEGORIES = {
    'Red': (0, 1),
    'Green': (1, 2),
    'Blue': (2, 3)
}

def get_main_color(image_path):
    try:
        image = Image.open(image_path).convert('RGB')
        w, h = image.size
        left = w // 8
        upper = h // 8
        right = w * 7 // 8
        lower = h * 7 // 8
        cropped = image.crop((left, upper, right, lower))

        arr = np.array(cropped)
        avg_color = np.mean(arr, axis=(0, 1))

        main_color_index = int(np.argmax(avg_color))
        if main_color_index == 0:
            return 'Red'
        elif main_color_index == 1:
            return 'Green'
        else:
            return 'Blue'
    except Exception as e:
        print(f"处理图片失败：{image_path}，错误：{e}")
        return None

def sort_images_by_color(src_dir, dest_dir, recursive):
    supported_ext = ['.jpg', '.jpeg', '.png', '.bmp']
    moved_count = 0

    if recursive:
        for root, _, files in os.walk(src_dir):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in supported_ext:
                    full_path = os.path.join(root, file)
                    classify_and_move(full_path, dest_dir)
                    moved_count += 1
    else:
        for file in os.listdir(src_dir):
            full_path = os.path.join(src_dir, file)
            if os.path.isfile(full_path) and os.path.splitext(file)[1].lower() in supported_ext:
                classify_and_move(full_path, dest_dir)
                moved_count += 1

    messagebox.showinfo("完成", f"共整理 {moved_count} 张图片")

def classify_and_move(image_path, dest_dir):
    main_color = get_main_color(image_path)
    if main_color:
        target_folder = os.path.join(dest_dir, main_color)
        os.makedirs(target_folder, exist_ok=True)
        shutil.move(image_path, os.path.join(target_folder, os.path.basename(image_path)))
        print(f"移动 {os.path.basename(image_path)} 到 {main_color}")

# GUI 部分
class ImageSorterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("三原色图片分类工具")

        tk.Label(root, text="源目录：").grid(row=0, column=0, sticky='w')
        self.src_entry = tk.Entry(root, width=50)
        self.src_entry.grid(row=0, column=1)
        tk.Button(root, text="浏览", command=self.browse_src).grid(row=0, column=2)

        tk.Label(root, text="目标目录：").grid(row=1, column=0, sticky='w')
        self.dest_entry = tk.Entry(root, width=50)
        self.dest_entry.grid(row=1, column=1)
        tk.Button(root, text="浏览", command=self.browse_dest).grid(row=1, column=2)

        self.recursive_var = tk.BooleanVar(value=True)
        self.recursive_cb = tk.Checkbutton(root, text="递归子目录", variable=self.recursive_var)
        self.recursive_cb.grid(row=2, column=1, sticky='w')

        tk.Button(root, text="开始分类", bg="lightgreen", command=self.start_sorting).grid(row=3, column=1)

    def browse_src(self):
        folder = filedialog.askdirectory()
        if folder:
            self.src_entry.delete(0, tk.END)
            self.src_entry.insert(0, folder)

    def browse_dest(self):
        folder = filedialog.askdirectory()
        if folder:
            self.dest_entry.delete(0, tk.END)
            self.dest_entry.insert(0, folder)

    def start_sorting(self):
        src = self.src_entry.get()
        dest = self.dest_entry.get()
        if not src or not dest:
            messagebox.showwarning("警告", "请选择源目录和目标目录")
            return
        sort_images_by_color(src, dest, self.recursive_var.get())

if __name__ == '__main__':
    root = tk.Tk()
    app = ImageSorterGUI(root)
    root.mainloop()

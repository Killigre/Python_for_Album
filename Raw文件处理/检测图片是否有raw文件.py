import os
import shutil
from tkinter import *
from tkinter import filedialog, messagebox
from threading import Thread


class NEFMatcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NEF匹配整理工具")
        self.root.geometry("520x280")

        self.folder_path = StringVar()
        self.running = False
        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="选择相册文件夹：").pack(pady=10)

        entry_frame = Frame(self.root)
        entry_frame.pack()
        Entry(entry_frame, textvariable=self.folder_path, width=50).pack(side=LEFT, padx=5)
        Button(entry_frame, text="浏览", command=self.select_folder).pack(side=LEFT)

        Button(self.root, text="开始整理", bg="lightgreen", command=self.start_sorting_thread).pack(pady=20)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)

    def start_sorting_thread(self):
        if self.running:
            return
        Thread(target=self.start_sorting, daemon=True).start()

    def start_sorting(self):
        self.running = True
        folder = self.folder_path.get()

        if not folder or not os.path.isdir(folder):
            messagebox.showerror("错误", "请选择有效的文件夹！")
            self.running = False
            return

        # 创建目标文件夹
        nef_folder = os.path.join(folder, "nef")
        double_folder = os.path.join(folder, "double")
        os.makedirs(nef_folder, exist_ok=True)
        os.makedirs(double_folder, exist_ok=True)

        # 1. 移动所有NEF文件到 /nef/
        nef_files = {}
        for root, _, files in os.walk(folder):
            if root in [nef_folder, double_folder]:
                continue

            for file in files:
                if file.lower().endswith(".nef"):
                    src = os.path.join(root, file)
                    dst = os.path.join(nef_folder, file)
                    try:
                        shutil.move(src, dst)
                        base_name = os.path.splitext(file)[0].lower()
                        nef_files[base_name] = dst  # 记录NEF文件路径
                    except Exception as e:
                        print(f"移动失败: {file} ({e})")

        # 2. 匹配并移动同名文件到 /double/
        matched_pairs = 0
        for root, _, files in os.walk(folder):
            if root in [nef_folder, double_folder]:
                continue

            for file in files:
                base_name = os.path.splitext(file)[0].lower()
                ext = os.path.splitext(file)[1].lower()

                # 如果是JPG/PNG/XML且匹配NEF文件
                if ext in (".jpg", ".jpeg", ".png", ".xml") and base_name in nef_files:
                    src = os.path.join(root, file)
                    dst = os.path.join(double_folder, file)
                    try:
                        shutil.move(src, dst)
                        print(f"匹配移动: {file}")
                        matched_pairs += 1

                        # 移动对应的NEF文件（如果尚未移动）
                        nef_src = nef_files[base_name]
                        nef_dst = os.path.join(double_folder, os.path.basename(nef_src))
                        if not os.path.exists(nef_dst):
                            shutil.move(nef_src, nef_dst)
                            print(f"移动NEF: {os.path.basename(nef_src)}")
                    except Exception as e:
                        print(f"移动失败: {file} ({e})")

        # 显示结果
        self.root.after(100, lambda: messagebox.showinfo(
            "完成",
            f"整理完成！\n匹配并移动了 {matched_pairs} 组文件到 /double/ 文件夹。")
                        )
        self.running = False


if __name__ == "__main__":
    root = Tk()
    app = NEFMatcherApp(root)
    root.mainloop()
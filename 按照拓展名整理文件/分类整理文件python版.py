import os
import shutil
from tkinter import *
from tkinter import messagebox, filedialog

class ExtensionSorterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("按扩展名整理文件")
        self.root.geometry("400x200+100+100")

        self.folder_path = ""
        self.recursive = BooleanVar(value=False)

        self.setup_ui()

    def setup_ui(self):
        Label(self.root, text="请选择需要整理的文件夹：").pack(pady=10)

        Button(self.root, text="选择文件夹", command=self.select_folder, bg="lightblue").pack()

        Checkbutton(self.root, text="是否递归整理子目录中的文件", variable=self.recursive).pack(pady=10)

        Button(self.root, text="开始整理", command=self.start_sorting, bg="lightgreen", width=20).pack(pady=10)

    def select_folder(self):
        self.folder_path = filedialog.askdirectory(title="请选择文件夹")
        if self.folder_path:
            messagebox.showinfo("提示", f"已选择：\n{self.folder_path}")

    def start_sorting(self):
        if not self.folder_path:
            messagebox.showwarning("警告", "请先选择文件夹")
            return

        self.organize_by_extension(self.folder_path, self.recursive.get())
        messagebox.showinfo("完成", f"整理完成！\n{self.folder_path}")

    def organize_by_extension(self, folder_path, recursive=False):
        if recursive:
            walker = os.walk(folder_path)
        else:
            walker = [(folder_path, [], os.listdir(folder_path))]

        for root, _, files in walker:
            for file in files:
                src_path = os.path.join(root, file)

                # 不处理已经是目标子文件夹的文件
                if os.path.dirname(src_path) != folder_path and not recursive:
                    continue

                if not os.path.isfile(src_path):
                    continue

                ext = os.path.splitext(file)[1].lower().strip(".")
                if not ext:
                    ext = "no_extension"

                dest_dir = os.path.join(folder_path, ext)
                os.makedirs(dest_dir, exist_ok=True)

                dest_path = os.path.join(dest_dir, file)

                if os.path.abspath(src_path) == os.path.abspath(dest_path):
                    continue

                try:
                    shutil.move(src_path, dest_path)
                    print(f"已移动：{file} → {ext}/")
                except Exception as e:
                    print(f"移动失败：{file}，原因：{e}")

def main():
    root = Tk()
    app = ExtensionSorterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

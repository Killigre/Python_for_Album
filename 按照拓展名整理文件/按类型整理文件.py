import os
import shutil
from tkinter import Tk, filedialog, messagebox
from tqdm import tqdm


def select_folder():
    root = Tk()
    root.withdraw()
    folder_selected = filedialog.askdirectory(title="选择要整理的文件夹")
    return folder_selected


def organize_files(source_folder):
    file_list = []

    # 获取所有文件（包括子目录）
    for root, dirs, files in os.walk(source_folder):
        for file in files:
            full_path = os.path.join(root, file)
            # 排除已经归类好的子文件夹
            if os.path.abspath(root) != os.path.abspath(source_folder):
                continue
            file_list.append(full_path)

    # 整理文件并显示进度条
    for file_path in tqdm(file_list, desc="正在整理文件", ncols=80):
        ext = os.path.splitext(file_path)[1].lower().strip(".")
        if not ext:
            continue
        subfolder = os.path.join(source_folder, ext)
        os.makedirs(subfolder, exist_ok=True)

        try:
            shutil.move(file_path, os.path.join(subfolder, os.path.basename(file_path)))
        except shutil.Error:
            # 如果文件已经存在，跳过
            pass


if __name__ == "__main__":
    folder = select_folder()
    if not folder:
        messagebox.showinfo("提示", "未选择文件夹，程序已退出。")
        exit()

    print("选择的文件夹：", folder)
    organize_files(folder)
    messagebox.showinfo("完成", "文件整理完成！")

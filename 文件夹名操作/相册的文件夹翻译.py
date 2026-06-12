import os
import asyncio
import tkinter as tk
from tkinter import filedialog
from googletrans import Translator


# 选择文件夹
def select_folder(title="选择文件夹"):
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    folder = filedialog.askdirectory(title=title)
    return folder


# 翻译函数（异步）
async def translate_text(text, translator):
    try:
        translated = await translator.translate(text, src='en', dest='zh-cn')
        return translated.text
    except Exception as e:
        print(f"翻译失败：{text}，错误：{e}")
        return text  # 如果翻译失败，则返回原文本


# 重命名文件夹和文件（同步）
async def rename_files_in_folder(folder_path):
    translator = Translator()  # 初始化翻译器

    # 遍历文件夹内的所有内容
    for root, dirs, files in os.walk(folder_path):
        for name in dirs + files:
            new_name = await translate_text(name, translator)
            old_path = os.path.join(root, name)
            new_path = os.path.join(root, new_name)

            if old_path != new_path:  # 确保名称有变化
                try:
                    os.rename(old_path, new_path)
                    print(f"已将 {old_path} 重命名为 {new_path}")
                except Exception as e:
                    print(f"重命名失败：{old_path}，错误：{e}")


# 主程序入口
def main():
    folder_path = select_folder()  # 用户选择文件夹
    if not folder_path:
        print("未选择文件夹，程序退出。")
        return

    asyncio.run(rename_files_in_folder(folder_path))
    print("翻译与重命名完成！")


if __name__ == "__main__":
    main()

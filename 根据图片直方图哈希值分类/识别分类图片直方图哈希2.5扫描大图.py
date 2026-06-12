import os
import shutil
from PIL import Image, ImageFile
import numpy as np
from tkinter import Tk, filedialog, messagebox, simpledialog
import warnings

# --- 解禁 Pillow 限制，防止跳过大图 ---
Image.MAX_IMAGE_PIXELS = None
ImageFile.LOAD_TRUNCATED_IMAGES = True
warnings.simplefilter('ignore', Image.DecompressionBombWarning)

# --- 支持的图片格式 ---
VALID_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp','.nef')


# --- dhash 哈希计算 ---
def dhash(image, hash_size=8):
    image = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    diff = np.array(image)[:, 1:] > np.array(image)[:, :-1]
    return sum([2 ** i for (i, v) in enumerate(diff.flatten()) if v])


# --- 汉明距离计算 ---
def hamming_distance(h1, h2):
    return bin(h1 ^ h2).count('1')


# --- 查找相似图片 ---
def find_similar_images(folder, threshold=5):
    hashes = {}
    for root, _, files in os.walk(folder):
        for file in files:
            if not file.lower().endswith(VALID_EXTENSIONS):
                continue
            path = os.path.join(root, file)
            try:
                with Image.open(path) as img:
                    hashes[path] = dhash(img)
            except Exception as e:
                print(f"⚠️ 无法打开图片: {path}，原因: {e}")

    similar_groups = []
    checked = set()
    paths = list(hashes.keys())

    print("\n🔍 正在计算图片相似度...\n")
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            f1, f2 = paths[i], paths[j]
            if f1 in checked or f2 in checked:
                continue
            dist = hamming_distance(hashes[f1], hashes[f2])
            print(f"对比: {os.path.basename(f1)} ↔ {os.path.basename(f2)} | 哈希差距: {dist}")
            if dist <= threshold:
                similar_groups.append((f1, f2))
                checked.add(f1)
                checked.add(f2)
    return similar_groups


# --- 移动重复图片 ---
def move_duplicates(similar_pairs, dest_folder):
    os.makedirs(dest_folder, exist_ok=True)
    for f1, f2 in similar_pairs:
        try:
            for f in (f1, f2):
                if os.path.exists(f):
                    filename = os.path.basename(f)
                    new_path = os.path.join(dest_folder, filename)
                    count = 1
                    while os.path.exists(new_path):
                        name, ext = os.path.splitext(filename)
                        new_path = os.path.join(dest_folder, f"{name}_{count}{ext}")
                        count += 1
                    shutil.move(f, new_path)
            print(f"\n✅ 已移动重复图片:\n  {f1}\n  {f2}\n")
        except Exception as e:
            print(f"❌ 移动文件时出错: {e}")


# --- 主程序 ---
def main():
    root = Tk()
    root.withdraw()

    folder = filedialog.askdirectory(title="选择要整理的相册文件夹")
    if not folder:
        messagebox.showinfo("提示", "未选择文件夹，已退出。")
        root.destroy()
        return

    # --- 说明哈希阈值逻辑 ---
    message = (
        "请设置图片相似度阈值（默认 5）：\n\n"
        "阈值越小 → 判断越严格（只识别几乎完全相同的图片）\n"
        "阈值越大 → 判断越宽松（可能包含构图相似的图片）\n\n"
        "建议范围：3～10\n"
        "例如：\n"
        "3 → 只认完全重复\n"
        "5 → 常规相似图去重\n"
        "8 → 包含轻微编辑、滤镜、截图变化的图片"
    )

    threshold = simpledialog.askinteger("设置阈值", message, minvalue=1, maxvalue=20)
    if threshold is None:
        threshold = 5

    print(f"📂 正在分析文件夹: {folder}")
    print(f"⚙️ 使用哈希相似度阈值: {threshold}\n")

    similar_pairs = find_similar_images(folder, threshold)
    print(f"\n✅ 检测到 {len(similar_pairs)} 组可能重复图片。")

    if similar_pairs:
        dup_folder = os.path.join(folder, "可能重复")
        move_duplicates(similar_pairs, dup_folder)
        messagebox.showinfo("完成", f"已将 {len(similar_pairs)} 组重复图片移动到：{dup_folder}")
    else:
        messagebox.showinfo("完成", "未发现重复图片。")

    root.destroy()
    exit(0)


if __name__ == "__main__":
    main()

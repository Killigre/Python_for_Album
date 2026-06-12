import os
import shutil
from PIL import Image
import numpy as np
from tkinter import Tk, filedialog, messagebox, simpledialog

# --- 支持的图片格式 ---
VALID_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp')


# --- dhash 哈希计算 ---
def dhash(image, hash_size=8):
    image = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    diff = np.array(image)[:, 1:] > np.array(image)[:, :-1]
    return sum([2 ** i for (i, v) in enumerate(diff.flatten()) if v])


# --- 汉明距离 ---
def hamming_distance(h1, h2):
    return bin(h1 ^ h2).count("1")


# --- 查找相似图片 ---
def find_similar_images(folder, threshold=5):
    hashes = {}
    image_paths = []
    print("\n🔍 正在扫描图片，请稍候...\n")

    # 收集所有图片文件路径
    for root, _, files in os.walk(folder):
        for file in files:
            if file.lower().endswith(VALID_EXTENSIONS):
                image_paths.append(os.path.join(root, file))

    total = len(image_paths)
    if total == 0:
        print("⚠️ 未发现任何图片文件。")
        return []

    # 计算 dhash
    for idx, path in enumerate(image_paths, start=1):
        try:
            with Image.open(path) as img:
                hashes[path] = dhash(img)
        except Exception as e:
            print(f"❌ 无法读取 {path}: {e}")

        progress = (idx / total) * 100
        print(f"\r进度: [{int(progress)}%] ({idx}/{total})", end="")

    print("\n✅ 图片扫描完成，开始比对相似度...\n")

    similar_groups = []
    checked = set()
    paths = list(hashes.keys())

    # 两两对比
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            f1, f2 = paths[i], paths[j]
            if f1 in checked or f2 in checked:
                continue
            dist = hamming_distance(hashes[f1], hashes[f2])
            if dist <= threshold:
                similar_groups.append((f1, f2))
                checked.add(f2)
                print(f"🔁 相似度匹配: {os.path.basename(f1)} ≈ {os.path.basename(f2)} (差距 {dist})")

    return similar_groups


# --- 移动重复图片 ---
def move_duplicates(similar_pairs, dest_folder):
    os.makedirs(dest_folder, exist_ok=True)
    for f1, f2 in similar_pairs:
        for f in (f1, f2):
            if os.path.exists(f):
                try:
                    filename = os.path.basename(f)
                    new_path = os.path.join(dest_folder, filename)
                    count = 1
                    while os.path.exists(new_path):
                        name, ext = os.path.splitext(filename)
                        new_path = os.path.join(dest_folder, f"{name}_{count}{ext}")
                        count += 1
                    shutil.move(f, new_path)
                    print(f"✅ 已移动: {f}")
                except Exception as e:
                    print(f"❌ 移动失败: {f}, 原因: {e}")


# --- 主程序 ---
def main():
    root = Tk()
    root.withdraw()
    
    folder = filedialog.askdirectory(title="选择要整理的相册文件夹")
    if not folder:
        messagebox.showinfo("提示", "未选择文件夹，已退出。")
        root.destroy()
        return

    # --- 阈值说明 ---
    messagebox.showinfo(
        "哈希阈值说明",
        (
            "🔧 【哈希阈值设置说明】\n\n"
            "哈希阈值决定两张图片被认为“相似”的严格程度：\n"
            "  - 阈值小 → 匹配更严格，只认几乎一样的图片为重复\n"
            "  - 阈值大 → 匹配更宽松，可能会误判不同图片为重复\n\n"
            "💡 建议：\n"
            "  - 普通照片：使用 5\n"
            "  - 连拍、轻微角度差的照片：使用 7 ~ 10\n"
            "  - 如果不确定，可以从 5 开始尝试"
        )
    )

    threshold = simpledialog.askinteger(
        "设置相似度阈值",
        "请输入哈希阈值（1-15，默认 5）：",
        minvalue=1,
        maxvalue=15
    )
    if threshold is None:
        threshold = 5

    print(f"\n📂 开始分析文件夹: {folder}")
    print(f"🔧 使用相似度阈值: {threshold}\n")

    similar_pairs = find_similar_images(folder, threshold)

    print(f"\n📊 检测到 {len(similar_pairs)} 组可能重复图片。\n")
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

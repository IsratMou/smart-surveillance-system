import os

ROOT = r"D:\mou-129\thesis_project"
OUTPUT_FILE = r"D:\mou-129\thesis_project\project_tree.txt"

# অপ্রয়োজনীয় ফোল্ডার (ডেটাসেট, মডেল লাইব্রেরি, ক্যাশ ইত্যাদি) বাদ
IGNORE_DIRS = {
    '.git', '.venv', '__pycache__', '.ipynb_checkpoints', 
    'runs', 'data', 'phase2', 'weights', 'raw', 'logs', 
    'frames', 'images', 'dataset', 'datasets', 'artifacts',
    'models', 'deps', 'cctv_synth', 'cctv_train_frames',
    'splits', 'video_frames', 'video_weapon_test', 'finetune_cctv',
    'm3_final_viz_v1', 'm3_final_viz_v2', 'm3_full_report_v1',
    'archive', 'internal'
}

# শুধুমাত্র এই ফাইলগুলো দেখাবে
ALLOWED_EXTS = {'.py', '.ipynb', '.md', '.csv', '.svg', '.png'}

lines = [ROOT]

def print_tree(path, prefix=""):
    try:
        items = sorted(os.listdir(path))
    except PermissionError:
        return

    filtered = []
    for item in items:
        full_path = os.path.join(path, item)
        if os.path.isdir(full_path):
            if item not in IGNORE_DIRS and not item.startswith('.'):
                filtered.append(item)
        else:
            ext = os.path.splitext(item)[1].lower()
            if ext in ALLOWED_EXTS and not item.startswith('.'):
                filtered.append(item)

    for i, item in enumerate(filtered):
        is_last = (i == len(filtered) - 1)
        # ASCII ক্যারেক্টার ব্যবহার (উইন্ডোজ এনকোডিং এরর এড়াতে)
        connector = "`-- " if is_last else "|-- "
        lines.append(f"{prefix}{connector}{item}")

        full_path = os.path.join(path, item)
        if os.path.isdir(full_path):
            extension = "    " if is_last else "|   "
            print_tree(full_path, prefix + extension)

print_tree(ROOT)

# ফাইলে সেভ করা
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Tree saved to {OUTPUT_FILE}")
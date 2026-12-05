import os
import shutil

def main():
    # 1. Nhập đường dẫn thư mục chứa smali
    raw_path = input("Nhập đường dẫn tới thư mục chứa file .smali: ").strip()
    target_dir = raw_path.strip('"').strip("'")

    if not os.path.isdir(target_dir):
        print("❌ Đường dẫn không tồn tại hoặc không phải thư mục!")
        return

    # 2. Quét toàn bộ file .smali bằng os.walk
    # Gom nhóm theo (thư mục cha, tên class chính)
    # Ví dụ: Main.smali và Main$1.smali -> key là (dirpath, "Main")
    class_groups = {}

    for root, dirs, files in os.walk(target_dir):
        dirs.sort()
        files.sort()
        for file in files:
            if file.endswith(".smali"):
                base_name = file[:-6]  # Bỏ đuôi .smali
                # Tách lấy tên class gốc trước dấu '$' đầu tiên
                main_class_name = base_name.split("$")[0]
                key = (root, main_class_name)

                if key not in class_groups:
                    class_groups[key] = []
                class_groups[key].append(os.path.join(root, file))

    # Chỉ giữ lại các nhóm có tồn tại file class chính (vd: Main.smali)
    valid_entries = []
    for (root, main_name), file_list in sorted(class_groups.items()):
        main_file_path = os.path.join(root, f"{main_name}.smali")
        if main_file_path in file_list:
            rel_path = os.path.relpath(main_file_path, target_dir)
            valid_entries.append({
                "rel_path": rel_path,
                "main_name": main_name,
                "files": sorted(file_list)
            })

    if not valid_entries:
        print("⚠️ Không tìm thấy file .smali chính nào trong thư mục.")
        return

    # 3. Liệt kê dạng cây đánh số (chỉ hiện class chính)
    print(f"\n📂 Tìm thấy {len(valid_entries)} class chính:\n")
    for idx, entry in enumerate(valid_entries, start=1):
        parts = entry["rel_path"].split(os.sep)
        depth = len(parts) - 1
        indent = "│   " * depth + ("├── " if depth > 0 else "")
        inner_count = len(entry["files"]) - 1
        extra_info = f" (+{inner_count} inner)" if inner_count > 0 else ""
        print(f"{idx}. {indent}{parts[-1]}{extra_info}")

    # 4. Chọn số thứ tự để copy
    print("\n💡 Có thể nhập 1 số (vd: 1) hoặc nhiều số cách nhau bằng dấu phẩy (vd: 1, 3, 5)")
    choice_str = input("👉 Nhập số muốn chọn: ").strip()

    try:
        selected_indices = []
        for x in choice_str.split(","):
            x = x.strip()
            if not x:
                continue
            num = int(x)
            if 1 <= num <= len(valid_entries):
                if num not in selected_indices:
                    selected_indices.append(num)
            else:
                print(f"⚠️ Bỏ qua số ngoài phạm vi: {num}")
    except ValueError:
        print("❌ Vui lòng chỉ nhập số hợp lệ!")
        return

    if not selected_indices:
        print("❌ Không có mục nào hợp lệ được chọn.")
        return

    # 5. Tạo thư mục output nằm cùng cấp với thư mục đầu vào
    parent_dir = os.path.dirname(os.path.abspath(target_dir))
    folder_name = os.path.basename(os.path.abspath(target_dir))
    
    # Đặt tên thư mục xuất ra kèm số đã chọn (vd: smali_out_1_3)
    tag = "_".join(map(str, selected_indices))
    output_dir = os.path.join(parent_dir, f"{folder_name}_selected_{tag}")
    os.makedirs(output_dir, exist_ok=True)

    # 6. Copy cả class chính lẫn toàn bộ inner class con (giữ nguyên cấu trúc package)
    copied_count = 0
    print(f"\n🚀 Đang copy sang: {output_dir}\n")

    for num in selected_indices:
        entry = valid_entries[num - 1]
        print(f"✔ Đã chọn [{num}] {entry['rel_path']}:")
        for src_file in entry["files"]:
            rel_file = os.path.relpath(src_file, target_dir)
            dst_file = os.path.join(output_dir, rel_file)

            os.makedirs(os.path.dirname(dst_file), exist_ok=True)
            shutil.copy2(src_file, dst_file)
            print(f"   └── Copy: {rel_file}")
            copied_count += 1

    print(f"\n✅ Hoàn tất! Đã copy tổng cộng {copied_count} file vào:\n{output_dir}")

if __name__ == "__main__":
    main()

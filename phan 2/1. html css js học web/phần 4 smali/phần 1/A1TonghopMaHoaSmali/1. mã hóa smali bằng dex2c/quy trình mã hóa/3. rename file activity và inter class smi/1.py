import os
import re
import random
import string

def generate_random_english_name(length=8):
    """Tạo tên random bằng chữ tiếng Anh thường và số (bắt đầu bằng chữ cái)"""
    first_char = random.choice(string.ascii_lowercase)
    if length <= 1:
        return first_char
    rest_chars = ''.join(random.choices(string.ascii_lowercase + string.digits, k=length - 1))
    return first_char + rest_chars

def generate_family_replacements(main_class, family_classes):
    """Tự động random toàn bộ tên class chính và các class con bằng tiếng Anh."""
    core = main_class.strip('L').strip(';')
    old_pkg = '.'.join(core.split('/')[:-1])
    
    # Tạo package mới (VD: ayeu29sje/kn) và tên class cha mới ngẫu nhiên
    pkg_part1 = generate_random_english_name(random.randint(6, 9))
    pkg_part2 = generate_random_english_name(random.randint(2, 5))
    random_pkg = f"{pkg_part1}/{pkg_part2}"
    new_pkg = f"{pkg_part1}.{pkg_part2}"
    
    new_parent_name = generate_random_english_name(random.randint(6, 10)).capitalize()
    new_main_core = f"{random_pkg}/{new_parent_name}"
    
    replacements = {}
    # Ánh xạ class chính
    replacements[main_class] = f"L{new_main_core};"
    
    # Ánh xạ các class con: random hóa luôn phần tên bên trong dấu $
    for cls in family_classes:
        if cls == main_class:
            continue
        
        idx_dollar = cls.find('$')
        if idx_dollar != -1:
            sub_suffix = cls[idx_dollar+1:-1]
            sub_parts = sub_suffix.split('$')
            new_sub_parts = [generate_random_english_name(random.randint(5, 8)) for _ in sub_parts]
            new_suffix = "$" + "$".join(new_sub_parts)
            replacements[cls] = f"L{new_main_core}{new_suffix};"
            
    return replacements, old_pkg, new_pkg

def scan_and_list_main_classes(input_root):
    classes_set = set()
    class_regex = re.compile(r'^\s*\.class\s+.*?(L[^;\s]+;)', re.MULTILINE)
    
    print("⏳ Đang quét danh sách các class trong thư mục...")
    
    all_found_classes = set()
    for root, dirs, files in os.walk(input_root):
        if "output" in root:
            continue
        for file in files:
            if file.endswith(".smali"):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(filepath, 'r', encoding='latin-1') as f:
                        content = f.read()
                
                matches = class_regex.findall(content)
                for match in matches:
                    all_found_classes.add(match)
                    if '$' not in match:
                        classes_set.add(match)
                    else:
                        base_name = match.split('$')[0] + ';'
                        classes_set.add(base_name)
                        
    return sorted(list(classes_set)), sorted(list(all_found_classes))

def process_android_manifests(input_root, replacements):
    """CHỈ cập nhật thuộc tính android:name trong AndroidManifest.xml"""
    output_root = os.path.join(input_root, "output")
    print("\n⏳ Đang tìm và xử lý file AndroidManifest.xml (Chỉ cập nhật android:name)...")
    
    dot_replacements = {}
    for old_cls, new_cls in replacements.items():
        old_dot = old_cls.strip('L;').replace('/', '.')
        new_dot = new_cls.strip('L;').replace('/', '.')
        dot_replacements[old_dot] = new_dot

    manifest_count = 0
    for root, dirs, files in os.walk(input_root):
        if "output" in root:
            continue
        for file in files:
            if file.lower() == "androidmanifest.xml":
                manifest_path = os.path.join(root, file)
                rel_path = os.path.relpath(manifest_path, input_root)
                output_manifest_path = os.path.join(output_root, rel_path)
                
                os.makedirs(os.path.dirname(output_manifest_path), exist_ok=True)
                
                try:
                    with open(manifest_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(manifest_path, 'r', encoding='latin-1') as f:
                        content = f.read()
                
                def replace_android_name(match):
                    prefix = match.group(1)
                    val = match.group(2)
                    quote = match.group(3)
                    
                    if val in dot_replacements:
                        return f"{prefix}{dot_replacements[val]}{quote}"
                    
                    if val.startswith('.'):
                        class_short = val[1:]
                        for old_dot, new_dot in dot_replacements.items():
                            if old_dot.endswith('.' + class_short) or old_dot == class_short:
                                return f"{prefix}{new_dot}{quote}"
                    
                    return match.group(0)

                name_regex = re.compile(r'(android:name\s*=\s*["\'])([^"\']+)(["\'])')
                new_content = name_regex.sub(replace_android_name, content)

                with open(output_manifest_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                manifest_count += 1
                print(f"📄 Đã cập nhật android:name trong Manifest: {rel_path}")
                
    if manifest_count == 0:
        print("ℹ️ Không tìm thấy file AndroidManifest.xml nào.")
    else:
        print(f"✅ Đã xử lý xong {manifest_count} file AndroidManifest.xml.")

def save_changed_packages(output_root, changed_packages):
    """Lưu danh sách package đã thay đổi theo đúng thứ tự vào capnhap.txt"""
    # Giữ nguyên thứ tự xuất hiện và loại bỏ trùng lặp nếu có
    ordered_unique_pkgs = list(dict.fromkeys(changed_packages))
    content = "\n".join(ordered_unique_pkgs) + ("\n" if ordered_unique_pkgs else "")
    
    # Lưu vào cả thư mục output và thư mục hiện tại đang chạy script
    output_txt_path = os.path.join(output_root, "capnhap.txt")
    local_txt_path = os.path.abspath("capnhap.txt")
    
    os.makedirs(output_root, exist_ok=True)
    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    if local_txt_path != os.path.abspath(output_txt_path):
        with open(local_txt_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
    print(f"📝 Đã xuất danh sách {len(ordered_unique_pkgs)} package mới theo thứ tự vào:")
    print(f"   - {output_txt_path}")
    if local_txt_path != os.path.abspath(output_txt_path):
        print(f"   - {local_txt_path}")

def process_batch_renaming(input_root, replacements, changed_packages):
    output_root = os.path.join(input_root, "output")
    
    print("\n----------------------------------------")
    print(f"📁 Thư mục nguồn: {input_root}")
    print(f"💾 Lưu tại:       {output_root}")
    print(f"🎯 Đang tiến hành đổi tên & random {len(replacements)} class (đồng bộ cha-con):")
    for old, new in replacements.items():
        print(f"   {old} \n-> {new}\n")
    print("----------------------------------------\n")
    
    count_files = 0
    
    for root, dirs, files in os.walk(input_root):
        if "output" in root:
            continue
            
        for file in files:
            if file.endswith(".smali"):
                input_file_path = os.path.join(root, file)
                rel_path = os.path.relpath(input_file_path, input_root)
                output_file_path = os.path.join(output_root, rel_path)
                
                os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
                
                try:
                    with open(input_file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(input_file_path, 'r', encoding='latin-1') as f:
                        content = f.read()
                
                new_content = content
                for old_cls, new_cls in replacements.items():
                    new_content = new_content.replace(old_cls, new_cls)
                
                with open(output_file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                count_files += 1

    print(f"✅ Thành công! Đã xử lý xong {count_files} file .smali.")
    
    # Cập nhật AndroidManifest.xml
    process_android_manifests(input_root, replacements)
    
    # Xuất file capnhap.txt theo thứ tự package đã thay đổi
    save_changed_packages(output_root, changed_packages)
    
    print(f"\n📂 Tất cả kết quả được lưu tại thư mục: {output_root}")

if __name__ == "__main__":
    print("=== CÔNG CỤ RANDOM TIẾNG ANH SMALI & MANIFEST ===")
    
    input_dir = input("\nNhập đường dẫn tới thư mục (VD: /storage/emulated/0/com/): ").strip()
    input_dir = input_dir.strip('"').strip("'")
    
    if not os.path.exists(input_dir):
        print(f"\n[Lỗi] Thư mục '{input_dir}' không tồn tại!")
    else:
        main_classes, all_classes = scan_and_list_main_classes(input_dir)
        
        if not main_classes:
            print("\n[!] Không tìm thấy file .smali nào hợp lệ.")
        else:
            print(f"\nTìm thấy {len(main_classes)} nhóm class chính. Dưới đây là danh sách:")
            print("=" * 65)
            for idx, cls in enumerate(main_classes, 1):
                print(f"{idx}. {cls}")
            print("=" * 65)
            
            print("👉 Cú pháp hỗ trợ:")
            print("   - Chọn tất cả: all")
            print("   - Loại trừ bớt: all -14 -R (hoặc all -BuildConfig)")
            print("   - Chọn cụ thể: 1, 2, LoginActivity.smali")
            
            choice_input = input("\nNhập lựa chọn của bạn: ").strip()
            
            selected_main_indices = set()
            parts = [p.strip() for p in re.split(r'[,\s]+', choice_input) if p.strip()]
            
            has_all = any(p.lower() == 'all' for p in parts)
            
            if has_all:
                selected_main_indices = set(range(len(main_classes)))
                for p in parts:
                    if p.startswith('-'):
                        ex_part = p[1:].strip()
                        if not ex_part:
                            continue
                        if ex_part.isdigit():
                            num = int(ex_part)
                            if 1 <= num <= len(main_classes):
                                selected_main_indices.discard(num - 1)
                        else:
                            ex_clean = ex_part.replace('.smali', '').lower()
                            to_remove = set()
                            for idx, m_cls in enumerate(main_classes):
                                class_name_only = m_cls.split('/')[-1].rstrip(';').lower()
                                if ex_clean == class_name_only:
                                    to_remove.add(idx)
                            selected_main_indices -= to_remove
            else:
                for part in parts:
                    if part.isdigit():
                        num = int(part)
                        if 1 <= num <= len(main_classes):
                            selected_main_indices.add(num - 1)
                    else:
                        part_clean = part.replace('.smali', '').lower()
                        matched = False
                        for idx, m_cls in enumerate(main_classes):
                            class_name_only = m_cls.split('/')[-1].rstrip(';').lower()
                            if part_clean == class_name_only:
                                selected_main_indices.add(idx)
                                matched = True
                        if not matched:
                            print(f"[!] Không tìm thấy class chính nào khớp với: '{part}'")
            
            if not selected_main_indices:
                print("\n[Lỗi] Không có class nào được chọn!")
            else:
                replacements = {}
                changed_packages = []
                package_mappings = []
                
                for idx in sorted(list(selected_main_indices)):
                    main_cls = main_classes[idx]
                    prefix_family = main_cls[:-1] + '$'
                    family_members = [c for c in all_classes if c == main_cls or c.startswith(prefix_family)]
                    
                    family_replacements, old_pkg, new_pkg = generate_family_replacements(main_cls, family_members)
                    replacements.update(family_replacements)
                    changed_packages.append(new_pkg)
                    package_mappings.append((old_pkg, new_pkg))
                
                print(f"\n📋 Tổng số class được random đồng bộ: {len(replacements)}")
                for old, new in replacements.items():
                    print(f" - {old} \n-> {new}\n")
                
                print("📦 Thứ tự package sẽ ghi vào capnhap.txt:")
                for old_p, new_p in package_mappings:
                    print(f"   {old_p} -> {new_p}")
                
                confirm = input("\nBạn có muốn tiến hành đổi tên và cập nhật Manifest không? (y/n): ").strip().lower()
                if confirm == 'y' or confirm == '':
                    process_batch_renaming(input_dir, replacements, changed_packages)
                else:
                    print("Đã hủy thao tác.")

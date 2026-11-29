import os
import re
import random

# Bộ ký tự Thái Lan
THAI_CHARS = "กขฃคฅฆงจฉชซฌญฎฏฐฑฒณดตถทธนบปผฝพฟภมยรลวศษสหฬอฮะัาำิีึืุูเแโใไๅๆ็่้๊๋์"

# Bộ ký tự Devanagari (Ấn Độ)
DEVANAGARI_CHARS = "अआइईउऊएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरลवशषसह"

def generate_random_unicode_name(length=10, char_set='thai'):
    """Tạo tên random bằng ký tự Unicode"""
    if char_set == 'thai':
        chars = THAI_CHARS
    elif char_set == 'devanagari':
        chars = DEVANAGARI_CHARS
    elif char_set == 'mixed':
        chars = THAI_CHARS + DEVANAGARI_CHARS
    else:
        chars = THAI_CHARS
    
    return ''.join(random.choices(chars, k=length))

def generate_family_replacements(main_class, family_classes, char_set='thai'):
    """Tự động random toàn bộ tên class chính và các class con (giữ nguyên cấu trúc liên kết cha-con)."""
    core = main_class.strip('L').strip(';')
    
    def rand_unicode(length):
        return generate_random_unicode_name(length, char_set)
    
    # Tạo package mới và tên class cha mới hoàn toàn ngẫu nhiên
    random_pkg = f"{rand_unicode(random.randint(4, 7))}/{rand_unicode(random.randint(4, 7))}"
    new_parent_name = rand_unicode(random.randint(6, 10))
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
            # Tách các tầng inner class (nếu có dạng $A$B) để random từng tầng
            sub_suffix = cls[idx_dollar+1:-1] # Bỏ dấu $ đầu và dấu ; cuối
            sub_parts = sub_suffix.split('$')
            
            # Random lại tên cho từng cấp độ inner class
            new_sub_parts = [rand_unicode(random.randint(5, 8)) for _ in sub_parts]
            new_suffix = "$" + "$".join(new_sub_parts)
            
            replacements[cls] = f"L{new_main_core}{new_suffix};"
            
    return replacements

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
    """CHỈ cập nhật thuộc tính android:name trong AndroidManifest.xml, an toàn tuyệt đối với các thuộc tính khác"""
    output_root = os.path.join(input_root, "output")
    print("\n⏳ Đang tìm và xử lý file AndroidManifest.xml (Chỉ cập nhật android:name)...")
    
    # Chuyển đổi ánh xạ Smali sang dạng dot notation (VD: com.example.MainActivity)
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
                
                # Hàm thay thế thông minh chỉ áp dụng cho android:name="..."
                def replace_android_name(match):
                    prefix = match.group(1) # android:name="
                    val = match.group(2)    # Giá trị bên trong (ví dụ: .MainActivity hoặc tên đầy đủ)
                    quote = match.group(3)  # Dấu đóng " hoặc '
                    
                    # 1. Nếu khớp chính xác tên đầy đủ
                    if val in dot_replacements:
                        return f"{prefix}{dot_replacements[val]}{quote}"
                    
                    # 2. Nếu là dạng rút gọn bắt đầu bằng dấu chấm (ví dụ: .MainActivity)
                    if val.startswith('.'):
                        class_short = val[1:]
                        for old_dot, new_dot in dot_replacements.items():
                            if old_dot.endswith('.' + class_short) or old_dot == class_short:
                                return f"{prefix}{new_dot}{quote}"
                    
                    # Nếu không khớp thì giữ nguyên giá trị cũ
                    return match.group(0)

                # Sử dụng Regex độc lập chỉ nhắm vào android:name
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

def process_batch_renaming(input_root, replacements):
    output_root = os.path.join(input_root, "output")
    
    print("\n----------------------------------------")
    print(f"📁 Thư mục nguồn: {input_root}")
    print(f"💾 Lưu tại:       {output_root}")
    print(f"🎯 Đang tiến hành đổi tên & random {len(replacements)} class (đồng bộ cha-con):")
    for old, new in replacements.items():
        print(f"   {old} \n-> {new}\n")
    print("----------------------------------------\n")
    
    count_files = 0
    
    # Xử lý các file .smali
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
    
    # Tự động tìm và cập nhật AndroidManifest.xml an toàn
    process_android_manifests(input_root, replacements)
    
    print(f"\n📂 Tất cả kết quả được lưu tại thư mục: {output_root}")

if __name__ == "__main__":
    print("=== CÔNG CỤ RANDOM VÔ HẠN SMALI & MANIFEST (AN TOÀN TUYỆT ĐỐI) ===")
    print("Hỗ trợ: Tiếng Thái, Devanagari (Ấn Độ), hoặc trộn cả hai")
    
    # Cho người dùng chọn bộ ký tự
    print("\nChọn bộ ký tự:")
    print("1. Tiếng Thái (กขฃคฅ...)")
    print("2. Devanagari (अआइई...)")
    print("3. Trộn cả hai")
    
    char_choice = input("Nhập lựa chọn (1/2/3, mặc định là 1): ").strip()
    
    if char_choice == '2':
        char_set = 'devanagari'
    elif char_choice == '3':
        char_set = 'mixed'
    else:
        char_set = 'thai'
    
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
                for idx in sorted(list(selected_main_indices)):
                    main_cls = main_classes[idx]
                    prefix_family = main_cls[:-1] + '$'
                    family_members = [c for c in all_classes if c == main_cls or c.startswith(prefix_family)]
                    
                    family_replacements = generate_family_replacements(main_cls, family_members, char_set)
                    replacements.update(family_replacements)
                
                print(f"\n📋 Tổng số class được random đồng bộ: {len(replacements)}")
                for old, new in replacements.items():
                    print(f" - {old} \n-> {new}\n")
                
                confirm = input("\nBạn có muốn tiến hành đổi tên và cập nhật Manifest không? (y/n): ").strip().lower()
                if confirm == 'y' or confirm == '':
                    process_batch_renaming(input_dir, replacements)
                else:
                    print("Đã hủy thao tác.")

import os
import re
import random
import string
import zipfile
import time
import shutil

def generate_random_suffix(length=20):
    """Tạo đuôi ngẫu nhiên dài tùy chỉnh"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def process_directory(input_dir, num_copies=10, suffix_length=20):
    """Xử lý quét file smali và tạo cả 2 loại: lấy ký tự đầu và giữ nguyên tên"""
    
    input_dir = input_dir.rstrip('/')
    
    if not os.path.exists(input_dir):
        print(f"❌ Thư mục không tồn tại: {input_dir}")
        return None
    
    print(f"📁 Đang quét thư mục: {input_dir}")
    print()
    
    # Tìm tất cả file .smali thực tế trong thư mục
    smali_files = []
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.endswith('.smali'):
                smali_files.append(os.path.join(root, file))
    
    if not smali_files:
        print("❌ Không tìm thấy file .smali nào")
        return None
    
    print(f"📊 Tìm thấy chính xác {len(smali_files)} file .smali vật lý")
    print()
    
    # Tạo thư mục output tạm
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    temp_dir = f"temp_output_{timestamp}"
    com_output_dir = os.path.join(temp_dir, "com")
    os.makedirs(com_output_dir, exist_ok=True)
    
    total_files = 0
    
    for smali_file in smali_files:
        with open(smali_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Trích xuất chính xác dòng .class
        class_name = None
        for line in content.splitlines():
            line_stripped = line.strip()
            if line_stripped.startswith('.class'):
                parts = line_stripped.split()
                for part in parts:
                    if part.startswith('L') and part.endswith(';'):
                        class_name = part
                        break
                if class_name:
                    break
        
        # Fallback an toàn nếu thiếu dòng .class
        if not class_name:
            file_basename = os.path.splitext(os.path.basename(smali_file))[0]
            rel_path = os.path.relpath(smali_file, input_dir)
            rel_dir = os.path.dirname(rel_path)
            package_parts = rel_dir.replace('\\', '/') if rel_dir else ""
            if package_parts:
                class_name = f"L{package_parts}/{file_basename};"
            else:
                class_name = f"L{file_basename};"

        # Tách package path và tên class ngắn
        inner_path = class_name[1:-1]
        last_slash = inner_path.rfind('/')
        
        if last_slash != -1:
            package_path = inner_path[:last_slash]
            class_short = inner_path[last_slash+1:]
        else:
            package_path = ""
            class_short = inner_path
        
        # Lấy ký tự đầu tiên
        first_char = class_short[0] if class_short else "X"
        
        print(f"   📝 Đang xử lý file/class: {class_short}")
        print(f"      🔤 Ký tự đầu: '{first_char}'")
        
        # Thiết lập đường dẫn thư mục đích bắt đầu từ 'com'
        if package_path.startswith("com/"):
            sub_package = package_path[4:]
            target_dir = os.path.join(com_output_dir, sub_package) if sub_package else com_output_dir
            full_pkg_for_replacement = package_path
        else:
            target_dir = os.path.join(temp_dir, package_path)
            full_pkg_for_replacement = package_path

        if not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
        
        # Tiến hành nhân bản - Tạo CẢ 2 LOẠI
        for i in range(num_copies):
            suffix = generate_random_suffix(suffix_length)
            
            # LOẠI 1: Chỉ lấy ký tự đầu + suffix
            new_class_short_1 = f"{first_char}{suffix}"
            full_new_class_1 = f"L{full_pkg_for_replacement}/{new_class_short_1};"
            
            # Tạo file smali rỗng cho loại 1
            empty_smali_1 = f""".class {full_new_class_1}
.super Ljava/lang/Object;
.source "{new_class_short_1}.java"
"""
            file_out_path_1 = os.path.join(target_dir, f"{new_class_short_1}.smali")
            with open(file_out_path_1, 'w', encoding='utf-8') as f_out:
                f_out.write(empty_smali_1)
            
            # LOẠI 2: Giữ nguyên tên + _ + suffix
            new_class_short_2 = f"{class_short}_{suffix}"
            full_new_class_2 = f"L{full_pkg_for_replacement}/{new_class_short_2};"
            
            # Tạo file smali rỗng cho loại 2
            empty_smali_2 = f""".class {full_new_class_2}
.super Ljava/lang/Object;
.source "{new_class_short_2}.java"
"""
            file_out_path_2 = os.path.join(target_dir, f"{new_class_short_2}.smali")
            with open(file_out_path_2, 'w', encoding='utf-8') as f_out:
                f_out.write(empty_smali_2)
            
            total_files += 2  # Tăng 2 vì tạo 2 file mỗi lần
        
        print(f"      ✅ Đã tạo {num_copies * 2} bản sao cho {class_short} ({num_copies} loại đầu + {num_copies} loại full)")

    print()
    print(f"📊 Tổng số file đã tạo: {total_files}")
    print()
    
    # Nén file zip bắt đầu từ thư mục com
    zip_name = f"com_{timestamp}.zip"
    print(f"📦 Đang nén thành {zip_name}...")
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(com_output_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                zipf.write(file_path, arcname)
    
    print(f"✅ Đã tạo file zip thành công: {zip_name}")
    print()
    
    shutil.rmtree(temp_dir)
    return zip_name

def main():
    print("=" * 70)
    print("🔧 CÔNG CỤ NHÂN BẢN CLASS SMALI (TẠO CẢ 2 LOẠI)")
    print("=" * 70)
    print()
    print("📌 Tool này sẽ tạo đồng thời:")
    print("   - Loại 1: Lấy ký tự đầu (DebugActivity → D5avasv7l3h...)")
    print("   - Loại 2: Giữ nguyên tên (DebugActivity → DebugActivity_5avasv7l3h...)")
    print()
    
    input_dir = input("📁 Nhập đường dẫn tới thư mục chứa .smali: ").strip()
    if not input_dir:
        input_dir = "."
    
    print()
    
    try:
        num_copies = int(input("📊 Số bản sao mỗi loại (mặc định 10): ").strip() or "10")
    except:
        num_copies = 10
    
    print(f"📊 Số bản sao mỗi loại: {num_copies}")
    print(f"📊 Tổng số file tạo ra: {num_copies * 2} file cho mỗi class gốc")
    print()
    
    try:
        suffix_length = int(input("📏 Độ dài đuôi (mặc định 20): ").strip() or "20")
    except:
        suffix_length = 20
    
    print(f"📏 Độ dài đuôi: {suffix_length} ký tự")
    print()
    print("=" * 70)
    print()
    
    zip_file = process_directory(input_dir, num_copies, suffix_length)
    
    if zip_file:
        print("=" * 70)
        print("✅ HOÀN THÀNH!")
        print(f"   File zip đầu ra: {zip_file}")
        print("=" * 70)

if __name__ == "__main__":
    main()
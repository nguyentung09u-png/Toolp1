import os
import random
import string
import time

def generate_random_name(prefix="", min_length=20, max_length=50):
    """Tạo tên ngẫu nhiên với độ dài từ 20-50 ký tự"""
    if prefix:
        length = random.randint(min_length, max_length)
        suffix_length = length - len(prefix)
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=suffix_length))
        return prefix + suffix
    else:
        length = random.randint(min_length, max_length)
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def create_smali_class(package_path, class_name, methods_count=30):
    """Tạo file smali giả với package và class tùy chỉnh"""
    
    # Tạo nội dung file smali
    smali_content = f""".class public L{package_path}/{class_name};
.super Ljava/lang/Object;
.source "{class_name}.java"


# static fields
.field private static final TAG:Ljava/lang/String; = "{class_name}"


# direct methods
.method public constructor <init>()V
    .registers 1
    .prologue
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static showMessage(Landroid/content/Context;Ljava/lang/String;)V
    .registers 3
    .prologue
    const-string v0, "{class_name}"
    invoke-static {{p0, p1, v0}}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/widget/Toast;->show()V
    return-void
.end method
"""
    
    # Tạo các method fake
    fake_methods = [
        "check_login", "verify_user", "authenticate", 
        "validate_session", "get_token", "refresh_token",
        "load_data", "save_data", "update_data",
        "delete_data", "fetch_data", "sync_data",
        "init_app", "start_service", "stop_service",
        "enable_feature", "disable_feature", "toggle_mode",
        "show_dialog", "hide_dialog", "update_ui",
        "handle_click", "handle_event", "process_input",
        "check_network", "check_permission", "request_permission"
    ]
    
    for i in range(methods_count):
        if i < len(fake_methods):
            method_name = fake_methods[i] + "_" + ''.join(random.choices(string.ascii_lowercase + string.digits, k=5))
        else:
            method_name = "method_" + generate_random_name("", 10, 15)
            
        smali_content += f"""
.method public static {method_name}()V
    .registers 5
    .prologue
    const-string v0, "fake_method_{i}"
    const-string v1, "is_valid"
    const-string v2, "login_success"
    const-string v3, "success"
    const-string v4, "main_menu"
    return-void
.end method
"""
    
    # Thêm method anti-crack
    anti_methods = [
        "anti_crack", "anti_debug", "check_integrity", 
        "verify_signature", "validate_license", "anti_tamper",
        "check_obfuscation", "verify_hash", "validate_checksum"
    ]
    for method in anti_methods:
        smali_content += f"""
.method public static {method}()Z
    .registers 2
    .prologue
    const/4 v0, 0x1
    return v0
.end method
"""
    
    return smali_content

def create_multiple_files():
    """Tạo nhiều file smali với package random 1 cấp"""
    
    print("=" * 60)
    print("🔧 TẠO FILE SMALI GIẢ - PACKAGE 1 CẤP + CLASS RANDOM")
    print("=" * 60)
    print()
    
    # Nhập prefix package
    prefix = input("📁 Nhập prefix package (vd: c hoặc com): ").strip()
    
    if not prefix:
        prefix = "c"
    
    print()
    print(f"📌 Prefix: {prefix}")
    print()
    
    # Nhập số file muốn tạo
    try:
        num_files = int(input("📊 Số file muốn tạo (mặc định 50): ").strip() or "50")
    except:
        num_files = 50
    
    print()
    print(f"📊 Số file: {num_files}")
    print()
    
    # Tạo thư mục output
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_dir = f"smali_output_{timestamp}"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    files_created = []
    
    print("⏳ Đang tạo file...")
    print()
    
    for i in range(num_files):
        # Tạo package: prefix + random dài (20-50 ký tự)
        # Ví dụ: c1dknenss, cdejndnx23020, comabcxyz123...
        package_name = prefix + generate_random_name("", 20, 50)
        
        # Tạo tên class random (dài 20-50 ký tự)
        class_name = generate_random_name("", 20, 50)
        
        # Đường dẫn: output_dir/package_name/class_name.smali
        dir_path = os.path.join(output_dir, package_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        
        file_path = os.path.join(dir_path, f"{class_name}.smali")
        
        # Số method ngẫu nhiên 30-80
        methods_count = random.randint(30, 80)
        
        # Tạo nội dung
        smali_content = create_smali_class(package_name, class_name, methods_count)
        
        # Ghi file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(smali_content)
        
        files_created.append(file_path)
        
        # Hiển thị tiến trình
        if (i + 1) % 10 == 0 or i == num_files - 1:
            print(f"   Đã tạo {i+1}/{num_files} file...")
    
    print()
    print("=" * 60)
    print("📊 TỔNG KẾT:")
    print(f"   - Prefix: {prefix}")
    print(f"   - Số file tạo: {len(files_created)}")
    print(f"   - Thư mục: {output_dir}/")
    print(f"   - Tổng method: ~{len(files_created) * 50}")
    print("=" * 60)
    print()
    
    # Hiển thị vài ví dụ
    print("📌 Ví dụ các package đã tạo:")
    for i in range(min(10, len(files_created))):
        file_path = files_created[i]
        # Lấy đường dẫn tương đối từ output_dir
        rel_path = os.path.relpath(file_path, output_dir)
        print(f"   {i+1}. {rel_path}")
    
    if len(files_created) > 10:
        print(f"   ... và {len(files_created) - 10} file khác")
    
    print()

def main():
    while True:
        create_multiple_files()
        
        print()
        choice = input("👉 Tiếp tục tạo file khác? (y/n): ").strip().lower()
        if choice != 'y':
            print("👋 Thoát chương trình...")
            break
        print()

if __name__ == "__main__":
    main()
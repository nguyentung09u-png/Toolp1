import re
import os
import random
import string

# Danh sách các const-string giả mạo với dấu đầy đủ
FAKE_STRINGS = [
    # Tiếng Việt có dấu
    "đăng nhập thành công",
    "đăng nhập thất bại",
    "vào menu chính thành công",
    "chuyển sang menu chính",
    "mở menu chính",
    "hiển thị menu chính",
    "đã chuyển sang màn hình chính",
    "màn hình chính đã sẵn sàng",
    "chào mừng đến với ứng dụng",
    "ứng dụng đã khởi động",
    "xác thực người dùng thành công",
    "xác thực người dùng thất bại",
    "tài khoản đã được kích hoạt",
    "tài khoản chưa được kích hoạt",
    "phiên đăng nhập đã hết hạn",
    "vui lòng đăng nhập lại",
    "đăng xuất thành công",
    "đăng ký tài khoản thành công",
    "cập nhật thông tin thành công",
    "lưu dữ liệu thành công",
    "tải dữ liệu thành công",
    "kết nối máy chủ thành công",
    "mất kết nối máy chủ",
    "đang kết nối đến máy chủ",
    "đồng bộ dữ liệu hoàn tất",
    "đang đồng bộ dữ liệu",
    "khởi tạo ứng dụng thành công",
    "đang khởi tạo ứng dụng",
    "chuẩn bị dữ liệu",
    "đang tải dữ liệu...",
    "vui lòng chờ trong giây lát",
    "thao tác thành công",
    "thao tác thất bại",
    "xin vui lòng thử lại",
    
    # Anti-crack, chống crack
    "anti_crack",
    "anti_crack_bypass",
    "anti_crack_detected",
    "anti_crack_enabled",
    "anti_crack_failed",
    "anti_crack_success",
    "anti_debug",
    "anti_debug_enabled",
    "anti_debug_detected",
    "anti_debug_bypass",
    "anti_tamper",
    "anti_tamper_enabled",
    "anti_tamper_detected",
    "anti_tamper_failed",
    "chong_crack",
    "chong_crack_thanh_cong",
    "chong_crack_that_bai",
    "chong_crack_da_phat_hien",
    "chong_crack_dang_hoat_dong",
    "chong_dump",
    "chong_dump_enabled",
    "chong_dump_detected",
    "chong_dump_thanh_cong",
    "chong_frida",
    "chong_frida_enabled",
    "chong_frida_detected",
    "chong_frida_bypass",
    "chong_frida_thanh_cong",
    "chong_debug",
    "chong_debug_enabled",
    "chong_debug_detected",
    "crack_ho_bo",
    "crack_ho_bo_detected",
    "crack_protection",
    "crack_protection_enabled",
    "crack_protection_detected",
    "crack_protection_bypass",
    "anti_crack_protection",
    "anti_crack_verification",
    "anti_crack_validation",
    "anti_crack_check",
    "anti_crack_scan",
    "anti_crack_guard",
    "anti_crack_shield",
    "anti_crack_wall",
    
    # is_* và logging_*
    "is_valid",
    "is_valid_user",
    "is_valid_token",
    "is_valid_session",
    "is_valid_login",
    "is_authenticated",
    "is_logged_in",
    "is_active",
    "is_enabled",
    "is_available",
    "is_ready",
    "is_connected",
    "is_loading",
    "is_completed",
    "is_success",
    "is_failed",
    "is_correct",
    "is_empty",
    "is_null",
    "is_true",
    "is_false",
    "is_cracked",
    "is_crack_detected",
    "is_anti_crack",
    "is_protected",
    "is_tampered",
    "is_debugged",
    "is_frida_detected",
    "is_dump_detected",
    "logging_enabled",
    "logging_disabled",
    "logging_success",
    "logging_failed",
    "logging_started",
    "logging_completed",
    "logging_error",
    "logging_debug",
    "logging_info",
    "logging_warning",
    "logging_error_occurred",
    "log_success",
    "log_failure",
    "log_error",
    "log_debug",
    "log_info",
    "log_warning",
    "log_anti_crack",
    "log_crack_detected",
    
    # Success và thành công
    "success",
    "successful",
    "successfully",
    "success_login",
    "success_logout",
    "success_register",
    "success_update",
    "success_delete",
    "success_insert",
    "success_connect",
    "success_authenticate",
    "success_validate",
    "success_anti_crack",
    "thanh_cong",
    "thanhcong",
    "login_success",
    "login_successful",
    "dang_nhap_thanh_cong",
    "thao_tac_thanh_cong",
    
    # Menu và chuyển menu
    "main_menu",
    "menu_chinh",
    "open_main_menu",
    "go_to_main_menu",
    "switch_to_main_menu",
    "navigate_to_main_menu",
    "chuyen_sang_menu_chinh",
    "vao_menu_chinh",
    "mo_menu_chinh",
    "hien_thi_menu_chinh",
    "show_main_menu",
    "display_main_menu",
    "load_main_menu",
    "menu_loaded",
    "menu_ready",
    "menu_opened",
    "menu_closed",
    "menu_protected",
    "menu_anti_crack",
    
    # Tiếng Anh thông thường
    "login_success",
    "login_failed",
    "authenticate_success",
    "authenticate_failed",
    "validate_success",
    "validate_failed",
    "verify_success",
    "verify_failed",
    "check_success",
    "check_failed",
    "connect_success",
    "connect_failed",
    "load_success",
    "load_failed",
    "save_success",
    "save_failed",
    "update_success",
    "update_failed",
    "delete_success",
    "delete_failed",
    "register_success",
    "register_failed",
    "logout_success",
    "logout_failed",
    "session_valid",
    "session_invalid",
    "token_valid",
    "token_invalid",
    "user_valid",
    "user_invalid",
    "password_valid",
    "password_invalid",
    "email_valid",
    "email_invalid",
    "phone_valid",
    "phone_invalid",
    "input_valid",
    "input_invalid",
    
    # Debug và Security
    "debug_mode_enabled",
    "debug_mode_disabled",
    "debug_detected",
    "debug_not_detected",
    "secure_mode_enabled",
    "secure_mode_disabled",
    "protection_enabled",
    "protection_disabled",
    "security_check_passed",
    "security_check_failed",
    "security_scan",
    "security_scan_complete",
    "integrity_check",
    "integrity_check_passed",
    "integrity_check_failed",
    "signature_verified",
    "signature_invalid",
    "license_valid",
    "license_invalid",
    "license_expired",
    "license_activated",
    "license_deactivated",
    
    # Frida và Dump detection
    "frida_detected",
    "frida_not_detected",
    "frida_bypass",
    "frida_anti_bypass",
    "dump_detected",
    "dump_not_detected",
    "dump_protected",
    "dump_prevented",
    "memory_protected",
    "memory_dump_prevented",
    "process_protected",
    "process_dump_prevented"
]

def generate_random_name(prefix, min_length=20, max_length=30):
    """Tạo tên method ngẫu nhiên với prefix và độ dài random từ 20-30"""
    length = random.randint(min_length, max_length)
    suffix_length = length - len(prefix)
    suffix = ''.join(random.choices(string.ascii_lowercase, k=suffix_length))
    return prefix + suffix

def generate_fake_method(prefix, method_type, params="", num_strings=10):
    """Tạo một method fake với nhiều const-string"""
    
    # Tạo tên method
    name = generate_random_name(prefix, 20, 30)
    
    # Chọn các const-string ngẫu nhiên
    selected_strings = random.sample(FAKE_STRINGS, min(num_strings, len(FAKE_STRINGS)))
    
    # Tạo danh sách v-registers ngẫu nhiên
    reg_numbers = random.sample(range(1, 30), len(selected_strings))
    
    strings = []
    for reg_num, str_val in zip(reg_numbers, selected_strings):
        strings.append(f'    const-string v{reg_num}, "{str_val}"')
    
    # Trộn thứ tự các const-string
    random.shuffle(strings)
    
    # Tạo method body
    method_body = strings.copy()
    
    # Thêm một số lệnh giả mạo
    extra_ops = [
        '    const/4 v0, 0x0',
        '    const/4 v1, 0x1',
        '    nop',
        '    nop'
    ]
    method_body.extend(random.sample(extra_ops, random.randint(2, 3)))
    
    method_body.append('    return-void')
    
    # Tạo method header
    if params:
        header = f'.method {method_type} {name}({params})V'
    else:
        header = f'.method {method_type} {name}()V'
    
    # Tạo method hoàn chỉnh
    method = [header]
    method.append('    .registers 30')
    method.append('    .prologue')
    method.extend(method_body)
    method.append('.end method')
    
    return '\n'.join(method)

def add_fake_methods_to_smali(file_path):
    """Thêm các method fake vào cuối file smali (giữ nguyên phần còn lại)"""
    
    # Đọc nội dung file gốc
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    
    # Tìm vị trí để chèn (cuối file, trước dấu })
    insert_position = len(lines)
    for i in range(len(lines)-1, -1, -1):
        if lines[i].strip() == '}' or lines[i].strip() == '}':
            insert_position = i
            break
    
    all_methods = []
    
    # 1. 500 method bắt đầu bằng 'i' (private, không tham số)
    print("   Đang tạo 500 method 'i'...")
    for i in range(500):
        method = generate_fake_method('i', 'private', num_strings=10)
        all_methods.append(method)
        all_methods.append('')
    
    # 2. 500 method bắt đầu bằng 'o' (protected, không tham số)
    print("   Đang tạo 500 method 'o'...")
    for i in range(500):
        method = generate_fake_method('o', 'protected', num_strings=10)
        all_methods.append(method)
        all_methods.append('')
    
    # 3. 500 method init fake (private, có Bundle param)
    print("   Đang tạo 500 method init...")
    for i in range(500):
        method = generate_fake_method('init', 'private', 'Landroid/os/Bundle;', num_strings=10)
        all_methods.append(method)
        all_methods.append('')
    
    # 4. 500 method onCreate fake (protected, không tham số)
    print("   Đang tạo 500 method onCreate...")
    for i in range(500):
        name = generate_random_name('onCreate', 20, 30)
        
        # Tạo các const-string cho onCreate
        selected_strings = random.sample(FAKE_STRINGS, 10)
        reg_numbers = random.sample(range(1, 30), len(selected_strings))
        
        strings = []
        for reg_num, str_val in zip(reg_numbers, selected_strings):
            strings.append(f'    const-string v{reg_num}, "{str_val}"')
        
        random.shuffle(strings)
        
        method_body = strings + [
            '    const/4 v0, 0x0',
            '    nop',
            '    return-void'
        ]
        
        method = f'''.method protected {name}()V
    .registers 30
    .prologue
{chr(10).join(method_body)}
.end method'''
        
        all_methods.append(method)
        all_methods.append('')
    
    # GIỮ NGUYÊN phần code gốc, chỉ thêm method mới vào cuối
    new_lines = lines[:insert_position] + all_methods + lines[insert_position:]
    
    # Ghi lại file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(new_lines))
    
    print(f"✅ Đã vá file: {file_path}")
    print(f"   - Thêm 500 method 'i' (private, 10 const-string)")
    print(f"   - Thêm 500 method 'o' (protected, 10 const-string)")
    print(f"   - Thêm 500 method init fake (private, Bundle param)")
    print(f"   - Thêm 500 method onCreate fake (protected)")
    print(f"   - Tổng: 2000 method fake, 20000 const-string")
    print()
    return 2000

def process_directory(directory_path):
    """Xử lý tất cả các file .smali trong thư mục"""
    total_methods = 0
    files_processed = 0
    
    print(f"🔍 Đang quét thư mục: {directory_path}")
    print("=" * 60)
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file.endswith('.smali'):
                file_path = os.path.join(root, file)
                try:
                    print(f"\n📝 Đang xử lý: {file_path}")
                    count = add_fake_methods_to_smali(file_path)
                    total_methods += count
                    files_processed += 1
                except Exception as e:
                    print(f"❌ Lỗi khi xử lý {file_path}: {e}")
                    print()
    
    print("=" * 60)
    print(f"📊 TỔNG KẾT:")
    print(f"   - Đã vá {files_processed} file .smali")
    print(f"   - Tổng số method fake đã thêm: {total_methods}")
    print(f"   - Tổng số const-string: {total_methods * 10}")
    print("=" * 60)

def main():
    print("=" * 60)
    print("🔧 CÔNG CỤ VÁ (PATCH) FILE SMALI - 500 METHOD MỖI LOẠI")
    print("=" * 60)
    print()
    print("📌 CHỈ THÊM METHOD FAKE - GIỮ NGUYÊN CODE GỐC")
    print()
    print("📌 Số lượng method:")
    print("   • 500 method bắt đầu bằng 'i' (private, 10 const-string)")
    print("   • 500 method bắt đầu bằng 'o' (protected, 10 const-string)")
    print("   • 500 method init fake (private, Bundle param)")
    print("   • 500 method onCreate fake (protected)")
    print("   • Tổng: 2000 method / file, 20000 const-string / file")
    print()
    print("📌 Các const-string bao gồm:")
    print("   • Tiếng Việt có dấu: 'đăng nhập thành công'")
    print("   • Anti-crack: 'anti_crack', 'chong_crack', 'crack_ho_bo'")
    print("   • Chống Frida: 'chong_frida', 'frida_detected'")
    print("   • Chống Dump: 'chong_dump', 'dump_detected'")
    print("   • is_*: 'is_valid', 'is_authenticated', 'is_cracked'")
    print("   • logging_*: 'logging_enabled', 'logging_success'")
    print("   • Success: 'success', 'login_success'")
    print("   • Menu: 'main_menu', 'chuyen_sang_menu_chinh'")
    print()
    print("⚠️  LƯU Ý: File sẽ tăng kích thước đáng kể (~2MB/file)")
    print()
    print("=" * 60)
    print()
    
    while True:
        print("📂 CHỌN CHỨC NĂNG:")
        print("1. Vá một file .smali")
        print("2. Vá toàn bộ thư mục")
        print("3. Thoát")
        print()
        
        choice = input("👉 Nhập lựa chọn (1/2/3): ").strip()
        
        if choice == '1':
            file_path = input("📁 Nhập đường dẫn đến file .smali: ").strip()
            print()
            if os.path.isfile(file_path) and file_path.endswith('.smali'):
                add_fake_methods_to_smali(file_path)
                print("✅ Vá thành công!")
            else:
                print("❌ File không tồn tại hoặc không phải file .smali")
            print()
            input("Nhấn Enter để tiếp tục...")
            print()
            
        elif choice == '2':
            dir_path = input("📁 Nhập đường dẫn đến thư mục: ").strip()
            print()
            if os.path.isdir(dir_path):
                process_directory(dir_path)
            else:
                print("❌ Thư mục không tồn tại")
            print()
            input("Nhấn Enter để tiếp tục...")
            print()
            
        elif choice == '3':
            print("👋 Thoát chương trình...")
            break
        
        else:
            print("❌ Lựa chọn không hợp lệ!")
            print()
            input("Nhấn Enter để tiếp tục...")
            print()

if __name__ == "__main__":
    main()
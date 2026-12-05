import os
import re
import shutil

def natural_key(text):
    """Hàm hỗ trợ sắp xếp tự nhiên (Mẫu 2 đứng trước Mẫu 10)."""
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', text)]

def extract_number(folder_name):
    """Lấy số từ tên thư mục (VD: 'Mẫu 12' -> 12). Trả về None nếu không có số."""
    numbers = re.findall(r'\d+', folder_name)
    return int(numbers[-1]) if numbers else None

def has_html_file(folder_path):
    """Kiểm tra xem trong thư mục đã có file .html nào chưa."""
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if os.path.isfile(item_path) and item.lower().endswith('.html'):
            return True
    return False

def main():
    # 1. Nhập đường dẫn thư mục chứa file .html
    src_dir = input("1. Nhập đường dẫn tới thư mục chứa file .html: ").strip().strip('"').strip("'")
    if not os.path.isdir(src_dir):
        print("❌ Lỗi: Đường dẫn thư mục nguồn không tồn tại!")
        return

    # Lấy danh sách file .html và sắp xếp theo thứ tự tự nhiên
    html_files = sorted(
        [f for f in os.listdir(src_dir) if os.path.isfile(os.path.join(src_dir, f)) and f.lower().endswith('.html')],
        key=natural_key
    )

    total_html = len(html_files)
    print(f"-> Tìm thấy tổng cộng: {total_html} file .html")
    if total_html == 0:
        return

    # 2. Nhập đường dẫn thư mục cha chứa các thư mục Mẫu
    dest_dir = input("\n2. Nhập đường dẫn tới thư mục chứa các thư mục đích (Mẫu 1, Mẫu 2...): ").strip().strip('"').strip("'")
    if not os.path.isdir(dest_dir):
        print("❌ Lỗi: Đường dẫn thư mục đích không tồn tại!")
        return

    # 3. Nhập khoảng số thứ tự thư mục muốn add
    try:
        start_num = int(input("\n3. Nhập số bắt đầu (VD: 1): ").strip())
        end_num = int(input("   Nhập số kết thúc (VD: 5): ").strip())
    except ValueError:
        print("❌ Lỗi: Vui lòng chỉ nhập số nguyên!")
        return

    if start_num > end_num:
        print("❌ Lỗi: Số bắt đầu không được lớn hơn số kết thúc!")
        return

    # Quét các thư mục con nằm trong khoảng [start_num, end_num]
    candidate_folders = []
    for name in os.listdir(dest_dir):
        full_path = os.path.join(dest_dir, name)
        if os.path.isdir(full_path):
            num = extract_number(name)
            if num is not None and start_num <= num <= end_num:
                candidate_folders.append((num, name, full_path))

    # Sắp xếp thư mục con theo số tăng dần
    candidate_folders.sort(key=lambda x: (x[0], natural_key(x[1])))

    if not candidate_folders:
        print(f"❌ Không tìm thấy thư mục nào mang số từ {start_num} đến {end_num}.")
        return

    # Lọc các thư mục hợp lệ (chưa có file .html)
    valid_folders = []
    print("\n--- KIỂM TRA THƯ MỤC ĐÍCH ---")
    for num, name, full_path in candidate_folders:
        if has_html_file(full_path):
            print(f"⚠️  Bỏ qua '{name}': Đã có sẵn file .html bên trong.")
        else:
            valid_folders.append((name, full_path))

    if not valid_folders:
        print("❌ Tất cả thư mục trong khoảng chọn đều đã có file .html. Dừng thao tác.")
        return

    # 4. Tiến hành copy file .html vào từng thư mục trống theo thứ tự
    print("\n--- BẮT ĐẦU THÊM FILE ---")
    limit = min(len(html_files), len(valid_folders))
    
    for i in range(limit):
        html_name = html_files[i]
        folder_name, folder_path = valid_folders[i]
        
        src_file = os.path.join(src_dir, html_name)
        dst_file = os.path.join(folder_path, html_name)
        
        # Dùng copy2 để giữ nguyên file gốc (đổi thành shutil.move nếu muốn di chuyển hẳn)
        shutil.copy2(src_file, dst_file)
        print(f"✅ [{i+1}/{limit}] Đã thêm '{html_name}' -> '{folder_name}'")

    # Thông báo nếu còn dư file hoặc dư thư mục
    if len(html_files) > len(valid_folders):
        print(f"\nℹ️  Còn dư {len(html_files) - len(valid_folders)} file .html chưa được add do hết thư mục trống trong khoảng {start_num}-{end_num}.")
    elif len(valid_folders) > len(html_files):
        print(f"\nℹ️  Hoàn tất toàn bộ {len(html_files)} file .html (còn dư {len(valid_folders) - len(html_files)} thư mục trống).")

if __name__ == "__main__":
    main()

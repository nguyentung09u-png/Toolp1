import os


def remove_source_directives(root_dir):
  count = 0
  for dirpath, _, filenames in os.walk(root_dir):
    for filename in filenames:
      if filename.endswith(".smali"):
        file_path = os.path.join(dirpath, filename)
        try:
          with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

          new_lines = []
          modified = False
          for line in lines:
            # Kiểm tra xem dòng có bắt đầu bằng .source hay không (lọc bỏ khoảng trắng thừa)
            if line.strip().startswith(".source"):
              modified = True
            else:
              new_lines.append(line)

          # Nếu phát hiện và đã xóa dòng .source thì ghi đè lại file
          if modified:
            with open(file_path, "w", encoding="utf-8") as f:
              f.writelines(new_lines)
            print(f"Đã dọn dẹp: {file_path}")
            count += 1

        except Exception as e:
          print(f"Lỗi khi đọc/ghi file {file_path}: {e}")

  print(f"\nHoàn tất! Đã xóa dòng .source trong tổng số {count} file smali.")


if __name__ == "__main__":
  target_dir = input("Nhập đường dẫn thư mục chứa mã nguồn smali: ").strip()
  # Xóa dấu nháy kép nếu người dùng lỡ copy path dạng "C:\path"
  target_dir = target_dir.strip('"').strip("'")

  if os.path.isdir(target_dir):
    print("Đang tiến hành quét và xóa...")
    remove_source_directives(target_dir)
  else:
    print("Đường dẫn thư mục không hợp lệ hoặc không tồn tại!")

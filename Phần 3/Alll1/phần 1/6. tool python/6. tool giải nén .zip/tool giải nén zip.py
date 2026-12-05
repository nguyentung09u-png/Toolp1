import zipfile, sys, os, time, shutil

def extract_zip(zip_path, dest_dir):
    zip_name = os.path.basename(zip_path)
    bad_files = []
    print(f"\n>>> Đang xử lý: {zip_name}")

    try:
        zf = zipfile.ZipFile(zip_path, 'r')
    except Exception as e:
        print(f"Lỗi không mở được file {zip_name}: {e}")
        return

    with zf:
        infos = zf.infolist()
        total_files = len(infos)
        total_bytes = sum(i.file_size for i in infos)
        extracted_bytes = 0
        start_time = time.time()
        last_update = 0

        for idx, info in enumerate(infos, 1):
            out_path = os.path.abspath(os.path.join(dest_dir, info.filename))
            if info.is_dir():
                os.makedirs(out_path, exist_ok=True)
                continue

            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            try:
                with zf.open(info) as src, open(out_path, "wb") as dst:
                    shutil.copyfileobj(src, dst, length=1024*1024)
            except zipfile.BadZipFile:
                bad_files.append(info.filename)
                if os.path.exists(out_path):
                    os.remove(out_path)
            extracted_bytes += info.file_size

            now = time.time()
            if now - last_update >= 0.2 or idx == total_files:
                elapsed = max(now - start_time, 0.01)
                speed = (extracted_bytes / (1024**2)) / elapsed
                pct = (extracted_bytes / total_bytes * 100) if total_bytes else 100
                short_name = os.path.basename(info.filename)[:20]
                sys.stdout.write(
                    f"\r\033[K[{pct:5.1f}%] {extracted_bytes/(1024**2):.0f}/{total_bytes/(1024**2):.0f} MB | "
                    f"{speed:.1f} MB/s | Lỗi: {len(bad_files)} | {short_name}"
                )
                sys.stdout.flush()
                last_update = now

    print(f"\nHoàn tất {zip_name} trong {time.time() - start_time:.1f}s! File hỏng: {len(bad_files)}")
    if bad_files:
        log_path = os.path.join(dest_dir, f"loi_{zip_name}.txt")
        with open(log_path, "w") as f:
            f.write("\n".join(bad_files))
        print(f"Danh sách file hỏng lưu tại: {log_path}")

def main():
    raw_input = sys.argv[1] if len(sys.argv) > 1 else input("Nhập đường dẫn thư mục (Enter = thư mục hiện tại): ")
    target = os.path.expanduser(raw_input.strip().strip('"').strip("'")) or "."

    if not os.path.exists(target):
        print("Đường dẫn không tồn tại:", target)
        sys.exit(1)

    if os.path.isfile(target):
        if target.lower().endswith(".zip"):
            extract_zip(target, os.path.dirname(os.path.abspath(target)))
        else:
            print("File được chọn không phải định dạng .zip")
        return

    zips = sorted([
        os.path.join(target, f) for f in os.listdir(target)
        if f.lower().endswith(".zip") and os.path.isfile(os.path.join(target, f))
    ])

    if not zips:
        print("Không tìm thấy file .zip nào trong:", os.path.abspath(target))
        return

    if len(zips) == 1:
        extract_zip(zips[0], target)
    else:
        print(f"\nTìm thấy {len(zips)} file .zip trong thư mục:")
        print("  [0] Giải nén TẤT CẢ")
        for i, z in enumerate(zips, 1):
            size_mb = os.path.getsize(z) / (1024**2)
            print(f"  [{i}] {os.path.basename(z)} ({size_mb:.1f} MB)")

        choice = input("\nChọn số (mặc định 0): ").strip()
        if choice == "" or choice == "0":
            for z in zips:
                extract_zip(z, target)
        elif choice.isdigit() and 1 <= int(choice) <= len(zips):
            extract_zip(zips[int(choice) - 1], target)
        else:
            print("Lựa chọn không hợp lệ.")

if __name__ == "__main__":
    main()

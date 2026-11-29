#!/usr/bin/env python3
import os
import sys
import subprocess
import shutil
import tempfile

def build_all_smali_to_dex(smali_dir, output_dex, smali_jar="smali.jar"):
    """
    Build tất cả file .smali trong thư mục thành 1 file .dex
    
    Args:
        smali_dir: Đường dẫn thư mục chứa các file .smali
        output_dex: Đường dẫn file .dex đầu ra
        smali_jar: Đường dẫn tới smali.jar
    """
    
    # Kiểm tra thư mục tồn tại
    if not os.path.exists(smali_dir):
        print(f"[!] Thư mục {smali_dir} không tồn tại!")
        return False
    
    # Kiểm tra smali.jar
    if not os.path.exists(smali_jar):
        # Thử tìm trong thư mục hiện tại
        smali_jar = os.path.join(os.getcwd(), "smali.jar")
        if not os.path.exists(smali_jar):
            print(f"[!] Không tìm thấy smali.jar!")
            print(f"    Đặt smali.jar cùng thư mục với script hoặc chỉ định đường dẫn.")
            return False
    
    # Tạo thư mục tạm để chứa tất cả smali
    temp_dir = tempfile.mkdtemp(prefix="smali_build_")
    
    try:
        # Đếm số file .smali
        smali_files = []
        for root, dirs, files in os.walk(smali_dir):
            for file in files:
                if file.endswith(".smali"):
                    smali_files.append(os.path.join(root, file))
        
        if not smali_files:
            print(f"[!] Không tìm thấy file .smali nào trong {smali_dir}")
            return False
        
        print(f"[*] Tìm thấy {len(smali_files)} file .smali")
        
        # Copy tất cả smali vào thư mục tạm
        print(f"[*] Đang copy file vào thư mục tạm...")
        for smali_file in smali_files:
            # Giữ cấu trúc thư mục
            rel_path = os.path.relpath(smali_file, smali_dir)
            dest_path = os.path.join(temp_dir, rel_path)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(smali_file, dest_path)
        
        # Build dex
        print(f"[*] Đang build {len(smali_files)} file smali thành 1 dex...")
        
        cmd = ["java", "-jar", smali_jar, "assemble", temp_dir, "-o", output_dex]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            # Kiểm tra file output
            if os.path.exists(output_dex):
                size = os.path.getsize(output_dex)
                print(f"[+] Build thành công!")
                print(f"    Output: {output_dex}")
                print(f"    Size: {size:,} bytes")
                return True
            else:
                print(f"[!] Build thất bại - Không tạo được file output")
                return False
        else:
            print(f"[!] Build thất bại!")
            print(f"    Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[!] Lỗi: {e}")
        return False
    finally:
        # Dọn dẹp
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"[*] Đã dọn dẹp thư mục tạm")

def main():
    print("=== SMALI TO DEX BUILDER ===\n")
    
    if len(sys.argv) < 2:
        smali_dir = input("Nhập đường dẫn thư mục chứa file .smali: ").strip()
    else:
        smali_dir = sys.argv[1]
    
    # Tự động đặt tên output
    default_output = os.path.join(os.getcwd(), "output.dex")
    output_dex = input(f"Nhập đường dẫn file .dex output (Enter để dùng: {default_output}): ").strip()
    if not output_dex:
        output_dex = default_output
    
    # Tự động tìm smali.jar
    smali_jar = os.path.join(os.getcwd(), "smali.jar")
    if not os.path.exists(smali_jar):
        smali_jar_input = input("Nhập đường dẫn tới smali.jar: ").strip()
        if smali_jar_input:
            smali_jar = smali_jar_input
    
    print(f"\n[*] Smali dir: {smali_dir}")
    print(f"[*] Output: {output_dex}")
    print(f"[*] Smali jar: {smali_jar}")
    print()
    
    # Build
    success = build_all_smali_to_dex(smali_dir, output_dex, smali_jar)
    
    if success:
        print("\n[✓] Hoàn thành!")
    else:
        print("\n[✗] Thất bại!")
        sys.exit(1)

if __name__ == "__main__":
    main()
import os
import re
import random
import string
from pathlib import Path

class SmaliStringFaker:
    def __init__(self, num_methods: int = 10, num_strings_per_method: int = 10):
        self.const_string_pattern = r'const-string\s+(v\d+),\s*"([^"]*)"'
        self.num_methods = num_methods
        self.num_strings_per_method = num_strings_per_method
        self.used_names = set()  # Để tránh trùng tên method
        
    def generate_random_method_name(self) -> str:
        """Tạo tên method ngẫu nhiên đa dạng, độ dài 50 ký tự"""
        while True:
            # Chọn ngẫu nhiên kiểu tên
            name_type = random.randint(1, 5)
            
            if name_type == 1:
                # Kiểu: bắt đầu bằng chữ cái, xen kẽ chữ và số
                prefix = random.choice(string.ascii_lowercase)
                chars = string.ascii_lowercase + string.digits
                body = ''.join(random.choice(chars) for _ in range(49))
                name = prefix + body
                
            elif name_type == 2:
                # Kiểu: bắt đầu bằng số, xen kẽ số và chữ
                prefix = random.choice(string.digits)
                chars = string.ascii_lowercase + string.digits
                body = ''.join(random.choice(chars) for _ in range(49))
                name = prefix + body
                
            elif name_type == 3:
                # Kiểu: a12oeodjej... (chữ-số-số-chữ...)
                name = ''
                for i in range(50):
                    if i % 3 == 0:
                        name += random.choice(string.ascii_lowercase)
                    else:
                        name += random.choice(string.digits)
                        
            elif name_type == 4:
                # Kiểu: toàn chữ cái thường
                name = ''.join(random.choice(string.ascii_lowercase) for _ in range(50))
                
            else:
                # Kiểu: chữ cái + số ngẫu nhiên hoàn toàn
                chars = string.ascii_lowercase + string.digits
                name = ''.join(random.choice(chars) for _ in range(50))
            
            # Đảm bảo không trùng lặp
            if name not in self.used_names:
                self.used_names.add(name)
                return name
    
    def create_fake_method(self, string_value: str) -> str:
        """Tạo một method fake chứa num_strings_per_method const-string giống nhau"""
        method_name = self.generate_random_method_name()
        
        # Tạo danh sách các thanh ghi ngẫu nhiên không trùng lặp
        registers = []
        available_regs = list(range(10))
        random.shuffle(available_regs)
        
        for i in range(self.num_strings_per_method):
            registers.append(f"v{available_regs[i]}")
        
        # Tạo method
        method_lines = []
        method_lines.append(f".method private {method_name}()V")
        method_lines.append(f"    .registers {self.num_strings_per_method}")
        method_lines.append("    .prologue")
        
        # Thêm các const-string
        for reg in registers:
            method_lines.append(f'    const-string {reg}, "{string_value}"')
        
        # Thêm code giả
        method_lines.append("    const/4 v0, 0x0")
        method_lines.append("    nop")
        method_lines.append("    return-void")
        method_lines.append(".end method")
        
        return "\n".join(method_lines)
    
    def extract_strings_from_smali(self, smali_content: str) -> set:
        """Trích xuất tất cả const-string unique"""
        matches = re.findall(self.const_string_pattern, smali_content)
        unique_strings = set()
        
        for register, string_value in matches:
            unique_strings.add(string_value)
        
        return unique_strings
    
    def process_smali_file(self, file_path: str) -> bool:
        """Xử lý một file .smali"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Reset used names cho mỗi file
            self.used_names = set()
            
            # Trích xuất các chuỗi unique
            unique_strings = self.extract_strings_from_smali(content)
            
            if not unique_strings:
                print(f"  [KHÔNG CÓ CHUỖI] Không tìm thấy const-string trong: {os.path.basename(file_path)}")
                return False
            
            # Tạo các method fake mới
            fake_methods = []
            total_methods = 0
            
            print(f"  Đang tạo method fake cho {len(unique_strings)} chuỗi...")
            
            for string_value in unique_strings:
                # Tạo num_methods method cho mỗi chuỗi
                for i in range(self.num_methods):
                    fake_method = self.create_fake_method(string_value)
                    fake_methods.append(fake_method)
                    total_methods += 1
                    
                    # Hiển thị tiến độ mỗi 5 method
                    if (i + 1) % 5 == 0:
                        print(f"    Chuỗi \"{string_value[:30]}{'...' if len(string_value) > 30 else ''}\": {i + 1}/{self.num_methods} methods")
            
            # Thêm separator và các method fake vào cuối file
            separator = f"""

# ===================================================
# PHẦN METHOD FAKE ĐƯỢC TỰ ĐỘNG THÊM VÀO
# Tổng: {total_methods} methods, mỗi method {self.num_strings_per_method} strings
# Tên method: ngẫu nhiên đa dạng (chữ + số, độ dài 50)
# ===================================================

"""
            
            modified_content = content.rstrip() + separator + "\n\n".join(fake_methods) + "\n"
            
            # Ghi file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(modified_content)
            
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            print(f"  [THÀNH CÔNG] {os.path.basename(file_path)}")
            print(f"    Chuỗi unique: {len(unique_strings)}")
            print(f"    Tổng methods tạo: {total_methods}")
            print(f"    Mỗi method: {self.num_strings_per_method} const-strings")
            print(f"    Kích thước file: {file_size:.2f} MB")
            
            # Hiển thị vài tên method mẫu
            sample_names = [m.split('\n')[0].replace('.method private ', '').replace('()V', '') for m in fake_methods[:3]]
            print(f"    Tên method mẫu:")
            for name in sample_names:
                print(f"      • {name}")
            
            return True
            
        except Exception as e:
            print(f"  [LỖI] Không thể xử lý {os.path.basename(file_path)}: {str(e)}")
            return False
    
    def process_directory(self, directory_path: str):
        """Xử lý tất cả file .smali trong thư mục"""
        smali_files = list(Path(directory_path).rglob("*.smali"))
        
        if not smali_files:
            print(f"Không tìm thấy file .smali nào trong: {directory_path}")
            return
        
        print(f"\nĐã tìm thấy {len(smali_files)} file .smali")
        print(f"Cấu hình: {self.num_methods} methods/chuỗi, {self.num_strings_per_method} strings/method")
        print(f"Tên method: ngẫu nhiên đa dạng, độ dài 50 ký tự")
        print("="*60)
        
        processed_count = 0
        
        for idx, smali_file in enumerate(smali_files, 1):
            print(f"\n[{idx}/{len(smali_files)}] Đang xử lý: {smali_file}")
            result = self.process_smali_file(str(smali_file))
            if result:
                processed_count += 1
        
        print("\n" + "="*60)
        print(f"✅ HOÀN THÀNH! Đã xử lý thành công {processed_count}/{len(smali_files)} file")

def main():
    print("="*60)
    print("SMALI STRING FAKER - 10 METHODS MỖI CHUỖI")
    print("TÊN METHOD NGẪU NHIÊN ĐA DẠNG - ĐỘ DÀI 50")
    print("="*60)
    print("\nCấu hình mặc định:")
    print("  • 10 methods cho mỗi chuỗi")
    print("  • 10 const-strings trong mỗi method")
    print("  • Tên method: chữ + số ngẫu nhiên, 50 ký tự")
    print("  • Các kiểu tên: a12oeodjej..., b2299eieis..., ceo3ojrjdnd..., 1isksjejsn..., 2kdjdnndnen...")
    
    directory_path = input("\nNhập đường dẫn đến thư mục chứa file .smali: ").strip()
    
    if not os.path.exists(directory_path):
        print("❌ Đường dẫn không tồn tại!")
        return
    
    print("\nBắt đầu xử lý...")
    
    faker = SmaliStringFaker(num_methods=10, num_strings_per_method=10)
    faker.process_directory(directory_path)
    
    print("\n✨ Đã hoàn thành! Kiểm tra các file .smali của bạn.")

if __name__ == "__main__":
    main()
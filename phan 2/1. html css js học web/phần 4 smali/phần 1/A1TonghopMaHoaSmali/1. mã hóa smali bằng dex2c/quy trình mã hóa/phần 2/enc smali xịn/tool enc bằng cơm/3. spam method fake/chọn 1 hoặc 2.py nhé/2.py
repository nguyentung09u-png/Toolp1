import os
import re
import random
import string

def generate_random_method_name(base_name, target_length=100):
    """Tạo tên method fake dài 100 ký tự"""
    valid_chars = string.ascii_letters + string.digits
    if len(base_name) >= target_length:
        return base_name[:target_length]
    random_part_length = target_length - len(base_name)
    random_part = ''.join(random.choice(valid_chars) for _ in range(random_part_length))
    return base_name + random_part

def generate_thai_150():
    """Tạo chuỗi 150 ký tự tiếng Thái - chửi và hù dọa"""
    words = ["ไอ้เวร", "ระวัง", "ตาย", "โง่", "เลว", "ขโมย", "แฮก", "ไวรัส", "ระเบิด",
             "ขู่", "กลัว", "เลวทราม", "ระวังตัว", "ไอ้โง่", "ไอ้เลว", "อย่ามายุ่ง",
             "ฉิบหาย", "เวรกรรม", "สาปแช่ง", "พังพินาศ", "หายนะ", "มึง", "กู",
             "ระยำ", "ชั่วช้า", "เลวร้าย", "อัปมงคล", "ซวย", "บรรลัย", "วายวอด"]
    result = ""
    while len(result) < 150:
        result += random.choice(words)
        if len(result) < 150 and random.random() < 0.3:
            result += " "
    return result[:150]

def generate_chinese_150():
    """Tạo chuỗi 150 ký tự tiếng Trung - chửi và hù dọa"""
    words = ["笨蛋", "去死", "小心", "小偷", "黑客", "病毒", "炸弹", "威胁", "害怕",
             "坏蛋", "滚蛋", "无耻", "混蛋", "去死吧", "你完了", "别惹我",
             "白痴", "愚蠢", "垃圾", "废物", "该死", "不得好死", "天打雷劈",
             "死无葬身", "断子绝孙", "倒霉", "诅咒", "毁灭", "灾难", "报应"]
    result = ""
    while len(result) < 150:
        result += random.choice(words)
        if len(result) < 150 and random.random() < 0.3:
            result += " "
    return result[:150]

def generate_korean_150():
    """Tạo chuỗi 150 ký tự tiếng Hàn - chửi và hù dọa"""
    words = ["바보", "죽어", "조심해", "도둑", "해커", "바이러스", "폭탄", "협박", "무서워",
             "나쁜놈", "꺼져", "뻔뻔한", "쓰레기", "죽어버려", "끝났어", "건드리지마",
             "멍청이", "한심한", "쓰레기같은", "재수없는", "저주", "파멸", "재앙",
             "벌받을", "지옥에나가", "개자식", "나쁜자식", "망할", "불행", "저주받은"]
    result = ""
    while len(result) < 150:
        result += random.choice(words)
        if len(result) < 150 and random.random() < 0.3:
            result += " "
    return result[:150]

def generate_vietnamese_150():
    """Tạo chuỗi 150 ký tự tiếng Việt - thả thính ngọt ngào"""
    words = ["bé iu nè", "anh yêu bé", "bé là cả thế giới của anh", "anh nhớ bé quá",
             "bé ngủ chưa", "bé ăn cơm chưa", "bé ơi anh thương bé", "bé là ánh nắng của anh",
             "bé là người anh yêu nhất", "anh chỉ yêu mình bé thôi", "bé đẹp nhất quả đất",
             "bé là công chúa của anh", "bé là hoàng tử của anh", "anh muốn nắm tay bé",
             "anh muốn ôm bé", "anh muốn hôn bé", "bé có yêu anh không", "anh yêu bé nhiều lắm",
             "bé là duy nhất", "bé là tất cả của anh", "bé ơi đừng giận anh nha",
             "bé cười xinh lắm", "bé là mặt trời của đời anh", "anh không thể sống thiếu bé",
             "bé là lẽ sống của anh", "bé là ngôi sao sáng nhất", "bé là đóa hoa đẹp nhất",
             "bé có biết anh thương bé nhiều không", "bé là thiên thần của anh",
             "anh chỉ cần bé thôi", "bé là giấc mơ của anh", "bé là tình yêu của đời anh",
             "bé ơi anh yêu bé", "bé là hạnh phúc của anh", "bé là lý do anh tồn tại"]
    result = ""
    while len(result) < 150:
        result += random.choice(words)
        if len(result) < 150 and random.random() < 0.3:
            result += " "
    return result[:150]

def extract_methods(smali_content):
    """Extract method info - hỗ trợ $, bỏ qua abstract, native, constructor"""
    methods = []
    
    method_pattern = re.compile(
        r'\.method\s+'
        r'((?:(?:public|private|protected|static|final|synthetic|abstract|'
        r'varargs|strictfp|constructor|declared-synchronized|synchronized|'
        r'bridge|native|miranda)\s+)*)'
        r'([\w$][\w$]*)\s*'
        r'\(([^)]*)\)'
        r'([\w$\[\];/]+)'
    )
    
    for match in method_pattern.finditer(smali_content):
        modifiers_str = match.group(1)
        method_name = match.group(2)
        params = match.group(3)
        return_type = match.group(4)
        
        # Bỏ qua constructor và static initializer
        if method_name in ['<init>', '<clinit>']:
            continue
        
        # Bỏ qua abstract methods
        if 'abstract' in modifiers_str.split():
            continue
        
        # Bỏ qua native methods
        if 'native' in modifiers_str.split():
            continue
        
        # Đếm tham số
        if params.strip() == '':
            param_count = 0
        else:
            param_list = [p.strip() for p in params.split(',') if p.strip()]
            param_count = len(param_list)
        
        methods.append({
            'name': method_name,
            'params': f"({params})",
            'return': return_type,
            'modifiers': modifiers_str.strip(),
            'param_count': param_count
        })
    
    return methods

def generate_fake_methods(method_info, fake_count):
    """Generate fake methods với 8 const-string"""
    fake_methods = []
    
    method_name = method_info['name']
    params = method_info['params']
    return_type = method_info['return']
    modifiers = method_info['modifiers']
    param_count = method_info['param_count']
    
    first_char = method_name[0]
    full_name = method_name
    
    is_static = 'static' in modifiers.split()
    const_string_count = 8
    
    if return_type == 'V':
        if is_static:
            registers_needed = param_count + const_string_count
        else:
            registers_needed = param_count + 1 + const_string_count
        
        if registers_needed < const_string_count:
            registers_needed = const_string_count
        
        modifier_str = modifiers if modifiers else ''
        
        first_half = fake_count // 2
        second_half = fake_count - first_half
        
        for _ in range(first_half):
            fake_name = generate_random_method_name(first_char, 100)
            const_lines = ""
            const_strings = []
            
            const_strings.append(generate_thai_150())
            const_strings.append(generate_thai_150())
            const_strings.append(generate_chinese_150())
            const_strings.append(generate_chinese_150())
            const_strings.append(generate_korean_150())
            const_strings.append(generate_korean_150())
            const_strings.append(generate_vietnamese_150())
            const_strings.append(generate_vietnamese_150())
            
            random.shuffle(const_strings)
            
            for j in range(const_string_count):
                const_lines += f"    const-string v{j}, \"{const_strings[j]}\"\n"
            
            if modifier_str:
                fake_method = f""".method {modifier_str} {fake_name}{params}{return_type}
    .registers {registers_needed}

{const_lines}
    return-void
.end method"""
            else:
                fake_method = f""".method {fake_name}{params}{return_type}
    .registers {registers_needed}

{const_lines}
    return-void
.end method"""
            
            fake_methods.append(fake_method)
        
        for _ in range(second_half):
            fake_name = generate_random_method_name(full_name, 100)
            const_lines = ""
            const_strings = []
            
            const_strings.append(generate_thai_150())
            const_strings.append(generate_thai_150())
            const_strings.append(generate_chinese_150())
            const_strings.append(generate_chinese_150())
            const_strings.append(generate_korean_150())
            const_strings.append(generate_korean_150())
            const_strings.append(generate_vietnamese_150())
            const_strings.append(generate_vietnamese_150())
            
            random.shuffle(const_strings)
            
            for j in range(const_string_count):
                const_lines += f"    const-string v{j}, \"{const_strings[j]}\"\n"
            
            if modifier_str:
                fake_method = f""".method {modifier_str} {fake_name}{params}{return_type}
    .registers {registers_needed}

{const_lines}
    return-void
.end method"""
            else:
                fake_method = f""".method {fake_name}{params}{return_type}
    .registers {registers_needed}

{const_lines}
    return-void
.end method"""
            
            fake_methods.append(fake_method)
    
    return fake_methods

def process_smali_file(file_path, fake_count):
    """Process a single smali file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = content.rstrip()
        while content.endswith('.'):
            content = content[:-1]
            content = content.rstrip()
        
        methods = extract_methods(content)
        
        if not methods:
            print(f"  No methods found in {file_path}")
            return
        
        fake_methods_section = []
        for method_info in methods:
            fake_methods_section.extend(generate_fake_methods(method_info, fake_count))
        
        if not content.endswith('\n'):
            content += '\n'
        
        modified_content = content + '\n# ============ FAKE METHODS (Auto-generated) ============\n\n' + '\n\n'.join(fake_methods_section) + '\n'
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        
        total_fake = len(methods) * fake_count
        print(f"✓ Processed: {file_path}")
        print(f"  - Methods found: {len(methods)}")
        print(f"  - Fake methods generated: {total_fake}")
        for method_info in methods:
            modifiers = method_info['modifiers'] if method_info['modifiers'] else "package-private"
            print(f"    + {modifiers} {method_info['name']} -> {fake_count} fake methods")
            
    except Exception as e:
        print(f"✗ Error processing {file_path}: {str(e)}")

def process_smali_directories(input_paths, fake_count):
    """Process smali files - hỗ trợ smali* directories"""
    total_files = 0
    total_methods = 0
    total_fake_methods = 0
    
    for path in input_paths:
        if os.path.isfile(path) and path.endswith('.smali'):
            print(f"\nProcessing single file: {path}")
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            methods = extract_methods(content)
            if methods:
                process_smali_file(path, fake_count)
                total_files += 1
                total_methods += len(methods)
                total_fake_methods += len(methods) * fake_count
        
        elif os.path.isdir(path):
            print(f"\nProcessing directory: {path}")
            
            # Hỗ trợ tìm tất cả thư mục smali* (smali, smali_classes2, smali_classes3...)
            smali_dirs = [path]
            for root, dirs, files in os.walk(path):
                for d in dirs:
                    if d.startswith('smali'):
                        smali_dirs.append(os.path.join(root, d))
            
            # Xử lý từng thư mục smali*
            for smali_dir in smali_dirs:
                for root, dirs, files in os.walk(smali_dir):
                    for file in files:
                        if file.endswith('.smali'):
                            file_path = os.path.join(root, file)
                            print(f"\nProcessing: {file_path}")
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            methods = extract_methods(content)
                            if methods:
                                process_smali_file(file_path, fake_count)
                                total_files += 1
                                total_methods += len(methods)
                                total_fake_methods += len(methods) * fake_count
        else:
            print(f"✗ Invalid path: {path}")
    
    print(f"\n{'='*50}")
    print(f"SUMMARY:")
    print(f"  - Total files processed: {total_files}")
    print(f"  - Total methods found: {total_methods}")
    print(f"  - Total fake methods generated: {total_fake_methods}")
    print(f"{'='*50}")

def main():
    print("Smali Fake Method Generator - v6 FINAL")
    print("=" * 60)
    print("CHỈ FAKE METHOD - KHÔNG FAKE FIELD")
    print("Bỏ qua: <init>, <clinit>, abstract, native")
    print("Hỗ trợ method names có $ (synthetic, access$)")
    print("Hỗ trợ smali* directories (smali, smali_classes2...)")
    print("Tên method fake dài 100 ký tự random")
    print("Mỗi method có 8 const-string 150 ký tự:")
    print("  2 Thái chửi, 2 Trung chửi, 2 Hàn chửi, 2 Việt thả thính")
    print("Giữ nguyên modifiers, thêm return-void")
    print("=" * 60)
    
    while True:
        try:
            fake_count = int(input("Nhập số lần fake cho mỗi method (ví dụ: 10): "))
            if fake_count <= 0:
                print("Số lần fake phải lớn hơn 0.")
                continue
            break
        except ValueError:
            print("Vui lòng nhập số nguyên hợp lệ.")
    
    paths_input = input("Nhập đường dẫn đến thư mục/file .smali (phân cách bằng dấu phẩy): ")
    paths = [p.strip() for p in paths_input.split(',') if p.strip()]
    
    if not paths:
        print("✗ Không có đường dẫn nào được nhập!")
        return
    
    print(f"\nĐang xử lý {len(paths)} đường dẫn...")
    print(f"Số lần fake mỗi method: {fake_count}")
    process_smali_directories(paths, fake_count)
    
    print("\nHoàn thành!")

if __name__ == "__main__":
    main()
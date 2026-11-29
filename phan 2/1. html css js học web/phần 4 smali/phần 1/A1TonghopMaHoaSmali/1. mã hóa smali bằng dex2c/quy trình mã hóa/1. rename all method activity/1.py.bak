import os
import re
import random

EXCLUDED_NAMES = {
    # Lifecycle methods
    "onCreate", "onStart", "onResume", "onPause", "onStop", "onDestroy", 
    "onRestart", "onSaveInstanceState", "onRestoreInstanceState", 
    "onActivityResult", "onRequestPermissionsResult",

    # Constructor & Initialization
    "<init>", "<clinit>", "initialize", "initializeLogic", "init", "setup", "configure",

    # System callbacks
    "onAttachedToWindow", "onDetachedFromWindow", "onWindowFocusChanged",
    "onKeyDown", "onKeyUp", "onTouchEvent", "onCreateOptionsMenu", 
    "onOptionsItemSelected", "onBackPressed",

    # Framework overrides
    "onClick", "onTextChanged", "beforeTextChanged", "afterTextChanged",
    "onItemClick", "onItemLongClick", "onPageSelected", "onPageScrolled",
    "onCheckedChanged", "onProgressChanged", "onStartTrackingTouch", "onStopTrackingTouch",

    # Object methods
    "toString", "equals", "hashCode", "clone", "finalize"
}

EXCLUDED_FLAGS = {'protected', 'native', 'abstract', 'synthetic', 'bridge'}

# Danh sách 3000+ ký tự Trung Quốc thông dụng
CHINESE_CHARS = (
    "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞"
)

def generate_random_chinese_name(length=100):
    """Tạo tên method random bằng ký tự Trung Quốc"""
    return ''.join(random.choices(CHINESE_CHARS, k=length))

def scan_smali_files(dir_path):
    smali_files = []
    for root, _, files in os.walk(dir_path):
        for file in files:
            if file.endswith('.smali'):
                smali_files.append(os.path.join(root, file))
    return smali_files

def get_class_name(content):
    match = re.search(r'^\.class\s+.*?(L[^\s;]+;)', content, re.MULTILINE)
    return match.group(1) if match else None

def collect_methods_from_file(file_path):
    method_pattern = re.compile(
        r'^\.method\s+(?P<flags>[^\n]*?)\s+(?P<name>[^\(\s]+)(?P<sig>\([^\)]*\)\S+)', 
        re.MULTILINE
    )
    methods = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return []

    class_name = get_class_name(content)
    if not class_name:
        return []

    for match in method_pattern.finditer(content):
        flags = set(match.group('flags').split())
        name = match.group('name')
        sig = match.group('sig')

        if name in EXCLUDED_NAMES or flags.intersection(EXCLUDED_FLAGS):
            continue

        methods.append({
            'class_name': class_name,
            'method_name': name,
            'signature': sig,
            'file_path': file_path
        })

    return methods

def process_renaming(all_smali_files, selected_methods):
    print("\n" + "=" * 60)
    print("BẮT ĐẦU KIỂM TRA VÀ ĐỔI TÊN")
    print("=" * 60)

    for item in selected_methods:
        target_class = item['class_name']
        old_name = item['method_name']
        sig = item['signature']
        decl_file = item['file_path']
        
        new_name = generate_random_chinese_name(length=100)
        
        print(f"\n[+] Đang xử lý: {target_class}->{old_name}{sig}")
        print(f"    Tên mới (100 ký tự Trung Quốc): {new_name[:20]}...{new_name[-20:]}")

        invoke_pattern = rf'{re.escape(target_class)}->{re.escape(old_name)}{re.escape(sig)}'
        
        external_invokes = []
        for file_path in all_smali_files:
            if file_path == decl_file:
                continue
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                if re.search(invoke_pattern, content):
                    external_invokes.append(file_path)
            except Exception:
                pass

        if external_invokes:
            print(f"    [!] Tìm thấy {len(external_invokes)} file Smali khác (Inner Class/Class khác) gọi method này:")
            for ext_file in external_invokes:
                print(f"        -> {os.path.basename(ext_file)}")
        else:
            print("    [i] Không có lời gọi invoke nào từ file Smali khác. Chỉ đổi tại file gốc và các ref nội bộ.")

        updated_count = 0
        for file_path in all_smali_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                current_class = get_class_name(content)
                modified = False

                # 1. Đổi tên khai báo .method
                if current_class == target_class:
                    decl_regex = rf'(\.method\s+[^\n]*?\s+){re.escape(old_name)}(?={re.escape(sig)})'
                    new_content, count = re.subn(decl_regex, rf'\g<1>{new_name}', content)
                    if count > 0:
                        content = new_content
                        modified = True

                # 2. Đổi tên tất cả lời gọi invoke-* trên toàn thư mục
                call_regex = rf'({re.escape(target_class)}->){re.escape(old_name)}(?={re.escape(sig)})'
                new_content, count = re.subn(call_regex, rf'\g<1>{new_name}', content)
                if count > 0:
                    content = new_content
                    modified = True

                if modified:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    updated_count += 1

            except Exception as e:
                print(f"    [-] Lỗi file {file_path}: {e}")

        print(f"    [✔] Đã đổi tên thành công trong {updated_count} file Smali.")

def main():
    dir_path = input("Nhập đường dẫn thư mục chứa các file .smali: ").strip('"').strip()
    if not os.path.exists(dir_path):
        print("[-] Thư mục không tồn tại!")
        return

    all_smali_files = scan_smali_files(dir_path)
    if not all_smali_files:
        print("[-] Không tìm thấy file .smali nào trong thư mục!")
        return

    # Bỏ qua các file Inner Class ($) khi hiển thị danh sách chọn file
    main_smali_files = [f for f in all_smali_files if '$' not in os.path.basename(f)]

    if not main_smali_files:
        print("[-] Không tìm thấy Class chính nào!")
        return

    print(f"\n--- DANH SÁCH FILE SMALI CHÍNH ({len(main_smali_files)} file) ---")
    file_info_list = []
    for idx, fpath in enumerate(main_smali_files, 1):
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                cname = get_class_name(f.read()) or "Unknown"
        except Exception:
            cname = "Unknown"
        filename = os.path.basename(fpath)
        file_info_list.append((fpath, filename, cname))
        print(f"[{idx}] {filename}  ({cname})")

    file_choice = input("\nNhập số thứ tự HOẶC tên file/class (Ví dụ: 1, 2, 3 hoặc MainActivity.smali,LoginActivity.smali): ").strip()
    
    selected_files = []
    
    # Tách input thành danh sách các lựa chọn
    choices = [choice.strip() for choice in file_choice.split(',') if choice.strip()]
    
    for choice in choices:
        if choice.isdigit():
            file_idx = int(choice) - 1
            if 0 <= file_idx < len(file_info_list):
                selected_files.append(file_info_list[file_idx])
            else:
                print(f"[-] Số thứ tự {choice} vượt quá phạm vi!")
                return
        else:
            query = choice.lower()
            matches = [
                item for item in file_info_list 
                if query in item[1].lower() or query in item[2].lower()
            ]
            
            if len(matches) == 1:
                selected_files.append(matches[0])
            elif len(matches) > 1:
                print(f"\n[!] Tìm thấy {len(matches)} file phù hợp với từ khóa '{choice}':")
                for idx, item in enumerate(matches, 1):
                    print(f"[{idx}] {item[1]}  ({item[2]})")
                sub_choice = input("\nNhập số thứ tự trong danh sách vừa tìm được: ").strip()
                if sub_choice.isdigit() and 1 <= int(sub_choice) <= len(matches):
                    selected_files.append(matches[int(sub_choice) - 1])
                else:
                    print("[-] Lựa chọn không hợp lệ!")
                    return
            else:
                print(f"[-] Không tìm thấy file Smali nào trùng khớp với từ khóa '{choice}'!")
                return
    
    if not selected_files:
        print("[-] Không có file nào được chọn!")
        return
    
    print(f"\n[+] Đã chọn {len(selected_files)} file:")
    for fpath, fname, cname in selected_files:
        print(f"    - {fname} ({cname})")
    
    # Thu thập tất cả methods từ các file đã chọn
    all_methods = []
    for fpath, fname, cname in selected_files:
        methods = collect_methods_from_file(fpath)
        if methods:
            print(f"\n--- DANH SÁCH METHOD TRONG FILE {fname} ---")
            for idx, item in enumerate(methods, 1):
                print(f"[{len(all_methods) + idx}] {cname}->{item['method_name']}{item['signature']}")
            all_methods.extend(methods)
    
    if not all_methods:
        print("[!] Không tìm thấy method nào hợp lệ trong các file đã chọn để đổi tên.")
        return
    
    user_input = input("\nNhập số thứ tự method (ví dụ: 1, 3, 5) hoặc gõ 'all' để đổi tên tất cả: ").strip()
    
    selected_methods = []
    if user_input.lower() == 'all':
        selected_methods = all_methods
    else:
        try:
            indices = [int(x.strip()) - 1 for x in user_input.split(',') if x.strip().isdigit()]
            selected_methods = [all_methods[i] for i in indices if 0 <= i < len(all_methods)]
        except Exception:
            print("Lựa chọn không hợp lệ!")
            return
    
    if not selected_methods:
        print("Không có method nào được chọn.")
        return
    
    process_renaming(all_smali_files, selected_methods)
    print("\n[✔] HOÀN TẤT TOÀN BỘ QUÁ TRÌNH!")

if __name__ == "__main__":
    main()
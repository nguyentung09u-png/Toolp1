import os
import re
import shutil
import ast
import random
import string
import base64
import xml.etree.ElementTree as ET

def unescape_smali_string(s):
    try:
        return ast.literal_eval(f'"{s}"')
    except Exception:
        return s.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')

def escape_xml_string(s):
    return (s.replace('&', '&amp;')
             .replace('<', '&lt;')
             .replace('>', '&gt;')
             .replace('"', '&quot;')
             .replace("'", "\\'"))

def is_valid_target_string(val):
    if not val or not val.strip():
        return False
    if val.startswith("L") and val.endswith(";") and "/" in val:
        return False
    if val.startswith("android.") or val.startswith("java.") or val.startswith("com.android."):
        return False
    if val in ("string", "id", "layout", "drawable", "color", "style", "dimen", "attr", "anim", "array", "bool", "integer"):
        return False
    return True

def generate_random_identifier(length=8, uppercase_first=False):
    chars = string.ascii_lowercase + string.digits
    first_char = random.choice(string.ascii_uppercase if uppercase_first else string.ascii_lowercase)
    rest = ''.join(random.choices(chars, k=length - 1))
    return first_char + rest

def inject_random_helper_class(output_dir):
    pkg_levels = random.randint(2, 3)
    pkg_parts = [generate_random_identifier(random.randint(3, 6)) for _ in range(pkg_levels)]
    pkg_path = "/".join(pkg_parts)
    
    class_name = generate_random_identifier(random.randint(6, 10), uppercase_first=True)
    method_name = generate_random_identifier(random.randint(6, 10))
    
    helper_smali_type = f"L{pkg_path}/{class_name};"
    
    helper_dir = os.path.join(output_dir, "smali", *pkg_parts)
    os.makedirs(helper_dir, exist_ok=True)
    helper_file = os.path.join(helper_dir, f"{class_name}.smali")
    
    # Helper Smali thuần túy: Tích hợp ActivityThread Reflection + Android Base64 Decode
    helper_code = f"""
.class public {helper_smali_type}
.super Ljava/lang/Object;

.method public static {method_name}(Ljava/lang/String;)Ljava/lang/String;
    .registers 5

    :try_start_0
    const-string v0, "android.app.ActivityThread"
    invoke-static {{v0}}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;
    move-result-object v0

    const-string v1, "currentApplication"
    const/4 v2, 0x0
    new-array v3, v2, [Ljava/lang/Class;
    invoke-virtual {{v0, v1, v3}}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;
    move-result-object v0

    const/4 v1, 0x0
    new-array v2, v2, [Ljava/lang/Object;
    invoke-virtual {{v0, v1, v2}}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v0

    check-cast v0, Landroid/app/Application;

    if-nez v0, :cond_0

    return-object p0

    :cond_0
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v1

    invoke-virtual {{v0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v0

    const-string v2, "string"

    invoke-virtual {{v1, p0, v2, v0}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0

    if-nez v0, :cond_1

    return-object p0

    :cond_1
    invoke-virtual {{v1, v0}}, Landroid/content/res/Resources;->getString(I)Ljava/lang/String;
    move-result-object v0

    # Giải mã Base64 tự động trong Smali
    const/4 v1, 0x0
    invoke-static {{v0, v1}}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B
    move-result-object v1

    new-instance v0, Ljava/lang/String;

    const-string v2, "UTF-8"
    invoke-direct {{v0, v1, v2}}, Ljava/lang/String;-><init>([BLjava/lang/String;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {{:try_start_0 .. :try_end_0}} :catch_0

    return-object v0

    :catch_0
    return-object p0
.end method
"""
    with open(helper_file, "w", encoding="utf-8") as f:
        f.write(helper_code)
        
    print(f"[+] Đã tạo Helper Smali (Base64 + Reflection): {helper_smali_type}->{method_name}")
    return helper_smali_type, method_name, pkg_path

def process_android_project(input_dir):
    input_dir = os.path.abspath(input_dir)
    output_dir = os.path.join(input_dir, "output")
    
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    
    shutil.copytree(input_dir, output_dir, ignore=shutil.ignore_patterns("output"))
    
    # 1. Inject Helper Class ngẫu nhiên
    helper_smali_type, random_method_name, helper_pkg_path = inject_random_helper_class(output_dir)

    # 2. Tìm hoặc tạo strings.xml
    strings_xml_path = None
    res_dir = None
    for root, dirs, files in os.walk(output_dir):
        if os.path.basename(root) == "values":
            res_dir = root
        for file in files:
            if file == "strings.xml":
                strings_xml_path = os.path.join(root, file)
                break
        if strings_xml_path:
            break

    if not strings_xml_path:
        if not res_dir:
            res_dir = os.path.join(output_dir, "res", "values")
            os.makedirs(res_dir, exist_ok=True)
        strings_xml_path = os.path.join(res_dir, "strings.xml")
        with open(strings_xml_path, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n</resources>')

    existing_keys = set()
    existing_strings = {}
    
    try:
        tree = ET.parse(strings_xml_path)
        for elem in tree.getroot().findall('string'):
            name = elem.get('name')
            if name:
                existing_keys.add(name)
                if elem.text:
                    existing_strings[elem.text] = name
    except Exception:
        pass

    def generate_unique_key():
        alnum = string.ascii_lowercase + string.digits
        while True:
            first_char = random.choice(string.ascii_lowercase)
            rest_chars = ''.join(random.choices(alnum, k=15))
            key = first_char + rest_chars
            if key not in existing_keys:
                existing_keys.add(key)
                return key

    new_strings_to_add = []

    # 3. Quét và thay thế chuỗi trong file Smali
    for root, dirs, files in os.walk(output_dir):
        if helper_pkg_path in root.replace("\\", "/"):
            continue

        for file in files:
            if file.endswith(".smali"):
                smali_path = os.path.join(root, file)
                with open(smali_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                method_pattern = re.compile(r'(\.method[\s\S]*?\.end method)', re.MULTILINE)
                
                def replace_method(m_match):
                    method_body = m_match.group(1)
                    first_line = method_body.splitlines()[0] if method_body.splitlines() else ""
                    
                    if "<init>" in first_line or "<clinit>" in first_line or "native" in first_line or "abstract" in first_line:
                        return method_body

                    const_str_pattern = re.compile(r'const-string(?:/jumbo)?\s+([vp]\d+),\s*"((?:[^"\\]|\\.)*)"')
                    
                    def sub_const(match_obj):
                        target_reg = match_obj.group(1)
                        raw_str = match_obj.group(2)
                        decoded_str = unescape_smali_string(raw_str)
                        
                        if not is_valid_target_string(decoded_str):
                            return match_obj.group(0)
                        
                        # Mã hóa chuỗi sang Base64 trước khi lưu
                        encoded_bytes = decoded_str.encode('utf-8')
                        base64_encoded_str = base64.b64encode(encoded_bytes).decode('utf-8')
                        
                        if base64_encoded_str in existing_strings:
                            key = existing_strings[base64_encoded_str]
                        else:
                            key = generate_unique_key()
                            existing_strings[base64_encoded_str] = key
                            new_strings_to_add.append((key, base64_encoded_str))
                        
                        return f'''    const-string/jumbo {target_reg}, "{key}"
    invoke-static/range {{{target_reg} .. {target_reg}}}, {helper_smali_type}->{random_method_name}(Ljava/lang/String;)Ljava/lang/String;
    move-result-object {target_reg}'''

                    return const_str_pattern.sub(sub_const, method_body)

                updated_content = method_pattern.sub(replace_method, content)
                if updated_content != content:
                    with open(smali_path, "w", encoding="utf-8") as f:
                        f.write(updated_content)

    # 4. Ghi các chuỗi đã mã hóa Base64 vào strings.xml
    if strings_xml_path and os.path.exists(strings_xml_path) and new_strings_to_add:
        with open(strings_xml_path, "r", encoding="utf-8") as f:
            xml_content = f.read()
            
        if "</resources>" in xml_content:
            new_lines = []
            for key, val in new_strings_to_add:
                safe_val = escape_xml_string(val)
                if '%' in val:
                    new_lines.append(f'    <string name="{key}" formatted="false">{safe_val}</string>')
                else:
                    new_lines.append(f'    <string name="{key}">{safe_val}</string>')
            
            insertion = "\n".join(new_lines) + "\n"
            xml_content = xml_content.replace("</resources>", insertion + "</resources>")
            
            with open(strings_xml_path, "w", encoding="utf-8") as f:
                f.write(xml_content)
                
    print(f"[✔] Hoàn tất! Dự án đã được xử lý (Pure Smali + Base64). Thư mục đầu ra: {output_dir}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        process_android_project(sys.argv[1])
    else:
        print("Usage: python script.py <input_directory>")

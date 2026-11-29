import os
import re
import shutil
import ast
import random
import string
import base64
import xml.etree.ElementTree as ET

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


# ============================================================
# UTILITIES
# ============================================================

def unescape_smali_string(s):
    try:
        return ast.literal_eval(f'"{s}"')
    except Exception:
        return (s.replace('\\n', '\n')
                 .replace('\\t', '\t')
                 .replace('\\"', '"')
                 .replace('\\\\', '\\'))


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
    if (val.startswith("android.") or
            val.startswith("java.") or
            val.startswith("com.android.")):
        return False
    if val in ("string", "id", "layout", "drawable", "color", "style",
               "dimen", "attr", "anim", "array", "bool", "integer"):
        return False
    return True


def generate_random_identifier(length=8, uppercase_first=False):
    chars = string.ascii_lowercase + string.digits
    first_char = random.choice(
        string.ascii_uppercase if uppercase_first else string.ascii_lowercase
    )
    rest = ''.join(random.choices(chars, k=length - 1))
    return first_char + rest


def encrypt_aes_cbc_base64(plain_text, key_str, iv_str):
    key_bytes = key_str.encode('utf-8')
    iv_bytes = iv_str.encode('utf-8')
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
    padded_data = pad(plain_text.encode('utf-8'), AES.block_size)
    encrypted_bytes = cipher.encrypt(padded_data)
    return base64.b64encode(encrypted_bytes).decode('utf-8')


# ============================================================
# HELPER SMALI INJECTOR
# ============================================================

def inject_random_helper_class(output_dir, aes_key_str, aes_iv_str):
    pkg_levels = random.randint(2, 3)
    pkg_parts = [generate_random_identifier(random.randint(3, 6))
                 for _ in range(pkg_levels)]
    pkg_path = "/".join(pkg_parts)

    class_name = generate_random_identifier(random.randint(6, 10),
                                             uppercase_first=True)
    method_name = generate_random_identifier(random.randint(6, 10))

    helper_smali_type = f"L{pkg_path}/{class_name};"

    helper_dir = os.path.join(output_dir, "smali", *pkg_parts)
    os.makedirs(helper_dir, exist_ok=True)
    helper_file = os.path.join(helper_dir, f"{class_name}.smali")

    helper_code = f""".class public {helper_smali_type}
.super Ljava/lang/Object;

.method public static {method_name}(Ljava/lang/String;)Ljava/lang/String;
    .registers 8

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

    # 1. Base64 decode
    const/4 v1, 0x0
    invoke-static {{v0, v1}}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B
    move-result-object v0

    # 2. Key and IV bytes
    const-string v1, "UTF-8"
    const-string v2, "{aes_key_str}"
    invoke-virtual {{v2, v1}}, Ljava/lang/String;->getBytes(Ljava/lang/String;)[B
    move-result-object v2

    const-string v3, "{aes_iv_str}"
    invoke-virtual {{v3, v1}}, Ljava/lang/String;->getBytes(Ljava/lang/String;)[B
    move-result-object v3

    # 3. SecretKeySpec and IvParameterSpec
    new-instance v4, Ljavax/crypto/spec/SecretKeySpec;
    const-string v5, "AES"
    invoke-direct {{v4, v2, v5}}, Ljavax/crypto/spec/SecretKeySpec;-><init>([BLjava/lang/String;)V

    new-instance v2, Ljavax/crypto/spec/IvParameterSpec;
    invoke-direct {{v2, v3}}, Ljavax/crypto/spec/IvParameterSpec;-><init>([B)V

    # 4. Cipher init and decrypt
    const-string v3, "AES/CBC/PKCS5Padding"
    invoke-static {{v3}}, Ljavax/crypto/Cipher;->getInstance(Ljava/lang/String;)Ljavax/crypto/Cipher;
    move-result-object v3

    const/4 v5, 0x2
    invoke-virtual {{v3, v5, v4, v2}}, Ljavax/crypto/Cipher;->init(ILjava/security/Key;Ljava/security/spec/AlgorithmParameterSpec;)V

    invoke-virtual {{v3, v0}}, Ljavax/crypto/Cipher;->doFinal([B)[B
    move-result-object v0

    # 5. String result
    new-instance v2, Ljava/lang/String;
    invoke-direct {{v2, v0, v1}}, Ljava/lang/String;-><init>([BLjava/lang/String;)V
    return-object v2
    :try_end_0
    .catch Ljava/lang/Throwable; {{:try_start_0 .. :try_end_0}} :catch_0

    :catch_0
    return-object p0
.end method
"""
    with open(helper_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(helper_code)

    print(f"[+] Đã tạo Helper Smali: {helper_smali_type}->{method_name}")
    return helper_smali_type, method_name, pkg_path


# ============================================================
# REGISTER OVERFLOW AUTO-FIX
# ============================================================

def fix_register_overflow(output_dir):
    fixed_files = 0
    method_pattern = re.compile(r'(\.method[\s\S]*?\.end method)', re.MULTILINE)
    reg_decl_pattern = re.compile(r'\.(registers|locals)\s+(\d+)')
    vreg_pattern = re.compile(r'\bv(\d+)\b')
    preg_pattern = re.compile(r'\bp(\d+)\b')

    smali_root = os.path.join(output_dir, "smali")
    if not os.path.isdir(smali_root):
        print("[!] Không tìm thấy thư mục smali, bỏ qua auto-fix register")
        return 0

    for root, dirs, files in os.walk(smali_root):
        for file in files:
            if not file.endswith(".smali"):
                continue

            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception:
                continue

            file_changed = [False]

            def fix_method(m):
                body = m.group(1)
                decl = reg_decl_pattern.search(body)
                if not decl:
                    return body

                is_locals = (decl.group(1) == "locals")
                declared = int(decl.group(2))

                v_nums = [int(x) for x in vreg_pattern.findall(body)]
                p_nums = [int(x) for x in preg_pattern.findall(body)]

                max_v = max(v_nums) if v_nums else -1
                max_p = max(p_nums) if p_nums else -1

                if is_locals:
                    needed = max_v + 1
                    if needed > declared:
                        file_changed[0] = True
                        return reg_decl_pattern.sub(
                            f'.locals {needed}', body, count=1
                        )
                else:
                    params_count = max_p + 1 if max_p >= 0 else 0
                    needed = max_v + 1 + params_count
                    if needed > declared:
                        file_changed[0] = True
                        return reg_decl_pattern.sub(
                            f'.registers {needed}', body, count=1
                        )
                return body

            new_content = method_pattern.sub(fix_method, content)

            if file_changed[0] and new_content != content:
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_content)
                fixed_files += 1
                rel = os.path.relpath(path, output_dir)
                print(f"[🔧] Fixed registers: {rel}")

    if fixed_files:
        print(f"[🔧] Tổng file đã fix register overflow: {fixed_files}")
    else:
        print("[🔧] Không có file nào cần fix register")
    return fixed_files


# ============================================================
# MAIN PROCESS
# ============================================================

def process_android_project(input_dir):
    input_dir = os.path.abspath(input_dir)
    output_dir = os.path.join(input_dir, "output")

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    shutil.copytree(input_dir, output_dir,
                    ignore=shutil.ignore_patterns("output"))

    aes_key_str = ''.join(random.choices(
        string.ascii_letters + string.digits, k=16))
    aes_iv_str = ''.join(random.choices(
        string.ascii_letters + string.digits, k=16))
    print(f"[*] AES Key: {aes_key_str}")
    print(f"[*] AES IV:  {aes_iv_str}")

    helper_smali_type, random_method_name, helper_pkg_path = \
        inject_random_helper_class(output_dir, aes_key_str, aes_iv_str)

    # --- Tìm strings.xml ---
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
        with open(strings_xml_path, "w", encoding="utf-8", newline="\n") as f:
            f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                    '<resources>\n</resources>')

    # --- Đọc strings.xml hiện có ---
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

    # --- Duyệt tất cả smali, mã hoá const-string ---
    for root, dirs, files in os.walk(output_dir):
        if helper_pkg_path in root.replace("\\", "/"):
            continue

        for file in files:
            if not file.endswith(".smali"):
                continue

            smali_path = os.path.join(root, file)
            with open(smali_path, "r", encoding="utf-8") as f:
                content = f.read()

            method_pattern = re.compile(
                r'(\.method[\s\S]*?\.end method)', re.MULTILINE)

            def replace_method(m_match):
                method_body = m_match.group(1)
                first_line = (method_body.splitlines()[0]
                              if method_body.splitlines() else "")

                if ("<init>" in first_line or
                        "<clinit>" in first_line or
                        "native" in first_line or
                        "abstract" in first_line):
                    return method_body

                const_str_pattern = re.compile(
                    r'const-string(?:/jumbo)?\s+([vp]\d+),\s*"((?:[^"\\]|\\.)*)"'
                )

                def sub_const(match_obj):
                    target_reg = match_obj.group(1)
                    raw_str = match_obj.group(2)
                    decoded_str = unescape_smali_string(raw_str)

                    if not is_valid_target_string(decoded_str):
                        return match_obj.group(0)

                    encrypted_base64_str = encrypt_aes_cbc_base64(
                        decoded_str, aes_key_str, aes_iv_str
                    )

                    if encrypted_base64_str in existing_strings:
                        key = existing_strings[encrypted_base64_str]
                    else:
                        key = generate_unique_key()
                        existing_strings[encrypted_base64_str] = key
                        new_strings_to_add.append((key, encrypted_base64_str))

                    # ✅ Chọn invoke-static hay invoke-static/range
                    #    dựa vào số register (format 35c giới hạn v0..v15)
                    reg_num = int(target_reg[1:])
                    if reg_num <= 15:
                        invoke_line = (
                            f'    invoke-static {{{target_reg}}}, '
                            f'{helper_smali_type}->{random_method_name}'
                            f'(Ljava/lang/String;)Ljava/lang/String;'
                        )
                    else:
                        invoke_line = (
                            f'    invoke-static/range '
                            f'{{{target_reg} .. {target_reg}}}, '
                            f'{helper_smali_type}->{random_method_name}'
                            f'(Ljava/lang/String;)Ljava/lang/String;'
                        )

                    return (f'    const-string/jumbo {target_reg}, "{key}"\n'
                            f'{invoke_line}\n'
                            f'    move-result-object {target_reg}')

                return const_str_pattern.sub(sub_const, method_body)

            updated_content = method_pattern.sub(replace_method, content)
            if updated_content != content:
                with open(smali_path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(updated_content)

    # --- Ghi strings.xml ---
    if strings_xml_path and os.path.exists(strings_xml_path) and new_strings_to_add:
        with open(strings_xml_path, "r", encoding="utf-8") as f:
            xml_content = f.read()

        if "</resources>" in xml_content:
            new_lines = []
            for key, val in new_strings_to_add:
                safe_val = escape_xml_string(val)
                if '%' in val:
                    new_lines.append(
                        f'    <string name="{key}" formatted="false">'
                        f'{safe_val}</string>')
                else:
                    new_lines.append(
                        f'    <string name="{key}">{safe_val}</string>')

            insertion = "\n".join(new_lines) + "\n"
            xml_content = xml_content.replace(
                "</resources>", insertion + "</resources>")

            with open(strings_xml_path, "w",
                      encoding="utf-8", newline="\n") as f:
                f.write(xml_content)

        print(f"[+] Đã thêm {len(new_strings_to_add)} string vào strings.xml")

    # --- Auto-fix register overflow ---
    fix_register_overflow(output_dir)

    print(f"[✔] Hoàn tất! Thư mục đầu ra: {output_dir}")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        process_android_project(sys.argv[1])
    else:
        print("Usage: python 1.py <input_directory>")
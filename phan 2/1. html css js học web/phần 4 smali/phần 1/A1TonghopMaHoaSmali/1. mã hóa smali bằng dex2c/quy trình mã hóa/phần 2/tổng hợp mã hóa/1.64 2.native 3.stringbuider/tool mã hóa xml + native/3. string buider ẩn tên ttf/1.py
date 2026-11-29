#!/usr/bin/env python3
"""
smali_string_obfuscator.py - Ẩn const-string trong file .smali bằng StringBuilder.append(C)
Tự động tăng .registers để có chỗ cho biến tạm.

Sử dụng:
    python3 smali_string_obfuscator.py --folder /path/to/smali
    python3 smali_string_obfuscator.py --folder /path/to/smali --replace
"""
import os, sys, re, argparse

def remove_emoji(text):
    emoji_pattern = re.compile(
        "[\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FA6F"
        "\U0001FA70-\U0001FAFF"
        "\U00002600-\U000026FF"
        "\U0000FE00-\U0000FE0F"
        "\U0000200D"
        "\U0000200C"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub('', text)

def unescape_smali_string(s):
    result = []
    i = 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == 'n':
                result.append('\n'); i += 2
            elif nxt == 't':
                result.append('\t'); i += 2
            elif nxt == 'r':
                result.append('\r'); i += 2
            elif nxt == '\\':
                result.append('\\'); i += 2
            elif nxt == '"':
                result.append('"'); i += 2
            elif nxt == 'u':
                result.append(chr(int(s[i+2:i+6], 16))); i += 6
            else:
                result.append(s[i]); i += 1
        else:
            result.append(s[i]); i += 1
    return ''.join(result)

def generate_smali_stringbuilder(reg_org, tmp_reg, string_value):
    """reg_org: register gốc từ const-string (vd: v1)
       tmp_reg: register tạm để const/16 (vd: v3)"""
    if not string_value:
        return f'    const-string {reg_org}, ""'

    lines = []
    lines.append(f"    new-instance {reg_org}, Ljava/lang/StringBuilder;")
    lines.append(f"    invoke-direct {{{reg_org}}}, Ljava/lang/StringBuilder;-><init>()V")

    for ch in string_value:
        code_point = ord(ch)
        lines.append(f"    const/16 {tmp_reg}, 0x{code_point:04x}    # '{ch}'")
        lines.append(f"    invoke-virtual {{{reg_org}, {tmp_reg}}}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;")

    lines.append(f"    invoke-virtual {{{reg_org}}}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;")
    lines.append(f"    move-result-object {reg_org}")
    return "\n".join(lines)

def process_smali_file(filepath, replace=False):
    print(f"  Đang xử lý: {filepath}")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Tìm tất cả const-string
    pattern = r'const-string\s+(v\d+),\s*"((?:[^"\\]|\\.)*)"'
    matches = list(re.finditer(pattern, content))

    if not matches:
        print("    Không tìm thấy const-string")
        return

    # Gom theo từng method (theo vị trí const-string nằm trong method nào)
    # Cần xác định method chứa const-string để đọc .registers
    method_pattern = r'\.method\s+.*?\n(.*?)\.end method'
    methods = list(re.finditer(method_pattern, content, re.DOTALL))

    # Tạo dict mapping: vị trí const-string -> method chứa nó
    match_method_map = {}
    for m in matches:
        m_start = m.start()
        for meth in methods:
            if meth.start() <= m_start < meth.end():
                match_method_map[m] = meth
                break

    # Sắp xếp matches từ dưới lên trên để thay thế không làm sai offset
    matches_sorted = sorted(matches, key=lambda x: x.start(), reverse=True)

    replacements_done = 0
    new_content = content

    for m in matches_sorted:
        reg_org = m.group(1)
        raw_val = m.group(2)
        real_val = unescape_smali_string(raw_val)
        clean_val = remove_emoji(real_val)

        reg_num = int(reg_org[1:])  # v1 -> 1

        # Tìm method chứa const-string này
        meth = match_method_map.get(m)
        if meth:
            meth_body = meth.group(1)
            # Tìm .registers hoặc .locals trong method
            reg_match = re.search(r'\.registers\s+(\d+)', meth_body)
            loc_match = re.search(r'\.locals\s+(\d+)', meth_body)
            if reg_match:
                total_regs = int(reg_match.group(1))
            elif loc_match:
                # .locals N -> tổng registers = N + số tham số (thường là v0..vN)
                total_regs = int(loc_match.group(1)) + 1  # ước lượng an toàn
            else:
                total_regs = reg_num + 2  # fallback

            # Chọn tmp_reg: dùng register cuối cùng hiện có
            tmp_reg = f"v{total_regs - 1}" if total_regs > reg_num else f"v{reg_num + 1}"
            # Tăng .registers nếu cần (để có thêm chỗ)
            # Tăng lên reg_num + 2 nếu tmp_reg bị trùng với reg_org
            if tmp_reg == reg_org:
                total_regs = reg_num + 2
                tmp_reg = f"v{reg_num + 1}"
                # Cập nhật .registers trong method
                old_reg_line = reg_match.group(0) if reg_match else loc_match.group(0)
                if reg_match:
                    new_reg_line = f".registers {total_regs}"
                else:
                    new_reg_line = f".registers {total_regs}"
                meth_start = meth.start()
                meth_content = content[meth.start():meth.end()]
                meth_updated = meth_content.replace(old_reg_line, new_reg_line, 1)
                new_content = new_content[:meth.start()] + meth_updated + new_content[meth.end():]
        else:
            tmp_reg = "v15"  # fallback

        new_code = generate_smali_stringbuilder(reg_org, tmp_reg, clean_val)
        old_text = m.group(0)

        # Thay thế
        new_content = new_content[:m.start()] + new_code + new_content[m.end():]
        replacements_done += 1

    # Ghi file
    if replace:
        outpath = filepath
    else:
        base, ext = os.path.splitext(filepath)
        outpath = f"{base}_new{ext}"

    with open(outpath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"    -> {replacements_done} chuỗi đã thay thế -> {outpath}")

def process_folder(folder, replace=False):
    if not os.path.isdir(folder):
        print(f"Lỗi: '{folder}' không phải thư mục")
        sys.exit(1)

    smali_files = []
    for root, dirs, files in os.walk(folder):
        for f in files:
            if f.endswith('.smali'):
                smali_files.append(os.path.join(root, f))

    if not smali_files:
        print("Không tìm thấy file .smali nào trong thư mục này.")
        return

    print(f"Tìm thấy {len(smali_files)} file .smali\n")
    for fp in smali_files:
        process_smali_file(fp, replace)

    print("\n=== HOÀN THÀNH ===")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Ẩn const-string bằng StringBuilder.append(C) - tự động tăng registers')
    parser.add_argument('--folder', required=True, help='Đường dẫn thư mục chứa file .smali')
    parser.add_argument('--replace', action='store_true', help='Ghi đè file gốc')

    args = parser.parse_args()
    process_folder(args.folder, args.replace)
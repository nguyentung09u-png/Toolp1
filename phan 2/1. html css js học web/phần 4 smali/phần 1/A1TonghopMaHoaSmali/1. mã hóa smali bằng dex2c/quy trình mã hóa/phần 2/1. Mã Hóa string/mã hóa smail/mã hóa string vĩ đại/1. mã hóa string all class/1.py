import base64
import os
import random
import re
import shutil
import string
import sys

# Yêu cầu cài đặt thư viện: pip install pycryptodome
try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
except ImportError:
    print(
        "[ERROR] Thiếu thư viện PyCryptodome! Hãy chạy lệnh: pip install pycryptodome"
    )
    sys.exit(1)

# =========================================================
# SYSTEM CONFIGURATION
# =========================================================
AES_KEY = b"1234567890123456"  # Key 16 bytes (128-bit) - Có thể đổi
AES_IV = b"6543210987654321"  # IV 16 bytes (128-bit) - Có thể đổi
REMOVE_EMOJI = False
THAI_FOLDER_DEPTH = 2  # Số cấp thư mục Thái Lan trong META-INF
# =========================================================

sys.setrecursionlimit(10000)

# Danh sách phụ âm Thái Lan
THAI_CONSONANTS = [
    "ก",
    "ข",
    "ค",
    "ง",
    "จ",
    "ฉ",
    "ช",
    "ซ",
    "ฌ",
    "ญ",
    "ด",
    "ต",
    "ถ",
    "ท",
    "ธ",
    "น",
    "บ",
    "ป",
    "ผ",
    "ฝ",
    "พ",
    "ฟ",
    "ภ",
    "ม",
    "ย",
    "ร",
    "ล",
    "ว",
    "ศ",
    "ษ",
    "ส",
    "ห",
    "ฬ",
    "อ",
    "ฮ",
]

EMOJI_PATTERN = re.compile(
    r"[\U00010000-\U0010FFFF"
    r"\u2600-\u27BF"
    r"\u1F300-\u1F6FF"
    r"\u1F900-\u1F9FF]",
    flags=re.UNICODE,
)


def encrypt_aes_b64(text: str) -> str:
    """Mã hóa chuỗi bằng AES-128-CBC + PKCS5Padding rồi chuyển sang Base64"""
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    padded_data = pad(text.encode("utf-8"), AES.block_size)
    encrypted_bytes = cipher.encrypt(padded_data)
    return base64.b64encode(encrypted_bytes).decode("ascii")


def generate_random_package():
    parts = []
    for _ in range(random.randint(3, 4)):
        length = random.randint(5, 8)
        part = "".join(random.choices(string.ascii_lowercase, k=length))
        parts.append(part)
    return "/".join(parts)


def to_smali_unicode_path(path_str):
    """Chuyển ký tự Unicode (tiếng Thái) thành dạng \\uXXXX cho Smali"""
    res = []
    for char in path_str:
        if ord(char) > 127:
            res.append(f"\\u{ord(char):04x}")
        else:
            res.append(char)
    return "".join(res)


def unescape_smali_string(smali_str):
    """Xử lý các escape character trong file Smali gốc"""
    smali_str = smali_str.replace("\\n", "\n")
    smali_str = smali_str.replace("\\t", "\t")
    smali_str = smali_str.replace("\\r", "\r")
    smali_str = smali_str.replace('\\"', '"')
    smali_str = smali_str.replace("\\\\", "\\")

    def replace_unicode(match):
        code = int(match.group(1), 16)
        return chr(code)

    return re.sub(r"\\u([0-9a-fA-F]{4})", replace_unicode, smali_str)


def generate_text_loader_smali(package_path, raw_meta_path):
    escaped_meta_path = to_smali_unicode_path(raw_meta_path)
    key_str = AES_KEY.decode("ascii")
    iv_str = AES_IV.decode("ascii")

    return f""".class public L{package_path}/TextLoader;
.super Ljava/lang/Object;
.source "TextLoader.java"

.field private static cache:Ljava/util/List;
    .annotation system Ldalvik/annotation/Signature;
        value = {{
            "Ljava/util/List<",
            "Ljava/lang/String;",
            ">;"
        }}
    .end annotation
.end field

.method public constructor <init>()V
    .registers 1
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static synchronized get(I)Ljava/lang/String;
    .registers 8

    const-class v0, L{package_path}/TextLoader;
    monitor-enter v0

    :try_start_0
    sget-object v1, L{package_path}/TextLoader;->cache:Ljava/util/List;

    if-nez v1, :cond_0

    new-instance v1, Ljava/util/ArrayList;

    invoke-direct {{v1}}, Ljava/util/ArrayList;-><init>()V

    sput-object v1, L{package_path}/TextLoader;->cache:Ljava/util/List;

    const-class v1, L{package_path}/TextLoader;

    invoke-virtual {{v1}}, Ljava/lang/Class;->getClassLoader()Ljava/lang/ClassLoader;

    move-result-object v1

    if-eqz v1, :cond_0

    const-string v2, "{escaped_meta_path}"

    invoke-virtual {{v1, v2}}, Ljava/lang/ClassLoader;->getResourceAsStream(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v1

    if-eqz v1, :cond_0

    new-instance v2, Ljava/io/InputStreamReader;

    const-string v3, "UTF-8"

    invoke-direct {{v2, v1, v3}}, Ljava/io/InputStreamReader;-><init>(Ljava/io/InputStream;Ljava/lang/String;)V

    new-instance v1, Ljava/io/BufferedReader;

    invoke-direct {{v1, v2}}, Ljava/io/BufferedReader;-><init>(Ljava/io/Reader;)V

    # Init AES Cipher
    new-instance v2, Ljavax/crypto/spec/SecretKeySpec;

    const-string v3, "{key_str}"

    invoke-virtual {{v3}}, Ljava/lang/String;->getBytes()[B

    move-result-object v3

    const-string v4, "AES"

    invoke-direct {{v2, v3, v4}}, Ljavax/crypto/spec/SecretKeySpec;-><init>([BLjava/lang/String;)V

    new-instance v3, Ljavax/crypto/spec/IvParameterSpec;

    const-string v4, "{iv_str}"

    invoke-virtual {{v4}}, Ljava/lang/String;->getBytes()[B

    move-result-object v4

    invoke-direct {{v3, v4}}, Ljavax/crypto/spec/IvParameterSpec;-><init>([B)V

    const-string v4, "AES/CBC/PKCS5Padding"

    invoke-static {{v4}}, Ljavax/crypto/Cipher;->getInstance(Ljava/lang/String;)Ljavax/crypto/Cipher;

    move-result-object v4

    const/4 v5, 0x2

    invoke-virtual {{v4, v5, v2, v3}}, Ljavax/crypto/Cipher;->init(ILjava/security/Key;Ljava/security/spec/AlgorithmParameterSpec;)V

:goto_0
    invoke-virtual {{v1}}, Ljava/io/BufferedReader;->readLine()Ljava/lang/String;

    move-result-object v2

    if-eqz v2, :cond_1

    invoke-virtual {{v2}}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v2

    invoke-virtual {{v2}}, Ljava/lang/String;->isEmpty()Z

    move-result v3

    if-nez v3, :goto_0

    const/4 v3, 0x0

    invoke-static {{v2, v3}}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B

    move-result-object v2

    invoke-virtual {{v4, v2}}, Ljavax/crypto/Cipher;->doFinal([B)[B

    move-result-object v2

    new-instance v3, Ljava/lang/String;

    const-string v5, "UTF-8"

    invoke-direct {{v3, v2, v5}}, Ljava/lang/String;-><init>([BLjava/lang/String;)V

    sget-object v2, L{package_path}/TextLoader;->cache:Ljava/util/List;

    invoke-interface {{v2, v3}}, Ljava/util/List;->add(Ljava/lang/Object;)Z

    goto :goto_0

:cond_1
    invoke-virtual {{v1}}, Ljava/io/BufferedReader;->close()V

:cond_0
    if-ltz p0, :cond_3

    sget-object v1, L{package_path}/TextLoader;->cache:Ljava/util/List;

    invoke-interface {{v1}}, Ljava/util/List;->size()I

    move-result v1

    if-ge p0, v1, :cond_3

    sget-object v1, L{package_path}/TextLoader;->cache:Ljava/util/List;

    invoke-interface {{v1, p0}}, Ljava/util/List;->get(I)Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Ljava/lang/String;
:try_end_0
    .catch Ljava/lang/Exception; {{:try_start_0 .. :try_end_0}} :catch_0
    .catchall {{:try_start_0 .. :try_end_0}} :catchall_0

    monitor-exit v0

    return-object v1

    :catch_0
:cond_3
    monitor-exit v0

    const-string v0, ""

    return-object v0

    :catchall_0
    move-exception p0

    monitor-exit v0

    throw p0
.end method
"""


def process_project(input_path):
    input_path = os.path.abspath(input_path)

    if not os.path.exists(input_path):
        print(f"[ERROR] Path not found: {input_path}")
        return

    PACKAGE_PATH = generate_random_package()

    # Tạo đường dẫn thư mục và file tiếng Thái ngẫu nhiên
    thai_folders = [random.choice(THAI_CONSONANTS) for _ in range(THAI_FOLDER_DEPTH)]
    thai_filename = f"{random.choice(THAI_CONSONANTS)}.txt"
    relative_meta_path = "META-INF/" + "/".join(thai_folders) + "/" + thai_filename

    output_dir = os.path.join(input_path, "output")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    # Đặt file tài nguyên vào đúng thư mục META-INF
    if os.path.exists(os.path.join(input_path, "unknown")):
        meta_inf_base = os.path.join(output_dir, "unknown", "META-INF")
    else:
        meta_inf_base = os.path.join(output_dir, "META-INF")

    target_meta_dir = os.path.join(meta_inf_base, *thai_folders)
    os.makedirs(target_meta_dir, exist_ok=True)

    pattern = r'const-string(?:/jumbo)?\s+([vp]\d+),\s*"((?:[^"\\]|\\.)*)"'

    global_b64_list = []
    global_index = 0
    total_files_scanned = 0
    total_files_modified = 0
    total_strings_replaced = 0

    print(f"[INFO] Scanning: {input_path}")
    print(f"[INFO] TextLoader Package: {PACKAGE_PATH}")
    print(f"[INFO] Generated Meta Path: {relative_meta_path}\n")

    for root, dirs, files in os.walk(input_path):
        if "output" in root.split(os.sep):
            continue

        for file_name in files:
            file_path = os.path.join(root, file_name)
            rel_path = os.path.relpath(file_path, input_path)
            dest_file_path = os.path.join(output_dir, rel_path)

            os.makedirs(os.path.dirname(dest_file_path), exist_ok=True)

            if file_name.endswith(".smali") and file_name != "TextLoader.smali":
                total_files_scanned += 1

                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                file_string_count = 0

                def replacer(match):
                    nonlocal global_index, file_string_count
                    reg = match.group(1)
                    raw_str = match.group(2)

                    if not raw_str:
                        return match.group(0)

                    real_str = unescape_smali_string(raw_str)

                    if REMOVE_EMOJI:
                        real_str = EMOJI_PATTERN.sub("", real_str)

                    # Mã hóa AES-128-CBC + Base64
                    b64_str = encrypt_aes_b64(real_str)
                    global_b64_list.append(b64_str)

                    if global_index <= 7:
                        const_op = f"const/4 {reg}, {global_index}"
                    elif global_index <= 32767:
                        const_op = f"const/16 {reg}, {global_index}"
                    else:
                        const_op = f"const {reg}, {global_index}"

                    replacement = (
                        f"{const_op}\n"
                        f"    invoke-static {{{reg}}}, L{PACKAGE_PATH}/TextLoader;->get(I)Ljava/lang/String;\n"
                        f"    move-result-object {reg}"
                    )

                    global_index += 1
                    file_string_count += 1
                    return replacement

                new_content = re.sub(pattern, replacer, content)

                with open(dest_file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)

                if file_string_count > 0:
                    total_files_modified += 1
                    total_strings_replaced += file_string_count
            else:
                shutil.copy2(file_path, dest_file_path)

    # Ghi danh sách chuỗi mã hóa AES vào file .txt
    asset_file_path = os.path.join(target_meta_dir, thai_filename)
    with open(asset_file_path, "w", encoding="ascii") as f:
        f.write("\n".join(global_b64_list))

    # Tạo file TextLoader.smali trong package ngẫu nhiên
    base_smali_dir = (
        os.path.join(output_dir, "smali")
        if os.path.exists(os.path.join(output_dir, "smali"))
        else output_dir
    )
    package_dir = os.path.join(base_smali_dir, *PACKAGE_PATH.split("/"))
    os.makedirs(package_dir, exist_ok=True)

    text_loader_path = os.path.join(package_dir, "TextLoader.smali")
    with open(text_loader_path, "w", encoding="utf-8") as f:
        f.write(generate_text_loader_smali(PACKAGE_PATH, relative_meta_path))

    print("\n================ [DONE] ================")
    print(f"[INFO] Output folder: {output_dir}")
    print(f"[INFO] Physical file: {asset_file_path}")
    print(f"[INFO] Resource Path: {relative_meta_path}")
    print(f"[INFO] Loader file: {text_loader_path}")
    print(
        f"[INFO] Encrypted {total_strings_replaced} strings using AES-128-CBC"
    )
    print("==========================================")


if __name__ == "__main__":
    path_input = input("Enter project path: ").strip()
    process_project(path_input)

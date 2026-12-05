import json
import os
import re
import shutil
import struct
import xml.etree.ElementTree as ET
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

CONST_STR_RE = re.compile(
    r'^(\s*)const-string(?:/jumbo)?\s+([vp]\d+),\s*"((?:\\.|[^"\\])*)"\s*$'
)

# Bộ lọc nhận diện toàn bộ dải Emoji Unicode (mặt cười, biểu tượng, cờ, ký hiệu...)
EMOJI_RE = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # Emoticons
    "\U0001F300-\U0001F5FF"  # Symbols & Pictographs
    "\U0001F680-\U0001F6FF"  # Transport & Map Symbols
    "\U0001F1E0-\U0001F1FF"  # Flags (iOS/Android)
    "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
    "\U0001FA00-\U0001FA6F"  # Chess Symbols / Extended-A
    "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
    "\U00002702-\U000027B0"  # Dingbats
    "\U00002600-\U000026FF"  # Miscellaneous Symbols
    "\U00002B50-\U00002B55"  # Stars / Circles
    "\U0000231A-\U000023FA"  # Watch / Media controls
    "\U0000FE00-\U0000FE0F"  # Variation Selectors
    "\U0000200D"             # Zero Width Joiner (ZWJ ghép emoji)
    "]+",
    flags=re.UNICODE
)

# Các thư mục thư viện hệ thống mặc định bỏ qua
IGNORE_PREFIXES = (
    "android/", "androidx/", "kotlin/", "kotlinx/",
    "com/google/", "org/intellij/", "org/jetbrains/"
)


def to_smali_signed_hex(val: int) -> str:
    """Chuyển số nguyên 32-bit không dấu sang hex có dấu chuẩn Smali."""
    signed = struct.unpack(">i", struct.pack(">I", val & 0xFFFFFFFF))[0]
    return f"-{hex(abs(signed))}" if signed < 0 else hex(signed)


def clean_smali_string(raw_smali_str: str) -> str:
    """Giải mã Unicode/khoảng trống từ Smali và xóa bỏ toàn bộ Emoji."""
    if not raw_smali_str:
        return ""

    def replace_escape(match):
        esc = match.group(0)
        mapping = {
            r"\n": "\n", r"\r": "\r", r"\t": "\t",
            r"\b": "\b", r"\f": "\f", r'\"': '"',
            r"\'": "'", r"\\": "\\"
        }
        if esc in mapping:
            return mapping[esc]
        if esc.startswith(r"\u"):
            return chr(int(esc[2:], 16))
        return esc

    # 1. Dịch escape cơ bản
    decoded = re.sub(r'\\(?:u[0-9a-fA-F]{4}|.)', replace_escape, raw_smali_str)

    # 2. Ghép các cặp UTF-16 surrogate (vd: \ud83d\udd25 -> 🔥) thành ký tự hoàn chỉnh
    try:
        decoded = decoded.encode("utf-16", "surrogatepass").decode("utf-16")
    except UnicodeDecodeError:
        decoded = decoded.encode("utf-8", "ignore").decode("utf-8")

    # 3. Xóa bỏ Emoji nhưng giữ nguyên tiếng Việt và khoảng trống
    cleaned = EMOJI_RE.sub("", decoded)
    return cleaned


def make_replacement_smali(indent: str, reg: str, index: int, pkg: str) -> str:
    """Thay const-string bằng lệnh gọi StringVault.get(index) an toàn với mọi thanh ghi."""
    return (
        f"{indent}const {reg}, {hex(index)}\n"
        f"{indent}invoke-static/range {{{reg} .. {reg}}}, L{pkg}/StringVault;->get(I)Ljava/lang/String;\n"
        f"{indent}move-result-object {reg}\n"
    )


def generate_vault_smali(pkg: str, asset_name: str, offset_start: int, offset_end: int, key: bytes) -> str:
    """Sinh file StringVault.smali dựa trên template bytecode thật đã biên dịch chuẩn."""
    mask = struct.unpack(">I", os.urandom(4))[0]
    k_ints = struct.unpack(">4I", key)
    k_xored = [k ^ mask for k in k_ints]

    v4_hex = to_smali_signed_hex(k_xored[0])
    v5_hex = to_smali_signed_hex(k_xored[1])
    v6_hex = to_smali_signed_hex(k_xored[2])
    v7_hex = to_smali_signed_hex(k_xored[3])
    mask_hex = to_smali_signed_hex(mask)
    nonce_len_hex = hex(offset_end - offset_start)

    return f""".class public L{pkg}/StringVault;
.super Ljava/lang/Object;
.source "StringVault.java"


# static fields
.field private static cache:[Ljava/lang/String;


# direct methods
.method public constructor <init>()V
    .registers 1

    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static get(I)Ljava/lang/String;
    .registers 3

    sget-object v0, L{pkg}/StringVault;->cache:[Ljava/lang/String;

    if-nez v0, :cond_7

    invoke-static {{}}, L{pkg}/StringVault;->init()V

    :cond_7
    sget-object v0, L{pkg}/StringVault;->cache:[Ljava/lang/String;

    if-eqz v0, :cond_13

    if-ltz p0, :cond_13

    array-length v1, v0

    if-ge p0, v1, :cond_13

    aget-object p0, v0, p0

    return-object p0

    :cond_13
    const-string p0, ""

    return-object p0
.end method

.method private static getAppContext()Landroid/content/Context;
    .registers 5

    const/4 v0, 0x0

    :try_start_1
    const-string v1, "android.app.ActivityThread"

    invoke-static {{v1}}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v1

    const-string v2, "currentApplication"

    const/4 v3, 0x0

    new-array v4, v3, [Ljava/lang/Class;

    invoke-virtual {{v1, v2, v4}}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v1

    move-object v2, v0

    check-cast v2, Ljava/lang/Object;

    new-array v2, v3, [Ljava/lang/Object;

    invoke-virtual {{v1, v0, v2}}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Landroid/content/Context;
    :try_end_1b
    .catch Ljava/lang/Exception; {{:try_start_1 .. :try_end_1b}} :catch_1c

    return-object v1

    :catch_1c
    move-exception v1

    move-object v1, v0

    check-cast v1, Landroid/content/Context;

    return-object v0
.end method

.method public static declared-synchronized init()V
    .registers 11
    .annotation system Ldalvik/annotation/Signature;
        value = {{
            "()V"
        }}
    .end annotation

    const-class v0, L{pkg}/StringVault;

    monitor-enter v0

    :try_start_3
    sget-object v1, L{pkg}/StringVault;->cache:[Ljava/lang/String;
    :try_end_5
    .catchall {{:try_start_3 .. :try_end_5}} :catchall_e8

    if-eqz v1, :cond_9

    monitor-exit v0

    return-void

    :cond_9
    :try_start_9
    invoke-static {{}}, L{pkg}/StringVault;->getAppContext()Landroid/content/Context;

    move-result-object v1
    :try_end_d
    .catchall {{:try_start_9 .. :try_end_d}} :catchall_e8

    if-nez v1, :cond_11

    monitor-exit v0

    return-void

    :cond_11
    :try_start_11
    invoke-virtual {{v1}}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v1

    const-string v2, "{asset_name}"

    invoke-virtual {{v1, v2}}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v1

    const/4 v2, 0x0

    int-to-long v3, v2

    move-wide v5, v3

    :goto_20
    const-wide v7, {hex(offset_start)}L

    cmp-long v9, v5, v7

    if-ltz v9, :cond_28

    goto :goto_31

    :cond_28
    sub-long/2addr v7, v5

    invoke-virtual {{v1, v7, v8}}, Ljava/io/InputStream;->skip(J)J

    move-result-wide v7

    cmp-long v9, v7, v3

    if-gtz v9, :cond_df

    :goto_31
    const-wide/16 v3, {nonce_len_hex}

    long-to-int v4, v3

    new-array v3, v4, [B

    const/4 v5, 0x0

    :goto_37
    if-lt v5, v4, :cond_3a

    goto :goto_42

    :cond_3a
    sub-int v6, v4, v5

    invoke-virtual {{v1, v3, v5, v6}}, Ljava/io/InputStream;->read([BII)I

    move-result v6

    if-gtz v6, :cond_dc

    :goto_42
    new-instance v4, Ljava/io/ByteArrayOutputStream;

    invoke-direct {{v4}}, Ljava/io/ByteArrayOutputStream;-><init>()V

    const/16 v5, 0x1000

    new-array v5, v5, [B

    :goto_4c
    invoke-virtual {{v1, v5}}, Ljava/io/InputStream;->read([B)I

    move-result v6

    const/4 v7, -0x1

    if-ne v6, v7, :cond_d7

    invoke-virtual {{v1}}, Ljava/io/InputStream;->close()V

    invoke-virtual {{v4}}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object v1

    const v4, {v4_hex}

    const v5, {v5_hex}

    const v6, {v6_hex}

    const v7, {v7_hex}

    filled-new-array {{v4, v5, v6, v7}}, [I

    move-result-object v4

    const/16 v5, 0x10

    new-array v5, v5, [B

    const/4 v6, 0x0

    :goto_70
    const/4 v7, 0x4

    if-lt v6, v7, :cond_b4

    const-string v4, "AES/GCM/NoPadding"

    invoke-static {{v4}}, Ljavax/crypto/Cipher;->getInstance(Ljava/lang/String;)Ljavax/crypto/Cipher;

    move-result-object v4

    new-instance v6, Ljavax/crypto/spec/GCMParameterSpec;

    const/16 v7, 0x80

    invoke-direct {{v6, v7, v3}}, Ljavax/crypto/spec/GCMParameterSpec;-><init>(I[B)V

    new-instance v3, Ljavax/crypto/spec/SecretKeySpec;

    const-string v7, "AES"

    invoke-direct {{v3, v5, v7}}, Ljavax/crypto/spec/SecretKeySpec;-><init>([BLjava/lang/String;)V

    const/4 v5, 0x2

    invoke-virtual {{v4, v5, v3, v6}}, Ljavax/crypto/Cipher;->init(ILjava/security/Key;Ljava/security/spec/AlgorithmParameterSpec;)V

    invoke-virtual {{v4, v1}}, Ljavax/crypto/Cipher;->doFinal([B)[B

    move-result-object v1

    new-instance v3, Lorg/json/JSONArray;

    new-instance v4, Ljava/lang/String;

    const-string v5, "UTF-8"

    invoke-direct {{v4, v1, v5}}, Ljava/lang/String;-><init>([BLjava/lang/String;)V

    invoke-direct {{v3, v4}}, Lorg/json/JSONArray;-><init>(Ljava/lang/String;)V

    invoke-virtual {{v3}}, Lorg/json/JSONArray;->length()I

    move-result v1

    new-array v1, v1, [Ljava/lang/String;

    :goto_a2
    invoke-virtual {{v3}}, Lorg/json/JSONArray;->length()I

    move-result v4

    if-lt v2, v4, :cond_ab

    sput-object v1, L{pkg}/StringVault;->cache:[Ljava/lang/String;

    goto :goto_e6

    :cond_ab
    invoke-virtual {{v3, v2}}, Lorg/json/JSONArray;->getString(I)Ljava/lang/String;

    move-result-object v4

    aput-object v4, v1, v2

    add-int/lit8 v2, v2, 0x1

    goto :goto_a2

    :cond_b4
    aget v7, v4, v6

    const v8, {mask_hex}

    xor-int/2addr v7, v8

    mul-int/lit8 v8, v6, 0x4

    ushr-int/lit8 v9, v7, 0x18

    int-to-byte v9, v9

    aput-byte v9, v5, v8

    add-int/lit8 v9, v8, 0x1

    ushr-int/lit8 v10, v7, 0x10

    int-to-byte v10, v10

    aput-byte v10, v5, v9

    add-int/lit8 v9, v8, 0x2

    ushr-int/lit8 v10, v7, 0x8

    int-to-byte v10, v10

    aput-byte v10, v5, v9

    add-int/lit8 v8, v8, 0x3

    int-to-byte v7, v7

    aput-byte v7, v5, v8

    add-int/lit8 v6, v6, 0x1

    goto :goto_70

    :cond_d7
    invoke-virtual {{v4, v5, v2, v6}}, Ljava/io/ByteArrayOutputStream;->write([BII)V
    :try_end_da
    .catch Ljava/lang/Exception; {{:try_start_11 .. :try_end_da}} :catch_e2
    .catchall {{:try_start_11 .. :try_end_da}} :catchall_e8

    goto/16 :goto_4c

    :cond_dc
    add-int/2addr v5, v6

    goto/16 :goto_37

    :cond_df
    add-long/2addr v5, v7

    goto/16 :goto_20

    :catch_e2
    move-exception v1

    :try_start_e3
    invoke-virtual {{v1}}, Ljava/lang/Exception;->printStackTrace()V
    :try_end_e6
    .catchall {{:try_start_e3 .. :try_end_e6}} :catchall_e8

    :goto_e6
    monitor-exit v0

    return-void

    :catchall_e8
    move-exception v1

    monitor-exit v0

    throw v1
.end method
"""


def detect_project(input_path: str):
    """Tự nhận diện project APK, danh sách các thư mục smali*, assets và package."""
    input_path = os.path.abspath(input_path.strip('"').strip("'"))
    if not os.path.isdir(input_path):
        raise FileNotFoundError(f"Không tìm thấy thư mục: {input_path}")

    root_dir = input_path
    manifest_path = None
    cur = input_path
    for _ in range(6):
        candidate = os.path.join(cur, "AndroidManifest.xml")
        if os.path.isfile(candidate):
            root_dir = cur
            manifest_path = candidate
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent

    pkg_path = None
    if manifest_path:
        try:
            tree = ET.parse(manifest_path)
            pkg_name = tree.getroot().attrib.get("package", "")
            if pkg_name:
                pkg_path = pkg_name.replace(".", "/")
        except Exception:
            pass

    norm_input = input_path.replace("\\", "/")
    smali_marker = re.search(r'/smali(?:_classes\d+)?/(.+)$', norm_input)
    if smali_marker:
        pkg_path = smali_marker.group(1).strip("/")

    if not pkg_path:
        pkg_path = "t/cation"

    if smali_marker or not manifest_path:
        smali_dirs = [input_path]
        vault_base_dir = input_path
    else:
        smali_dirs = sorted([
            os.path.join(root_dir, d)
            for d in os.listdir(root_dir)
            if os.path.isdir(os.path.join(root_dir, d)) and d.startswith("smali")
        ])
        if not smali_dirs:
            smali_dirs = [input_path]
        vault_base_dir = smali_dirs[0]

    assets_dir = os.path.join(root_dir, "assets")
    return root_dir, smali_dirs, assets_dir, pkg_path, vault_base_dir


def main():
    print("=== SMALI MULTI-CLASS AES-MP3 STRING VAULT ===")
    target_dir = input("1. Nhập đường dẫn thư mục project hoặc thư mục chứa .smali: ").strip()
    root_dir, smali_dirs, assets_dir, detected_pkg, vault_base_dir = detect_project(target_dir)

    print(f"   -> Tìm thấy {len(smali_dirs)} thư mục Smali.")
    print(f"   -> Package mặc định: {detected_pkg}")
    custom_pkg = input("   -> Nhấn Enter để giữ nguyên, hoặc nhập package khác (vd: t/cation): ").strip()
    pkg_path = custom_pkg.replace(".", "/").strip("/") if custom_pkg else detected_pkg

    mp3_input = input("2. Nhập đường dẫn tới file .mp3 thật: ").strip().strip('"').strip("'")
    if not os.path.isfile(mp3_input):
        print(f"[LỖI] Không tìm thấy file MP3: {mp3_input}")
        return

    skip_libs = input("3. Bỏ qua thư mục thư viện (androidx, kotlin, google...)? [Y/n]: ").strip().lower() != "n"

    # Sao chép file MP3 vào assets/ (kèm backup .bak)
    os.makedirs(assets_dir, exist_ok=True)
    asset_name = os.path.basename(mp3_input)
    dest_mp3 = os.path.join(assets_dir, asset_name)
    backup_mp3 = dest_mp3 + ".bak"

    if os.path.abspath(mp3_input) == os.path.abspath(dest_mp3):
        if os.path.isfile(backup_mp3):
            shutil.copy2(backup_mp3, dest_mp3)
        else:
            shutil.copy2(dest_mp3, backup_mp3)
    else:
        shutil.copy2(mp3_input, backup_mp3)
        shutil.copy2(mp3_input, dest_mp3)

    # Quét toàn bộ file .smali trên tất cả thư mục smali*
    secrets = []
    secret_to_index = {}
    modified_files = 0
    total_occurrences = 0
    skipped_empty = 0

    for s_dir in smali_dirs:
        for root, _, files in os.walk(s_dir):
            rel_dir = os.path.relpath(root, s_dir).replace("\\", "/") + "/"
            if skip_libs and any(rel_dir.startswith(p) for p in IGNORE_PREFIXES):
                continue

            for fname in files:
                if not fname.endswith(".smali") or fname == "StringVault.smali":
                    continue

                fpath = os.path.join(root, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    lines = f.readlines()

                new_lines = []
                changed = False

                for line in lines:
                    m = CONST_STR_RE.match(line)
                    if m:
                        indent, reg, raw_val = m.groups()
                        cleaned_str = clean_smali_string(raw_val)

                        # Bỏ qua chuỗi rỗng ("") hoặc chuỗi chỉ toàn emoji sau khi đã xóa
                        if cleaned_str == "":
                            new_lines.append(line)
                            skipped_empty += 1
                            continue

                        if cleaned_str not in secret_to_index:
                            secret_to_index[cleaned_str] = len(secrets)
                            secrets.append(cleaned_str)

                        idx = secret_to_index[cleaned_str]
                        new_lines.append(make_replacement_smali(indent, reg, idx, pkg_path))
                        changed = True
                        total_occurrences += 1
                    else:
                        new_lines.append(line)

                if changed:
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.writelines(new_lines)
                    modified_files += 1

    if not secrets:
        print("[!] Không tìm thấy chuỗi hợp lệ nào để mã hóa.")
        return

    # Mã hóa toàn bộ chuỗi gộp chung (ensure_ascii=True để an toàn tuyệt đối với mọi ký tự Unicode)
    offset_start = os.path.getsize(dest_mp3)
    key = os.urandom(16)
    nonce = os.urandom(12)
    offset_end = offset_start + len(nonce)

    plaintext = json.dumps(secrets, ensure_ascii=True).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)

    with open(dest_mp3, "ab") as f:
        f.write(nonce)
        f.write(ciphertext)

    # Ghi file StringVault.smali vào đúng cấu trúc thư mục package
    norm_base = vault_base_dir.replace("\\", "/")
    if re.search(r'/smali(?:_classes\d+)?/(.+)$', norm_base):
        vault_dir = vault_base_dir
    else:
        vault_dir = os.path.join(vault_base_dir, *pkg_path.split("/"))

    os.makedirs(vault_dir, exist_ok=True)
    vault_path = os.path.join(vault_dir, "StringVault.smali")

    with open(vault_path, "w", encoding="utf-8") as f:
        f.write(generate_vault_smali(pkg_path, asset_name, offset_start, offset_end, key))

    print("\n=== HOÀN TẤT ===")
    print(f"- Số class (.smali) đã ẩn : {modified_files} file")
    print(f"- Tổng chuỗi đã ẩn        : {len(secrets)} chuỗi duy nhất ({total_occurrences} vị trí)")
    print(f"- Chuỗi rỗng đã bỏ qua    : {skipped_empty} vị trí")
    print(f"- File MP3 chứa dữ liệu   : {dest_mp3}")
    print(f"- offsetStart / offsetEnd : {offset_start} ({hex(offset_start)}) -> {offset_end} ({hex(offset_end)})")
    print(f"- File giải mã đã tạo     : {vault_path}")
    print(f"- Lưu ý                   : Xóa file {asset_name}.bak trong assets/ trước khi đóng gói APK.")


if __name__ == "__main__":
    main()

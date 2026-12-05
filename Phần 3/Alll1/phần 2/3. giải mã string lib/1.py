import os
import re
import zlib
import base64
import codecs
import urllib.parse
from Crypto.Cipher import AES, ARC4
from Crypto.Util.Padding import unpad

# ==========================================
# CẤU HÌNH DANH SÁCH KEY/IV AES MUỐN THỬ
# (Thêm các key/iv bạn tìm được trong file .so vào đây)
# ==========================================
AES_CANDIDATES = [
    # (Tên gợi nhớ, Key bytes (16 hoặc 32 bytes), IV bytes (16 bytes hoặc None nếu ECB))
    ("AES-128-CBC (dex2c default)", b"0123456789abcdef", b"fedcba9876543210"),
    ("AES-128-CBC (Zero IV)",       b"0123456789abcdef", b"\x00" * 16),
    ("AES-128-ECB (dex2c key)",     b"0123456789abcdef", None),
    ("AES-256-CBC (Default 32B)",   b"0123456789abcdef0123456789abcdef", b"fedcba9876543210"),
    ("AES-256-CBC (Zero Key/IV)",   b"\x00" * 32, b"\x00" * 16),
    ("AES-256-ECB (Default 32B)",   b"0123456789abcdef0123456789abcdef", None),
]

def is_valid_text(data_bytes):
    """Kiểm tra xem dữ liệu sau giải mã có phải văn bản đọc được không."""
    if not data_bytes or len(data_bytes) < 3:
        return None
    try:
        text = data_bytes.decode("utf-8").strip()
        if len(text) < 3:
            return None
        # Tỷ lệ ký tự in được phải đạt >= 90%
        printable = sum(c.isprintable() or c in "\n\r\t" for c in text)
        if printable / len(text) >= 0.90:
            return text
    except UnicodeDecodeError:
        return None
    return None

def try_aes(raw_bytes):
    """Thử giải mã AES-128 / AES-256 với các Key/IV đã cấu hình."""
    if len(raw_bytes) == 0 or len(raw_bytes) % 16 != 0:
        return None
    for name, key, iv in AES_CANDIDATES:
        try:
            if iv is not None:
                cipher = AES.new(key, AES.MODE_CBC, iv)
            else:
                cipher = AES.new(key, AES.MODE_ECB)
            decrypted = unpad(cipher.decrypt(raw_bytes), 16)
            text = is_valid_text(decrypted)
            if text:
                return f"[{name}] -> {text}"
        except Exception:
            continue
    return None

def try_single_byte_xor(raw_bytes):
    """Dò thử XOR 1-byte (0x01 -> 0xFF) cho các chuỗi ngắn."""
    if len(raw_bytes) < 5 or len(raw_bytes) > 256:
        return None
    for key in range(1, 256):
        xored = bytes(b ^ key for b in raw_bytes)
        text = is_valid_text(xored)
        # Chỉ nhận nếu kết quả toàn chữ cái, số hoặc dấu câu cơ bản (tránh dương tính giả)
        if text and sum(c.isalnum() or c in " _-./:" for c in text) / len(text) > 0.95:
            return f"[XOR 0x{key:02X}] -> {text}"
    return None

def decode_pipeline(token):
    """Thử giải mã một chuỗi qua nhiều phương pháp."""
    results = []

    # 1. Thử Hex (hệ 16)
    if len(token) >= 8 and len(token) % 2 == 0 and re.fullmatch(r'[0-9a-fA-F]+', token):
        try:
            raw = bytes.fromhex(token)
            # Kiểm tra xem Hex có bọc AES không
            aes_res = try_aes(raw)
            if aes_res:
                results.append(f"Hex + {aes_res}")
            else:
                text = is_valid_text(raw)
                if text and text != token:
                    results.append(f"[Hex] -> {text}")
        except Exception:
            pass

    # 2. Thử Base64 (và giải lớp bên trong: AES, Zlib, Plaintext)
    if len(token) >= 8 and len(token) % 4 == 0 and re.fullmatch(r'[A-Za-z0-9+/=_-]+', token):
        try:
            # Hỗ trợ cả Base64 chuẩn và URL-safe Base64
            b64_normalized = token.replace('-', '+').replace('_', '/')
            raw = base64.b64decode(b64_normalized, validate=True)

            # Lớp trong 2a: AES-128 / AES-256
            aes_res = try_aes(raw)
            if aes_res:
                results.append(f"Base64 + {aes_res}")

            # Lớp trong 2b: Zlib / Gzip nén
            try:
                decompressed = zlib.decompress(raw, zlib.MAX_WBITS | 32)
                text = is_valid_text(decompressed)
                if text:
                    results.append(f"[Base64 + Zlib/Gzip] -> {text}")
            except Exception:
                pass

            # Lớp trong 2c: Base64 thuần
            if not aes_res:
                text = is_valid_text(raw)
                if text and text != token:
                    results.append(f"[Base64] -> {text}")
        except Exception:
            pass

    # 3. Thử Base32
    if len(token) >= 8 and len(token) % 8 == 0 and re.fullmatch(r'[A-Z2-7=]+', token):
        try:
            raw = base64.b32decode(token)
            text = is_valid_text(raw)
            if text and text != token:
                results.append(f"[Base32] -> {text}")
        except Exception:
            pass

    # 4. Thử URL Decode (%xx)
    if '%' in token:
        unquoted = urllib.parse.unquote(token)
        if unquoted != token:
            results.append(f"[URL Decode] -> {unquoted}")

    # 5. Thử Unicode Escape (\uXXXX)
    if '\\u' in token or '\\x' in token:
        try:
            unescaped = codecs.decode(token, 'unicode_escape')
            if unescaped != token:
                results.append(f"[Escape Decode] -> {unescaped}")
        except Exception:
            pass

    return results

def process_folder(folder_path):
    if not os.path.isdir(folder_path):
        print(f"[!] Thư mục không tồn tại: {folder_path}")
        return

    txt_files = [
        f for f in os.listdir(folder_path)
        if f.endswith('.txt') and f != "dec.txt" and os.path.isfile(os.path.join(folder_path, f))
    ]

    if not txt_files:
        print("[!] Không tìm thấy file .txt nào trong thư mục.")
        return

    output_path = os.path.join(folder_path, "dec.txt")
    total_decoded = 0

    with open(output_path, "w", encoding="utf-8") as out_file:
        for filename in txt_files:
            filepath = os.path.join(folder_path, filename)
            print(f"[*] Đang phân tích: {filename}...")

            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            # Tách từng chuỗi tiềm năng theo dòng hoặc khoảng trắng
            tokens = []
            for line in lines:
                line = line.strip()
                if line:
                    tokens.append(line)
                    # Tách thêm các token con nếu dòng chứa nhiều cụm
                    for sub in re.split(r'[\s"\']+', line):
                        if len(sub) >= 8 and sub != line:
                            tokens.append(sub)

            tokens = list(dict.fromkeys(tokens))
            file_hits = []

            for tok in tokens:
                decoded_list = decode_pipeline(tok)
                for res in decoded_list:
                    file_hits.append((tok, res))

            if file_hits:
                out_file.write(f"=== FILE: {filename} ({len(file_hits)} kết quả) ===\n")
                for orig, dec in file_hits:
                    out_file.write(f"[Gốc] : {orig}\n")
                    out_file.write(f"[Giải]: {dec}\n")
                    out_file.write("-" * 45 + "\n")
                total_decoded += len(file_hits)

    print(f"[+] Hoàn tất! Đã giải mã được {total_decoded} chuỗi.")
    print(f"[+] Kết quả lưu tại: {output_path}")

if __name__ == "__main__":
    default_dir = "/storage/emulated/0/cc/"
    user_dir = input(f"Nhập đường dẫn thư mục chứa .txt (Enter để dùng {default_dir}): ").strip()
    target_dir = user_dir if user_dir else default_dir
    process_folder(target_dir)

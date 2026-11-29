import os
import re
import random
import string
import subprocess

def safe_unescape_smali(text):
    def unescape_u(match):
        try:
            return chr(int(match.group(1), 16))
        except Exception:
            return match.group(0)
    
    text = re.sub(r'\\u([0-9a-fA-F]{4})', unescape_u, text)
    text = text.replace(r'\n', '\n').replace(r'\r', '\r').replace(r'\t', '\t').replace(r'\"', '"').replace(r'\\', '\\')
    return text

def remove_emojis_and_high_unicode(text):
    cleaned = []
    for char in text:
        cp = ord(char)
        if 0xD800 <= cp <= 0xDFFF or cp >= 0x10000:
            continue
        if (0x2600 <= cp <= 0x27BF) or (0x2300 <= cp <= 0x23FF):
            continue
        cleaned.append(char)
    return "".join(cleaned)

def escape_for_smali(text):
    out = []
    for char in text:
        cp = ord(char)
        if char == '"':
            out.append('\\"')
        elif char == '\\':
            out.append('\\\\')
        elif char == '\n':
            out.append('\\n')
        elif char == '\r':
            out.append('\\r')
        elif char == '\t':
            out.append('\\t')
        elif 32 <= cp <= 126:
            out.append(char)
        else:
            out.append(f"\\u{cp:04x}")
    return "".join(out)

def generate_random_identifier(min_len=8, max_len=14):
    length = random.randint(min_len, max_len)
    first_char = random.choice(string.ascii_letters)
    rest_chars = ''.join(random.choices(string.ascii_letters + string.digits, k=length - 1))
    return first_char + rest_chars

def create_native_bridge_smali(pkg_path, class_name, method_name, lib_name):
    full_class_spec = f"{pkg_path}/{class_name}" if pkg_path else class_name
    return f"""# OLLVM_GENERATED_NATIVE_BRIDGE
.class public L{full_class_spec};
.super Ljava/lang/Object;

.method static constructor <clinit>()V
    .registers 1

    const-string v0, "{lib_name}"
    invoke-static {{v0}}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V

    return-void
.end method

.method public constructor <init>()V
    .registers 1
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static native {method_name}(Ljava/lang/String;)Ljava/lang/String;
.end method
"""

def encrypt_c_string(plain_str, key):
    """Mã hóa chuỗi C sang dạng mảng byte XOR"""
    return ", ".join([hex(ord(c) ^ key) for c in plain_str]) + ", 0x00"

def create_cpp_source_with_encrypted_metadata(pkg_path, class_name, method_name, xor_key):
    """Tạo C++ mã hóa toàn bộ Class Name, Method Name và Signature để ẩn khỏi file .so"""
    
    hidden_func_name = generate_random_identifier(10, 16)
    jni_class_path = f"{pkg_path}/{class_name}" if pkg_path else class_name
    sig_str = "(Ljava/lang/String;)Ljava/lang/String;"
    
    meta_key = random.randint(0x11, 0xFE)
    
    enc_class_bytes = encrypt_c_string(jni_class_path, meta_key)
    enc_method_bytes = encrypt_c_string(method_name, meta_key)
    enc_sig_bytes = encrypt_c_string(sig_str, meta_key)

    return f"""#include <jni.h>
#include <stdlib.h>
#include <string.h>

// Mảng chứa chuỗi metadata đã mã hóa XOR
static const unsigned char g_enc_class[] = {{{enc_class_bytes}}};
static const unsigned char g_enc_method[] = {{{enc_method_bytes}}};
static const unsigned char g_enc_sig[] = {{{enc_sig_bytes}}};
static const unsigned char g_meta_key = {hex(meta_key)};

// Hàm giải mã chuỗi tạm thời trên RAM
static char* decrypt_meta(const unsigned char* src) {{
    size_t len = 0;
    while (src[len] != 0x00) len++;
    char* out = (char*)malloc(len + 1);
    if (!out) return NULL;
    for (size_t i = 0; i < len; i++) {{
        out[i] = (char)(src[i] ^ g_meta_key);
    }}
    out[len] = '\\0';
    return out;
}}

// Hàm giải mã String runtime
static jstring {hidden_func_name}_impl(JNIEnv *env, jclass clazz, jstring input, int key) {{
    if (!input) return NULL;

    jsize total_len = env->GetStringLength(input);
    if (total_len < 1) return NULL;

    const jchar *chars = env->GetStringChars(input, NULL);
    if (!chars) return NULL;

    jsize real_len = chars[0] ^ key;

    if (real_len <= 0 || real_len > total_len - 1) {{
        env->ReleaseStringChars(input, chars);
        return NULL;
    }}

    jchar *decrypted = (jchar *)malloc(real_len * sizeof(jchar));
    if (!decrypted) {{
        env->ReleaseStringChars(input, chars);
        return NULL;
    }}

    for (int i = 0; i < real_len; i++) {{
        decrypted[i] = chars[i + 1] ^ key;
    }}

    jstring result = env->NewString(decrypted, real_len);

    env->ReleaseStringChars(input, chars);
    free(decrypted);

    return result;
}}

static jstring {hidden_func_name}(JNIEnv *env, jclass clazz, jstring input) {{
    return {hidden_func_name}_impl(env, clazz, input, {hex(xor_key)});
}}

// Dynamic Registration với Metadata giải mã động trên RAM
JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM *vm, void *reserved) {{
    JNIEnv *env = NULL;
    if (vm->GetEnv((void **)&env, JNI_VERSION_1_6) != JNI_OK) {{
        return JNI_ERR;
    }}

    char* class_path = decrypt_meta(g_enc_class);
    char* method_name = decrypt_meta(g_enc_method);
    char* sig = decrypt_meta(g_enc_sig);

    if (!class_path || !method_name || !sig) {{
        if (class_path) free(class_path);
        if (method_name) free(method_name);
        if (sig) free(sig);
        return JNI_ERR;
    }}

    jclass clazz = env->FindClass(class_path);
    if (!clazz) {{
        free(class_path);
        free(method_name);
        free(sig);
        return JNI_ERR;
    }}

    JNINativeMethod methods[] = {{
        {{method_name, sig, (void *){hidden_func_name}}}
    }};

    jint res = env->RegisterNatives(clazz, methods, 1);

    // Xóa sạch bộ nhớ tạm sau khi đăng ký thành công
    free(class_path);
    free(method_name);
    free(sig);

    if (res < 0) {{
        return JNI_ERR;
    }}

    return JNI_VERSION_1_6;
}}
"""

def build_so_file(cpp_file_path, output_so_path, libs_arm64_dir):
    os.makedirs(libs_arm64_dir, exist_ok=True)
    
    cmd = (
        f"clang -target aarch64-linux-android24 -shared -fPIC "
        f"-fvisibility=hidden -Wl,-s -Wl,--exclude-libs,ALL "
        f"-o \"{output_so_path}\" \"{cpp_file_path}\" -llog"
    )
    
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if res.returncode == 0:
            return True, f"OK (Full Obfuscated) -> {os.path.basename(output_so_path)}"
        else:
            return False, f"Lỗi Clang: {res.stderr}"
    except Exception as e:
        return False, f"Lỗi build: {str(e)}"

def format_invoke_instruction(reg, pkg_path, bridge_class_name, native_method_name):
    full_class_spec = f"{pkg_path}/{bridge_class_name}" if pkg_path else bridge_class_name
    is_p_reg = reg.startswith('p')
    reg_num = int(reg[1:]) if reg[1:].isdigit() else 0

    if is_p_reg or reg_num >= 16:
        return f'invoke-static/range {{{reg} .. {reg}}}, L{full_class_spec};->{native_method_name}(Ljava/lang/String;)Ljava/lang/String;'
    else:
        return f'invoke-static {{{reg}}}, L{full_class_spec};->{native_method_name}(Ljava/lang/String;)Ljava/lang/String;'

def process_smali_file(file_path, cpp_dir, libs_arm64_dir):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    content = content.lstrip('\ufeff')

    if "# OLLVM_GENERATED_NATIVE_BRIDGE" in content:
        return 0

    class_match = re.search(r'\.class\s+.*?L([^;\s]+);', content)
    if not class_match:
        return 0

    full_class_path = class_match.group(1)
    parts = full_class_path.split("/")
    pkg_path = "/".join(parts[:-1]) if len(parts) > 1 else ""

    bridge_class_name = generate_random_identifier(10, 16)
    native_method_name = generate_random_identifier(8, 12)
    lib_name = generate_random_identifier(8, 12)
    xor_key = random.randint(0x11, 0xFF)

    pattern = re.compile(r'(\s*)(const-string(?:/jumbo)?)\s+([vp]\d+),\s*"((?:[^"\\]|\\.)*)"')

    count = 0
    def replace_func(match):
        nonlocal count
        indent = match.group(1)
        opcode = match.group(2)
        reg = match.group(3)
        raw_str = match.group(4)

        if not raw_str:
            return match.group(0)

        unescaped = safe_unescape_smali(raw_str)
        clean_str = remove_emojis_and_high_unicode(unescaped)
        if not clean_str:
            return match.group(0)

        real_len = len(clean_str)
        len_char = chr(real_len ^ xor_key)
        encrypted_body = "".join(chr(ord(c) ^ xor_key) for c in clean_str)

        target_len = random.randint(100, 120)
        padding_needed = max(0, target_len - (1 + real_len))
        junk_str = "".join(chr(random.randint(32, 126) ^ xor_key) for _ in range(padding_needed))

        full_encrypted = len_char + encrypted_body + junk_str
        final_smali_str = escape_for_smali(full_encrypted)

        invoke_cmd = format_invoke_instruction(reg, pkg_path, bridge_class_name, native_method_name)

        count += 1
        return (
            f'{indent}{opcode} {reg}, "{final_smali_str}"\n'
            f'{indent}{invoke_cmd}\n'
            f'{indent}move-result-object {reg}'
        )

    new_content = pattern.sub(replace_func, content)

    if count > 0:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)

        bridge_file_path = os.path.join(os.path.dirname(file_path), f"{bridge_class_name}.smali")
        bridge_code = create_native_bridge_smali(pkg_path, bridge_class_name, native_method_name, lib_name)
        with open(bridge_file_path, "w", encoding="utf-8") as f:
            f.write(bridge_code)

        os.makedirs(cpp_dir, exist_ok=True)
        cpp_file_path = os.path.join(cpp_dir, f"{lib_name}.cpp")
        
        cpp_code = create_cpp_source_with_encrypted_metadata(
            pkg_path, 
            bridge_class_name, 
            native_method_name, 
            xor_key
        )
        
        with open(cpp_file_path, "w", encoding="utf-8") as f:
            f.write(cpp_code)

        output_so_path = os.path.join(libs_arm64_dir, f"lib{lib_name}.so")
        success, log_msg = build_so_file(cpp_file_path, output_so_path, libs_arm64_dir)

        print(f"[+] {os.path.basename(file_path)}: Đã xử lý {count} chuỗi")
        print(f" ├─ Bridge Class: {bridge_class_name}.smali")
        print(f" ├─ Native Method: {native_method_name}")
        print(f" └─ Output .so: lib{lib_name}.so ({log_msg})")

    return count

def main():
    folder_path = input("Nhập đường dẫn thư mục .smali: ").strip().strip('"')

    if not os.path.exists(folder_path):
        print("[-] Đường dẫn không tồn tại!")
        return

    output_native_dir = os.path.join(folder_path, "output")
    cpp_dir = os.path.join(output_native_dir, "jni")
    libs_arm64_dir = os.path.join(output_native_dir, "libs", "arm64-v8a")

    print(f"[*] Thư mục đầu ra: {output_native_dir}")
    print(f"[*] Đang xử lý mã hóa với Encrypted JNI Metadata...")

    total_files = 0
    total_strings = 0
    for root, dirs, files in os.walk(folder_path):
        if "output" in dirs:
            dirs.remove("output")

        for file in files:
            if file.endswith(".smali"):
                full_path = os.path.join(root, file)
                count = process_smali_file(full_path, cpp_dir, libs_arm64_dir)
                total_strings += count
                total_files += 1

    print("\n" + "="*50)
    if total_strings > 0:
        print(f"[✓] ĐÃ MÃ HÓA THÀNH CÔNG {total_strings} CHUỖI TRONG {total_files} FILE .SMALI!")
        print(f" Thư viện Native (.so) xuất tại: {libs_arm64_dir}")
        print(f" [*] Đã ẩn hoàn toàn tên Class, Method và Signature trong file .so")
    else:
        print(f"[!] KHÔNG CÓ CHUỖI 'const-string' NÀO ĐƯỢC MÃ HÓA!")
    print("="*50)

if __name__ == "__main__":
    main()

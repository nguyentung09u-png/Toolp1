import os
import re
import random
import string
import subprocess

def generate_random_identifier(min_len=8, max_len=12):
    length = random.randint(min_len, max_len)
    first_char = random.choice(string.ascii_letters)
    rest_chars = ''.join(random.choices(string.ascii_letters + string.digits, k=length - 1))
    return first_char + rest_chars

def encrypt_to_cpp_byte_array(s, key):
    """Mã hóa chuỗi sang mảng Byte XOR có ký tự kết thúc \\0"""
    encoded_bytes = [ord(c) ^ key for c in s] + [0 ^ key]
    array_str = "{" + ", ".join(f"0x{b:02X}" for b in encoded_bytes) + "}"
    return array_str, len(encoded_bytes)

def create_cpp_source_full_encrypted(full_class_path, method_name, method_sig):
    key = random.randint(0x11, 0xFF)

    # Danh sách toàn bộ chuỗi JNI Reflection cần giấu khỏi .rodata
    strings_to_encrypt = {
        "CLS_META": full_class_path,
        "MTH_META": method_name,
        "SIG_META": method_sig,
        "ACT_THREAD": "android/app/ActivityThread",
        "CURR_APP": "currentApplication",
        "SIG_APP": "()Landroid/app/Application;",
        "CTX_CLS": "android/content/Context",
        "GET_RES": "getResources",
        "SIG_RES": "()Landroid/content/res/Resources;",
        "GET_PKG": "getPackageName",
        "SIG_PKG": "()Ljava/lang/String;",
        "RES_CLS": "android/content/res/Resources",
        "GET_IDENT": "getIdentifier",
        "SIG_IDENT": "(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I",
        "STR_TYPE": "string",
        "GET_STR": "getString",
        "SIG_GET_STR": "(I)Ljava/lang/String;",
        "B64_CLS": "android/util/Base64",
        "DEC_MTH": "decode",
        "SIG_DEC": "(Ljava/lang/String;I)[B",
        "JAVA_STR": "java/lang/String",
        "INIT_MTH": "<init>",
        "SIG_INIT": "([BLjava/lang/String;)V",
        "UTF8_STR": "UTF-8"
    }

    cpp_arrays_def = []
    for var_prefix, text_val in strings_to_encrypt.items():
        arr_str, arr_len = encrypt_to_cpp_byte_array(text_val, key)
        cpp_arrays_def.append(f"static const unsigned char ENC_{var_prefix}[] = {arr_str};")

    arrays_code = "\n".join(cpp_arrays_def)
    hidden_func_impl = generate_random_identifier(10, 14)

    return f"""#include <jni.h>
#include <string.h>
#include <stdlib.h>

#define OBF_KEY {hex(key)}

// Toàn bộ chuỗi đã hóa thành mảng Byte XOR
{arrays_code}

// Macro giải mã chuỗi trực tiếp lên Stack RAM (Không để lại dấu vết trong .rodata)
#define STACK_STR(var_name, enc_array) \\
    char var_name[sizeof(enc_array)]; \\
    for(size_t _i = 0; _i < sizeof(enc_array); _i++) {{ \\
        var_name[_i] = (char)(enc_array[_i] ^ OBF_KEY); \\
    }}

static jstring {hidden_func_impl}(JNIEnv *env, jclass clazz, jstring p0) {{
    if (!p0) return env->NewStringUTF("");

    #define CHECK_EXC() if (env->ExceptionCheck()) {{ env->ExceptionClear(); return p0; }}

    // 1. ActivityThread.currentApplication()
    STACK_STR(s_act_thread, ENC_ACT_THREAD);
    jclass threadCls = env->FindClass(s_act_thread);
    CHECK_EXC();
    if (!threadCls) return p0;

    STACK_STR(s_curr_app, ENC_CURR_APP);
    STACK_STR(s_sig_app, ENC_SIG_APP);
    jmethodID currentAppMethod = env->GetStaticMethodID(threadCls, s_curr_app, s_sig_app);
    CHECK_EXC();
    if (!currentAppMethod) return p0;

    jobject app = env->CallStaticObjectMethod(threadCls, currentAppMethod);
    CHECK_EXC();
    if (!app) return p0;

    // 2. Context.getResources() & getPackageName()
    STACK_STR(s_ctx_cls, ENC_CTX_CLS);
    jclass contextCls = env->FindClass(s_ctx_cls);
    CHECK_EXC();

    STACK_STR(s_get_res, ENC_GET_RES);
    STACK_STR(s_sig_res, ENC_SIG_RES);
    jmethodID getResMethod = env->GetMethodID(contextCls, s_get_res, s_sig_res);
    CHECK_EXC();
    jobject res = env->CallObjectMethod(app, getResMethod);
    CHECK_EXC();
    if (!res) return p0;

    STACK_STR(s_get_pkg, ENC_GET_PKG);
    STACK_STR(s_sig_pkg, ENC_SIG_PKG);
    jmethodID getPkgMethod = env->GetMethodID(contextCls, s_get_pkg, s_sig_pkg);
    CHECK_EXC();
    jstring pkgName = (jstring)env->CallObjectMethod(app, getPkgMethod);
    CHECK_EXC();

    // 3. Resources.getIdentifier(p0, "string", pkgName)
    STACK_STR(s_res_cls, ENC_RES_CLS);
    jclass resCls = env->FindClass(s_res_cls);
    CHECK_EXC();

    STACK_STR(s_get_ident, ENC_GET_IDENT);
    STACK_STR(s_sig_ident, ENC_SIG_IDENT);
    jmethodID getIdentMethod = env->GetMethodID(resCls, s_get_ident, s_sig_ident);
    CHECK_EXC();

    STACK_STR(s_str_type, ENC_STR_TYPE);
    jstring strType = env->NewStringUTF(s_str_type);
    jint resId = env->CallIntMethod(res, getIdentMethod, p0, strType, pkgName);
    CHECK_EXC();

    if (resId == 0) return p0;

    // 4. Resources.getString(resId)
    STACK_STR(s_get_str, ENC_GET_STR);
    STACK_STR(s_sig_get_str, ENC_SIG_GET_STR);
    jmethodID getStrMethod = env->GetMethodID(resCls, s_get_str, s_sig_get_str);
    CHECK_EXC();
    jstring base64Str = (jstring)env->CallObjectMethod(res, getStrMethod, resId);
    CHECK_EXC();
    if (!base64Str) return p0;

    // 5. Base64.decode(base64Str, 0)
    STACK_STR(s_b64_cls, ENC_B64_CLS);
    jclass b64Cls = env->FindClass(s_b64_cls);
    CHECK_EXC();

    STACK_STR(s_dec_mth, ENC_DEC_MTH);
    STACK_STR(s_sig_dec, ENC_SIG_DEC);
    jmethodID decodeMethod = env->GetStaticMethodID(b64Cls, s_dec_mth, s_sig_dec);
    CHECK_EXC();
    jobject byteArray = env->CallStaticObjectMethod(b64Cls, decodeMethod, base64Str, 0);
    CHECK_EXC();
    if (!byteArray) return p0;

    // 6. new String(byteArray, "UTF-8")
    STACK_STR(s_java_str, ENC_JAVA_STR);
    jclass stringCls = env->FindClass(s_java_str);
    CHECK_EXC();

    STACK_STR(s_init_mth, ENC_INIT_MTH);
    STACK_STR(s_sig_init, ENC_SIG_INIT);
    jmethodID strInitMethod = env->GetMethodID(stringCls, s_init_mth, s_sig_init);
    CHECK_EXC();

    STACK_STR(s_utf8_str, ENC_UTF8_STR);
    jstring utf8Encoding = env->NewStringUTF(s_utf8_str);
    jstring result = (jstring)env->NewObject(stringCls, strInitMethod, byteArray, utf8Encoding);
    CHECK_EXC();

    return result ? result : p0;
}}

extern "C" __attribute__((visibility("default"))) jint JNI_OnLoad(JavaVM *vm, void *reserved) {{
    JNIEnv *env = NULL;
    if (vm->GetEnv((void **)&env, JNI_VERSION_1_6) != JNI_OK) {{
        return JNI_ERR;
    }}

    STACK_STR(cls_name, ENC_CLS_META);
    STACK_STR(mth_name, ENC_MTH_META);
    STACK_STR(mth_sig, ENC_SIG_META);

    jclass clazz = env->FindClass(cls_name);
    if (!clazz) return JNI_ERR;

    JNINativeMethod methods[] = {{
        {{mth_name, mth_sig, (void *){hidden_func_impl}}}
    }};

    if (env->RegisterNatives(clazz, methods, 1) < 0) {{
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
            return True, f"OK -> {os.path.basename(output_so_path)}"
        else:
            return False, f"Lỗi Clang: {res.stderr}"
    except Exception as e:
        return False, f"Lỗi build: {str(e)}"

def process_smali_file(file_path, cpp_dir, libs_arm64_dir):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    content = content.lstrip('\ufeff')

    if "# OLLVM_FULL_ENCRYPTED_BRIDGE" in content:
        print("[-] File này đã được chuyển sang Native từ trước đó!")
        return 0

    class_match = re.search(r'\.class\s+.*?L([^;\s]+);', content)
    if not class_match:
        print("[-] Không tìm thấy khai báo .class")
        return 0

    full_class_path = class_match.group(1)
    parts = full_class_path.split("/")
    class_name = parts[-1]

    method_match = re.search(
        r'\.method\s+[\w\s]*?([a-zA-Z0-9_\$]+)\s*\(\s*Ljava/lang/String;\s*\)\s*Ljava/lang/String;', 
        content
    )
    if not method_match:
        print("[-] Không tìm thấy method dạng (String) -> String trong file Smali.")
        return 0

    method_name = method_match.group(1)
    method_sig = "(Ljava/lang/String;)Ljava/lang/String;"
    lib_name = generate_random_identifier(8, 12)

    clinit_code = f"""
.method static constructor <clinit>()V
    .registers 1

    const-string v0, "{lib_name}"
    invoke-static {{v0}}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V

    return-void
.end method
"""

    target_method_pattern = re.compile(
        rf'(\.method\s+[\w\s]*?{re.escape(method_name)}\s*\(\s*Ljava/lang/String;\s*\)\s*Ljava/lang/String;.*?\.end\s+method)',
        re.DOTALL
    )

    native_method_def = f""".method public static native {method_name}(Ljava/lang/String;)Ljava/lang/String;
.end method"""

    if target_method_pattern.search(content):
        new_content = target_method_pattern.sub(native_method_def, content)
    else:
        print("[-] Không thể thay thế thân hàm giải mã.")
        return 0

    if ".method static constructor <clinit>()V" not in new_content:
        super_match = re.search(r'\.super\s+[^\n]+', new_content)
        if super_match:
            pos = super_match.end()
            new_content = new_content[:pos] + "\n" + clinit_code + new_content[pos:]
        else:
            new_content = clinit_code + new_content

    new_content = "# OLLVM_FULL_ENCRYPTED_BRIDGE\n" + new_content

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    os.makedirs(cpp_dir, exist_ok=True)
    cpp_file_path = os.path.join(cpp_dir, f"{lib_name}.cpp")
    
    cpp_code = create_cpp_source_full_encrypted(
        full_class_path, 
        method_name, 
        method_sig
    )
    
    with open(cpp_file_path, "w", encoding="utf-8") as f:
        f.write(cpp_code)

    output_so_path = os.path.join(libs_arm64_dir, f"lib{lib_name}.so")
    success, log_msg = build_so_file(cpp_file_path, output_so_path, libs_arm64_dir)

    print(f"[+] Đã mã hóa 100% C++ Strings | Class: {class_name} | Method: {method_name}")
    print(f" ├─ Zero Plaintext Strings (Stack XOR Protected)")
    print(f" └─ Thư viện xuất: lib{lib_name}.so ({log_msg})")
    return 1

def main():
    path_input = input("Nhập đường dẫn thư mục hoặc file .smali chứa hàm giải mã: ").strip().strip('"')

    if not os.path.exists(path_input):
        print("[-] Đường dẫn không tồn tại!")
        return

    smali_dir = os.path.dirname(path_input) if os.path.isfile(path_input) else path_input
    output_native_dir = os.path.join(smali_dir, "output")
    cpp_dir = os.path.join(output_native_dir, "jni")
    libs_arm64_dir = os.path.join(output_native_dir, "libs", "arm64-v8a")

    print(f"[*] Thư mục đầu ra: {output_native_dir}")
    print(f"[*] Đang mã hóa 100% chuỗi C++ sang Stack Byte XOR...")

    total_files = 0
    if os.path.isfile(path_input):
        if path_input.endswith(".smali"):
            if process_smali_file(path_input, cpp_dir, libs_arm64_dir) > 0:
                total_files = 1
    else:
        for root, dirs, files in os.walk(path_input):
            if "output" in dirs:
                dirs.remove("output")
            for file in files:
                if file.endswith(".smali"):
                    full_path = os.path.join(root, file)
                    if process_smali_file(full_path, cpp_dir, libs_arm64_dir) > 0:
                        total_files += 1

    print("\n" + "="*50)
    if total_files > 0:
        print(f"[✓] HOÀN TẤT CHO {total_files} FILE SMALI!")
        print(f" Thư viện .so xuất tại: {libs_arm64_dir}")
        print(f" [*] Đã ẩn hoàn toàn chuỗi văn bản khỏi lệnh `strings`!")
    else:
        print(f"[!] KHÔNG TÌM THẤY HÀM GIẢI MÃ PHÙ HỢP HOẶC FILE ĐÃ ĐƯỢC XỬ LÝ RỒI!")
    print("="*50)

if __name__ == "__main__":
    main()

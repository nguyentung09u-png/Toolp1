import os
import re
import random
import string
import subprocess
import uuid


def generate_random_identifier(min_len=8, max_len=12):
    length = random.randint(min_len, max_len)
    first_char = random.choice(string.ascii_letters)
    rest_chars = ''.join(random.choices(string.ascii_letters + string.digits, k=length - 1))
    return first_char + rest_chars


def generate_random_package(depth=2):
    return "/".join(generate_random_identifier(5, 8) for _ in range(depth))


def generate_long_asset_name(length=200):
    chars = string.ascii_letters + string.digits
    rand_str = ''.join(random.choices(chars, k=length))
    ext = random.choice([".ttf", ".json", ".dat"])
    return rand_str + ext


def get_random_label(prefix="lbl"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def build_smali_string_builder(target_str):
    lines = [
        "    new-instance v0, Ljava/lang/StringBuilder;",
        "    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V"
    ]
    for char in target_str:
        escaped_char = char.replace('\\', '\\\\').replace('"', '\\"')
        lines.append(f'    const-string v1, "{escaped_char}"')
        lines.append('    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;')
    lines.append('    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;')
    lines.append('    move-result-object v0')
    return "\n".join(lines)


def encrypt_to_cpp_byte_array(s, key):
    encoded_bytes = [ord(c) ^ key for c in s] + [0 ^ key]
    array_str = "{" + ", ".join(f"0x{b:02X}" for b in encoded_bytes) + "}"
    return array_str, len(encoded_bytes)


def extract_aes_key_iv(content):
    """Trích xuất AES key & IV (2 chuỗi 16 ký tự alphanumeric) từ smali helper."""
    matches = re.findall(r'const-string\s+v\d+,\s*"([A-Za-z0-9]{16})"', content)
    seen = []
    for m in matches:
        if m not in seen:
            seen.append(m)
    if len(seen) >= 2:
        return seen[0], seen[1]
    return None, None


def generate_asset_loader_smali(package_path, class_name, method_name):
    c_0 = get_random_label("cond")
    c_1 = get_random_label("cond")
    c_2 = get_random_label("cond")
    g_0 = get_random_label("goto")
    t_start = get_random_label("try_start")
    t_end = get_random_label("try_end")
    t_catch = get_random_label("catch")

    return f""".class public L{package_path}/{class_name};
.super Ljava/lang/Object;

.method public constructor <init>()V
    .registers 1
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static {method_name}(Ljava/lang/String;)V
    .registers 8

    :{t_start}
    invoke-static {{}}, Landroid/app/ActivityThread;->currentApplication()Landroid/app/Application;
    move-result-object v0

    if-nez v0, :{c_0}
    return-void

    :{c_0}
    invoke-virtual {{v0}}, Landroid/content/Context;->getCacheDir()Ljava/io/File;
    move-result-object v1

    new-instance v2, Ljava/io/File;
    invoke-direct {{v2, v1, p0}}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {{v2}}, Ljava/io/File;->exists()Z
    move-result v3

    if-nez v3, :{c_2}

    invoke-virtual {{v0}}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;
    move-result-object v0
    invoke-virtual {{v0, p0}}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;
    move-result-object v0

    new-instance v3, Ljava/io/FileOutputStream;
    invoke-direct {{v3, v2}}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V

    const/16 v4, 0x1000
    new-array v4, v4, [B

    :{g_0}
    invoke-virtual {{v0, v4}}, Ljava/io/InputStream;->read([B)I
    move-result v5
    const/4 v6, -0x1

    if-ne v5, v6, :{c_1}

    invoke-virtual {{v0}}, Ljava/io/InputStream;->close()V
    invoke-virtual {{v3}}, Ljava/io/FileOutputStream;->flush()V
    invoke-virtual {{v3}}, Ljava/io/FileOutputStream;->close()V

    goto :{c_2}

    :{c_1}
    const/4 v6, 0x0
    invoke-virtual {{v3, v4, v6, v5}}, Ljava/io/FileOutputStream;->write([BII)V

    goto :{g_0}

    :{c_2}
    invoke-virtual {{v2}}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;
    move-result-object v0
    invoke-static {{v0}}, Ljava/lang/System;->load(Ljava/lang/String;)V
    :{t_end}
    .catch Ljava/lang/Exception; {{:{t_start} .. :{t_end}}} :{t_catch}

    :{t_catch}
    return-void
.end method
"""


def create_cpp_source_full_encrypted(full_class_path, method_name, method_sig,
                                       aes_key_str, aes_iv_str):
    key = random.randint(0x11, 0xFF)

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
        "UTF8_STR": "UTF-8",
        # === AES Decrypt qua JNI ===
        "SK_SPEC_CLS": "javax/crypto/spec/SecretKeySpec",
        "IV_SPEC_CLS": "javax/crypto/spec/IvParameterSpec",
        "CIPHER_CLS": "javax/crypto/Cipher",
        "AES_ALG": "AES",
        "TRANSFORMATION": "AES/CBC/PKCS5Padding",
        "GET_INSTANCE": "getInstance",
        "SIG_GET_INSTANCE": "(Ljava/lang/String;)Ljavax/crypto/Cipher;",
        "CIPHER_INIT": "init",
        "SIG_CIPHER_INIT": "(ILjava/security/Key;Ljava/security/spec/AlgorithmParameterSpec;)V",
        "DO_FINAL": "doFinal",
        "SIG_DO_FINAL": "([B)[B",
        "SK_INIT_SIG": "([BLjava/lang/String;)V",
        "IV_INIT_SIG": "([B)V",
        # === AES key & IV (từ helper smali) ===
        "AES_KEY": aes_key_str,
        "AES_IV": aes_iv_str,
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
#include <android/log.h>

#define LOG_TAG "JNI_BRIDGE"
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, LOG_TAG, __VA_ARGS__)

#define OBF_KEY {hex(key)}

{arrays_code}

#define STACK_STR(var_name, enc_array) \\
    char var_name[sizeof(enc_array)]; \\
    for(size_t _i = 0; _i < sizeof(enc_array); _i++) {{ \\
        var_name[_i] = (char)(enc_array[_i] ^ OBF_KEY); \\
    }}

static jstring {hidden_func_impl}(JNIEnv *env, jclass clazz, jstring p0) {{
    if (!p0) return env->NewStringUTF("");

    #define CHECK_EXC() if (env->ExceptionCheck()) {{ env->ExceptionClear(); return p0; }}

    // ========== 1. Lấy Application context ==========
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

    STACK_STR(s_ctx_cls, ENC_CTX_CLS);
    jclass contextCls = env->FindClass(s_ctx_cls);
    CHECK_EXC();

    // ========== 2. Lấy Resources ==========
    STACK_STR(s_get_res, ENC_GET_RES);
    STACK_STR(s_sig_res, ENC_SIG_RES);
    jmethodID getResMethod = env->GetMethodID(contextCls, s_get_res, s_sig_res);
    CHECK_EXC();
    jobject res = env->CallObjectMethod(app, getResMethod);
    CHECK_EXC();
    if (!res) return p0;

    // ========== 3. Lấy Package Name ==========
    STACK_STR(s_get_pkg, ENC_GET_PKG);
    STACK_STR(s_sig_pkg, ENC_SIG_PKG);
    jmethodID getPkgMethod = env->GetMethodID(contextCls, s_get_pkg, s_sig_pkg);
    CHECK_EXC();
    jstring pkgName = (jstring)env->CallObjectMethod(app, getPkgMethod);
    CHECK_EXC();

    // ========== 4. Tra Resource ID từ tên ==========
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

    // ========== 5. Lấy chuỗi Base64 từ resource ==========
    STACK_STR(s_get_str, ENC_GET_STR);
    STACK_STR(s_sig_get_str, ENC_SIG_GET_STR);
    jmethodID getStrMethod = env->GetMethodID(resCls, s_get_str, s_sig_get_str);
    CHECK_EXC();
    jstring base64Str = (jstring)env->CallObjectMethod(res, getStrMethod, resId);
    CHECK_EXC();
    if (!base64Str) return p0;

    // ========== 6. Base64 decode ==========
    STACK_STR(s_b64_cls, ENC_B64_CLS);
    jclass b64Cls = env->FindClass(s_b64_cls);
    CHECK_EXC();

    STACK_STR(s_dec_mth, ENC_DEC_MTH);
    STACK_STR(s_sig_dec, ENC_SIG_DEC);
    jmethodID decodeMethod = env->GetStaticMethodID(b64Cls, s_dec_mth, s_sig_dec);
    CHECK_EXC();
    jbyteArray byteArray = (jbyteArray)env->CallStaticObjectMethod(b64Cls, decodeMethod, base64Str, 0);
    CHECK_EXC();
    if (!byteArray) return p0;

    // ========== 7. AES-CBC Decrypt (bước còn thiếu!) ==========
    STACK_STR(s_sk_spec_cls, ENC_SK_SPEC_CLS);
    jclass skSpecCls = env->FindClass(s_sk_spec_cls);
    CHECK_EXC();
    if (!skSpecCls) return p0;

    STACK_STR(s_iv_spec_cls, ENC_IV_SPEC_CLS);
    jclass ivSpecCls = env->FindClass(s_iv_spec_cls);
    CHECK_EXC();
    if (!ivSpecCls) return p0;

    STACK_STR(s_cipher_cls, ENC_CIPHER_CLS);
    jclass cipherCls = env->FindClass(s_cipher_cls);
    CHECK_EXC();
    if (!cipherCls) return p0;

    // Tạo key bytes (16 bytes)
    STACK_STR(s_aes_key, ENC_AES_KEY);
    jbyteArray keyBytes = env->NewByteArray(16);
    env->SetByteArrayRegion(keyBytes, 0, 16, (const jbyte*)s_aes_key);

    // Tạo IV bytes (16 bytes)
    STACK_STR(s_aes_iv, ENC_AES_IV);
    jbyteArray ivBytes = env->NewByteArray(16);
    env->SetByteArrayRegion(ivBytes, 0, 16, (const jbyte*)s_aes_iv);

    // new SecretKeySpec(keyBytes, "AES")
    STACK_STR(s_aes_alg, ENC_AES_ALG);
    jstring aesAlgStr = env->NewStringUTF(s_aes_alg);
    STACK_STR(s_sk_init_sig, ENC_SK_INIT_SIG);
    jmethodID skInitMth = env->GetMethodID(skSpecCls, "<init>", s_sk_init_sig);
    CHECK_EXC();
    jobject skSpec = env->NewObject(skSpecCls, skInitMth, keyBytes, aesAlgStr);
    CHECK_EXC();
    if (!skSpec) return p0;

    // new IvParameterSpec(ivBytes)
    STACK_STR(s_iv_init_sig, ENC_IV_INIT_SIG);
    jmethodID ivInitMth = env->GetMethodID(ivSpecCls, "<init>", s_iv_init_sig);
    CHECK_EXC();
    jobject ivSpec = env->NewObject(ivSpecCls, ivInitMth, ivBytes);
    CHECK_EXC();
    if (!ivSpec) return p0;

    // Cipher.getInstance("AES/CBC/PKCS5Padding")
    STACK_STR(s_transformation, ENC_TRANSFORMATION);
    jstring transformation = env->NewStringUTF(s_transformation);
    STACK_STR(s_get_instance, ENC_GET_INSTANCE);
    STACK_STR(s_sig_get_instance, ENC_SIG_GET_INSTANCE);
    jmethodID getInstanceMth = env->GetStaticMethodID(cipherCls, s_get_instance, s_sig_get_instance);
    CHECK_EXC();
    jobject cipher = env->CallStaticObjectMethod(cipherCls, getInstanceMth, transformation);
    CHECK_EXC();
    if (!cipher) return p0;

    // cipher.init(Cipher.DECRYPT_MODE=2, skSpec, ivSpec)
    STACK_STR(s_cipher_init, ENC_CIPHER_INIT);
    STACK_STR(s_sig_cipher_init, ENC_SIG_CIPHER_INIT);
    jmethodID cipherInitMth = env->GetMethodID(cipherCls, s_cipher_init, s_sig_cipher_init);
    CHECK_EXC();
    env->CallVoidMethod(cipher, cipherInitMth, 2, skSpec, ivSpec);
    CHECK_EXC();

    // decryptedBytes = cipher.doFinal(byteArray)
    STACK_STR(s_do_final, ENC_DO_FINAL);
    STACK_STR(s_sig_do_final, ENC_SIG_DO_FINAL);
    jmethodID doFinalMth = env->GetMethodID(cipherCls, s_do_final, s_sig_do_final);
    CHECK_EXC();
    jbyteArray decryptedBytes = (jbyteArray)env->CallObjectMethod(cipher, doFinalMth, byteArray);
    CHECK_EXC();
    if (!decryptedBytes) return p0;

    // ========== 8. new String(decryptedBytes, "UTF-8") ==========
    STACK_STR(s_java_str, ENC_JAVA_STR);
    jclass stringCls = env->FindClass(s_java_str);
    CHECK_EXC();

    STACK_STR(s_init_mth, ENC_INIT_MTH);
    STACK_STR(s_sig_init, ENC_SIG_INIT);
    jmethodID strInitMethod = env->GetMethodID(stringCls, s_init_mth, s_sig_init);
    CHECK_EXC();

    STACK_STR(s_utf8_str, ENC_UTF8_STR);
    jstring utf8Encoding = env->NewStringUTF(s_utf8_str);
    jstring result = (jstring)env->NewObject(stringCls, strInitMethod, decryptedBytes, utf8Encoding);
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
        {{(char*)mth_name, (char*)mth_sig, (void *){hidden_func_impl}}}
    }};

    if (env->RegisterNatives(clazz, methods, 1) < 0) {{
        return JNI_ERR;
    }}

    return JNI_VERSION_1_6;
}}
"""


def build_so_file(cpp_file_path, output_so_path):
    os.makedirs(os.path.dirname(output_so_path), exist_ok=True)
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


def process_smali_file(file_path, base_smali_dir, cpp_dir, assets_dir):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    content = content.lstrip('\ufeff')

    if "# OLLVM_FULL_ENCRYPTED_BRIDGE" in content:
        print("[-] File này đã được xử lý trước đó!")
        return 0

    class_match = re.search(r'\.class\s+.*?L([^;\s]+);', content)
    if not class_match:
        print("[-] Không tìm thấy khai báo .class")
        return 0

    full_class_path = class_match.group(1)
    class_name = full_class_path.split("/")[-1]

    method_match = re.search(
        r'\.method\s+[\w\s]*?([a-zA-Z0-9_\$]+)\s*\(\s*Ljava/lang/String;\s*\)\s*Ljava/lang/String;',
        content
    )
    if not method_match:
        print("[-] Không tìm thấy method dạng (String) -> String.")
        return 0

    method_name = method_match.group(1)
    method_sig = "(Ljava/lang/String;)Ljava/lang/String;"

    # ✅ Trích xuất AES key/IV từ chính file helper này
    aes_key, aes_iv = extract_aes_key_iv(content)
    if not aes_key or not aes_iv:
        print("[-] Không trích xuất được AES key/IV. Bỏ qua file này.")
        return 0
    print(f"[*] AES Key: {aes_key}")
    print(f"[*] AES IV:  {aes_iv}")

    asset_file_name = generate_long_asset_name(200)
    loader_pkg = generate_random_package(depth=2)
    loader_class = generate_random_identifier(8, 12)
    loader_method = generate_random_identifier(8, 12)
    loader_full_path = f"{loader_pkg}/{loader_class}"

    loader_smali_code = generate_asset_loader_smali(loader_pkg, loader_class, loader_method)
    loader_file_dir = os.path.join(base_smali_dir, loader_pkg)
    os.makedirs(loader_file_dir, exist_ok=True)

    loader_smali_path = os.path.join(loader_file_dir, f"{loader_class}.smali")
    with open(loader_smali_path, "w", encoding="utf-8") as f:
        f.write(loader_smali_code)

    sb_smali_code = build_smali_string_builder(asset_file_name)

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

    clinit_call_code = f"""{sb_smali_code}
    invoke-static {{v0}}, L{loader_full_path};->{loader_method}(Ljava/lang/String;)V"""

    if ".method static constructor <clinit>()V" in new_content:
        def update_clinit(match):
            clinit_body = match.group(0)
            reg_match = re.search(r'(\.(?:registers|locals))\s+(\d+)', clinit_body)
            if reg_match:
                reg_type = reg_match.group(1)
                reg_count = int(reg_match.group(2))
                if reg_type == ".registers" and reg_count < 2:
                    clinit_body = re.sub(r'\.registers\s+\d+', '.registers 2', clinit_body, count=1)
                elif reg_type == ".locals" and reg_count < 2:
                    clinit_body = re.sub(r'\.locals\s+\d+', '.locals 2', clinit_body, count=1)

                clinit_body = re.sub(
                    r'(\.(?:registers|locals)\s+\d+)',
                    rf'\1\n\n{clinit_call_code}\n',
                    clinit_body,
                    count=1
                )
            else:
                clinit_body = re.sub(
                    r'(\.method static constructor <clinit>\(\)V)',
                    rf'\1\n    .registers 2\n\n{clinit_call_code}\n',
                    clinit_body,
                    count=1
                )
            return clinit_body

        new_content = re.sub(
            r'\.method static constructor <clinit>\(\)V.*?\.end method',
            update_clinit,
            new_content,
            flags=re.DOTALL
        )
    else:
        clinit_code = f"""
.method static constructor <clinit>()V
    .registers 2

{clinit_call_code}

    return-void
.end method
"""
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
    cpp_file_name = generate_random_identifier(8, 12)
    cpp_file_path = os.path.join(cpp_dir, f"{cpp_file_name}.cpp")

    cpp_code = create_cpp_source_full_encrypted(
        full_class_path,
        method_name,
        method_sig,
        aes_key_str=aes_key,
        aes_iv_str=aes_iv
    )

    with open(cpp_file_path, "w", encoding="utf-8") as f:
        f.write(cpp_code)

    output_so_path = os.path.join(assets_dir, asset_file_name)
    success, log_msg = build_so_file(cpp_file_path, output_so_path)

    print(f"[+] Đã xử lý | Class: {class_name} | Method: {method_name}")
    print(f" ├─ Loader Class & Method : L{loader_full_path};->{loader_method}()")
    print(f" ├─ Asset File (200+ chars): assets/{asset_file_name[:30]}...{asset_file_name[-10:]}")
    print(f" └─ Thư viện biên dịch    : {log_msg}")
    return 1


def main():
    path_input = input("Nhập đường dẫn thư mục hoặc file .smali chứa hàm giải mã: ").strip().strip('"')

    if not os.path.exists(path_input):
        print("[-] Đường dẫn không tồn tại!")
        return

    smali_dir = os.path.dirname(path_input) if os.path.isfile(path_input) else path_input
    output_native_dir = os.path.join(smali_dir, "output")
    cpp_dir = os.path.join(output_native_dir, "jni")
    assets_dir = os.path.join(output_native_dir, "assets")

    total_files = 0
    if os.path.isfile(path_input):
        if path_input.endswith(".smali"):
            if process_smali_file(path_input, smali_dir, cpp_dir, assets_dir) > 0:
                total_files = 1
    else:
        for root, dirs, files in os.walk(path_input):
            if "output" in dirs:
                dirs.remove("output")
            for file in files:
                if file.endswith(".smali"):
                    full_path = os.path.join(root, file)
                    if process_smali_file(full_path, smali_dir, cpp_dir, assets_dir) > 0:
                        total_files += 1

    print("\n" + "=" * 50)
    if total_files > 0:
        print(f"[✓] HOÀN TẤT CHO {total_files} FILE SMALI!")
        print(f" -> File giả danh lưu tại: {assets_dir}")
    else:
        print(f"[!] KHÔNG TÌM THẤY HÀM GIẢI MÃ PHÙ HỢP!")
    print("=" * 50)


if __name__ == "__main__":
    main()
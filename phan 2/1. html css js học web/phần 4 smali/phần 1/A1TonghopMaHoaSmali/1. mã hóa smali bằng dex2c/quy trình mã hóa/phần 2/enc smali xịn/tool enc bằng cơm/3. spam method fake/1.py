import os
import sys

# 24 tên file .so giả lập mang chủ đề Reverse Engineering & Anti-Crack
LIB_NAMES = [
    "anticrack_guard_core_v3",
    "ptrace_anti_debug_shield",
    "dex_integrity_vmp_engine",
    "ssl_pinning_native_verifier",
    "frida_detector_native_core",
    "root_hide_checker_system",
    "memory_dump_protector_v2",
    "syscall_bypasser_guard",
    "kernel_patch_checker_core",
    "inline_hook_detector_v4",
    "art_method_obfuscator_sys",
    "checksum_verifier_native",
    "emulator_sandbox_filter",
    "xposed_module_blocker_v2",
    "key_exchange_sec_native",
    "native_symbol_scrambler",
    "anti_ida_decompiler_shield",
    "java_native_bridge_sec_v1",
    "heavy_vmp_executor_engine",
    "hardware_attestation_core",
    "anti_ghidra_deobf_protector",
    "runtime_code_encryptor_v3",
    "sig_verifier_native_core",
    "anti_unidbg_emulation_layer"
]

# 6 tên method giả dài đúng ~50 ký tự
METHOD_NAMES = [
    "checkIntegrityAntiDebugSecurityShieldCoreEngineV100",  # 50 chars
    "validateNativeEnvironmentAgainstFridaAndPTraceCore01", # 51 chars
    "performAntiCrackCheckAndVerifyChecksumNativeEngine",  # 50 chars
    "initializeVmpProtectionAndAntiDecompilerShieldV20",   # 50 chars
    "detectEmulatorAndRootEnvironmentWithSecurityCore01",  # 51 chars
    "decryptNativePayloadAndVerifySignatureIntegrity01"    # 51 chars
]

def build_smali_load_lib(lib_name):
    """
    Tạo đoạn Smali ghép chuỗi qua StringBuilder và gọi System.loadLibrary
    """
    smali = []
    smali.append("    new-instance v0, Ljava/lang/StringBuilder;")
    smali.append("    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V")
    
    # Cắt từng ký tự để append
    for char in lib_name:
        smali.append(f'    const-string v1, "{char}"')
        smali.append("    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;")
        
    smali.append("    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;")
    smali.append("    move-result-object v0")
    smali.append("    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V")
    return "\n".join(smali)

def generate_fake_methods_block():
    """
    Tạo block chứa đủ 6 fake method, mỗi method có 4 loadLibrary
    """
    methods_smali = []
    lib_idx = 0
    
    for m_name in METHOD_NAMES:
        smali = []
        smali.append(f".method public static {m_name}()V")
        smali.append("    .registers 2")
        smali.append("")
        
        # 4 loadLibrary trong 1 method
        for _ in range(4):
            smali.append(build_smali_load_lib(LIB_NAMES[lib_idx]))
            smali.append("")
            lib_idx += 1
            
        smali.append("    return-void")
        smali.append(".end method")
        methods_smali.append("\n".join(smali))
        
    return "\n\n".join(methods_smali)

def process_smali_directory(dir_path):
    if not os.path.exists(dir_path):
        print(f"[-] Thư mục '{dir_path}' không tồn tại!")
        return

    fake_block = generate_fake_methods_block()
    count = 0

    print(f"[+] Đang tìm kiếm và xử lý các file .smali trong: {dir_path} ...\n")

    for root, dirs, files in os.walk(dir_path):
        for file in files:
            if file.endswith(".smali"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    # Thêm newline nếu cuối file chưa có, sau đó nối khối code fake
                    if not content.endswith("\n"):
                        content += "\n"
                    
                    content += "\n# ================= FAKE DECOY METHODS =================\n"
                    content += fake_block
                    content += "\n"

                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(content)

                    count += 1
                    print(f"[✓] Đã thêm code fake vào: {file_path}")
                except Exception as e:
                    print(f"[!] Lỗi khi xử lý {file_path}: {e}")

    print(f"\n[+] Hoàn thành! Đã chèn vào tổng cộng {count} file .smali.")

if __name__ == "__main__":
    print("=" * 60)
    print("      TOOL CHÈN FAKE METHOD LOADLIBRARY VÀO FILE SMALI")
    print("=" * 60)
    target_dir = input("Nhập đường dẫn thư mục chứa các file .smali: ").strip()
    # Bỏ dấu ngoặc kép nếu người dùng kéo thả thư mục vào
    target_dir = target_dir.strip('"').strip("'")
    
    if target_dir:
        process_smali_directory(target_dir)
    else:
        print("[-] Đường dẫn không được để trống!")

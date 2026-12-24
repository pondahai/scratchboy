import os
import paramiko
import time
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

print(f"[*] 正在連線至 {hostname} 準備編譯 LCD 驅動...")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

def run_cmd(cmd, check_error=True):
    print(f"\\n>>> 執行指令: {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    
    # Stream output for long running tasks like 'make'
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            sys.stdout.write(stdout.channel.recv(1024).decode('utf-8', errors='replace'))
            sys.stdout.flush()
        if stderr.channel.recv_stderr_ready():
            sys.stderr.write(stderr.channel.recv_stderr(1024).decode('utf-8', errors='replace'))
            sys.stderr.flush()
        time.sleep(0.1)
        
    # Read remaining buffer
    if stdout.channel.recv_ready():
        sys.stdout.write(stdout.channel.recv(1024).decode('utf-8', errors='replace'))
    if stderr.channel.recv_stderr_ready():
        sys.stderr.write(stderr.channel.recv_stderr(1024).decode('utf-8', errors='replace'))
        
    status = stdout.channel.recv_exit_status()
    if status != 0 and check_error:
        print(f"\\n[!] 錯誤: 指令失敗，退出碼 {status}")
        sys.exit(1)

# 1. 準備編譯環境與源碼
run_cmd("sudo apt-get update && sudo apt-get install -y cmake git")
run_cmd("rm -rf /home/pi/fbcp-ili9341-src")
run_cmd("git clone https://github.com/juj/fbcp-ili9341.git /home/pi/fbcp-ili9341-src")

# 2. 撰寫 Python 修補程式，精準替換 C++ 與標頭檔代碼
patch_script = """
import re

# 修改 config.h
with open('/home/pi/fbcp-ili9341-src/config.h', 'r') as f:
    content = f.read()

content = content.replace('//#define BACKLIGHT_CONTROL', '#define BACKLIGHT_CONTROL')
content = content.replace('//#define USE_GPU_VSYNC', '#define USE_GPU_VSYNC')
content = content.replace('//#define NO_THROTTLING', '#define NO_THROTTLING')

with open('/home/pi/fbcp-ili9341-src/config.h', 'w') as f:
    f.write(content)

# 修改 fbcp-ili9341.cpp 的 RGB 邏輯
with open('/home/pi/fbcp-ili9341-src/fbcp-ili9341.cpp', 'r') as f:
    cpp_content = f.read()

cpp_content = re.sub(r"uint16_t r = \\(pixel >> 8\\) & 0xFC;", "uint16_t r = (pixel >> 10) & 0x03f;", cpp_content)
cpp_content = re.sub(r"uint16_t g = \\(pixel >> 3\\) & 0xF8;", "uint16_t g = (pixel >> 5) & 0x03f;", cpp_content)
cpp_content = re.sub(r"uint16_t b = \\(pixel << 3\\) & 0xFC;", "uint16_t b = (pixel << 1) & 0x03f;", cpp_content)

with open('/home/pi/fbcp-ili9341-src/fbcp-ili9341.cpp', 'w') as f:
    f.write(cpp_content)

print("[+] C++ 原始碼與 config.h 已成功注入您的專屬修改！")
"""

# 將 Python 修補腳本寫入遠端並執行
print("\\n[*] 正在注入專屬的 C++ 改機代碼...")
sftp = ssh.open_sftp()
with sftp.file('/tmp/patch_fbcp.py', 'w') as f:
    f.write(patch_script)
sftp.close()
run_cmd("python3 /tmp/patch_fbcp.py")

# 3. 執行 CMake 與 Make 編譯
print("\\n[*] 開始進行驅動程式核心編譯...")
cmake_command = (
    "cd /home/pi/fbcp-ili9341-src && mkdir build && cd build && "
    "cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 "
    "-DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=11 "
    "-DGPIO_TFT_BACKLIGHT=13 .. && make -j4"
)
run_cmd(cmake_command)

# 4. 覆蓋舊驅動並重啟服務
print("\\n[*] 編譯完成！正在部署至系統...")
run_cmd("sudo systemctl stop fbcp.service", check_error=False)
run_cmd("sudo cp /home/pi/fbcp-ili9341-src/build/fbcp-ili9341 /home/pi/fbcp-ili9341/build/fbcp-ili9341")
run_cmd("sudo chmod +x /home/pi/fbcp-ili9341/build/fbcp-ili9341")
run_cmd("sudo systemctl start fbcp.service")
run_cmd("systemctl status fbcp.service --no-pager", check_error=False)

print("\\n[+] 任務完成！LCD 驅動程式已重新編譯並上線運行。")
ssh.close()

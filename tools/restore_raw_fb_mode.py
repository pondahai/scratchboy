import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    # 1. 註解掉所有 vc4 顯卡驅動
    "sudo sed -i 's/^dtoverlay=vc4/#dtoverlay=vc4/g' /boot/config.txt",
    
    # 2. 徹底關閉系統內建的 SPI，不讓核心去把持 spidev
    "sudo sed -i 's/^dtparam=spi=on/dtparam=spi=off/g' /boot/config.txt",
    "grep -q '^dtparam=spi=off' /boot/config.txt || echo 'dtparam=spi=off' | sudo tee -a /boot/config.txt > /dev/null",
    
    # 3. 檢查修正後的 config.txt 結尾
    "tail -n 20 /boot/config.txt",
    
    # 4. 重啟
    "sudo reboot"
]

print("[*] 正在執行「原始顯示模式」還原，將釋放被核心把持的顯示與 SPI 資源...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        if "reboot" not in cmd:
            print(stdout.read().decode().strip())
            err = stderr.read().decode().strip()
            if err:
                print(f"Error: {err}")
    except Exception as e:
        print(f"Exception: {e}")

ssh.close()

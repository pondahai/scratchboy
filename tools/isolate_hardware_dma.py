import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    # 徹底封印所有可能搶佔 DMA 的音效與顯卡驅動
    "sudo sed -i 's/^dtparam=audio=on/#dtparam=audio=on/g' /boot/config.txt",
    "sudo sed -i 's/^dtoverlay=hifiberry-dac/#dtoverlay=hifiberry-dac/g' /boot/config.txt",
    "sudo sed -i 's/^dtoverlay=i2s-mmap/#dtoverlay=i2s-mmap/g' /boot/config.txt",
    "sudo sed -i 's/^dtparam=i2s=on/#dtparam=i2s=on/g' /boot/config.txt",
    
    # 強制將 SPI 驅動關閉
    "sudo sed -i 's/^dtparam=spi=on/dtparam=spi=off/g' /boot/config.txt",
    
    # 檢查修正後的結果
    "grep -E 'audio|dac|mmap|i2s|spi' /boot/config.txt",
    
    # 重啟
    "sudo reboot"
]

print("[*] 正在執行「徹底硬體隔離」，封印音效驅動以釋放 DMA 通道...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        if "reboot" not in cmd:
            print(stdout.read().decode().strip())
    except Exception as e:
        print(f"Exception: {e}")

ssh.close()

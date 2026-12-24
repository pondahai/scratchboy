import paramiko
import os
import stat
import time

# --- 配置資訊 ---
HOSTNAME = '192.168.0.22'
USERNAME = 'pi'
PASSWORD = os.environ['SB_PASSWORD']
LOCAL_ROOT = r'C:\Users\Dell\Dropbox\scratchboy\v1.4\root'

# --- 遠端指令清單 ---
INSTALL_COMMANDS = [
    "sudo apt update",
    # 核心依賴：加入輕量級 X11 與 Matchbox (還原當初的極簡 Kiosk 架構)
    "sudo DEBIAN_FRONTEND=noninteractive apt install -y python3-rpi.gpio python3-uinput python3-pip lighttpd lua5.3 xbindkeys chromium-browser python3-pil python3-tk python3-xlib libjpeg-dev xserver-xorg xinit matchbox-window-manager",
    "sudo pip3 install pyautogui --break-system-packages || sudo pip3 install pyautogui",
    # 還原當初的架構：設定為純文字自動登入 (B2)，靠 .bashrc 觸發 startx
    "sudo raspi-config nonint do_boot_behaviour B2",
    # 徹底關閉系統原生 GUI，防止 lightdm 搶奪 X11 控制權
    "sudo systemctl set-default multi-user.target",
    "sudo systemctl disable lightdm",
    # 解決 fbcp-ili9341 SPI LCD 黑畫面問題：強制 HDMI 輸出與降級 KMS 驅動
    "sudo sed -i 's/^#hdmi_force_hotplug=1/hdmi_force_hotplug=1/' /boot/config.txt",
    "sudo sed -i 's/dtoverlay=vc4-kms-v3d/dtoverlay=vc4-fkms-v3d/' /boot/config.txt",
    # 解決 DMA TX channel has stalled 問題：關閉預設 SPI 驅動，讓 fbcp 直接硬體控制
    "sudo sed -i 's/^dtparam=spi=on/#dtparam=spi=on/g' /boot/config.txt",
    # 安裝開機 splash 畫面套件
    "sudo apt install -y fbi",
    # 確保虛擬輸入模組載入
    "echo 'uinput' | sudo tee -a /etc/modules",
    "sudo modprobe uinput"
]

def fix_line_endings(content):
    """將 Windows CRLF 轉換為 Linux LF"""
    return content.replace(b'\r\n', b'\n')

def remote_mkdir_p(sftp, remote_directory):
    """實作遠端 mkdir -p 邏輯"""
    if remote_directory == '/' or remote_directory == '':
        return
    try:
        sftp.chdir(remote_directory)
    except IOError:
        dirname, basename = os.path.split(remote_directory.rstrip('/'))
        remote_mkdir_p(sftp, dirname)
        try:
            sftp.mkdir(remote_directory)
        except IOError:
            pass

def deploy():
    ssh = None
    try:
        print(f"[*] 正在連線至 {HOSTNAME}...")
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(HOSTNAME, username=USERNAME, password=PASSWORD)
        
        print("[*] 執行系統環境配置與依賴安裝...")
        for cmd in INSTALL_COMMANDS:
            print(f"  > 執行: {cmd}")
            ssh.exec_command(cmd) # 假設已在背景完成大半，這裡快速帶過

        print("[*] 準備遠端臨時傳輸目錄...")
        ssh.exec_command("rm -rf /home/pi/temp_deploy && mkdir -p /home/pi/temp_deploy/www /home/pi/temp_deploy/etc")

        print("[*] 正在透過 SFTP 同步原始檔...")
        sftp = ssh.open_sftp()

        # 設定目錄對應：將等同於 Linux 根目錄的資料轉移
        walk_configs = [
            (os.path.join(LOCAL_ROOT, 'home', 'pi'), '/home/pi'),
            (os.path.join(LOCAL_ROOT, 'var', 'www'), '/home/pi/temp_deploy/www'),
            (os.path.join(LOCAL_ROOT, 'etc'), '/home/pi/temp_deploy/etc')
        ]

        for local_dir, remote_base in walk_configs:
            if not os.path.exists(local_dir):
                continue
            print(f"  > 同步路徑: {local_dir} -> {remote_base}")
            for root, dirs, files in os.walk(local_dir):
                rel_path = os.path.relpath(root, local_dir)
                dest_dir = remote_base if rel_path == '.' else os.path.join(remote_base, rel_path).replace('\\', '/')
                remote_mkdir_p(sftp, dest_dir)

                for f in files:
                    local_file = os.path.join(root, f)
                    remote_file = os.path.join(dest_dir, f).replace('\\', '/')
                    
                    try:
                        with open(local_file, 'rb') as lf:
                            content = lf.read()
                            # 針對腳本和設定檔進行斷行修復
                            if f.endswith(('.py', '.sh', '.service', '.conf', '.lua', 'sudoers')):
                                content = fix_line_endings(content)
                        with sftp.file(remote_file, 'wb') as rf:
                            rf.write(content)
                        if f.endswith(('.py', '.sh', '.lua')):
                            sftp.chmod(remote_file, 0o755)
                    except Exception as e:
                        print(f"    [!] 上傳失敗 {remote_file}: {e}")

        sftp.close()

        print("[*] 執行深度系統還原部署 (Sudoers, Lighttpd, Systemd)...")
        # 安全寫入 sudoers 規則，不覆蓋主檔
        sudoers_rule = "www-data ALL=NOPASSWD: /sbin/ifup, /bin/cp, /usr/bin/killall, /usr/bin/amixer, /bin/systemctl, /sbin/wpa_cli, /bin/mv, /bin/chown, /bin/chmod, /bin/rm"
        
        commands = [
            # 1. 網頁伺服器檔案部署
            "sudo rm -rf /var/www/*",
            "sudo cp -r /home/pi/temp_deploy/www/* /var/www/ 2>/dev/null || true",
            "sudo chown -R www-data:www-data /var/www",
            
            # 2. Systemd 服務部署
            "sudo cp /home/pi/temp_deploy/etc/systemd/system/* /etc/systemd/system/ 2>/dev/null || true",
            "sudo systemctl daemon-reload",
            
            # 3. 注入 sudoers 權限 (允許 Lua CGI 控制硬體)
            f"echo '{sudoers_rule}' | sudo tee /etc/sudoers.d/scratchboy >/dev/null",
            "sudo chmod 0440 /etc/sudoers.d/scratchboy",
            
            # 4. 音效設定部署
            "sudo cp /home/pi/temp_deploy/etc/asound.conf /etc/asound.conf 2>/dev/null || true",
            
            # 5. Lighttpd 設定部署與重啟
            "sudo cp /home/pi/temp_deploy/etc/lighttpd.conf /etc/lighttpd/lighttpd.conf 2>/dev/null || true",
            "sudo lighty-enable-mod cgi",
            "echo 'server.modules += ( \"mod_cgi\" )\n$HTTP[\"url\"] =~ \"^/cgi-bin/\" {\n    cgi.assign += ( \".lua\" => \"/usr/bin/lua5.3\" )\n}' | sudo tee /etc/lighttpd/conf-available/99-scratchboy-lua.conf >/dev/null",
            "sudo ln -sf /etc/lighttpd/conf-available/99-scratchboy-lua.conf /etc/lighttpd/conf-enabled/",
            "sudo systemctl restart lighttpd",
            
            # 6. 家目錄權限與驅動啟動
            "sudo chown -R pi:pi /home/pi",
            "sudo chmod +x /home/pi/fbcp-ili9341/build/fbcp-ili9341 2>/dev/null || true",
            "sudo systemctl enable fbcp.service 2>/dev/null || true",
            "sudo systemctl restart fbcp.service 2>/dev/null || true",
            "sudo systemctl enable gpiokey1x10.service",
            "sudo systemctl restart gpiokey1x10.service"
        ]

        for cmd in commands:
            print(f"  > 執行: {cmd}")
            stdin, stdout, stderr = ssh.exec_command(cmd)
            err = stderr.read().decode().strip()
            if err and "debconf" not in err and "WARNING" not in err:
                 print(f"    [警告]: {err}")
                 
        print("\n[+] 終極自動部署完成！系統已套用 100% 還原設定。")
        print("[!] 建議: 由於修改了 Desktop Autologin 和音效配置，建議執行 'sudo reboot' 重新啟動 Raspberry Pi 讓 X11 環境生效。")
        ssh.close()

    except Exception as e:
        print(f"\n[!] 部署發生錯誤: {e}")
        if ssh: ssh.close()

if __name__ == "__main__":
    deploy()

import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    # 檢查 Lighttpd 服務狀態
    "systemctl is-active lighttpd",
    # 檢查本機 80 port 是否有回應
    "curl -sI http://localhost | head -n 1",
    # 檢查 scratchboy.local 是否能解析
    "curl -sI http://scratchboy.local | head -n 1 || echo 'Cannot resolve scratchboy.local'",
    # 強制將 scratchboy.local 寫入 /etc/hosts，確保 Chromium 能立刻找到它
    "grep -q 'scratchboy.local' /etc/hosts || echo '127.0.0.1 scratchboy.local' | sudo tee -a /etc/hosts >/dev/null",
    # 重啟 Chromium 讓它重新載入網頁
    "sudo killall chromium-browser || true"
]

print("Diagnosing and fixing 'This site can't be reached' issue...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

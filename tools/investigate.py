import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "systemctl status lighttpd --no-pager",
    "ps aux | grep chromium | grep -v grep",
    "ls -l /home/pi/fbcp-ili9341/build/fbcp-ili9341",
    "file /home/pi/fbcp-ili9341/build/fbcp-ili9341",
    "journalctl -u fbcp -n 20 --no-pager"
]

print("Investigating issues...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

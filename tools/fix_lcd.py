import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "sudo chmod +x /home/pi/fbcp-ili9341/build/fbcp-ili9341",
    "sudo systemctl enable fbcp.service",
    "sudo systemctl restart fbcp.service",
    "systemctl status fbcp.service --no-pager",
    "# Reload Chromium just in case",
    "export DISPLAY=:0 && xdotool key F5 || true",
    "sudo killall chromium-browser || true"
]

print("Applying LCD fixes...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err and "no process found" not in err and "xdotool" not in err:
        print(f"Error: {err}")

ssh.close()

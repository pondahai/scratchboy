import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

def check():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname, username=username, password=password)
    
    commands = [
        "echo '--- Try Import with DISPLAY=:0 ---' && DISPLAY=:0 python3 -c 'import pyautogui; print(\"Success with DISPLAY=:0\")' 2>&1 || echo 'Still failed'",
        "echo '--- Check Xorg Process ---' && ps aux | grep -E 'Xorg|X11' | grep -v grep || echo 'No X Server found'",
        "echo '--- Check Lighttpd Port 80 ---' && sudo netstat -tulpn | grep :80 || echo 'Port 80 is not listening'"
    ]
    
    for cmd in commands:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode())
    
    ssh.close()

if __name__ == "__main__":
    check()

import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

try:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname, username=username, password=password, timeout=10)

    commands = [
        "cat /boot/cmdline.txt",
        "lsmod | grep -E 'fb|spi|ili|fbtft'",
        "systemctl status fbcp.service --no-pager",
        "cat /boot/config.txt | grep overscan"
    ]

    for cmd in commands:
        print(f'\\n--- {cmd} ---')
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode().strip())
        err = stderr.read().decode().strip()
        if err:
            print(f"Error: {err}")

    ssh.close()
except Exception as e:
    print(f"Failed: {e}")

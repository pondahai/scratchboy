import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "echo '--- Checking loaded SPI / FB modules ---'",
    "lsmod | grep -iE 'spi|fb|ili|tft|bcm2835_spi'",
    "echo '\\n--- Checking /etc/modules ---'",
    "cat /etc/modules",
    "echo '\\n--- Checking /boot/config.txt for overlays ---'",
    "grep -iE 'dtoverlay.*(tft|lcd|ili|spi|piscreen)' /boot/config.txt",
    "echo '\\n--- Checking /etc/rc.local ---'",
    "cat /etc/rc.local | grep -v '^#'"
]

for cmd in commands:
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

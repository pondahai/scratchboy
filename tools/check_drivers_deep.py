import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "echo '--- Framebuffer devices ---'",
    "ls -l /dev/fb*",
    "echo '\\n--- cmdline.txt ---'",
    "cat /boot/cmdline.txt",
    "echo '\\n--- All loaded modules related to SPI/Display ---'",
    "lsmod | grep -E 'spi|fb|ili|tft|video|display|bcm2835'",
    "echo '\\n--- Kernel messages related to display ---'",
    "dmesg | grep -iE 'spi|fb|ili|lcd' | tail -n 20"
]

for cmd in commands:
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())

ssh.close()

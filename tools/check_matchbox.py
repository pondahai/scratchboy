import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "which matchbox-window-manager || echo 'Matchbox NOT FOUND'",
    "ls -l /home/pi/.xinitrc",
    "cat /home/pi/.local/share/xorg/Xorg.0.log | grep -E '\(EE\)|\(WW\)'",
    "tail -n 20 /var/log/syslog | grep -i xorg",
    "DISPLAY=:0 matchbox-window-manager & sleep 1; kill $!"
]

for cmd in commands:
    print(f'\\n--- {cmd} ---')
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    print(stderr.read().decode().strip())

ssh.close()

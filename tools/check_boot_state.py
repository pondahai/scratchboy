import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    'systemctl get-default',
    'systemctl is-active lightdm',
    'systemctl is-enabled lightdm',
    'ps aux | grep -E "Xorg|X11|matchbox" | grep -v grep',
    'cat /etc/systemd/system/getty.target.wants/getty@tty1.service 2>/dev/null | grep ExecStart'
]

for cmd in commands:
    print(f'\\n--- {cmd} ---')
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err: print(f'Error: {err}')

ssh.close()

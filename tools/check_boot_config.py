import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "grep -E 'hdmi_force_hotplug|vc4-kms|vc4-fkms' /boot/config.txt"
]

for cmd in commands:
    print(f'\\n--- {cmd} ---')
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

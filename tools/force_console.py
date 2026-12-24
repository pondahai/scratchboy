import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "sudo systemctl set-default multi-user.target",
    "sudo systemctl stop lightdm",
    "sudo systemctl disable lightdm",
    "sudo raspi-config nonint do_boot_behaviour B2",
    "sudo reboot"
]

print("Executing commands synchronously on remote Pi...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    
    # Wait for command to finish
    exit_status = stdout.channel.recv_exit_status()
    
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

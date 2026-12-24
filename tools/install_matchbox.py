import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

print("Installing matchbox-window-manager...")
stdin, stdout, stderr = ssh.exec_command('sudo apt update && sudo apt install -y matchbox-window-manager matchbox')

# Wait for completion and read output
exit_status = stdout.channel.recv_exit_status()
print(stdout.read().decode().strip())
print(stderr.read().decode().strip())

ssh.close()

import os
import paramiko
import time

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

print("Rebooting the Pi to clear locked DMA channels...")
ssh.exec_command('sudo reboot')
ssh.close()

print('Waiting for Pi to reboot...')
for i in range(20):
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, password=password, timeout=5)
        
        print('\\n[SUCCESS] Pi is back online!')
        stdin, stdout, stderr = ssh.exec_command('systemctl status fbcp.service --no-pager')
        print(stdout.read().decode())
        ssh.close()
        break
    except Exception as e:
        print('.', end='', flush=True)
        time.sleep(3)

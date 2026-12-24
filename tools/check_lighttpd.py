import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

print("Checking lighttpd status...")
stdin, stdout, stderr = ssh.exec_command('systemctl status lighttpd --no-pager')
print(stdout.read().decode())
print(stderr.read().decode())

print("Checking lighttpd syntax...")
stdin, stdout, stderr = ssh.exec_command('sudo lighttpd -t -f /etc/lighttpd/lighttpd.conf')
print(stdout.read().decode())
print(stderr.read().decode())

ssh.close()

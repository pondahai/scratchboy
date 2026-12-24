import os
import paramiko
import time

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

# Comment out the $HTTP["remoteip"] != "127.0.0.1" block and access-deny
cmd = '''
sudo sed -i 's/$HTTP\\["remoteip"\\] != "127.0.0.1"/#$HTTP\\["remoteip"\\] != "127.0.0.1"/' /etc/lighttpd/lighttpd.conf
sudo sed -i 's/url.access-deny = ( "" )/#url.access-deny = ( "" )/' /etc/lighttpd/lighttpd.conf
sudo systemctl restart lighttpd
sudo killall chromium-browser
'''

print("Applying fix to lighttpd config...")
ssh.exec_command(cmd)

time.sleep(2)
print("Testing HTTP response via IPv4 localhost...")
stdin, stdout, stderr = ssh.exec_command('curl -sI http://127.0.0.1/')
print(stdout.read().decode().strip())

print("Testing HTTP response via scratchboy.local...")
stdin, stdout, stderr = ssh.exec_command('curl -sI http://scratchboy.local/')
print(stdout.read().decode().strip())

ssh.close()

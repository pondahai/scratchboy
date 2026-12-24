import os
import paramiko
import time

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

print("Checking if Scratchboy UI has successfully started...")
# Give it a few seconds to start up from the loop
time.sleep(3)

stdin, stdout, stderr = ssh.exec_command('ps aux | grep -E "matchbox|chromium|Xorg" | grep -v grep')
output = stdout.read().decode().strip()

if "matchbox" in output and "chromium" in output:
    print("[SUCCESS] Found matchbox and chromium running!")
else:
    print("[WARNING] One or more processes missing:")
    
print("\\n--- Running UI Processes ---")
print(output)

ssh.close()

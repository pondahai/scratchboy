import os
import paramiko
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

def run_command(client, command):
    stdin, stdout, stderr = client.exec_command(command)
    return stdout.read().decode('utf-8')

try:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname, username=username, password=password, timeout=10)
    
    print("Checking active installation processes on remote Pi:")
    processes = run_command(client, "ps aux | grep -E 'apt|dpkg|pip' | grep -v grep")
    if processes:
        print(processes)
    else:
        print("No active installation processes found.")
        
    client.close()
except Exception as e:
    print(f"Connection failed: {e}")

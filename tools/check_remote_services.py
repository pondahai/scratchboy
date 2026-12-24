import os
import paramiko
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

def run_command(client, command):
    print(f"\n--- Running: {command} ---")
    stdin, stdout, stderr = client.exec_command(command)
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    if output:
        print(output)
    if error:
        print(f"Error: {error}")

try:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname, username=username, password=password, timeout=10)
    
    print(f"Successfully connected to {hostname}")
    
    # Search for "scratchboy" in /home/pi
    print("\n--- Searching for 'scratchboy' in /home/pi ---")
    run_command(client, 'find /home/pi -name "*scratchboy*"')

    # Look for any hidden directories that might contain it
    print("\n--- Searching for folders with 'scratch' in the name ---")
    run_command(client, 'find /home/pi -type d -name "*scratch*"')

    client.close()
except Exception as e:
    print(f"Connection failed: {e}")

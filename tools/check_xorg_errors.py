import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "echo '--- .xsession-errors ---'",
    "tail -n 30 /home/pi/.xsession-errors 2>/dev/null || echo 'No .xsession-errors'",
    "echo '\\n--- Xorg Logs (Errors) ---'",
    "grep -E '(EE)' /var/log/Xorg.0.log 2>/dev/null || echo 'No Xorg.0.log'",
    "echo '\\n--- Running Processes ---'",
    "ps aux | grep -E 'Xorg|xinit|matchbox|chromium|scratchboy' | grep -v grep"
]

for cmd in commands:
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err: print(f'Error: {err}')

ssh.close()

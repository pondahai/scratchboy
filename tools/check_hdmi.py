import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    "cat /boot/config.txt | grep -E 'hdmi_force_hotplug|vc4'",
    "tvservice -s || echo 'tvservice not available'",
    "vcgencmd display_power || echo 'vcgencmd not available'"
]

print("Checking HDMI/FB output status...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    print(stderr.read().decode().strip())

ssh.close()

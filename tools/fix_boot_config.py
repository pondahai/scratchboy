import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    # Uncomment hdmi_force_hotplug=1
    "sudo sed -i 's/^#hdmi_force_hotplug=1/hdmi_force_hotplug=1/' /boot/config.txt",
    # Change Full KMS to Fake KMS (required for DispmanX / fbcp-ili9341)
    "sudo sed -i 's/dtoverlay=vc4-kms-v3d/dtoverlay=vc4-fkms-v3d/' /boot/config.txt",
    "grep -E 'hdmi_force_hotplug|vc4-kms|vc4-fkms' /boot/config.txt",
    "sudo reboot"
]

print("Fixing /boot/config.txt for fbcp compatibility and rebooting...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    
    # Read output unless it's the reboot command which breaks the connection
    if "reboot" not in cmd:
        print(stdout.read().decode().strip())
        err = stderr.read().decode().strip()
        if err:
            print(f"Error: {err}")

ssh.close()

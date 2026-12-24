import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

# The required HDMI configuration for fbcp to work correctly with ILI9488
hdmi_config = """
# --- Scratchboy HDMI Settings for fbcp ---
hdmi_force_hotplug=1
hdmi_group=2
hdmi_mode=87
hdmi_cvt 720 480 60 6 0 0 0
hdmi_drive=2
# -----------------------------------------
"""

commands = [
    # Remove any existing hdmi settings we added previously
    "sudo sed -i '/hdmi_force_hotplug/d' /boot/config.txt",
    "sudo sed -i '/hdmi_group/d' /boot/config.txt",
    "sudo sed -i '/hdmi_mode/d' /boot/config.txt",
    "sudo sed -i '/hdmi_cvt/d' /boot/config.txt",
    "sudo sed -i '/hdmi_drive/d' /boot/config.txt",
    
    # Append the correct HDMI settings
    f"echo '{hdmi_config}' | sudo tee -a /boot/config.txt > /dev/null",
    
    # Ensure vc4-fkms-v3d is still set
    "sudo sed -i 's/dtoverlay=vc4-kms-v3d/dtoverlay=vc4-fkms-v3d/g' /boot/config.txt",
    
    # Check the result
    "tail -n 15 /boot/config.txt",
    
    # Reboot to apply changes
    "sudo reboot"
]

print("Applying original HDMI resolution settings to /boot/config.txt...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        if "reboot" not in cmd:
            print(stdout.read().decode().strip())
            err = stderr.read().decode().strip()
            if err:
                print(f"Error: {err}")
    except Exception as e:
        print(f"Exception: {e}")

ssh.close()

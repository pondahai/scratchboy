import os
import paramiko
import time

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

commands = [
    # Disable the default SPI driver because fbcp drives the hardware directly
    "sudo sed -i 's/^dtparam=spi=on/#dtparam=spi=on/g' /boot/config.txt",
    # Verify changes
    "grep spi /boot/config.txt",
    # Reboot to release the locked DMA/SPI hardware
    "sudo reboot"
]

print("Disabling conflicting SPI driver and rebooting...")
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

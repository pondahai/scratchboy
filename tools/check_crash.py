import os
import paramiko
import time

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

try:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname, username=username, password=password, timeout=10)

    commands = [
        "echo '--- Running Processes (Xorg, matchbox, chromium, fbcp) ---'",
        "ps aux | grep -E 'Xorg|matchbox|chromium|fbcp|startx|xinit' | grep -v grep",
        "echo '\\n--- Xorg Errors ---'",
        "cat /home/pi/.local/share/xorg/Xorg.0.log 2>/dev/null | grep -E '\\(EE\\)|\\(WW\\)' | tail -n 20",
        "echo '\\n--- .xsession-errors ---'",
        "tail -n 20 /home/pi/.xsession-errors 2>/dev/null",
        "echo '\\n--- fbcp service status ---'",
        "systemctl status fbcp.service --no-pager"
    ]

    for cmd in commands:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode().strip())
        err = stderr.read().decode().strip()
        if err:
            print(f"Error: {err}")

    ssh.close()
except Exception as e:
    print(f"Failed to connect or execute: {e}")

import os
import paramiko
import time
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

print(f"[*] Recompiling fbcp with different DMA channels to avoid collision...")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

def run_cmd(cmd):
    print(f"\\n>>> {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            sys.stdout.write(stdout.channel.recv(1024).decode('utf-8', errors='replace'))
            sys.stdout.flush()
        time.sleep(0.1)
    if stdout.channel.recv_ready():
        sys.stdout.write(stdout.channel.recv(1024).decode('utf-8', errors='replace'))
    if stderr.channel.recv_stderr_ready():
        sys.stderr.write(stderr.channel.recv_stderr(1024).decode('utf-8', errors='replace'))

run_cmd("sudo systemctl stop fbcp.service || true")

cmake_command = (
    "cd /home/pi/fbcp-ili9341-src/build && rm -rf CMakeCache.txt CMakeFiles && "
    "cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 "
    "-DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=11 "
    "-DGPIO_TFT_BACKLIGHT=13 -DDMA_TX_CHANNEL=7 -DDMA_RX_CHANNEL=3 .. && make -j4"
)
run_cmd(cmake_command)

run_cmd("sudo cp /home/pi/fbcp-ili9341-src/build/fbcp-ili9341 /home/pi/fbcp-ili9341/build/fbcp-ili9341")
run_cmd("sudo systemctl start fbcp.service")
run_cmd("sleep 3 && systemctl status fbcp.service --no-pager")
run_cmd("journalctl -u fbcp -n 15 --no-pager")

ssh.close()

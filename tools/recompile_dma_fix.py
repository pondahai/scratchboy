import os
import paramiko
import time
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

print(f"[*] 正在連線至 {hostname} 準備重新編譯 fbcp (更換 DMA 通道)...")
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

# 使用系統中目前閒置的 DMA 通道 (0 和 5)
cmake_command = (
    "cd /home/pi/fbcp-ili9341-src/build && rm -rf CMakeCache.txt CMakeFiles && "
    "cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 "
    "-DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=11 "
    "-DGPIO_TFT_BACKLIGHT=13 -DDMA_TX_CHANNEL=0 -DDMA_RX_CHANNEL=5 .. && make -j4"
)
run_cmd(cmake_command)

run_cmd("sudo cp /home/pi/fbcp-ili9341-src/build/fbcp-ili9341 /home/pi/fbcp-ili9341/build/fbcp-ili9341")
run_cmd("sudo systemctl start fbcp.service")
run_cmd("sleep 3 && systemctl status fbcp.service --no-pager")
run_cmd("journalctl -u fbcp -n 15 --no-pager")

ssh.close()

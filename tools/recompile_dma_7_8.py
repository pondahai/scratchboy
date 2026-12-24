import os
import paramiko
import sys

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

def run_cmd(cmd):
    print(f"\\n>>> {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    exit_status = stdout.channel.recv_exit_status()
    print(stdout.read().decode('utf-8', errors='replace').strip())
    err = stderr.read().decode('utf-8', errors='replace').strip()
    if err: print(err)

run_cmd("sudo systemctl stop fbcp.service || true")

cmake_command = (
    "cd /home/pi/fbcp-ili9341-src/build && rm -rf CMakeCache.txt CMakeFiles && "
    "cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 "
    "-DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=11 "
    "-DGPIO_TFT_BACKLIGHT=13 -DDMA_TX_CHANNEL=7 -DDMA_RX_CHANNEL=8 .. && make -j4"
)
run_cmd(cmake_command)

run_cmd("sudo cp /home/pi/fbcp-ili9341-src/build/fbcp-ili9341 /home/pi/fbcp-ili9341/build/fbcp-ili9341")
run_cmd("sudo systemctl start fbcp.service")
run_cmd("sleep 3 && systemctl status fbcp.service --no-pager")
run_cmd("journalctl -u fbcp -n 25 --no-pager")

ssh.close()

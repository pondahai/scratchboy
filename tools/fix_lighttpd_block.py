import paramiko
import os

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']
local_file = r'C:\\Users\\Dell\\Dropbox\\scratchboy\\v1.4\\root\\etc\\lighttpd.conf'

with open(local_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove the troublesome remoteip block safely
# Instead of deleting, just replace the remoteip condition to match something impossible
# so it never blocks anything
new_content = content.replace('$HTTP["remoteip"] != "127.0.0.1"', '$HTTP["remoteip"] == "999.999.999.999"')
# Convert CRLF to LF
new_content = new_content.replace('\\r\\n', '\\n')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(hostname, username=username, password=password)

sftp = ssh.open_sftp()
with sftp.file('/tmp/lighttpd.conf.fixed', 'w') as f:
    f.write(new_content)
sftp.close()

commands = [
    "sudo cp /tmp/lighttpd.conf.fixed /etc/lighttpd/lighttpd.conf",
    "sudo chown root:root /etc/lighttpd/lighttpd.conf",
    "sudo lighttpd -t -f /etc/lighttpd/lighttpd.conf",
    "sudo systemctl restart lighttpd",
    "curl -sI http://127.0.0.1/ | head -n 1"
]

print("Deploying fixed lighttpd.conf...")
for cmd in commands:
    print(f"\\n--- {cmd} ---")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode().strip())
    err = stderr.read().decode().strip()
    if err:
        print(f"Error: {err}")

ssh.close()

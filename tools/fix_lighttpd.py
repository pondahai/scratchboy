import os
import paramiko

hostname = '192.168.0.22'
username = 'pi'
password = os.environ['SB_PASSWORD']

conf_content = """server.modules += ( "mod_cgi" )
$HTTP["url"] =~ "^/cgi-bin/" {
    cgi.assign += ( ".lua" => "/usr/bin/lua5.3" )
}
"""

def fix():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname, username=username, password=password)
    
    # Write the fixed config
    sftp = ssh.open_sftp()
    with sftp.file('/tmp/99-scratchboy-lua.conf', 'w') as f:
        f.write(conf_content)
    sftp.close()
    
    # Move it into place and restart
    commands = [
        "sudo mv /tmp/99-scratchboy-lua.conf /etc/lighttpd/conf-available/99-scratchboy-lua.conf",
        "sudo chown root:root /etc/lighttpd/conf-available/99-scratchboy-lua.conf",
        "sudo lighttpd -t -f /etc/lighttpd/lighttpd.conf",
        "sudo systemctl restart lighttpd",
        "systemctl status lighttpd --no-pager | grep -E 'Active:|Error'"
    ]
    
    for cmd in commands:
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(f"[{cmd}] ->")
        print(stdout.read().decode().strip())
        print(stderr.read().decode().strip())
        print("-" * 20)
        
    ssh.close()

if __name__ == "__main__":
    fix()

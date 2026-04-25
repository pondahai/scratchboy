#!/usr/bin/lua

local GET = os.getenv("QUERY_STRING")

-- urldecode function
function urldecode( str, no_plus )
 
 local function __chrdec( hex )
  return string.char( tonumber( hex, 16 ) )
 end
 
 if type(str) == "string" then
  if not no_plus then
   str = str:gsub( "+", " " )
  end
 
  str = str:gsub( "%%([a-fA-F0-9][a-fA-F0-9])", __chrdec )
 end
 
 return str
end

function parseurl(s)
  -- s = s:match('%s+(.+)')
  local ans = {}
  for k,v in s:gmatch('([^&=?]-)=([^&=?]+)' ) do
    ans[ k ] = urldecode(v)
  end
  return ans
end

function scandir(directory, type)
    local i, t, popen = 0, {}, io.popen
    local pfile = popen('find '..directory..' -maxdepth 1 -type '..type)
    for filename in pfile:lines() do
        i = i + 1
        t[i] = filename
    end
    pfile:close()
    return t
end

local path = urldecode(GET)

command = "ip a"
os.execute(command)

-- ssid=`iwconfig wlan0 | grep -ioE 'ssid:".*"' | awk -F '"' '{print $2}'`
-- ipaddr=`ifconfig | grep -A1 "wlan0" | grep -oP "(?<=inet )\\b([0-9]{1,3}\\.){3}[0-9]{1,3}\\b"`
-- sudo iwlist wlan0 scan  | grep "$ssid" -B3 | grep -i "quality"
cmd=[[iwconfig wlan0 | grep -ioE 'ssid:".*"' | awk -F '"' '{print $2}']]
f = assert(io.popen(cmd, 'r')) 
ssid = assert(f:read('*l')) 
f:close()

cmd=[[ifconfig | grep -A1 "wlan0" | grep -oP "(?<=inet )\\b([0-9]{1,3}\\.){3}[0-9]{1,3}\\b"]]
f = assert(io.popen(cmd, 'r')) 
ipaddr = assert(f:read('*l')) 
f:close()

cmd=[[sudo iwlist wlan0 scan  | grep "]]..ssid..[[" -B3 | grep -i "quality"]]
f = assert(io.popen(cmd, 'r')) 
qualityLine = assert(f:read('*l')) 
f:close()

quality=string.gsub(string.sub(qualityLine,string.find(qualityLine,"Quality=%S+")),"Quality=","")


-- html response header
io.write("Content-Type: application/json\r\n\r\n")

io.write([[{
    "ssid":"]]..ssid..[[",
    "ipaddr":"]]..ipaddr..[[",
    "quality":"]]..quality..[["
}]])

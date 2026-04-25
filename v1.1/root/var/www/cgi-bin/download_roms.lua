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

-- html response header
-- io.write("Content-Type: text/html\r\n\r\n")

local url = urldecode(GET)
local s = string.match(url, "[^/]+$")

-- io.write(url..'<br>')
-- io.write(s..'<br>')
url = url:gsub('%.%.','')

command = "sudo chmod 644 \"/home/pi/RetroPie/"..url.."\""
os.execute(command)

local file = assert(io.open("/home/pi/RetroPie/"..url))
local output = file:read('*a')
file:close()
io.write("Content-Type: text/html; charset=UTF-8".."\r\n")
io.write("Content-Length: " .. #output.."\r\n")
io.write("Content-Disposition: " .. 'attachment;filename="'..s..'"'.."\r\n")
io.write("Content-Type: application/binary\r\n\r\n")
io.write(output)

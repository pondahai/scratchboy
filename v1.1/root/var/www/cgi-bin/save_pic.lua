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

-- html response header
io.write("Content-Type: text/plain\r\n\r\n")

local url = urldecode(GET)
local filename = string.match(url, "[^/]+$")

dymmy = os.execute('wget -q ' .. url .. ' -O ' .. '/tmp/' .. filename)
dymmy = os.execute('sudo mv /tmp' .. '/' .. filename .. ' ' .. '/var/www/html' .. '/' .. filename)

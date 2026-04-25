#!/usr/bin/lua

local client = os.getenv("REMOTE_ADDR")
local GET = os.getenv("QUERY_STRING")
local POST = nil
local POSTLength = tonumber(os.getenv("CONTENT_LENGTH")) or 0
if (POSTLength > 0) then
  POST = io.read(POSTLength)
  --POST = io.read("*a")
end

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

local filename = GET
file = assert(io.open('/tmp' .. '/' .. filename,'w'))
--file:write(string.sub(urldecode(POST),9))
file:write(POST)
file:close()

dymmy = os.execute('sudo mv /tmp' .. '/' .. filename .. ' ' .. '/var/www/html' .. '/' .. filename)

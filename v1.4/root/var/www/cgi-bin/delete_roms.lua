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

command = "sudo rm "..'"/home/pi/RetroPie/'..path..'"'
os.execute(command)


-- html response header
io.write("Content-Type: text/html\r\n\r\n")


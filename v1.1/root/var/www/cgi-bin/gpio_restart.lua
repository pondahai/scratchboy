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
io.write("Content-Type: text/plain\r\n\r\n")

local url = urldecode(GET)
local s = string.match(url, "[^/]+$")

-- io.write(url)
-- io.write('\n')
-- io.write(s)
-- io.write('\n')

t = parseurl(url)

function convert(s)
	if s == "␣" then
		str = 'SPACE'
	elseif s == "⇧" then
		str = 'UP'
	elseif s == "⇩" then
		str = 'DOWN'
	elseif s == "⇦" then
		str = 'LEFT'
	elseif s == "⇨" then
		str = 'RIGHT'
	else
		str = string.upper(s)
	end
	return str
end

r = '((ui.KEY_'..convert(t.sw10)..',0),(ui.KEY_'..convert(t.sw11)..',1),(-1,FUNC_ACTION),(-1,FUNC_OPT),(ui.KEY_'..convert(t.sw8)..',6),(ui.KEY_'..convert(t.sw6)..',20),(ui.KEY_UP,26),(ui.KEY_RIGHT,12),(ui.KEY_LEFT,27),(ui.KEY_DOWN,22))'
-- io.write(r)

-- dymmy = os.execute('echo ' .. r ..' /tmp/gpio_key_mapping.conf')
file = io.open("/tmp/gpio_key_mapping.conf", "w")

-- appends a word test to the last line of the file
file:write(r)

-- closes the open file
file:close()

dymmy = os.execute('sudo systemctl restart gpiokey1x10.service')

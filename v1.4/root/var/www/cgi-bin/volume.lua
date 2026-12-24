#!/usr/bin/lua

print ("Content-type: Text/html\n")
--print("\n")

local info = os.getenv("QUERY_STRING")
local params = {}
local echo = {}

--print(info)

for name, value in string.gmatch(info .. '&', '(.-)%=(.-)%&') do
        value = string.gsub(value , '%+', ' ')
        value = string.gsub(value , '%%(%x%x)', function(dpc)
                return string.char(tonumber(dpc,16))
                end )
        params[name] = value

        value = string.gsub(value, "%&", "&amp;")
        value = string.gsub(value, "%<", "&lt;")
        value = string.gsub(value, '%"', "&quot;")
        echo[name] = value

        end

pagetop = [[
]]
print (pagetop)

if params["set"] ~= ""  and params["set"] ~= nil then
        dymmy = os.execute("sudo /usr/bin/amixer -c 0 set PCM " .. echo["set"])
else
        print ""
end

pagebase = [[
]]

print (pagebase)

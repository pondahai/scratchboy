#!/usr/bin/lua


local prevbuf = ""
local blocksize = 4096
local req = {}

   req.content_length = os.getenv("CONTENT_LENGTH")
   req.request_method = os.getenv("REQUEST_METHOD")
   if req.request_method == "POST" then
      req.content_type, req.boundary = string.match(os.getenv("CONTENT_TYPE"),"^(multipart/form%-data); boundary=\"?(.+)\"?$")
      req.boundary = "--" .. req.boundary
   end
   -- this is useful only if you have /tmp on tmpfs like in openwrt. otherwise can be set to ""
   req.tempdir = "/tmp"
   req.post = {}


-- local client = os.getenv("REMOTE_ADDR")
local GET = os.getenv("QUERY_STRING")
-- local POST = nil
-- local POSTLength = tonumber(os.getenv("CONTENT_LENGTH")) or 0
-- if (POSTLength > 0) then
--   POST = io.read(POSTLength)
--   --POST = io.read("*a")
-- end




function new()
   req.content_length = os.getenv("CONTENT_LENGTH")
   req.request_method = os.getenv("REQUEST_METHOD")
   if req.request_method == "POST" then
      req.content_type, req.boundary = string.match(os.getenv("CONTENT_TYPE"),"^(multipart/form%-data); boundary=\"?(.+)\"?$")
      req.boundary = "--" .. req.boundary
   end
   -- this is useful only if you have /tmp on tmpfs like in openwrt. otherwise can be set to ""
   req.tempdir = "/mnt/piratebox/tmp"
   req.post = {}
end

-- this function is needed to clean temp file since and hide implementation details
function cleanup()
   for k, v in pairs(req.post) do
      for j, v in pairs(req.post[k]) do
         if req.post[k][j].tempname then
            os.remove(req.post[k][j].tempname) -- if file unused
            os.remove("/tmp/" .. string.match(req.post[k][j].tempname,"^" .. req.tempdir .. "(.+)"))
         end
      end
   end
end

-- del: delimiter
-- return chunk (string), found (boolean)
local function chunkread(del)
   local buf, found = 0
   local del = del or "\r\n"

   buf = io.read(math.max(0,blocksize + #del - #prevbuf))
   if prevbuf ~= "" then buf = prevbuf .. ( buf or "" ); prevbuf = "" end
   if not buf then return end

   s, e = string.find(buf,del,1,true)
   if s and e then
      found = 1
      prevbuf = string.sub(buf,e+1)
      buf = string.sub(buf,1,s-1)
   else
      prevbuf = string.sub(buf,math.min(blocksize,#buf)+1)
      buf = string.sub(buf,1,math.min(blocksize,#buf))
   end

   return buf, found
end


function parse_request_body ()
   local chunk, found, type, tempname, tempfile
   local param = {}

   -- read first boundary line
   chunk, found = chunkread(req.boundary)
   chunk, found = chunkread("\r\n")
   while chunk == "" do
      -- read part headers and get parameters value
      repeat
         chunk, found = chunkread("\r\n")
         if not found then return 400, "Malformed POST. Missing Part Header or Part Header too long." end
         string.gsub(chunk, ';%s*([^%s=]+)="(.-[^\\])"', function(k, v) param[k] = v end)
         param.type = param.type or string.match(chunk, "^Content%-Type: (.+)$")
      until chunk == ""

      -- prepare file data read
      if not param.name then return 400, "Malformed POST. Check Header parameters." end
      param.size=0
      param.tempname = req.tempdir .. string.match(os.tmpname(),  "^/tmp(.+)")
      tempfile = io.open(param.tempname, "w")

      -- read part body content until boundary
      repeat
         chunk, found = chunkread("\r\n" .. req.boundary)
         if not chunk then return 400, "Malformed POST. Incomplete Part received." end
         tempfile:write(chunk)
         param.size = param.size + #chunk
      until found
      tempfile:close()
      req.post[param.name] = req.post[param.name] or {}
      table.insert(req.post[param.name], 1, param)
      param = {}

      -- read after boundary. if CRLF ("") repeat. if "--" end POST processing
      chunk, found = chunkread("\r\n")
   end

   if found and chunk == "--" then return 0, "OK" end
   return 400, "Malformed POST. Boundary not properly ended with CRLF or --."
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
local dest_path = ""
if path ~= "" then
  dest_path = "/home/pi/RetroPie/"..path
end

-- file = assert(io.open('/tmp' .. '/' .. 'temp','w'))
-- file:write(POST)
-- file:flush()
-- file:close()

local filename = 'test'
file = assert(io.open('/tmp' .. '/' .. filename,'w'))
-- file:write(POST)

-- local body = POST

file:write(path.."\n")

if dest_path ~= "" then
  file:write(dest_path.."\n")
end

-- html response header
-- io.write("Content-Type: text/html\r\n\r\n")
io.write("Content-Type: text/html\r\n\r\n")
-- io.write("Content-Type: application/json\r\n\r\n")

-- file:write(os.getenv("REQUEST_METHOD"))

-- for k, v in pairs(req) do
--    file:write(k)
-- end

-- file.flush()

if req.boundary then
   ret, msg = parse_request_body()
end

for k, v in pairs(req.post) do
   file:write("<p>input table " .. k .. "</p>\n")
   for j, v in pairs(req.post[k]) do
      file:write("<p>  file index " .. tostring(j) .. "</p>\n")
      if req.post[k][j].type then
        file:write("<p>  type       " .. req.post[k][j].type .. "</p>\n")
      end
      file:write("<p>  tempname   " .. req.post[k][j].tempname .. "</p>\n")
      if req.post[k][j].filename then
        file:write("<p>  filename   " .. req.post[k][j].filename .. "</p>\n")
        os.rename(req.post[k][j].tempname, "/tmp/" .. req.post[k][j].filename)
        if dest_path ~= "" then
          command = "sudo mv \"/tmp/"..req.post[k][j].filename .. "\"  " .. dest_path
          file:write(command.."\n")
          os.execute(command)
          command = "sudo chown pi:pi \""..dest_path.."/"..req.post[k][j].filename.."\""
          file:write(command.."\n")
          os.execute(command)
          command = "sudo chmod 644 \""..dest_path.."/"..req.post[k][j].filename.."\""
          file:write(command.."\n")
          os.execute(command)
        end
      end
      file:write("<p>  size       " .. req.post[k][j].size .. "</p>\n")
   end
end


cleanup()

file:close()




-- io.write('{"success":true, "error":""}')
-- file=io.open('/tmp/test','r')
-- body=file:read('*a')
-- file:close()


--  position=1
--  done=false
--  filename
-- repeat
--    s = string.find(body, '[\r\n]', position)
--    line
--   if s then
--     line = string.sub(body, position, s - 1)
--     position = s + 1
--   else
--     if position == 1 then
--       line = body
--     else
--       line = string.sub(body, position)
--     end
--     done = true
--   end
--   -- print(line)
--   if line == '' then
--   else
--     filename = string.match(line,'filename=')
--     if filename then
--       print(filename)
--     end
--   end
-- until done


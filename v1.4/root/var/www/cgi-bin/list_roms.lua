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

-- html response header
io.write("Content-Type: text/html\r\n\r\n")

io.write('<html>')
io.write('<head>')
io.write('\
    <style>\
      body{ \
        color: white; \
      } \
      a{ \
        color: white; \
      } \
    </style>\
    ')
io.write([[
        <style>
        /* The switch - the box around the slider */
        .switch {
          position: relative;
          display: inline-block;
          width: 50px;
          height: 24px;
        }

        /* Hide default HTML checkbox */
        .switch input {
          opacity: 0;
          width: 0;
          height: 0;
        }

        /* The slider */
        .slider {
          position: absolute;
          cursor: pointer;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background-color: #2196F3;
          -webkit-transition: .4s;
          transition: .4s;
        }

        .slider:before {
          position: absolute;
          content: "";
          height: 17px;
          width: 16px;
          left: 4px;
          bottom: 4px;
          background-color: white;
          -webkit-transition: .4s;
          transition: .4s;
        }

        input:checked + .slider {
          background-color: #2196F3;
        }

        input:focus + .slider {
          box-shadow: 0 0 1px #2196F3;
        }

        input:checked + .slider:before {
          -webkit-transform: translateX(26px);
          -ms-transform: translateX(26px);
          transform: translateX(26px);
        }

        /* Rounded sliders */
        .slider.round {
          border-radius: 34px;
        }

        .slider.round:before {
          border-radius: 50%;
        }
    </style>
    ]])
io.write('\
<script src="/retro/jquery-2.2.4.min.js"></script>\
<script src="/retro/jquery-ui.min.js"></script>    \
    ')

io.write([[
    <script>
function file_action() {
  f_action = document.getElementById("file_action").checked;
  //console.log(f_action);
  var downloads = document.getElementsByClassName('download');
  var deletes = document.getElementsByClassName('delete');
  if (downloads[0] ) {
    if (f_action) {
        Array.prototype.forEach.call(downloads, elem => elem.hidden = true);
        Array.prototype.forEach.call(deletes, elem => elem.hidden = false);
    }else{
        Array.prototype.forEach.call(downloads, elem => elem.hidden = false);
        Array.prototype.forEach.call(deletes, elem => elem.hidden = true);
    }
  }
}

function file_delete(target_path, now_path) {
    console.log(target_path);

    var request = new XMLHttpRequest();
    request.open('GET', '/cgi-bin/delete_roms.lua?'+target_path);
    request.onload = function(e) {
        location="/cgi-bin/list_roms.lua?path="+now_path;
    };
    request.send();


    
}
    </script>
    ]])
io.write('</head>')
io.write('<body>')

local url = urldecode(GET)
local s = string.match(url, "[^/]+$")

-- io.write(url..'<br>')
-- io.write('\n')
-- io.write(s)
-- io.write('\n')

-- parsing ?path=xxxx
t = parseurl(url)

target = t.path:gsub('%.%.','')

io.write([[
            <!-- Rounded switch -->
            <font size="5" style="position: absolute;right: 19%;">&dArr;</font>
            <label class="switch" style="position: absolute;right: 8%;">
              <input id="file_action" type="checkbox" onclick="file_action()">
              <span class="slider round"></span>
            </label>
            <font size="5" style="position: absolute;right: 2%;">&#10060;</font>
    ]])
io.write(target..'<br><hr>')


if target == '.' then
    tbl = scandir('/home/pi/RetroPie/', 'd')
    for index,value in pairs(tbl) do
        if string.sub(value,1,1) ~= '.' then
            i,j = string.find(value,'/home/pi/RetroPie/')
            relative = string.sub(value,j+1)
            if string.match(relative, 'roms') or string.match(relative,'BIOS') then
                io.write('<a href="/cgi-bin/list_roms.lua?path='..relative..'">'..relative..'</a><br>'..'\r\n')
            end
        end
    end
else
    tbl = scandir('/home/pi/RetroPie/'..target, 'd')
    for index,value in pairs(tbl) do
        if string.sub(value,1,1) ~= '.' then
            i,j = string.find(value,'/home/pi/RetroPie/')
            relative = string.sub(value,j+1)
            -- if first line
            if relative == target then
                relative = relative:gsub("(.*)/.*$","%1")
                if relative == target then
                    relative = '.'
                end
                io.write('<a href="/cgi-bin/list_roms.lua?path='..relative..'">'..'..'..'</a><br>'..'\r\n')
            else
                io.write('<a href="/cgi-bin/list_roms.lua?path='..relative..'">'..relative..'</a><br>'..'\r\n')
            end
        end
    end
end

io.write('<br>')

if target == '.' then
    tbl = scandir('/home/pi/RetroPie/', 'f')
else
    tbl = scandir('/home/pi/RetroPie/'..target, 'f')
end
for index,value in pairs(tbl) do
    if string.sub(value,1,1) ~= '.' then
        i,j = string.find(value,'/home/pi/RetroPie/'..target:gsub("%-","%%-")..'/')
        relative = string.sub(value,j+1)
        -- io.write('<div style="display:block;>')
        io.write('<a href="/cgi-bin/download_roms.lua?'..target..'/'..relative..'" class="download">'..'<strong>&dArr;</strong>'..'</a>')
        -- io.write('</div>')
        -- io.write('<div style="display:none;">')
        io.write('<a onclick="file_delete(&quot;'..target..'/'..relative..'&quot;,&quot;'..target..'&quot;)" hidden class="delete">'..'&#10060;'..'</a>')
        -- io.write('</div>')
        io.write(' '..relative..'\r\n')
        io.write('<br>')
    end
end

if target ~= '.' then
    io.write([[
        <script>
        $(window).load(function() {
            parent.postMessage("]]..target..[[","*");
            file_action();
        });
        </script>
        ]])
end

io.write('</body>')
io.write('</html>')

#!/usr/bin/python3
# -*- coding: UTF-8 -*-

import cgi, cgitb 
cgitb.enable()
import sys
from time import sleep
import os
import subprocess
import re
import urllib

def wifi_ap_list():
  print ("Content-type: text/html")
  print ("")
  print ("<meta charset=\"utf-8\">")

  print("<script src=\"/jquery-2.2.4.min.js\"></script>")
  print("<script src=\"/jquery-ui.min.js\"></script>")
  print("<script src=\"/spatial_navigation.js\"></script>")
  print("""<script>
      window.addEventListener('load', function() {
        // Initialize
        SpatialNavigation.init();

        // Define navigable elements (anchors and elements with "focusable" class).
        SpatialNavigation.add({
          selector: 'a, .focusable'
        });

        // Make the *currently existing* navigable elements focusable.
        SpatialNavigation.makeFocusable();

        // Focus the first navigable element.
        SpatialNavigation.focus();
      });

      //$('div').focus(function(){
      function centering_element(self){
      //console.log("focus!");
      var center = $(window).height()/2;
      //var top = $(this).offset().top ;
      var top = $(self).offset().top ;
      // console.log(top,center);
      //if (top > center){
          //$(window).scrollTop(top-160);        
      //}
      var $body = (window.opera) ? (document.compatMode == "CSS1Compat" ? $('html') : $('body')) : $('html,body');
      $body.animate({
          scrollTop: (top-window.outerHeight*0.33)
    }, 300, 'easeOutBounce');

      }
      //});

      </script>""")
  print(""" <style>
      /* Add style to the focused elements */
      .focusable, .unfocusable {
        height:33%;
        font-size:3em;
        line-height:200px;
        margin: auto;
      }
      :focus {
        outline: 2px solid red;
        background-color: yellow;
      }
      .pp {
          position:fixed;
          top: 30px;
          width: 100%;
          z-index:1;
          top:5px;

      }
      header {
        background-color: gray;
      }
    </style>""")
  print(""" <style>
    .no-js #loader { display: none;  }
      .js #loader { display: block; position: absolute; left: 100px; top: 0; }
      .se-pre-con {
        position: fixed;
        left: 0px;
        top: 0px;
        width: 100%;
        height: 100%;
        z-index: 9999;
        background: url(/Preloader_11.gif) center no-repeat #fff;
      }
    </style>""")

  print("<div class=\"se-pre-con\"></div>")

  print("""<script>
      $("body").css("overflow", "hidden");
     
      $(window).load(function() {
      // Animate loader off screen
      $(".se-pre-con").fadeOut("slow");;
    });
    </script>""")
  print("""<header class="pp">
    <h1>WiFi Setting</h1>
    </header>
    """)
  #print(p2.stdout.readlines())
  now_connect=""
  for element in p2.stdout.readlines():
      now_connect = (element.decode("utf-8")).rstrip('\n')

  scan_results = p1.stdout.read().decode("utf-8")
  accesspoints = scan_results.split("          Cell ")

  ip_addr = (p5.stdout.read().decode("utf-8")).rstrip('\n')

  print("<div class=\"unfocusable\"> ","</div>")
  #print(accesspoints)
  for text in accesspoints:
      matches=re.findall(r'SSID:\"(.+?)\"',text)
      if matches is not None and len(matches) != 0:
          #print("ssid=",matches[0])
          ap = matches[0].strip()
          matches=re.findall(r'Quality=(.+?) ',text)
          if matches is not None and len(matches) != 0:
              #print("Quality=",round(eval(matches[0]),1))
              quality = round(eval(matches[0]),1)
              if ap == now_connect:
                  check_symbol = """<font color="green">&#10004;</font>"""
                  ip_string = ip_addr
              else:
                  check_symbol = ""
                  ip_string = ""
              quality_symbol = """"""
              if quality >= 0 and quality < 0.25:
                  quality_symbol = """<img src="/cgi-bin/1.png" />"""
              if quality >= 0.25 and quality < 0.5:
                  quality_symbol = """<img src="/cgi-bin/2.png" />"""
              if quality >= 0.5 and quality < 0.75:
                  quality_symbol = """<img src="/cgi-bin/3.png" />"""
              if quality >= 0.75:
                  quality_symbol = """<img src="/cgi-bin/4.png" />"""
              print ("<a href=\"/cgi-bin/wifi.py?ap="+urllib.parse.quote(ap)+"\">")
              print ("<div id=\"ap_list\" onfocus=\"centering_element(this)\" class=\"focusable\">")
              print (check_symbol+ap+quality_symbol+ip_string)
              print ("</div>")
              print ("</a>")
  # for element in results_decoded:
  #   ap = element.decode("utf-8")
  #   if ap == now_connect:
  #     check_symbol = """<font color="green">&#10004;</font>"""
  #   else:
  #     check_symbol = ""
  #   print ("<div id=\"ap_list\" onfocus=\"centering_element(this)\" class=\"focusable\">",ap,check_symbol ,"</div>")
  print("<div class=\"unfocusable\">","</div>")

password_from_wpa_match=""
def read_wpa(ap_name_quote):
  global password_from_wpa_match
  ap_name = urllib.parse.unquote(ap_name_quote)
  with open('/etc/wpa_supplicant/wpa_supplicant.conf','r') as f:
    wpa_file = f.readlines()
    f.close()
  wap_iter=iter(wpa_file)
  for line in wap_iter:
    if line.startswith("\tssid="):
      matched_name = re.findall(r'\"(.+?)\"',line)
      if matched_name is not None and len(matched_name) != 0:
        if matched_name[0] == ap_name:
          #print(next(it))
          matched_pass = re.findall(r'\"(.+?)\"',next(wap_iter))
          if matched_pass is not None and len(matched_pass) != 0:
            password_from_wpa_match = matched_pass[0]

def wifi_password_setting(ap_name_quote):
  global password_from_wpa_match
  ap_name = urllib.parse.unquote(ap_name_quote)
  print("""
    <style  type="text/css">
input
{
    font-size:20px;
    width:20px;
}
input:focus,
textarea:focus {
  /* override default browser outline */

  outline: none;
  /* apply other styles */

  outline: 2px solid #F47E58;
  border-radius: 5px;
}
input:focus,
textarea:focus
{
    background-color: #FFFF66;
}
.pp{
        position:fixed;
        top: 30px;
        width: 100%;
        z-index:1;
        top:5px;

    }
header{
      background-color: gray;
    }
</style>
    """)
  print("""
  <style>
  	.no-js #loader { display: none;  }
    .js #loader { display: block; position: absolute; left: 100px; top: 0; }
    .se-pre-con {
	    position: fixed;
	    left: 0px;
	    top: 0px;
	    width: 100%;
	    height: 100%;
	    z-index: 9999;
	    background: url(/Preloader_11.gif) center no-repeat #fff;
    }

	</style>
	 """)
  print("""
    <script src="/jquery-2.2.4.min.js"></script>
    """)
  print("""<body>""")
  print("""<div id="se-pre-con" class="se-pre-con"></div> """)
  print("""
    <header class="pp">
    <h1>Wifi Password</h1>
    </header>
    <br><br><br><br>
    """)
  print("<h1>"+ap_name+"</h1>")
  print("""
<input class='move' value=" " id="digit1" maxlength="1"  />
<input class='move' value=" " id="digit2" maxlength="1" />
<input class='move' value=" " id="digit3" maxlength="1" />
<input class='move' value=" " id="digit4" maxlength="1" />
<input class='move' value=" " id="digit5" maxlength="1" />
<input class='move' value=" " id="digit6" maxlength="1" />
<input class='move' value=" " id="digit7" maxlength="1" />
<input class='move' value=" " id="digit8" maxlength="1" />
<input class='move' value=" " id="digit9" maxlength="1" />
<input class='move' value=" " id="digit10" maxlength="1" />
<input class='move' value=" " id="digit11" maxlength="1" />
<input class='move' value=" " id="digit12" maxlength="1" />
<input class='move' value=" " id="digit13" maxlength="1" />
<input class='move' value=" " id="digit14" maxlength="1" />
<input class='move' value=" " id="digit15" maxlength="1" />
<input class='move' value=" " id="digit16" maxlength="1" />
<input class='move' value=" " id="digit17" maxlength="1" />
<input class='move' value=" " id="digit18" maxlength="1" />
<input class='move' value=" " id="digit19" maxlength="1" />
<input class='move' value=" " id="digit20" maxlength="1" />
<input class='move' value=" " id="digit21" maxlength="1" />
<br>
    """)
  print("<h1 id=\"ap_password\" hidden>"+password_from_wpa_match+"</h1>")
  print("""
<h1 id="ap_name" hidden>"""+ap_name+"""</h1>
    """)
  print("""
    <script src="/cookie.js"></script>
    """)
  print("""
<script>
$(document).keydown(
    function(e)
    {    
        if (e.keyCode == 39) {      
            $(".move:focus").next().focus();
   
        }
        if (e.keyCode == 37) {      
            $(".move:focus").prev().focus();
   
        }
    }
);

/*
https://github.com/nakupanda/number-updown
*/
/* ================================================
 * Increase/decrease number for Input field by using arrow up/down keys.
 * 
 * Useful when it's not possible to use HTML5's Number.
 * 
 * No modern version of jQuery UI is required.
 * 
 * Licensed under The MIT License.
 * ================================================ */

!function($) {
    "use strict";

    var Updown = function($element, options) {
        this.defaultOptions = {
            step: 1,
            shiftStep: 6,
            circle: false,
            min: null,
            max: null
        };
        this.init($element, options);
    };

    Updown.prototype = {
        constructor: Updown,
        init: function($element, options) {
            this.$element = $element;
            this.options = $.extend(true, this.defaultOptions, options);
            this.watchKeyboard();
            //this.watchMouse();
            
            return this;
        },
        watchKeyboard: function() {
            var self = this;
            this.$element.bind('keydown', function(event) {
                var code = (event.keyCode ? event.keyCode : event.which);
                if (self.keysMap[code] && !isNaN(self.getInputVal())) {
                    self.keysMap[code].call(self, event);
                    event.preventDefault();
                }
            });

            return this;
        },
        watchMouse: function() {
            var self = this;
            this.$element.bind('mousewheel DOMMouseScroll', function(event) {
                var e = window.event || event; // old IE support
                var delta = Math.max(-1, Math.min(1, (e.wheelDelta || -e.detail || -e.originalEvent.detail)));
                if (delta < 0) {
                    self.keysMap[40].call(self, event);
                } else {
                    self.keysMap[38].call(self, event);
                }
                event.preventDefault();
            });

            return this;
        },
        keysMap: {
            38: function(event) {
                this.increase(event);
                this.triggerEvents();

                return this;
            },
            40: function(event) {
                this.decrease(event);
                this.triggerEvents();

                return this;
            }
        },
        getNumberVal: function(val) {
            if (!val) {
                return 0;
            }

            return Number(val);
        },
        getASCIIVal: function(val) {
            if (!val) {
                return 0;
            }
            
            return val.charCodeAt();
        },
        getInputVal: function() {
            //return this.getNumberVal(this.$element.val());
            return this.getASCIIVal(this.$element.val());
        },
        setInputVal: function(val) {
            //this.$element.val(val);
            this.$element.val(String.fromCharCode(val));
            return this;
        },
        increase: function(event) {
            var step = event.shiftKey ? this.options.shiftStep : this.options.step;
            var val = this.getInputVal() + step;
            if (this.options.max !== null && val > this.options.max) {
                val = this.options.circle ? this.options.min : this.options.max;
            }
            if (this.options.min !== null && val < this.options.min) {
                val = this.options.circle ? this.options.max : this.options.min;
            }
            this.setInputVal(val);
            document.getElementById("ap_password").innerHTML=document.getElementById("digit1").value+
            document.getElementById("digit2").value+
            document.getElementById("digit3").value+
            document.getElementById("digit4").value+
            document.getElementById("digit5").value+
            document.getElementById("digit6").value+
            document.getElementById("digit7").value+
            document.getElementById("digit8").value+
            document.getElementById("digit9").value+
            document.getElementById("digit10").value+
            document.getElementById("digit11").value+
            document.getElementById("digit12").value+
            document.getElementById("digit13").value+
            document.getElementById("digit14").value+
            document.getElementById("digit15").value+
            document.getElementById("digit16").value+
            document.getElementById("digit17").value+
            document.getElementById("digit18").value+
            document.getElementById("digit19").value+
            document.getElementById("digit20").value+
            document.getElementById("digit21").value;
            doCookieSetup("ap_password",document.getElementById("ap_password").innerHTML.replace(/^\s+|\s+$/g, ""));
            return this;
        },
        decrease: function(event) {
            var step = event.shiftKey ? this.options.shiftStep : this.options.step;
            var val = this.getInputVal() - step;
            if (this.options.max !== null && val > this.options.max) {
                val = this.options.circle ? this.options.min : this.options.max;
            }
            if (this.options.min !== null && val < this.options.min) {
                val = this.options.circle ? this.options.max : this.options.min;
            }
            this.setInputVal(val);
            document.getElementById("ap_password").innerHTML=document.getElementById("digit1").value+
            document.getElementById("digit2").value+
            document.getElementById("digit3").value+
            document.getElementById("digit4").value+
            document.getElementById("digit5").value+
            document.getElementById("digit6").value+
            document.getElementById("digit7").value+
            document.getElementById("digit8").value+
            document.getElementById("digit9").value+
            document.getElementById("digit10").value+
            document.getElementById("digit11").value+
            document.getElementById("digit12").value+
            document.getElementById("digit13").value+
            document.getElementById("digit14").value+
            document.getElementById("digit15").value+
            document.getElementById("digit16").value+
            document.getElementById("digit17").value+
            document.getElementById("digit18").value+
            document.getElementById("digit19").value+
            document.getElementById("digit20").value+
            document.getElementById("digit21").value;
            doCookieSetup("ap_password",document.getElementById("ap_password").innerHTML.replace(/^\s+|\s+$/g, ""));
            return this;
        },
        triggerEvents: function() {
            this.$element.trigger('keyup');

            return this;
        }
    };

    $.fn.updown = function(options) {
        return this.each(function(index) {
            var $this = $(this);
            var data = $this.data('updown');
            if (!data) {
                $this.data('updown', new Updown($(this), options));
            }
        });
    };
}(window.jQuery);

$('#digit1').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit2').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit3').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit4').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit5').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit6').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit7').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit8').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit9').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit10').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit11').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit12').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit13').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit14').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit15').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit16').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit17').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit18').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit19').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit20').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });
$('#digit21').updown({
            min: " ".charCodeAt(),
            max: "~".charCodeAt(),
            circle: true
        });


window.onload = function() {
  // console.log("window loaded")
  if (document.getElementById("ap_password").innerHTML != ""){
     doCookieSetup("ap_password",document.getElementById("ap_password").innerHTML.replace(/^\s+|\s+$/g, ""));
  }
  var ap_password = getCookie("ap_password");
  document.getElementById("digit1").value = ap_password.charAt(0);
  document.getElementById("digit1").focus();
  document.getElementById("digit2").value = ap_password.charAt(1);
  document.getElementById("digit3").value = ap_password.charAt(2);
  document.getElementById("digit4").value = ap_password.charAt(3);
  document.getElementById("digit5").value = ap_password.charAt(4);
  document.getElementById("digit6").value = ap_password.charAt(5);
  document.getElementById("digit7").value = ap_password.charAt(6);
  document.getElementById("digit8").value = ap_password.charAt(7);
  document.getElementById("digit9").value = ap_password.charAt(8);
  document.getElementById("digit10").value = ap_password.charAt(9);
  document.getElementById("digit11").value = ap_password.charAt(10);
  document.getElementById("digit12").value = ap_password.charAt(11);
  document.getElementById("digit13").value = ap_password.charAt(12);
  document.getElementById("digit14").value = ap_password.charAt(13);
  document.getElementById("digit15").value = ap_password.charAt(14);
  document.getElementById("digit16").value = ap_password.charAt(15);
  document.getElementById("digit17").value = ap_password.charAt(16);
  document.getElementById("digit18").value = ap_password.charAt(17);
  document.getElementById("digit19").value = ap_password.charAt(18);
  document.getElementById("digit20").value = ap_password.charAt(19);
  document.getElementById("digit21").value = ap_password.charAt(20);

  //console.log('wifi_password_setting');
};
</script>
    """)
  print("""
    <script>
    $("body").css("overflow", "hidden");
    $(window).load(function() {
		// Animate loader off screen
		$(".se-pre-con").fadeOut("slow");;
	});
	function loading_animate() {
		document.getElementById("se-pre-con").style.display = "block";
	}
    window.addEventListener('click', function(e) {
        //window.history.back();
        //e.preventDefault();
        //document.getElementById("digit1").focus();
        loading_animate();
        var ap_pass = getCookie("ap_password");
        if (ap_pass.length < 8) {
        	ap_pass = "";
          window.location.replace("wifi.py?ap="""+urllib.parse.quote(ap_name)+"""&key_mgmt=NONE");
          document.getElementById("ap_password").innerHTML = "";
          doCookieSetup("ap_password","");
        } else {
          window.location.replace("wifi.py?ap="""+urllib.parse.quote(ap_name)+"""&password="+encodeURIComponent(ap_pass));
        }
    });
</script>
    """)
  print("""</body>""")

def update_wpa_restart_wlan0(out_file):
  with open('/tmp/wpa_supplicant.conf','w') as f:
    for line in out_file:
      f.write(line)
    f.close()  
  command4 = """sudo cp /tmp/wpa_supplicant.conf /etc/wpa_supplicant/wpa_supplicant.conf"""
  p4 = subprocess.Popen(command4, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p4.wait()

  command3 = """sudo wpa_cli -i wlan0 reconfigure """
  p3 = subprocess.Popen(command3, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p3.wait()

def wifi_wpa_setting(name_quote,password_quote):
  ap_name = urllib.parse.unquote(name_quote)
  password = urllib.parse.unquote(password_quote)
  with open('/etc/wpa_supplicant/wpa_supplicant.conf','r') as f:
    wpa_file = f.readlines()
    f.close()
  elem = "\tssid=\""+ap_name+"\"\n"
  i = wpa_file.index(elem) if elem in wpa_file else -1
  if i is -1:
    wpa_file.append("network={\n")
    wpa_file.append("\tssid=\""+ap_name+"\"\n")
    if password == "":
      wpa_file.append("\n")
    else:
      wpa_file.append("\tpsk=\""+password+"\"\n")
    wpa_file.append("}\n")
  elif i > 0:
    if password == "":
      wpa_file[i+1] = "\n"
    else:
      wpa_file[i+1] = "\tpsk=\""+password+"\"\n"

  print ("Content-type: text/html")
  print ("")
  print ("<meta charset=\"utf-8\">")

  print("<script src=\"/jquery-2.2.4.min.js\"></script>")
  print("<script src=\"/jquery-ui.min.js\"></script>")
  print("<script src=\"/spatial_navigation.js\"></script>")
  print("""
  <style>
  	.no-js #loader { display: none;  }
    .js #loader { display: block; position: absolute; left: 100px; top: 0; }
    .se-pre-con {
	    position: fixed;
	    left: 0px;
	    top: 0px;
	    width: 100%;
	    height: 100%;
	    z-index: 9999;
	    background: url(/Preloader_11.gif) center no-repeat #fff;
    }

	</style>
	 """)
  print("""<body onclink="loading_animate()">""")
  print("""<div id="se-pre-con" class="se-pre-con"></div> """)
  print("""    
  	<script>
	$("body").css("overflow", "hidden");    

    $(window).load(function() {
		// Animate loader off screen
		$(".se-pre-con").fadeOut("slow");;

    //console.log('wifi_wpa_setting');
	});
	function loading_animate() {
		document.getElementById("se-pre-con").style.display = "block";
	}
	</script> 
	""")
  print("""</body>""")

  update_wpa_restart_wlan0(wpa_file)
  #print(wpa_file)
  print("""
    <script>
    parent.location.reload();
    </script>
    """)
#   print("""
#   	<script> 
# window.history.go(-4); 	
# </script>
#   	""")
  #print(ap_name, password)


# program start
form = cgi.FieldStorage() 
func_str = form.getvalue('func')
ap_str = form.getvalue('ap')
pw_str = form.getvalue('password')
key_mgmt = form.getvalue('key_mgmt')
if ap_str is not None and key_mgmt is not None:
  wifi_wpa_setting(ap_str, '')
elif ap_str is not None and pw_str is None:
  read_wpa(ap_str)
  wifi_password_setting(ap_str)
elif ap_str is not None and pw_str is not None:
  wifi_wpa_setting(ap_str, pw_str)
else:
  #sys.stderr = sys.stdout
  #cgi.test()
  #print(os.path.dirname(os.path.realpath(__file__)))
  command2 = """iwconfig wlan0 | grep -ioE 'ssid:".*"' | awk -F '"' '{print $2}'"""
  #command1 = """sudo iwlist wlan0 scan | grep -ioE 'ssid:".*"' | awk -F '"' '{print $2}'"""
  command1 = """sudo iwlist wlan0 scan """
  #command = os.path.dirname(os.path.realpath(__file__)) + "/find_ap.sh"
  #command = ["sudo", "iwlist", "wlan0", "scan", "\|", "grep", "-ioE", "'ssid:\".*\"'", "\|", "awk", "-F", "'\"'", "'{print $2}'"]
  p1 = subprocess.Popen(command1, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p1.wait()

  p2 = subprocess.Popen(command2, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p2.wait()

  command5 = """ifconfig | grep -A1 "wlan0" | grep -oP "(?<=inet )\\b([0-9]{1,3}\\.){3}[0-9]{1,3}\\b" """
  p5 = subprocess.Popen(command5, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p5.wait()

  wifi_ap_list()

#out, err  = p.communicate()
#results = out.decode()
#results = list(results)



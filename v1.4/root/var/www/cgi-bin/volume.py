#!/usr/bin/python3
# -*- coding: UTF-8 -*-

import cgi, cgitb 
#cgitb.enable()
#import sys
#from time import sleep
#import os
import subprocess
#import re
import urllib



# program start
form = cgi.FieldStorage() 
set_str = form.getvalue('set')
command1 = ""
set_str_unquote = ""
if set_str is not None:
  set_str_unquote = urllib.parse.unquote(set_str)
  
  #amixer -c 0 set PCM 5%+

  command1 = "sudo /usr/bin/amixer -c 0 set PCM " + set_str_unquote
  p1 = subprocess.Popen(command1, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, shell=True)
  p1.wait()
  #subprocess.run(command1, shell=True)

print ("Content-type: text/html")
print ("")
print ("<meta charset=\"utf-8\">")
#
#print (set_str, command1,  set_str_unquote)
try:
  p1
except:
  pass
else:
  print (set_str, command1, set_str_unquote)
  for element in p1.stdout.readlines():
    print(element.decode("utf-8"))
  for element in p1.stderr.readlines():
    print(element.decode("utf-8"))

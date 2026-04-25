function getCookie(name) {
    function escape(s) { return s.replace(/([.*+?\^${}()|\[\]\/\\])/g, '\\$1'); };
    var match = document.cookie.match(RegExp('(?:^|;\\s*)' + escape(name) + '=([^;]*)'));
    return match ? match[1] : null;
}

function doCookieSetup(name, value) {
  //var expires = new Date();
  //有效時間保存 2 天 2*24*60*60*1000
  //expires.setTime(expires.getTime() + 172800000);
  //document.cookie = name + "=" + escape(value) + ";expires=" + expires.toGMTString()
  
  document.cookie = name + "=" + escape(value) + "; max-age=31536000; path=/"
}


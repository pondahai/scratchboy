#!/usr/bin/python3
# -*- coding: UTF-8 -*-
# Scratch 網站介面的本機代理
#
# 為什麼需要：
#   1. 舊的工作室清單 (site-api/projects/in/...) 已經停用
#   2. 下載專案需要 project_token，而新的 api.scratch.mit.edu
#      只允許 scratch.mit.edu 的網頁讀取，瀏覽器無法直接呼叫
#
# 用法：
#   scratch_api.py?studio=工作室編號    -> [{"id":..,"title":..,"owner":..}, ...]
#   scratch_api.py?project=專案編號     -> 專案內容 (project.json)

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.scratch.mit.edu"
PROJECTS = "https://projects.scratch.mit.edu"
TIMEOUT = 15
PAGE_SIZE = 40
MAX_PROJECTS = 60  # 跟舊介面一頁的數量相同


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def studio_projects(studio_id):
    projects = []
    while len(projects) < MAX_PROJECTS:
        page = json.loads(fetch("%s/studios/%s/projects?limit=%d&offset=%d"
                                % (API, studio_id, PAGE_SIZE, len(projects))))
        projects += [{"id": str(p["id"]), "title": p["title"], "owner": p["username"]}
                     for p in page]
        if len(page) < PAGE_SIZE:
            break
    return json.dumps(projects[:MAX_PROJECTS]).encode("utf-8")


def project_json(project_id):
    # token 有時效，所以每次下載前重新取得
    token = json.loads(fetch("%s/projects/%s" % (API, project_id)))["project_token"]
    return fetch("%s/%s?token=%s" % (PROJECTS, project_id, urllib.parse.quote(token)))


def respond(status, body, content_type="application/json; charset=utf-8"):
    sys.stdout.buffer.write(("Status: %s\r\nContent-Type: %s\r\nCache-Control: no-store\r\n"
                             "Content-Length: %d\r\n\r\n"
                             % (status, content_type, len(body))).encode("ascii"))
    sys.stdout.buffer.write(body)


def main():
    # 只給機器自己的瀏覽器使用
    if os.environ.get("REMOTE_ADDR") not in ("127.0.0.1", "::1"):
        return respond("403 Forbidden", b'{"error":"local only"}')

    query = urllib.parse.parse_qs(os.environ.get("QUERY_STRING", ""))
    for name, handler in (("studio", studio_projects), ("project", project_json)):
        if name in query:
            if not re.fullmatch(r"[0-9]{1,12}", query[name][0]):
                break
            try:
                return respond("200 OK", handler(query[name][0]))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return respond("404 Not Found", b'{"error":"not found"}')
                return respond("502 Bad Gateway", b'{"error":"scratch refused"}')
            except (OSError, ValueError, KeyError):
                return respond("502 Bad Gateway", b'{"error":"cannot reach scratch"}')
    respond("400 Bad Request", b'{"error":"bad request"}')


main()

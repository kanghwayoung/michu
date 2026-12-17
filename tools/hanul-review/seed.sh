#!/bin/bash
U="https://script.google.com/macros/s/AKfycbxU9aKktYPevzj13DLdBgnhgEIrkJ3mOQ9WnmFoe-pW_m48Q931LPHxGqfyp92ngMA/exec"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

post() {
  curl -sL --max-time 60 -A "$UA" -X POST -H "Content-Type: text/plain;charset=utf-8" --data "$1" "$U" -o /dev/null -w "%{http_code} "
}

post '{"name":"미추홀 주민","body":"동네 소식이 한자리에 모여 있어서 좋습니다.","hp":"","elapsed":9000,"page":"/preview-review/"}'
post '{"name":"당원","body":"여순 연재 천천히 읽고 있어요. 다음 편 궁금합니다.","hp":"","elapsed":9000,"page":"/preview-review/"}'
echo
echo "== list =="
curl -sL --max-time 60 -A "$UA" "$U?limit=20" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['count']); [print('-', r['n'], '|', r['t']) for r in d['reviews']]"

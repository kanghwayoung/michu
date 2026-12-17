#!/bin/bash
U="https://script.google.com/macros/s/AKfycbxU9aKktYPevzj13DLdBgnhgEIrkJ3mOQ9WnmFoe-pW_m48Q931LPHxGqfyp92ngMA/exec"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

echo "== list =="
curl -sL --max-time 60 -A "$UA" "$U?limit=20" | tail -c 1200
echo
echo "== post valid (headers only) =="
curl -s --max-time 60 -A "$UA" -X POST -H "Content-Type: text/plain;charset=utf-8" \
  --data '{"name":"테스트2","body":"표지 사진이 좋았습니다","hp":"","elapsed":6000,"page":"/preview-review/"}' \
  -D - -o /dev/null "$U" | head -20
echo "== list again =="
curl -sL --max-time 60 -A "$UA" "$U?limit=20" | tail -c 1200
echo

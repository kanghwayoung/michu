#!/bin/bash
U="https://script.google.com/macros/s/AKfycbxU9aKktYPevzj13DLdBgnhgEIrkJ3mOQ9WnmFoe-pW_m48Q931LPHxGqfyp92ngMA/exec"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

post() {
  curl -sL --max-time 60 -A "$UA" -X POST -H "Content-Type: text/plain;charset=utf-8" --data "$1" "$U"
  echo
}

echo "1 valid:";    post '{"name":"테스트","body":"창간호 잘 읽었습니다. 표지 사진이 참 좋네요.","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "2 link:";     post '{"name":"테스트","body":"여기 보세요 https://spam.example.com","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "3 www:";      post '{"name":"테스트","body":"www.spam.co.kr 에서 확인","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "4 profanity:"; post '{"name":"테스트","body":"이런 씨발 매거진 최고","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "5 promo:";    post '{"name":"테스트","body":"카지노 토토 먹튀 없이 안전합니다","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "6 honey:";    post '{"name":"테스트","body":"허니팟 테스트 글입니다","hp":"bot","elapsed":6000,"page":"/preview-review/"}'
echo "7 fast:";     post '{"name":"테스트","body":"너무 빨리 등록하는 글","hp":"","elapsed":1200,"page":"/preview-review/"}'
echo "8 longname:"; post '{"name":"열두글자를넘기는아주긴이름입니다","body":"이름 길이 테스트","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "9 empty:";    post '{"name":"","body":"","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "10 dup:";     post '{"name":"테스트","body":"창간호 잘 읽었습니다. 표지 사진이 참 좋네요.","hp":"","elapsed":6000,"page":"/preview-review/"}'
echo "11 list:";    curl -sL --max-time 60 -A "$UA" "$U?limit=10"; echo

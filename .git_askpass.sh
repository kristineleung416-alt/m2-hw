#!/bin/bash
# git 认证时弹出 macOS 输入框；输入内容直接交给 git，不打印、不存盘
PROMPT="$1"
ANSWER=$(/usr/bin/osascript -e "display dialog \"$PROMPT\" default answer \"\" with hidden answer buttons {\"OK\"} default button 1" -e 'text returned of result' 2>/dev/null)
printf '%s' "$ANSWER"

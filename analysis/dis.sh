#!/bin/sh
# dis.sh START END : disassemble the original game
cd /var/home/Seth/Projects/fomt-plus; distrobox enter fomt-dev -- arm-none-eabi-objdump -D -b binary -marm -Mforce-thumb --adjust-vma=0x08000000 --start-address=$1 --stop-address=$2 ${3:-fomt/baserom.gba} | tail -n +8 | cut -f1,3-

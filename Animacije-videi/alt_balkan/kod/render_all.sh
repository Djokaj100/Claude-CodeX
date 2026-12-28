#!/bin/bash
# renderuje strane redom (preskače gotove); argumenti: brojevi strana
cd "$(dirname "$0")"
for i in "$@"; do
  [ -s raw_p$i.mp4 ] && continue
  (cd p$i && PRODUCER_PAGE_UNRESPONSIVE_TIMEOUT_MS=900000 npx -y hyperframes@0.10.56 render -o ../raw_p$i.mp4 -w 3 --crf 18 --player-ready-timeout 180000 --protocol-timeout 900000) > render_p$i.log 2>&1 || echo "PUKLO $i" >> render_all.log
  echo "gotovo $i $(date +%T)" >> render_all.log
done
echo KRAJ >> render_all.log

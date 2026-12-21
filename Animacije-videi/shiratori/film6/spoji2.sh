#!/bin/bash
# skida 8 delova, spaja, dodaje zvuk
set -e
cd ~/Animacije-videi/shiratori/film6/delovi2
cd /home/user/Claude-CodeX
for k in 1 2 3 4 5 6 7 8; do
  [ -s ~/Animacije-videi/shiratori/film6/delovi2/part-$k.mp4 ] && continue
  git fetch -q origin claude/shiratori2-part-$k || { echo "nema $k"; continue; }
  files=$(git ls-tree --name-only FETCH_HEAD Animacije-videi/shiratori/film6/delovi/ | grep "part-$k.mp4")
  : > ~/Animacije-videi/shiratori/film6/delovi2/part-$k.mp4
  for f in $(echo "$files" | sort); do git show FETCH_HEAD:$f >> ~/Animacije-videi/shiratori/film6/delovi2/part-$k.mp4; done
done
cd ~/Animacije-videi/shiratori/film6/delovi2
ls -la
for k in 1 2 3 4 5 6 7 8; do [ -s part-$k.mp4 ] || { echo "FALI $k"; exit 1; }; done
printf "file 'part-%d.mp4'\n" 1 2 3 4 5 6 7 8 > lista.txt
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i lista.txt -c copy video.mp4
ffmpeg -y -hide_banner -loglevel error -i video.mp4 -i ../miks/final2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ../shiratori_v2_1080p.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 ../shiratori_v2_1080p.mp4
ls -la ../shiratori_v2_1080p.mp4

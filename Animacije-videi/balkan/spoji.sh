#!/bin/bash
# Preuzmi 8 delova sa grana, proveri broj frejmova, spoji i dodaj zvuk
set -e
cd /home/user/Claude-CodeX; mkdir -p ~/Animacije-videi/balkan/delovi
for k in 1 2 3 4 5 6 7 8; do
  git fetch -q origin claude/balkan-part-$k
  git show FETCH_HEAD:Animacije-videi/balkan/delovi/part-$k.mp4 > ~/Animacije-videi/balkan/delovi/part-$k.mp4
  echo "deo $k: $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height -of csv=p=0 ~/Animacije-videi/balkan/delovi/part-$k.mp4)"
done
cd ~/Animacije-videi/balkan/delovi && rm -f lista.txt && for k in 1 2 3 4 5 6 7 8; do echo "file 'part-$k.mp4'" >> lista.txt; done
ffmpeg -loglevel error -y -f concat -safe 0 -i lista.txt -an -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -r 30 video.mp4
ffmpeg -loglevel error -y -i video.mp4 -i ../video/assets/zvuk/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ../brendovi_balkana_1080.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of compact ../brendovi_balkana_1080.mp4; ls -la ../brendovi_balkana_1080.mp4

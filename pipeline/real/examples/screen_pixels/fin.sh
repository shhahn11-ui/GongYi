cd "$(dirname "$0")"
[ "$(ls c????.mp4 | wc -l)" = 44 ] || { echo "조각 부족"; exit 1; }
python3 comp.py 0 660 f0.mp4 & python3 comp.py 660 1320 f1.mp4 & wait
printf "file f0.mp4\nfile f1.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart tmp_final.mp4 && mv tmp_final.mp4 final.mp4

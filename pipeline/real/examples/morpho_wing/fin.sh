cd "$(dirname "$0")"
[ "$(ls c????.mp4 | wc -l)" = 44 ] || { echo "조각 부족"; exit 1; }
python3 comp.py 0 654 f0.mp4 & python3 comp.py 654 1308 f1.mp4 & wait
printf "file f0.mp4\nfile f1.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart tmp_final.mp4 && ffmpeg -y -loglevel error -i tmp_final.mp4 -c:v libx264 -preset medium -crf 21 -maxrate 10M -bufsize 15M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart tmp_o.mp4 && mv tmp_o.mp4 final.mp4

python3 comp.py 0 657 f0.mp4 & python3 comp.py 657 1314 f1.mp4 & wait
printf "file f0.mp4\nfile f1.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart tmp_final.mp4 && ffmpeg -y -loglevel error -i tmp_final.mp4 -c:v libx264 -preset medium -crf 21 -maxrate 11M -bufsize 16M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart tmp_o.mp4 && mv tmp_o.mp4 final.mp4

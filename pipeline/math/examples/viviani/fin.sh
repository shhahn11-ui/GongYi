set -e
for f in c[0-9]*.mp4; do n=$(ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 $f | tr -d ,); [ "$n" = 42 ] || [ $f = c1638.mp4 -a "$n" = 42 ] || echo BAD $f $n; echo "file $f"; done > l.txt; grep BAD l.txt && exit 1
ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t 55.2 out.mp4

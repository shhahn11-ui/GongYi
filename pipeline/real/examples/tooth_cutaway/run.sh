seq 0 41 1229 | while read a; do b=$((a+41)); [ $b -gt 1230 ] && b=1230; printf "%d %d c%04d.mp4\n" $a $b $a; done > jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' < jobs > run.log 2>&1
[ $(ls c????.mp4 | wc -l) = 30 ] || exit 1
ls c????.mp4 | sed "s/^/file /" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart tmp_f.mp4 && mv tmp_f.mp4 final.mp4

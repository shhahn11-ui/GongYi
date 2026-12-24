seq 132 34 1361 | while read a; do b=$((a+34)); [ $b -gt 1362 ] && b=1362; printf "%d %d c%04d.mp4\n" $a $b $a; done > jobs; printf "0 33 c0000.mp4\n33 66 c0033.mp4\n66 99 c0066.mp4\n99 132 c0099.mp4\n" >> jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' < jobs > run.log 2>&1

(seq 0 30 1307 | while read a; do b=$((a+30)); [ $b -gt 1308 ] && b=1308; printf "%d %d c%04d.mp4\n" $a $b $a; done) > jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 clean.py $0 $1 $2' < jobs > run.log 2>&1

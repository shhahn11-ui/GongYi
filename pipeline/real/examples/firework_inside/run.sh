(seq 0 26 1301 | while read a; do b=$((a+26)); [ $b -gt 1302 ] && b=1302; printf "%d %d c%04d.mp4\n" $a $b $a; done) > jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 drv.py $0 $1 $2' < jobs > run.log 2>&1

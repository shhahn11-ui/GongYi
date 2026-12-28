(seq 0 24 1319 | while read a; do printf "%d %d c%04d.mp4\n" $a $((a+24)) $a; done) > jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 drv.py $0 $1 $2' < jobs > run.log 2>&1

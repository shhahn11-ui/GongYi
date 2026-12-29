seq 0 42 1302 | while read a; do printf "%d %d c%04d.mp4\n" $a $((a+42)) $a; done | xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' > run.log 2>&1

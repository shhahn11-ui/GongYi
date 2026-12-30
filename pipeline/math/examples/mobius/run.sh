seq 0 42 1457 | while read a; do b=$((a+42)); [ $b -gt 1458 ] && b=1458; printf "%d %d c%04d.mp4\n" $a $b $a; done | xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' > run.log 2>&1

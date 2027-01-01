seq 0 45 1394 | while read a; do b=$((a+45)); [ $b -gt 1395 ] && b=1395; printf "%d %d c%04d.mp4\n" $a $b $a; done | xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' > run.log 2>&1

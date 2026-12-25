seq 0 40 1718 | while read a; do b=$((a+40)); [ $b -gt 1719 ] && b=1719; printf "%d %d c%04d.mp4\n" $a $b $a; done | xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 comp.py $0 $1 $2' > run.log 2>&1

(seq 0 30 1136 | while read a; do b=$((a+30)); [ $b -gt 1137 ] && b=1137; printf "%d %d c%04d.mp4\n" $a $b $a; done; for a in 1191 1221 1251 1281; do b=$((a+30)); [ $b -gt 1314 ] && b=1314; [ $a = 1281 ] && b=1314; printf "%d %d c%04d.mp4\n" $a $b $a; done) > jobs
xargs -P 2 -L 1 sh -c '[ -f $2 ] || python3 clean.py $0 $1 $2' < jobs > run.log 2>&1

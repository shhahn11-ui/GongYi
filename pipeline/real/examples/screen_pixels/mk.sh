gcc -O3 -march=native -ffast-math -shared -fPIC p.c -o p_t.so -lm 2>&1 | grep -A3 error; mv p_t.so p.so
[ -f n.c ] && gcc -O3 -march=native -ffast-math -shared -fPIC n.c -o n_t.so -lm 2>&1 | grep -A3 error; [ -f n_t.so ] && mv n_t.so n.so; true

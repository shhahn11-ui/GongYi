gcc -O3 -march=native -ffast-math -shared -fPIC s.c -o s_t.so -lm 2>&1 | grep -A3 error; mv s_t.so s.so
gcc -O3 -march=native -ffast-math -shared -fPIC sea.c -o sea_t.so -lm 2>&1 | grep -A3 error; mv sea_t.so sea.so

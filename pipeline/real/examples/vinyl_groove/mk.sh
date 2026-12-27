gcc -O3 -march=native -ffast-math -shared -fPIC lp.c -o lp_t.so -lm 2>&1 | grep -A3 error; mv lp_t.so lp.so

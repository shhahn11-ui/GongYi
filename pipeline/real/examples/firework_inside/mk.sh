gcc -O3 -march=native -ffast-math -shared -fPIC c.c -o c_t.so -lm 2>&1 | grep -A3 error; mv c_t.so c.so

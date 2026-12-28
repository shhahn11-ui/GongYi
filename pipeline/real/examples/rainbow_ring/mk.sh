gcc -O3 -march=native -ffast-math -shared -fPIC rb.c -o rb_t.so -lm 2>&1 | grep -A3 -E 'error|warning: unused var'; mv rb_t.so rb.so

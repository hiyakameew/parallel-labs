#!/bin/sh
# Tests for VECTOR_WIDTH = 2, 4, 8, 16
cp CS149intrin.h CS149intrin.h.bak
for w in 2 4 8 16; do
  sed "s/^#define VECTOR_WIDTH .*/#define VECTOR_WIDTH $w/" CS149intrin.h.bak > CS149intrin.h
  make -s clean; make -s || break
  echo "===== VECTOR_WIDTH=$w, N=10000 ====="
  ./myexp -s 10000
  for n in 1 3 16 17 1001; do
    printf 'N=%s: ' $n; ./myexp -s $n | grep -E '^(Passed|@@@)' | head -1
  done
done
mv CS149intrin.h.bak CS149intrin.h
make -s clean; make -s

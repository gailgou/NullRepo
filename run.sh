#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="$SCRIPT_DIR/out"

if [ ! -d "$OUT_DIR" ]; then
    echo "请先运行 compile.sh 编译项目"
    exit 1
fi

java -cp "$OUT_DIR" com.library.LibraryManagementSystem

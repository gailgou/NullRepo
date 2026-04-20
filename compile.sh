#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$SCRIPT_DIR/src/main/java"
OUT_DIR="$SCRIPT_DIR/out"

mkdir -p "$OUT_DIR"

echo "正在编译Java文件..."
javac -d "$OUT_DIR" \
    "$SRC_DIR/com/library/model/Book.java" \
    "$SRC_DIR/com/library/model/BorrowRecord.java" \
    "$SRC_DIR/com/library/dao/DataManager.java" \
    "$SRC_DIR/com/library/service/BookService.java" \
    "$SRC_DIR/com/library/service/BorrowService.java" \
    "$SRC_DIR/com/library/LibraryManagementSystem.java"

if [ $? -eq 0 ]; then
    echo "编译成功！"
    echo "运行命令: java -cp $OUT_DIR com.library.LibraryManagementSystem"
else
    echo "编译失败！"
    exit 1
fi

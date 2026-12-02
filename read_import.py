#!/usr/bin/env python3
"""Read a bounded import file and return its text as one JSON string."""

import json
import os
import stat
import sys


MAX_IMPORT_BYTES = 1_048_576
MAX_JSON_DEPTH = 64


def check_json_depth(data):
    depth = 0
    in_string = False
    escaped = False
    for byte in data:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 0x5C:
                escaped = True
            elif byte == 0x22:
                in_string = False
        elif byte == 0x22:
            in_string = True
        elif byte in (0x5B, 0x7B):
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError("JSON nesting is too deep")
        elif byte in (0x5D, 0x7D):
            depth -= 1


def main():
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open(sys.argv[1], flags)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("not a regular file")
        if info.st_size > MAX_IMPORT_BYTES:
            raise OverflowError("import file is too large")

        content = bytearray()
        while len(content) <= MAX_IMPORT_BYTES:
            chunk = os.read(fd, min(65536, MAX_IMPORT_BYTES + 1 - len(content)))
            if not chunk:
                break
            content.extend(chunk)
        if len(content) > MAX_IMPORT_BYTES:
            raise OverflowError("import file is too large")
    finally:
        os.close(fd)

    # Decode only after enforcing the byte limit. JSON encoding keeps the
    # bounded result on one line for QML's SplitParser.
    check_json_depth(content)
    print(json.dumps(content.decode("utf-8"), ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except OverflowError as error:
        print("Recurring Tasks: " + str(error), file=sys.stderr)
        raise SystemExit(2)
    except Exception:
        print("Recurring Tasks: import could not be read", file=sys.stderr)
        raise SystemExit(1)

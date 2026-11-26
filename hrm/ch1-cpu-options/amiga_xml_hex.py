#!/usr/bin/env python3
"""Produce amiga_xml.hex from amiga.xml the way NanoMig's own build does.

Newer NanoMig trees no longer ship misc/amiga_xml.hex. Upstream's
src/scripts/build.tcl runs src/scripts/update_xml.tcl, which reads
misc/amiga.xml, strips and filters it for one board, gzips it and writes one
hex byte per line. This is the same conversion, step for step (the Tcl
regsub -line passes are newline-sensitive, the others are not), so that the
package can build against a tree that has only the XML. Nothing is written
into the RTL tree: the output path is the caller's.

    amiga_xml_hex.py <amiga.xml> <out.hex> [board] [version]

The packed bytes are not identical to the Tcl tool's (another zlib build, other
header), and this package's claims do not read the menu ROM; the unpacked
XML is what matches.
"""
import gzip
import re
import sys


def convert(xml, board, tag):
    d = xml.replace('version="unset"', 'version="%s"' % tag)
    b = re.escape(board)
    m = re.M  # Tcl -line: '.' stops at newline, ^/$ match at line ends
    d = re.sub(r"<!--IS[^\n]*? %s [^\n]*?-->" % b, "<!--KEEP-->", d, flags=m)
    d = re.sub(r"<!--IS[^\n]*? %s-->" % b, "<!--KEEP-->", d, flags=m)
    d = re.sub(r"<!--IS[^\n]*?-->", "<!--REMOVE-->", d, flags=m)
    d = re.sub(r"<!--NOT[^\n]*? %s [^\n]*?-->" % b, "<!--REMOVE-->", d, flags=m)
    d = re.sub(r"<!--NOT[^\n]*? %s-->" % b, "<!--REMOVE-->", d, flags=m)
    d = re.sub(r"<!--NOT[^\n]*?-->", "<!--KEEP-->", d, flags=m)
    d = re.sub(r"<!--REMOVE-->.*?<!--END-->", "", d, flags=re.S)
    d = re.sub(r"<!--KEEP-->(.*?)<!--END-->", r"\1", d, flags=re.S)
    d = re.sub(r"<!--.*?-->", "", d, flags=re.S)
    d = re.sub(r"^\s*$\n?", "", d, flags=m)
    d = re.sub(r"^[ \t]+|[ \t]+$", "", d, flags=m)
    return d


def main(argv):
    if len(argv) < 3:
        sys.stderr.write(__doc__)
        return 2
    board = argv[3] if len(argv) > 3 else "tang_nano20k"
    tag = argv[4] if len(argv) > 4 else "unknown"
    with open(argv[1], "r", newline="", encoding="utf-8") as f:
        xml = f.read()
    data = gzip.compress(convert(xml, board, tag).encode("utf-8"), mtime=0)
    with open(argv[2], "w", newline="") as f:
        f.write("".join("%02x\n" % c for c in data))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

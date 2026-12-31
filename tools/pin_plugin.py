#!/usr/bin/env python3
"""
Point the CLI at a plugin release and record that release's checksums.

The CLI checks an auto-downloaded plugin against the digests in
`PLUGIN_SHA256` (src/renmori/cli.py), so they have to be updated together with
`PLUGIN_RELEASE_TAG`. This reads the release's SHA256SUMS and rewrites both:

    python tools/pin_plugin.py plugin-v1.2.6
    python tools/pin_plugin.py plugin-v1.2.6 --sums path/to/SHA256SUMS

Run it once the plugin release is final. Replacing an asset afterwards breaks
the download for everyone on this CLI version, which is the point.
"""

import argparse
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(ROOT, "src", "renmori", "cli.py")
RELEASE_BASE = "https://github.com/MewBaka/RenMori/releases/download"

_TAG_RE = re.compile(r'^PLUGIN_RELEASE_TAG = "[^"]*"$', re.M)
_TABLE_RE = re.compile(r"^PLUGIN_SHA256 = \{\n(?:.*\n)*?\}$", re.M)


def parse_sums(text):
    """`sha256  name` lines -> {name: digest} for the plugin binaries."""
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        digest, name = parts[0].lower(), os.path.basename(parts[1].lstrip("*"))
        if not name.startswith("renmori-plugin-"):
            continue
        if len(digest) != 64 or set(digest) - set("0123456789abcdef"):
            raise ValueError("not a SHA-256 digest for %s: %r" % (name, digest))
        out[name] = digest
    return out


def rewrite(source, tag, sums):
    """Return `source` with the tag and the digest table replaced."""
    table = "PLUGIN_SHA256 = {\n%s}" % "".join(
        '    "%s": "%s",\n' % (name, sums[name]) for name in sorted(sums))
    source, n_tag = _TAG_RE.subn('PLUGIN_RELEASE_TAG = "%s"' % tag, source)
    source, n_table = _TABLE_RE.subn(lambda _m: table, source)
    if n_tag != 1 or n_table != 1:
        raise ValueError("could not find PLUGIN_RELEASE_TAG / PLUGIN_SHA256 in cli.py")
    return source


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("tag", help="plugin release tag, e.g. plugin-v1.2.6")
    ap.add_argument("--sums", help="read SHA256SUMS from this file instead of the release")
    args = ap.parse_args(argv)

    if args.sums:
        with open(args.sums, encoding="utf-8") as f:
            text = f.read()
    else:
        url = "%s/%s/SHA256SUMS" % (RELEASE_BASE, args.tag)
        text = urllib.request.urlopen(url, timeout=60).read().decode("utf-8")
    sums = parse_sums(text)
    if not sums:
        print("no renmori-plugin-* entries in SHA256SUMS", file=sys.stderr)
        return 1

    # Keep the file's own line endings (a Windows checkout may be CRLF).
    with open(CLI, encoding="utf-8", newline="") as f:
        source = f.read()
    crlf = "\r\n" in source
    updated = rewrite(source.replace("\r\n", "\n"), args.tag, sums)
    with open(CLI, "w", encoding="utf-8", newline="") as f:
        f.write(updated.replace("\n", "\r\n") if crlf else updated)

    print("cli.py now points at %s:" % args.tag)
    for name in sorted(sums):
        print("  %s  %s" % (sums[name], name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

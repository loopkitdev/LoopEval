"""A donor pool's file manifest, so two machines cannot run the same command on different data.

    python3 scripts/pool_manifest.py write ice_v32 [-o out.tsv]     # on each machine
    python3 scripts/pool_manifest.py diff a.tsv b.tsv [--names-only]

A manifest is one line per file: relative path, size, md5 (or size alone under --fast, which is
enough to catch a file that is absent and cheap on a 100 GB pool). Pools live under LOOPEVAL_POOLS
(default ~/.loop-eval); a pool argument may also be an absolute path.

Why this exists: on 2026-12-24 one machine's ice_v32 pool was missing every donor's
low_response_trigger.json, which the engine reads when present and silently replaces with a
POPULATION fit when absent -- one stderr line apart, identical output shape either way. The gap
reached no result (ice LESSONS 358), but nothing in either machine's output said the two held
different data, and a count of donor directories matched on both. Compare before a batch, not after
a surprise: `diff` exits 1 when the two manifests differ, so it can gate a run.
"""
import hashlib, os, sys


def pool_dir(name):
    if os.path.isabs(name):
        return name
    return os.path.join(os.path.expanduser(os.environ.get("LOOPEVAL_POOLS", "~/.loop-eval")), name)


def walk(root, fast=False):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        dirnames.sort()
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            try:
                size = os.path.getsize(p)
            except OSError as e:          # a dangling symlink is a difference, not a crash
                yield rel, -1, f"unreadable:{e.errno}"
                continue
            if fast:
                yield rel, size, "-"
                continue
            h = hashlib.md5()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            yield rel, size, h.hexdigest()


def cmd_write(argv):
    fast = "--fast" in argv
    argv = [a for a in argv if a != "--fast"]
    out = None
    if "-o" in argv:
        i = argv.index("-o"); out = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    if len(argv) != 1:
        raise SystemExit("write <pool> [-o out.tsv] [--fast]")
    root = pool_dir(argv[0])
    if not os.path.isdir(root):
        raise SystemExit(f"no such pool: {root}")
    fh = open(out, "w") if out else sys.stdout
    n = 0
    for rel, size, digest in walk(root, fast):
        fh.write(f"{rel}\t{size}\t{digest}\n"); n += 1
    if out:
        fh.close(); print(f"{root}: {n} files -> {out}")


def read_manifest(path):
    d = {}
    with open(path) as f:
        for line in f:
            rel, size, digest = line.rstrip("\n").split("\t")
            d[rel] = (size, digest)
    return d


def cmd_diff(argv):
    names_only = "--names-only" in argv
    argv = [a for a in argv if a != "--names-only"]
    if len(argv) != 2:
        raise SystemExit("diff <a.tsv> <b.tsv> [--names-only]")
    a, b = (read_manifest(p) for p in argv)
    only_a = sorted(set(a) - set(b)); only_b = sorted(set(b) - set(a))
    changed = [] if names_only else sorted(k for k in set(a) & set(b) if a[k] != b[k])
    for label, items in (("only in " + argv[0], only_a), ("only in " + argv[1], only_b), ("differing", changed)):
        print(f"{label}: {len(items)}")
        for k in items[:40]:
            print(f"  {k}")
        if len(items) > 40:
            print(f"  ... and {len(items) - 40} more")
    same = len(set(a) & set(b)) - len(changed)
    print(f"identical: {same} of {len(set(a) | set(b))}")
    raise SystemExit(1 if (only_a or only_b or changed) else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("write", "diff"):
        raise SystemExit(__doc__)
    (cmd_write if sys.argv[1] == "write" else cmd_diff)(sys.argv[2:])

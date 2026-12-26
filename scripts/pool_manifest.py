"""A donor pool's file manifest, so two machines cannot run the same command on different data.

    python3 scripts/pool_manifest.py write ice_v32 [-o out.tsv]     # on each machine
    python3 scripts/pool_manifest.py diff a.tsv b.tsv [--names-only]
    python3 scripts/pool_manifest.py check ice_v32 --against ref.tsv   # gate: recompute, then diff

A manifest is one line per file: relative path, size, md5 (or size alone under --fast, which is
enough to catch a file that is absent and cheap on a 100 GB pool). Pools live under LOOPEVAL_POOLS
(default ~/.loop-eval); a pool argument may also be an absolute path.

Why this exists: on 2026-12-24 one machine's ice_v32 pool was missing every donor's
low_response_trigger.json, which the engine reads when present and silently replaces with a
POPULATION fit when absent -- one stderr line apart, identical output shape either way. The gap
reached no result (ice LESSONS 358), but nothing in either machine's output said the two held
different data, and a count of donor directories matched on both. Compare before a batch, not after
a surprise: `diff` and `check` exit 1 when the two manifests differ, so either can gate a run.

SCOPE. A pool directory holds inputs a replay reads and, usually, analysis output beside them:
rep_v33 carries 469 files under code/, screen/ and sit_bed/ that no replay reads, and broad_bed is a
working directory with twenty such subdirectories. A gate that reports those as differences fires on
every run and stops being read, so a manifest covers only the pool's INPUTS. The default scope is
`full/**` -- the per-donor export the card named -- and POOL_SCOPES below overrides it for the pools
whose inputs sit elsewhere. `--include GLOB` (repeatable) overrides both. Every command prints the
scope it used and the number of files it covered: a scope that silently matches nothing or matches a
whole analysis tree is visible in that line, which is the check that the scope itself is right.

GATING A JOB. A job declares the pools it reads in a header comment, and the queue runner checks
each one before starting it, so a job on a stale pool fails instead of returning a plausible number:

    # pools: rep_v33 gen-v32

The runner's side of that contract (it lives outside this checkout, under the job queue):

    for pool in $(sed -n 's/^#[[:space:]]*pools:[[:space:]]*//p' "$job" | head -1); do
      python3 "$REPO/scripts/pool_manifest.py" check "$pool" || exit 1
    done

With no --against, check reads the reference manifest from `<pool>/MANIFEST.inputs.tsv`, which the
Mac writes at export time so it travels with the pool and cannot be separated from it. The reference
is excluded from its own scope. A reference that has itself gone stale fails the check rather than
passing it, which is the point: on 2026-12-25 the box's gen-v32/MANIFEST was six weeks older than
the Mac's and nothing noticed.
"""
import fnmatch, hashlib, os, sys

REFERENCE_NAME = "MANIFEST.inputs.tsv"

# Inputs a replay reads, per pool; the default is `full/**`. Keep this beside the pools it names.
POOL_SCOPES = {
    # No full/ tree: the generator's inputs are its own root files, under plant/.
    "gen-v32": ["*.json", "*.csv", "*.parquet", "*.pt", "MANIFEST", "plant/**"],
    "gen-mu": ["*.json", "*.csv", "*.parquet", "*.pt", "plant/**"],
    # Per-donor steps plus the two root tables the fits are indexed on.
    "ice_v32": ["full/**", "persons.csv", "sensor_family_by_alias.csv", "steps/**", "meals/**", "meals_fit/**"],
    # A working directory, not an export: only the four files that build an arm's command line.
    "broad_bed": ["config.csv", "controller_curves.json", "donor_extra_flags.json", "announce.csv"],
}
DEFAULT_SCOPE = ["full/**"]



def pool_dir(name):
    if os.path.isabs(name):
        return name
    return os.path.join(os.path.expanduser(os.environ.get("LOOPEVAL_POOLS", "~/.loop-eval")), name)


def scope_for(name, include=None):
    """The globs defining a pool's inputs, and where they came from (printed, never guessed at)."""
    if include:
        return list(include), "--include"
    base = os.path.basename(name.rstrip("/"))
    if base in POOL_SCOPES:
        return list(POOL_SCOPES[base]), f"POOL_SCOPES[{base}]"
    return list(DEFAULT_SCOPE), "default"


def in_scope(rel, globs):
    """fnmatch's `*` crosses directory separators, so a root glob like `*.json` would also match
    full/<alias>/carbs.json and quietly pull a whole export into a root-files scope. Here `**` is the
    only pattern that descends: `dir/**` matches everything under dir, a glob with no `/` matches
    root files only, and anything else must match the whole relative path."""
    if rel == REFERENCE_NAME:            # a manifest never covers itself
        return False
    for g in globs:
        if g.endswith("/**"):
            if rel.startswith(g[:-2]):
                return True
        elif "/" not in g:
            if "/" not in rel and fnmatch.fnmatch(rel, g):
                return True
        elif fnmatch.fnmatch(rel, g):
            return True
    return False


def walk(root, fast=False, globs=None):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        dirnames.sort()
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            if globs is not None and not in_scope(rel, globs):
                continue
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


def _take_opt(argv, flag):
    if flag in argv:
        i = argv.index(flag)
        return argv[:i] + argv[i + 2:], argv[i + 1]
    return argv, None


def _collect(root, name, fast, include, label):
    globs, origin = scope_for(name, include)
    rows = list(walk(root, fast, globs))
    print(f"scope {origin}: {' '.join(globs)} -> {len(rows)} files {label}", file=sys.stderr)
    if not rows:
        # An empty scope and a pool whose inputs are all absent produce the same manifest, and the
        # second is exactly what this tool exists to catch. Refuse to call either one a pass.
        raise SystemExit(f"scope matched 0 files under {root}: fix the scope or the pool, do not gate on this")
    return rows


def cmd_write(argv):
    fast = "--fast" in argv
    argv = [a for a in argv if a != "--fast"]
    argv, out = _take_opt(argv, "-o")
    include = []
    while "--include" in argv:
        argv, g = _take_opt(argv, "--include"); include.append(g)
    if len(argv) != 1:
        raise SystemExit("write <pool> [-o out.tsv] [--fast] [--include GLOB]...")
    root = pool_dir(argv[0])
    if not os.path.isdir(root):
        raise SystemExit(f"no such pool: {root}")
    rows = _collect(root, argv[0], fast, include, f"under {root}")
    fh = open(out, "w") if out else sys.stdout
    for rel, size, digest in rows:
        fh.write(f"{rel}\t{size}\t{digest}\n")
    if out:
        fh.close(); print(f"{root}: {len(rows)} files -> {out}")


def cmd_check(argv):
    """Recompute a pool's manifest here and diff it against the reference that travels with it.

    This is the gate a job runs before it starts: it exits non-zero on any difference, so a batch
    against a stale or incomplete pool fails loudly instead of returning a number of the right shape.
    """
    fast = "--fast" in argv
    argv = [a for a in argv if a != "--fast"]
    argv, ref = _take_opt(argv, "--against")
    include = []
    while "--include" in argv:
        argv, g = _take_opt(argv, "--include"); include.append(g)
    if len(argv) != 1:
        raise SystemExit("check <pool> [--against ref.tsv] [--fast] [--include GLOB]...")
    pool = argv[0]
    root = pool_dir(pool)
    if not os.path.isdir(root):
        raise SystemExit(f"POOL GATE FAIL {pool}: no such pool: {root}")
    if ref is None:
        ref = os.path.join(root, REFERENCE_NAME)
    if not os.path.isfile(ref):
        raise SystemExit(
            f"POOL GATE FAIL {pool}: no reference manifest at {ref}\n"
            f"  write one on the machine the pool was exported from:\n"
            f"  python3 scripts/pool_manifest.py write {pool} -o {os.path.join(root, REFERENCE_NAME)}")
    here = {rel: (str(size), digest) for rel, size, digest in _collect(root, pool, fast, include, f"here, under {root}")}
    there = read_manifest(ref)
    if fast:                 # a size-only run cannot speak to digests; compare what both measured
        here = {k: (v[0], "-") for k, v in here.items()}
        there = {k: (v[0], "-") for k, v in there.items()}
    missing = sorted(set(there) - set(here))      # in the reference, absent here: the 2026-12-24 case
    extra = sorted(set(here) - set(there))
    differing = sorted(k for k in set(here) & set(there) if here[k] != there[k])
    same = len(set(here) & set(there)) - len(differing)
    print(f"pool {pool}: reference {ref}")
    print(f"  compared {len(set(here) | set(there))} paths: {same} identical, "
          f"{len(missing)} absent here, {len(extra)} not in the reference, {len(differing)} differing")
    for label, items in (("absent here", missing), ("not in the reference", extra), ("differing", differing)):
        for k in items[:40]:
            print(f"  {label}: {k}")
        if len(items) > 40:
            print(f"  {label}: ... and {len(items) - 40} more")
    if missing or extra or differing:
        raise SystemExit(f"POOL GATE FAIL {pool}: {len(missing) + len(extra) + len(differing)} of "
                         f"{len(set(here) | set(there))} paths do not match the reference")
    print(f"POOL GATE OK {pool}: {same} files match the reference")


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
    cmds = {"write": cmd_write, "diff": cmd_diff, "check": cmd_check}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        raise SystemExit(__doc__)
    cmds[sys.argv[1]](sys.argv[2:])

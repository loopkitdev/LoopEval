"""Export provenance — so a STALE export can never masquerade as a fresh one.

An exported donor dir (`data_causal/`) is effectively a **cache** of a Databricks pull
shaped by the ETL code. When the ETL changes in a way that alters the data, every export
made before that change is silently wrong — and nothing in the files says so.

That is not hypothetical: on 2026-08-13 the basal-dedup fix (92fafda, 21:17) landed 3.5 h
*after* most of the cohort was exported. The stale dirs carried 21-88 h of phantom basal,
which read as a systematic insulin-curve bias and inverted an insulin-model conclusion
before anyone noticed the files were old. See [[stale-preFix-cohort-exports]].

**The staleness gate is `etl.DATA_VERSION`, bumped by hand when a change alters output.**
That is deliberate: hashing the ETL source would flag every comment and refactor too, and a
checker that cries wolf gets ignored — or worse, gets `--purge`d past. The source hash IS
recorded alongside, but only as a forensic hint ("source drifted since this export"), never
as a staleness verdict.

    python3 -m loopeval_analysis.tidepool.provenance runs/           # report
    python3 -m loopeval_analysis.tidepool.provenance runs/ --purge --yes
"""
from __future__ import annotations

import hashlib
import hmac
import json
from datetime import datetime
import os
import secrets
import shutil
import sys
import time

MANIFEST = "_export_manifest.json"
_SHAPING_SOURCES = ("etl.py",)


def _current_data_version() -> int:
    from . import etl
    return int(getattr(etl, "DATA_VERSION", 0))


def etl_source_hash() -> str:
    """SHA-256 (first 12) over ETL sources — forensic hint only, NOT the gate."""
    h = hashlib.sha256()
    here = os.path.dirname(os.path.abspath(__file__))
    for name in sorted(_SHAPING_SOURCES):
        with open(os.path.join(here, name), "rb") as fh:
            h.update(name.encode())
            h.update(fh.read())
    return h.hexdigest()[:12]


_SALT_FILE = os.path.expanduser("~/.loop-eval/uid_salt")


def _uid_salt() -> bytes:
    """Secret key for the fingerprint: $LOOPEVAL_UID_SALT, else ~/.loop-eval/uid_salt, created on
    first use (owner-only). It never enters the repo, so the fingerprint can't be matched back to
    a `_userId` by anyone holding a list of them."""
    env = os.environ.get("LOOPEVAL_UID_SALT")
    if env:
        return env.encode()
    if not os.path.exists(_SALT_FILE):
        os.makedirs(os.path.dirname(_SALT_FILE), exist_ok=True)
        fd = os.open(_SALT_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(secrets.token_hex(32))
    with open(_SALT_FILE) as fh:
        return fh.read().strip().encode()


def _uid_fingerprint(user: str) -> str:
    """Never store the raw `_userId` — it is a pseudonymous access key. A keyed hash (HMAC-SHA-256
    with a secret salt, as Tidepool's own export does) still lets an export be matched to a donor
    without carrying the key around."""
    return hmac.new(_uid_salt(), str(user).encode(), hashlib.sha256).hexdigest()[:16]


def file_hashes(outdir):
    """SHA-256 (first 16) and byte count per exported file — so a MODIFIED export cannot pass as
    the one the ETL wrote.

    The DATA_VERSION gate above catches a STALE export; it cannot see a file edited after the
    fact, which is the same failure with the modification deliberate. Confirmed 2026-12-16
    (TIDEPOOL-334): an export whose `therapy.json` had been rewritten, with this manifest
    symlinked in unchanged beside it, replayed with no stderr warning and an empty
    `provenanceWarnings`.

    **Size and mtime are not sufficient and that is why this hashes content**: a build that
    symlinks the unchanged files carries the ORIGINAL's size and mtime, so only the bytes
    distinguish it. Written last, after every other file, which is what makes hashing the
    directory here correct. The manifest cannot hash itself.
    """
    out = {}
    for name in sorted(os.listdir(outdir)):
        path = os.path.join(outdir, name)
        if name == MANIFEST or not os.path.isfile(path):
            continue
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        out[name] = {"sha256": h.hexdigest()[:16], "bytes": os.path.getsize(path)}
    return out


def write_manifest(outdir, user, start, end, counts=None):
    m = {
        "data_version": _current_data_version(),
        "etl_source_hash": etl_source_hash(),
        "exported_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "window": {"start": str(start), "end": str(end)},
        "uid_fingerprint": _uid_fingerprint(user),
        "counts": counts or {},
        "files": file_hashes(outdir),
    }
    with open(os.path.join(outdir, MANIFEST), "w") as fh:
        json.dump(m, fh, indent=2)
    return m


def _v42_affected(dirpath):
    """v42 superseded override windows of DIFFERENT enactments. An export is affected iff it holds
    such an overlap; versions of ONE override (shared `revisionKey`) overlap by design and the
    engine collapses them, so they are not it."""
    try:
        ws = json.load(open(os.path.join(dirpath, "therapy.json"))).get("overrideWindows") or []
    except Exception:
        return None                       # can't tell -- treat as affected
    ws = sorted(ws, key=lambda w: w["start"])
    for i, a in enumerate(ws):
        ka = a.get("revisionKey")
        for b in ws[i + 1:]:
            if b["start"] >= a["end"]:
                break
            if ka is None or b.get("revisionKey") != ka:
                return True
    return False


def _v45_affected(dirpath):
    """v45 ends an override that has NO end record from the pump's scheduled rate. The file does not
    say how an end was resolved, so this is the widest set that CAN differ: an indefinite window with
    a needs factor 0.15 or more from 1 whose end is the export's end or the next window's start
    (within 10 s). rep_v33: one of 155 people has one inside a replay window."""
    try:
        t = json.load(open(os.path.join(dirpath, "therapy.json")))
        ws = sorted(t.get("overrideWindows") or [], key=lambda w: w["start"])
        export_end = max(b["endDate"] for b in t["basal"])
    except Exception:
        return None                       # can't tell -- treat as affected
    ms = lambda x: datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp()
    for i, w in enumerate(ws):
        f = w.get("factor")
        if not w.get("indefinite") or f is None or f != f or abs(f - 1.0) < 0.15:
            continue
        if w["end"] >= export_end or (i + 1 < len(ws) and 0 <= ms(ws[i + 1]["start"]) - ms(w["end"]) <= 10):
            return True
    return False


# What each bump actually CHANGED, keyed by the version that introduced it.
#
# A bump marks every older export STALE -- "known-wrong, re-export" -- and `--purge --yes` deletes.
# For v42 the honest scope was **32 of 1,410 donors using overrides**, with the rest replaying
# correctly as they stand (the engine supersedes at read time too), so the single STALE overstated
# the damage ~44x while attached to a destructive command, aimed at whoever next scans a bed they
# did not export. A bed is >100 GB and a warehouse-sourced one costs ~104 GB of scan per block to
# rebuild, so a wrongful purge costs far more than a re-export.
#
# The value is a PREDICATE over the export dir, not a list of donors: the manifest is written at
# export time and cannot know what a FUTURE bump affects, which is most of the problem since every
# export on disk already has its manifest. A predicate needs no identifiers, is machine-independent
# (a `uid_fingerprint` list would be meaningless off the machine holding the salt), and checks the
# donor in front of it. A version with NO entry means "effect not characterized" -> affected, which
# is the safe default and keeps this honest: the record only ever narrows a STALE, never widens it.
_VERSION_EFFECT = {
    42: ("override windows of two distinct enactments overlapped (the engine now supersedes at read"
         " time as well, so an affected export replays correctly -- re-export only to fix the file)",
         _v42_affected),
    45: ("an indefinite override with no end record ran to the next enactment or the export's end; it now"
         " ends where the pump's scheduled rate returns to the schedule (re-export to apply)",
         _v45_affected),
}


def version_effect(dirpath, from_version, to_version):
    """(affected, note) for the span (from_version, to_version]. affected is True, False, or None
    when any bump in the span has no predicate."""
    reasons = []
    for v in range(int(from_version) + 1, int(to_version) + 1):
        entry = _VERSION_EFFECT.get(v)
        if entry is None:
            return None, f"v{v} effect not characterized"
        why, pred = entry
        hit = pred(dirpath)
        if hit is None:
            return None, f"v{v} could not be evaluated on this export"
        if hit:
            reasons.append(f"v{v}: {why}")
    return (bool(reasons), "; ".join(reasons) if reasons else "no characterized change touches this donor")


def scan(root="runs"):
    """[(dir, status, detail)] — status 'ok' | 'STALE' | 'UNKNOWN'.

    STALE  = an older DATA_VERSION, and a bump in between changed THIS donor's data (or a bump's
             effect is not characterized) → re-export.
    behind = an older DATA_VERSION, and every bump in between is characterized and does not touch
             this donor → the file is old, the data is right, and it must NOT be purged. See
             `_VERSION_EFFECT`.
    UNKNOWN = no manifest (predates provenance) → provenance can't be established;
              treat with suspicion but don't assume it's wrong.
    """
    cur = _current_data_version()
    cur_hash = etl_source_hash()
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        if "doses.json" not in filenames:
            continue
        dirnames[:] = []
        mp = os.path.join(dirpath, MANIFEST)
        if not os.path.exists(mp):
            out.append((dirpath, "UNKNOWN", "no manifest (predates provenance)"))
            continue
        try:
            m = json.load(open(mp))
        except Exception as e:
            out.append((dirpath, "UNKNOWN", f"unreadable manifest: {e}"))
            continue
        v = int(m.get("data_version", -1))
        when = m.get("exported_at", "?")
        if v < cur:
            affected, why = version_effect(dirpath, v, cur)
            if affected is False:
                out.append((dirpath, "behind", f"data_version {v} < current {cur} · exported {when}"
                                               f" · {why} — replays correctly as it stands, DO NOT purge"))
            else:
                detail = f"data_version {v} < current {cur} · exported {when} · {why}"
                out.append((dirpath, "STALE", detail))
        else:
            drift = "" if m.get("etl_source_hash") == cur_hash else "  (etl source drifted — cosmetic unless DATA_VERSION bumped)"
            out.append((dirpath, "ok", f"data_version {v} · exported {when}{drift}"))
    return sorted(out)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    root = args[0] if args else "runs"
    purge = "--purge" in argv
    yes = "--yes" in argv
    include_unknown = "--include-unknown" in argv

    rows = scan(root)
    if not rows:
        print(f"no export dirs found under {root}/")
        return 0
    stale = [r for r in rows if r[1] == "STALE"]
    unknown = [r for r in rows if r[1] == "UNKNOWN"]
    behind = [r for r in rows if r[1] == "behind"]
    ok = [r for r in rows if r[1] == "ok"]

    print(f"current DATA_VERSION={_current_data_version()}  etl_source_hash={etl_source_hash()}\n")
    for d, status, detail in rows:
        if status == "ok" and not ("-v" in argv or "--verbose" in argv):
            continue
        print(f"[{status:^8}] {d}\n           {detail}")
    print(f"\n{len(rows)} export(s): {len(ok)} ok, {len(behind)} behind (old version, data unaffected), "
          f"{len(stale)} STALE, {len(unknown)} UNKNOWN")

    targets = list(stale) + (list(unknown) if include_unknown else [])
    if not purge:
        if targets:
            print("\nStale exports produce results that look physiological but aren't.")
            print(f"Re-export, or delete: python3 -m loopeval_analysis.tidepool.provenance {root} "
                  f"--purge --yes{' --include-unknown' if unknown and not stale else ''}")
        return 1 if stale else 0

    if not targets:
        print("\nnothing to purge")
        return 0
    print(f"\nwould delete {len(targets)} dir(s):")
    for d, _s, _ in targets:
        print(f"  {d}")
    if not yes:
        print("\nre-run with --yes to actually delete (nothing deleted)")
        return 1
    for d, _s, _ in targets:
        shutil.rmtree(d)
        print(f"deleted {d}")
    print(f"\npurged {len(targets)} export(s) — re-export before analysing")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

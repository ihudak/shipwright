#!/usr/bin/env python3
"""opened_prs.py — the records of the branches a handoff pushed and left to merge.

One JSON file per pushed branch in ~/.claude/dev-workflows/opened-prs/ (~ is HOME), outside every repository, named
from sha256(host + "\\n" + slug + "\\n" + branch), so a later push of the same branch of the same origin replaces
its own record and parallel sessions never share a file. after-merge.py is its command line.

A record holds FIELDS, NULLABLE's of them perhaps null. host is "" for an origin that is a local path. origin's URL is
never a field, since it can hold a credential. specs says which specs repository key belongs to, as specs_name gives it:
two specs repositories can hold the same key. A record of kind specs whose specs is null is of its own host and slug.
head is the commit that was pushed, a full object id, or null where the handoff could not tell it. A record read that
lacks specs or head reads as null there.

A record is data: write() and read_all() both check every field. A branch is of safe_branch's class, a key of KEY's and
a command of COMMAND's, so no caller hands git a name that reads as an option, and none prints one that a shell would
run. This module imports nothing of specs-git.py, which loads it; after-merge.py's selftest holds safe_branch and KEY
equal to that script's.
"""
import hashlib
import json
import os
import re
import stat
import tempfile

FIELDS = ("repo_path", "host", "slug", "branch", "pr", "url", "kind", "command", "key", "specs", "head", "at")
KINDS = ("specs", "code", "docs", "architecture")
NULLABLE = ("pr", "url", "key", "specs", "head")
READ_CAP = 64 * 1024  # bytes: a larger file is no record

SAFE_BRANCH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z")
KEY = re.compile(r"(?:[A-Z][A-Z0-9_]*(-[0-9]+)+)\Z")
COMMAND = re.compile(r"/[a-z0-9-]+:[a-z0-9-]+\Z")
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")
# A control character, or a lone surrogate, which no UTF-8 file can hold.
_UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\ud800-\udfff]")


def safe_branch(name):
    """Whether <name> is a branch name a command may hand git: specs-git.py's safe_branch."""
    return isinstance(name, str) and SAFE_BRANCH.match(name) is not None


def is_commit(value):
    """Whether <value> is a commit's full object id."""
    return isinstance(value, str) and _COMMIT.match(value) is not None


def specs_name(origin, path=None):
    """What the field specs holds for the specs repository whose origin is <origin>, {host, slug}: host/slug, never a
    URL; or <path>, the repository's own, where origin names no host. None where neither can be told, or in text no
    record may hold."""
    name = "%s/%s" % (origin["host"], origin["slug"]) if origin["host"] and origin["slug"] else path
    return name if name and not _UNPRINTABLE.search(name) else None


def folder():
    """Where the records are."""
    return os.path.join(os.path.expanduser("~"), ".claude", "dev-workflows", "opened-prs")


def _validated(rec):
    """<rec>'s FIELDS as a new dict; ValueError names the first field that fails, never its value."""
    if not isinstance(rec, dict):
        raise ValueError("a record is a JSON object")
    for field in FIELDS:
        if field not in rec:
            raise ValueError("%s is missing" % field)
        value = rec[field]
        if value is None and field in NULLABLE:
            continue
        if field == "pr":
            if type(value) is not int or value < 1:
                raise ValueError("pr is not a pull request number")
        elif not isinstance(value, str) or _UNPRINTABLE.search(value) or (not value and field != "host"):
            raise ValueError("%s is not one line of text" % field)
    if not os.path.isabs(rec["repo_path"]):
        raise ValueError("repo_path is not an absolute path")
    if not safe_branch(rec["branch"]):
        raise ValueError("branch is not a safe branch name")
    if rec["key"] is not None and not KEY.match(rec["key"]):
        raise ValueError("key is not a unit's key")
    if not COMMAND.match(rec["command"]):
        raise ValueError("command is not /<plugin>:<name>")
    if rec["head"] is not None and not is_commit(rec["head"]):
        raise ValueError("head is not a full commit id")
    if rec["kind"] not in KINDS:
        raise ValueError("kind is not one of %s" % ", ".join(KINDS))
    if not _AT.match(rec["at"]):
        raise ValueError("at is not a UTC time")
    return {field: rec[field] for field in FIELDS}


def _path_of(host, slug, branch):
    """Where the record of <branch> of the origin <host>, <slug> stands."""
    identity = "\n".join((host, slug, branch))
    return os.path.join(folder(), hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24] + ".json")


def write(rec):
    """Write <rec> over any record of its host, slug and branch, whole or not at all; the file's path. ValueError
    says why where it was not written."""
    rec = _validated(rec)
    data = (json.dumps(rec, indent=2) + "\n").encode("utf-8")
    if len(data) > READ_CAP:
        raise ValueError("too large to be a record")
    path = _path_of(rec["host"], rec["slug"], rec["branch"])
    try:
        os.makedirs(folder(), exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=folder(), suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.replace(temp, path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    except OSError as e:
        raise ValueError("the record could not be written: %s" % (e.strerror or e))
    return path


def _read(path):
    """The record in <path>; ValueError or OSError where it holds none."""
    if not stat.S_ISREG(os.stat(path).st_mode):  # checked before opening: an open of a FIFO waits
        raise ValueError("not a regular file")
    with open(path, "rb") as fh:
        data = fh.read(READ_CAP + 1)
    if len(data) > READ_CAP:
        raise ValueError("too large to be a record")
    try:
        rec = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):
        raise ValueError("not JSON")
    return _validated(dict({"specs": None, "head": None}, **rec) if isinstance(rec, dict) else rec)


def held(host, slug, branch):
    """The record of <branch> of the origin <host>, <slug>, or None where there is none that can be read."""
    try:
        rec = _read(_path_of(host, slug, branch))
    except (OSError, ValueError, TypeError):
        return None
    return rec if (rec["host"], rec["slug"], rec["branch"]) == (host, slug, branch) else None


def read_all():
    """(the records, oldest `at` first, each with its file's `path`; {path, reason} for each file that holds none,
    or for the folder where it cannot be listed)."""
    try:
        names = sorted(os.listdir(folder()))
    except FileNotFoundError:
        return [], []
    except OSError as e:
        return [], [{"path": folder(), "reason": e.strerror or "unreadable"}]
    good, bad = [], []
    for name in names:
        if not name.endswith(".json"):
            continue
        path = os.path.join(folder(), name)
        try:
            good.append(dict(_read(path), path=path))
        except ValueError as e:
            bad.append({"path": path, "reason": str(e)})
        except OSError as e:
            bad.append({"path": path, "reason": e.strerror or "unreadable"})
    good.sort(key=lambda r: (r["at"], r["path"]))
    return good, bad


def remove(path):
    """Delete the record at <path>, which may already be gone. ValueError says why where it was not deleted: a path
    outside folder(), or what the system refused."""
    if os.path.dirname(os.path.abspath(path)) != os.path.abspath(folder()):
        raise ValueError("not a record's path")
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass
    except OSError as e:
        raise ValueError("the record could not be removed: %s" % (e.strerror or e))

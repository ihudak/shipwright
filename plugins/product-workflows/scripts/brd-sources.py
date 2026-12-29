#!/usr/bin/env python3
"""brd-sources.py -- one BRD out of the files a customer sent: a program reads them into numbered passages, agents choose by
number, and this program writes the BRD and checks it. No requirement is ever typed by an agent.

  brd-sources.py read --out <dir> --list <file>
  brd-sources.py show --dir <dir> --file <S1> [--from <n or id>] [--to <n or id>]
  brd-sources.py page --dir <dir> --passage <id>
  brd-sources.py adopt --dir <dir> --passage <id> --from <file>
  brd-sources.py plan --dir <dir> --plan <file>
  brd-sources.py gather --dir <dir> --plan <file> --result <file>... [--changes <folder>] --into <file>
  brd-sources.py taken --dir <dir> --choice <file>
  brd-sources.py compose --dir <dir> --choice <file> --into <folder> [--draft] [--root <folder>]
  brd-sources.py check --dir <dir> --brd <file>
  brd-sources.py compare --old <file> --new <file>
  brd-sources.py --selftest

read takes the paths in <file>, each ended by a NUL, a folder standing for the files in it and below it, in the order of
their names. It writes <dir>/sources.json, the pictures it finds, <dir>/pictures/, and where each file lies on this machine,
<dir>/paths.json, and prints the "files" of the first:

  {"version": 1, "files": [F], "passages": [P]}
  F = {"id": "S1", "name", "format", "sha256", "bytes", "dated": "YYYY-MM-DD"|null, "pages": n|null, "status":
       "read"|"not-read", "why", "was": "new"|"same"|"changed", "before": id, "notes": [text], "units": [{"name", "place", "hidden": bool, "passages": n}]}
  P = {"id": "S1-0001", "place", "kind": "heading"|"text"|"item"|"row"|"comment"|"picture", "level": n|null, "label", "text",
       "cells": [text]|null, "sentences": [text], "under": id|null, "marks": [mark], "picture": file|null}

A passage is a paragraph, a list item, a heading, or a row of a table or a sheet, whose cells stand in "cells" and, those
that hold something, joined by " | " in "text". "label" is the number Word itself puts before a paragraph, which stands in
no text of the file. "sentences" joined by a blank are the text again. "under" is the nearest heading above. The marks:
hidden (a hidden sheet, row or column, hidden words), inserted and deleted (a tracked change; the text beside it is the
accepted one), struck (struck out by hand, and taken out of the text it stood in), margin (a header, a footer, a line that runs
on most pages), no-text (a picture whose words nobody has read yet), table-guess (a row of a PDF's table that nobody marked as
one, put together by where the words stand), and the two of adopt: words-on-page, from-picture, with not-placed. A name two
files share is told apart by its folders.

Every letter and digit of a file it read stands in a passage, in the file's order, save the pages' own numbers: that is what
makes "nothing was left out" a statement a program can check. What it does not open, a chart, a file set into this one, a
formula without a value, stands in "notes". A file it cannot read is "not-read", "why" saying what to do, and stops nothing:
another format, a password, a damaged file, one that unpacks to more than 500 MB or holds a part larger than 24 MB, a link, a
name that cannot be printed. <dir>/files.json holds the files for an agent, without what changes from one read to the next.

Where <dir> holds an earlier read, a file with the same bytes keeps its id and its passages, what adopt put there among them. A
file that changed gets a new id, "before" naming the old one, and no id is given twice, so a number of the old read is never taken for one of the new. "gone",
beside "files", names the files that are no longer given.

The words of a PDF are those of pdftotext, page by page. What the PDF says of its own structure cuts them into passages on the
pages where it holds at least 97 in 100 letters; elsewhere they are cut at blank lines, bullets and numbers, and a sentence that
a blank line or a page's end tore apart is put together again. Comments in a PDF are not read, and a note says that it has some.

show prints the passages for a reader, their sentences numbered from 1, the cells of a row from 0.

page prints the file that shows where a passage stands, below <dir>: the picture itself, or the page of the PDF, drawn into
<dir>/pages/. Where the page has words, they stand in the file on the second line, for the agent that reads the picture.

adopt puts what was read off a picture, or put together from a page's table, in the place of the passages it stands for; <file>
is markdown. In the place of a picture it is marked from-picture, and no program can vouch for it. In the place of a page's text
it is marked words-on-page: a word that does not stand on the page is refused, and the page's words that it leaves out follow as
a passage of their own, marked not-placed. The new passages are numbered S1-0007.1, S1-0007.2, and no other number moves.

plan holds a plan, the "title", "words", "files", "plan" and "themes" of a choice, against what was read. It prints {"files": [{"id",
"label", "uses": {use: passages}}], "look": [{"passage", "place", "why": "picture"|"table"}], "running": [{"passage", "place",
"text"}], "not_read": [name]}. look names, in the files used for scope or requirements, each picture nobody has read and one
passage of each page whose table is a guess; running, what stands on most pages and is in no requirement unless somebody takes
it. It writes <dir>/plan-<id>.json for each file: the plan as the agent is handed it that chooses from that file.

gather puts the agents' results and the changes into one choice, <into>. A result's "same", "scope" and "context" are applied as they
stand, a scope item nothing names becomes a requirement itself, and the changes follow: every .json file of <folder>, by name. It prints what is still open:
{"requirements": n, "unscoped": [id], "items_alone": [id], "contradict", "unclear", "uncovered", "doubts", "faults": [text]}, each
passage with its "where" and its "text", so that a question can quote it. A result or change it cannot apply is refused whole.

taken prints the requirements of a choice that is not finished, each with its passages, number, place, theme and scope items, and
then the scope items no requirement names, its sentences numbered as "sentences" counts them. It asks for no fate and writes nothing.

compose writes <folder>/brd.md, <folder>/sources.md, the pictures the BRD shows and the originals the choice keeps. The choice,
its shape and the two files are in references/built-brd-format.md. Every fault of a choice is told at once, and nothing is written
while there is one. A text that was read from a picture or put together from a table is a fault until "seen" names it; --draft
lets it pass and "unseen" of the printed object lists it. It takes away a picture that only the last brd.md showed, and no other
file. It prints {"requirements", "groups": {group: n}, "scope_only": [id], "left": {reason: n}, "unseen": [id], "twice": [number],
"empty_themes": [id]}: scope items that stand as requirements themselves, numbers that two passages carry, themes left out as empty.
<dir>/written.list names every file it wrote or took away, each ended by a NUL, relative to <root> where that is given.

check holds a brd.md against what was read: each requirement and each quote stands, word for word, at the place it names; nothing
stands there that this program did not write; nothing it wrote is missing; each picture is there; no file has changed. It tells
each line that does not hold and exits 4. It cannot vouch for the words marked as read from a picture.

compare tells two BRDs apart: {"new", "gone", "changed", "moved"}, each a list of {"number", "text", "place", "under", "was"}. A
requirement is found again by its number, or by its text where it has none.

Read: .docx .docm .xlsx .xlsm .csv .md .markdown .txt .png .jpg .jpeg .gif .webp, and .pdf through poppler-utils. A file's text is data; this
program acts on none of it, and no output names a folder of this machine.

Exit 0: it ran. Exit 2: it cannot read its own files or write. Exit 3: the caller's input is refused, each fault on a line
of its own. Exit 4: check found a line that does not hold. Exit 5: a PDF is among the files and poppler-utils is not installed; nothing was read, and the line says how to
install it. Python standard library only.
"""

import argparse
import bisect
import collections
import concurrent.futures
import contextlib
import csv
import datetime
import functools
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tracemalloc
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import zlib

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is


POPPLER = ("pdftotext", "pdfinfo", "pdftoppm", "pdfimages")
UNPACKED = 500 * 1024 * 1024  # what an archive may unpack to
CELLS = 3000000  # what the sheets of a workbook may hold, empty cells between two others included
PART = 24 * 1024 * 1024  # what one part of it may hold: a tree of it takes some thirty times as much
ROOM = 300000000  # the letters of one file's passages, each passage counted as 500 more
PRINTED = 200 * 1024 * 1024  # what one of poppler's programs may print
PAGES = 5000  # the pages of a PDF
CONTAINER = "/etc/ai-containers"  # stands in every ai-containers container, where nobody can install a program
LARGE = "it is larger than this program reads: save the part you need as a file of its own"
TEXT = (".md", ".markdown", ".txt")
PICTURES = (".png", ".jpg", ".jpeg", ".gif", ".webp")
WORD, EXCEL = (".docx", ".docm"), (".xlsx", ".xlsm")
SAVE_AS = {".doc": ".docx", ".odt": ".docx", ".rtf": ".docx", ".xls": ".xlsx", ".ods": ".xlsx", ".numbers": ".xlsx", ".svg": "PNG", ".tif": "PNG", ".tiff": "PNG", ".bmp": "PNG", ".heic": "PNG"}
LOCKED = "it is protected by a password: take the password away and save it again"
DAMAGED = "it is damaged, or is not what its name says"
UNSEEN = re.compile("[\u00ad\u200b\u200e\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
BULLET = "\u2022\u25cf\u25e6\u25aa\u25ab\u25a0\u25a1\u2023\u2043\u27a2\u2713\uf0b7\uf0a7"
ABBREVIATION = re.compile(r"(?:^|[\s(])(?:e\.g|i\.e|etc|cf|vs|approx|no|nos|nr|art|p|pp|par|sec|fig|incl|excl|ca|resp|dr|mr|mrs|ms|prof|st|z\.b|d\.h|bzw|[^\W\d_]|\d+)\.$", re.I)


class Stop(Exception):
    """Ends the call: (exit code, the faults, each a line)."""

    def __init__(self, code, *faults):
        super().__init__("; ".join(faults))
        self.code, self.faults = code, faults


class Unreadable(Exception):
    """One file cannot be read; its text is the why of that file."""


HELD = threading.local()  # .room: what the passages of the file this thread reads may still hold


def _spend(n):
    """Counts letters of the file being read. Every passage passes here, so no file, however it repeats a text, fills the memory."""
    room = getattr(HELD, "room", None)
    if room is not None:
        HELD.room = room - n
        if room < n:
            raise Unreadable(LARGE)


# ---- text ----

def tag(text):
    """A name as it can stand between backticks and dots, in the bracket before a requirement."""
    return clean(str(text or "")).translate({ord("`"): "'", ord("\u00b7"): "-", ord("|"): "/"})


def clean(text):
    """The text on one line, what nobody can see in it taken out."""
    return " ".join("".join(" " if unicodedata.category(c) == "Cc" else c for c in UNSEEN.sub("", text)).split())


def letters(text):
    """The letters, marks and digits alone, in lower case: what stays the same whatever a layout does to a text."""
    return "".join(c for c in unicodedata.normalize("NFKC", UNSEEN.sub("", text)).lower() if unicodedata.category(c)[0] in "LMN")


def cut_sentences(text):
    """The sentences of a text on one line; joined by a blank they are the text again."""
    out, start = [], 0
    for m in re.finditer(r"([.!?:;\u2026])[\"'\u201d\u2019\u00bb)\]]*\s+(?=(\S))", text):
        after = m.group(2)
        if m.group(1) != ";" and not (after.isupper() or after.isdigit() or after in "\"'\u201c\u201e\u2018\u00ab(["):
            continue
        if m.group(1) == "." and ABBREVIATION.search(text, max(start - 1, m.end(1) - 80, 0), m.end(1)):
            continue
        out.append(text[start:m.end()].rstrip())
        start = m.end()
    return out + [text[start:]] if text[start:] else out


def passage(place, kind, text, level=None, label="", cells=None, marks=(), picture=None):
    _spend(500 + len(text) + len(label))
    return {"id": "", "place": tag(place), "kind": kind, "level": level, "label": label, "text": text, "cells": cells,
            "sentences": cut_sentences(text), "under": None, "marks": list(marks), "picture": picture}


def row(place, cells, marks=()):
    """A passage of a table's or a sheet's row, or None where no cell holds anything."""
    cells = [clean(c) for c in cells]
    text = " | ".join(c for c in cells if c)
    return passage(place, "row", text, cells=cells, marks=marks) if text else None


# ---- the two archives ----

def _name(element):
    return element.tag.rsplit("}", 1)[-1]


def _attr(element, name, default=None):
    return next((v for k, v in (element.attrib.items() if element is not None else ()) if k.rsplit("}", 1)[-1] == name), default)


def _kids(element, *names):
    return [e for e in (element if element is not None else ()) if _name(e) in names]


def _outer(element, *names):
    """The elements of these names in an element, in their order, none of them inside another one."""
    open_ = [element] if element is not None else []
    while open_:
        e = open_.pop()
        if _name(e) in names:
            yield e
        else:
            open_.extend(reversed(e))


def _kid(element, *path):
    for name in path:
        element = next(iter(_kids(element, name)), None)
    return element


class Archive:
    def __init__(self, path):
        with open(path, "rb") as fh:
            if fh.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
                raise Unreadable(LOCKED)
        try:
            self.zip = zipfile.ZipFile(path)
        except (zipfile.BadZipFile, NotImplementedError):
            raise Unreadable(DAMAGED)
        self.names, self.room = set(self.zip.namelist()), UNPACKED
        if sum(i.file_size for i in self.zip.infolist()) > UNPACKED:
            self._too_much()

    @staticmethod
    def _too_much():
        raise Unreadable("it unpacks to more than %d MB" % (UNPACKED // 1024 // 1024))

    def picture(self, name, pictures):
        """The bytes of a picture, or None where the pictures have no room for it."""
        return self._bytes(name) if pictures.takes(self.zip.getinfo(name).file_size) else None

    def data(self, name):
        """The bytes of a part. A part is counted each time it is read: a small file can name one a million times."""
        self.room -= self.zip.getinfo(name).file_size if name in self.names else 0
        if self.room < 0:
            self._too_much()
        return self._bytes(name)

    def _bytes(self, name):
        """In small pieces, and only from the two ways an Office file is packed: what a file says of its own size is not believed."""
        try:
            if self.zip.getinfo(name).compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise Unreadable(DAMAGED)
            with self.zip.open(name) as fh:
                return b"".join(iter(lambda: fh.read(1 << 16), b""))
        except RuntimeError:
            raise Unreadable(LOCKED)
        except (KeyError, zipfile.BadZipFile, EOFError, OSError, ValueError, NotImplementedError):
            raise Unreadable(DAMAGED)

    def xml(self, name, needed=False):
        if name not in self.names:
            if needed:
                raise Unreadable(DAMAGED)
            return None
        if self.zip.getinfo(name).file_size > PART:
            raise Unreadable(LARGE)
        data = self.data(name)
        if b"<!DOCTYPE" in data or b"<!ENTITY" in data or "<!DOCTYPE".encode("utf-16-le") in data or "<!DOCTYPE".encode("utf-16-be") in data:
            raise Unreadable(DAMAGED)
        try:
            return ET.fromstring(data)
        except (ET.ParseError, ValueError, LookupError):
            raise Unreadable(DAMAGED)

    def rels(self, part):
        """{id: (kind, the part it names)} of a part."""
        folder, _, name = part.rpartition("/")
        out = {}
        for r in _kids(self.xml("%s/_rels/%s.rels" % (folder, name)), "Relationship"):
            if _attr(r, "TargetMode") != "External":
                target = _attr(r, "Target", "")
                path = target[1:] if target.startswith("/") else os.path.normpath(folder + "/" + target).replace(os.sep, "/")
                out[_attr(r, "Id")] = (_attr(r, "Type", "").rsplit("/", 1)[-1], path)
        return out

    def dated(self):
        root = self.xml("docProps/core.xml")
        when = next((e.text or "" for e in (root if root is not None else ()) if _name(e) == "modified"), "")
        return when[:10] if re.match(r"\d{4}-\d\d-\d\d", when) else None


class Pictures:
    """The pictures of one file: each passage that holds one keeps its bytes here until the ids are known."""

    def __init__(self):
        self.bytes, self.notes, self.full, self.room = {}, [], False, UNPACKED

    def takes(self, size):
        """Whether there is room for a picture of this size. One is counted as often as its file shows it."""
        self.room -= size
        return self.room >= 0

    def passage(self, place, name, data):
        ext = os.path.splitext(name)[1].lower()
        p = passage(place, "picture", "", marks=["no-text"])
        if ext in PICTURES and data is not None:
            self.bytes[id(p)] = (ext, data)
        elif ext in PICTURES:
            self.notes += ["its pictures come to more than %d MB: from %s on they are not shown, look at them in the file" % (UNPACKED // 1024 // 1024, place)] * (not self.full)
            self.full = True
        else:
            self.notes.append("a picture in %s format, at %s, cannot be shown: look at it in the file" % (ext[1:].upper() or "an unknown", place))
        return p


# ---- Word ----

ASIDE = (("del", "deleted"), ("struck", "struck"), ("hidden", "hidden"))  # what a paragraph or a row holds beside its text, each a passage of its own
SIGNS = {"symbol": dict(zip(b"abgdepqlmfwsDSWF", "\u03b1\u03b2\u03b3\u03b4\u03b5\u03c0\u03b8\u03bb\u03bc\u03c6\u03c9\u03c3\u0394\u03a3\u03a9\u03a6")),
         "wingdings": {0xa7: "\u25aa", 0xa8: "\u2610", 0x6f: "\u2610", 0xfe: "\u2611", 0xfd: "\u2612", 0xfc: "\u2713", 0xfb: "\u2717", 0xdf: "\u2190", 0xe0: "\u2192", 0xe8: "\u2192", 0x6c: "\u25cf", 0x6e: "\u25a0", 0x9f: "\u2022", 0xd8: "\u27a2"}}
SIGNS["symbol"].update({0xa3: "\u2264", 0xb3: "\u2265", 0xb1: "\u00b1", 0xb4: "\u00d7", 0xb8: "\u00f7", 0xb9: "\u2260", 0xbb: "\u2248", 0xba: "\u2261", 0xae: "\u2192", 0xac: "\u2190", 0xab: "\u2194", 0xad: "\u2191", 0xaf: "\u2193", 0xde: "\u21d2",
                        0xb0: "\u00b0", 0xa5: "\u221e", 0xb7: "\u2022", 0xce: "\u2208", 0xd2: "\u00ae", 0xd3: "\u00a9", 0xd4: "\u2122", 0xd6: "\u221a", 0x2d: "\u2212", 0x3c: "<", 0x3e: ">", 0x3d: "=", 0x2b: "+", 0x25: "%", 0xbc: "\u2026", 0xe5: "\u2211"})

class Word:
    def __init__(self, archive, pictures):
        self.archive, self.pictures, self.out = archive, pictures, []
        self.styles = {_attr(s, "styleId"): s for s in _kids(archive.xml("word/styles.xml"), "style")}
        numbering = archive.xml("word/numbering.xml")
        self.lists = {_attr(a, "abstractNumId"): {int(_attr(v, "ilvl", "0")): v for v in _kids(a, "lvl")} for a in _kids(numbering, "abstractNum")}
        self.numbers = {_attr(n, "numId"): n for n in _kids(numbering, "num")}
        self.counts, self.begun, self.notes, self.chunks = {}, set(), [], 0
        self.rels = archive.rels("word/document.xml")

    def _style_chain(self, props):
        seen, key = [], _attr(_kid(props, "pStyle"), "val")
        while key in self.styles and key not in seen and len(seen) < 50:
            seen.append(key)
            yield self.styles[key]
            key = _attr(_kid(self.styles[key], "basedOn"), "val")

    def _level(self, props):
        for source, name in [(props, "")] + [(_kid(s, "pPr"), _attr(_kid(s, "name"), "val", "")) for s in self._style_chain(props)]:
            outline = _kid(source, "outlineLvl")
            if outline is not None:
                n = int(_attr(outline, "val", "9"))
                return n + 1 if n < 9 else None
            m = re.match(r"heading (\d)$", name, re.I)
            if m:
                return int(m.group(1))
            if name.lower() == "title":
                return 1
        return None

    def _number(self, props):
        """(is it an item, the number Word puts before it)."""
        found = next((n for n in [_kid(props, "numPr")] + [_kid(s, "pPr", "numPr") for s in self._style_chain(props)] if n is not None), None)
        num = _attr(_kid(found, "numId"), "val")
        if num is None or num == "0" or num not in self.numbers:
            return num not in (None, "0"), ""
        level = int(_attr(_kid(found, "ilvl"), "val", "0"))
        key = _attr(_kid(self.numbers[num], "abstractNumId"), "val")
        levels, counts = self.lists.get(key, {}), self.counts.setdefault(key, {})
        if num not in self.begun:
            self.begun.add(num)
            for o in _kids(self.numbers[num], "lvlOverride"):
                if _kid(o, "startOverride") is not None:
                    counts[int(_attr(o, "ilvl", "0"))] = int(_attr(_kid(o, "startOverride"), "val", "1")) - 1
        start = lambda n: int(_attr(_kid(levels.get(n), "start"), "val", "1"))
        counts[level] = counts.get(level, start(level) - 1) + 1
        for deeper in [n for n in counts if n > level]:
            del counts[deeper]
        kind = lambda n: _attr(_kid(levels.get(n), "numFmt"), "val", "decimal")
        if kind(level) in ("bullet", "none") or level not in levels:
            return True, ""
        text = _attr(_kid(levels[level], "lvlText"), "val", "")[:255]
        return True, clean(re.sub(r"%(\d)", lambda m: _count(counts.get(int(m.group(1)) - 1, start(int(m.group(1)) - 1)), kind(int(m.group(1)) - 1)), text))

    def _worn(self, run):
        """Whether a run is struck out or hidden, by itself or by its character style."""
        props = _kid(run, "rPr")
        for source in (props, _kid(self.styles.get(_attr(_kid(props, "rStyle"), "val")), "rPr")):
            for name, state in (("strike", "struck"), ("dstrike", "struck"), ("vanish", "hidden")):
                if _kid(source, name) is not None:
                    if _attr(_kid(source, name), "val", "1") not in ("0", "false", "off"):
                        return state
                    if source is props:
                        return None
        return None

    def _walk(self, node, state, got):
        for e in node:
            name = _name(e)
            into = state if state in ("del", "struck", "hidden") else "text"
            if name in ("t", "delText"):
                got["del" if name == "delText" else into].append(e.text or "")
                got["ins"] |= state == "ins" and bool((e.text or "").strip())
            elif name in ("tab", "br", "cr", "noBreakHyphen", "ptab"):
                got[into].append("-" if name == "noBreakHyphen" else " ")
            elif name == "sym":
                font, code = _attr(e, "font", ""), int(_attr(e, "char", "0"), 16) & 0xff
                sign = SIGNS.get(font.lower(), {}).get(code, "\ufffd")
                got[into].append(sign)
                got["signs"] += [font] * (sign == "\ufffd")
            elif name == "r" and state != "del" and self._worn(e):
                self._walk(e, self._worn(e), got)
            elif name == "relIds":
                got["drawn"].append(_attr(e, "dm"))
            elif name in ("OLEObject", "chart") and _attr(e, "id"):
                got["other"].append("a chart at %s is not read: look at it in the file" if name == "chart" else "a file set into this one, at %s, is not read: give it as a file of its own")
            elif name == "txbxContent":
                got["boxes"].append(e)
            elif name in ("blip", "imagedata"):
                got["pictures"].append(_attr(e, "embed") or _attr(e, "id"))
            elif name in ("ins", "moveTo", "del", "moveFrom"):
                self._walk(e, "ins" if name in ("ins", "moveTo") else "del", got)
            elif name == "p":
                self._walk(e, state, got)
                got[into].append(" ")
            elif name not in ("pPr", "rPr", "tblPr", "tcPr", "trPr", "instrText", "delInstrText", "Fallback"):
                self._walk(e, state, got)

    def _take(self, *nodes, state=None):
        got = {"text": [], "del": [], "struck": [], "hidden": [], "ins": False, "boxes": [], "pictures": [], "drawn": [], "signs": [], "other": []}
        for node in nodes:
            self._walk(node, state, got)
        return got

    def _rest(self, place, got):
        for n, box in enumerate(got["boxes"]):
            self.blocks(box, place + ", box")
        for rid in got["pictures"]:
            kind, part = self.rels.get(rid, ("", ""))
            if part in self.archive.names:
                self.out.append(self.pictures.passage(place, part, self.archive.picture(part, self.pictures)))
        for rid in got["drawn"]:
            drawing = self.archive.xml(self.rels.get(rid, ("", ""))[1])
            for point in _outer(drawing, "pt"):
                text = clean("".join(e.text or "" if _name(e) == "t" else " " for e in point.iter() if _name(e) in ("p", "br") or _name(e) == "t" and e.text))
                if text:
                    self.out.append(passage(place + ", drawing", "text", text))
        self.notes += [words % place for words in got["other"]] + ["a sign of the font %s, at %s, has no letter: look at it in the file" % (clean(font), place) for font in dict.fromkeys(got["signs"])]

    def _paragraph(self, p, place, marks, state):
        props, got = _kid(p, "pPr"), self._take(p, state=state)
        text = clean("".join(got["text"]))
        level = self._level(props)
        item, label = self._number(props) if text else (False, "")
        if text:
            self.out.append(passage(place, "heading" if level else "item" if item else "text", text, level=level, label=label, marks=marks + ["inserted"] * got["ins"]))
        for part, mark in ASIDE:
            gone = clean("".join(got[part]))
            if gone:
                self.out.append(passage(place, "text", gone, marks=marks + [mark]))
        self._rest(place, got)

    def _table(self, table, place, marks, state):
        rows = [r for e in table for r in ([e] if _name(e) == "tr" else _kids(_kid(e, "sdtContent"), "tr"))]
        for n, tr in enumerate(rows, 1):
            props, where = _kid(tr, "trPr"), "%s, row %d" % (place, n)
            state_now = "del" if _kid(props, "del") is not None else "ins" if _kid(props, "ins") is not None else state
            cells = [self._take(c, state=state_now) for e in tr for c in ([e] if _name(e) == "tc" else _kids(_kid(e, "sdtContent"), "tc"))]
            for part, mark in [("text", ["inserted"] * any(c["ins"] for c in cells))] + [(p, [m]) for p, m in ASIDE]:
                one = row(where, ["".join(c[part]) for c in cells], marks + mark)
                if one:
                    self.out.append(one)
            for c in cells:
                self._rest(where, c)

    def blocks(self, container, inside="", marks=(), state=None, seen=None):
        seen = seen if seen is not None else collections.Counter()
        for e in container:
            name = _name(e)
            if name in ("p", "tbl"):
                seen[name] += 1
                place = inside or "%s %d" % ("paragraph" if name == "p" else "table", seen[name])
                (self._paragraph if name == "p" else self._table)(e, place, list(marks), state)
            elif name == "altChunk":
                self.chunks += 1
            elif name in ("sdt", "sdtContent", "customXml", "smartTag", "ins", "moveTo", "del", "moveFrom", "comment", "footnote", "endnote", "body"):
                self.blocks(e, inside, marks, {"ins": "ins", "moveTo": "ins", "del": "del", "moveFrom": "del"}.get(name, state), seen)


def _count(n, kind):
    if not 0 <= n < 4000:
        return str(n)
    if kind in ("lowerLetter", "upperLetter"):
        text = chr(97 + (n - 1) % 26) * ((n - 1) // 26 + 1)
    elif kind in ("lowerRoman", "upperRoman"):
        text = ""
        for value, sign in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
            text, n = text + sign * (n // value), n % value
    else:
        return "%02d" % n if kind == "decimalZero" else str(n)
    return text.upper() if kind.startswith("upper") else text


def _aside(got):
    """The notes on what is struck out or hidden in a text."""
    count = collections.Counter(m for p in got for m in p["marks"])
    return ["%d passage%s %s" % (count[m], "" if count[m] == 1 else "s", words[count[m] > 1]) for m, words in (("struck", ("holds struck-out text", "hold struck-out text")), ("hidden", ("is hidden", "are hidden"))) if count[m]]


def read_docx(path, pictures):
    archive = Archive(path)
    word = Word(archive, pictures)
    word.blocks(_kids(archive.xml("word/document.xml", needed=True), "body"))
    for part, kind in (("footnotes", "footnote"), ("endnotes", "endnote")):
        n = 0
        for note in _kids(archive.xml("word/%s.xml" % part), kind):
            if clean("".join(word._take(note)["text"])):
                n += 1
                word.blocks(note, "%s %d" % (kind, n))
    margins = set()
    for name in sorted(archive.names):
        m = re.match(r"word/(header|footer)\d*\.xml$", name)
        if m:
            got = word._take(archive.xml(name))
            text = clean("".join(got["text"]))
            if text and (m.group(1), text) not in margins:
                margins.add((m.group(1), text))
                word.out.append(passage(m.group(1), "text", text, marks=["margin"]))
    for n, c in enumerate(_kids(archive.xml("word/comments.xml"), "comment"), 1):
        text = clean("".join(word._take(c)["text"]))
        if text:
            word.out.append(passage("comment %d" % n, "comment", text))
    changed = sum("inserted" in p["marks"] or "deleted" in p["marks"] for p in word.out)
    notes = ["%d passage%s tracked changes" % (changed, " holds" if changed == 1 else "s hold")] if changed else []
    remarks = sum(p["kind"] == "comment" for p in word.out)
    notes += ["%d comment%s" % (remarks, "" if remarks == 1 else "s")] if remarks else []
    chunks = word.chunks
    notes += _aside(word.out) + list(dict.fromkeys(word.notes)) + ["%d text%s taken in from another file %s not read: open the file in Word, save it and give it again" % (chunks, "" if chunks == 1 else "s", "is" if chunks == 1 else "are")] * bool(chunks)
    return word.out, [{"name": "", "place": "", "hidden": False, "passages": len(word.out)}], notes, archive.dated(), None


# ---- Excel ----

FORMATS = {0: "General", 1: "0", 2: "0.00", 3: "#,##0", 4: "#,##0.00", 9: "0%", 10: "0.00%", 11: "0.00E+00", 14: "yyyy-mm-dd", 15: "yyyy-mm-dd", 16: "yyyy-mm-dd", 17: "yyyy-mm",
           18: "hh:mm", 19: "hh:mm:ss", 20: "hh:mm", 21: "hh:mm:ss", 22: "yyyy-mm-dd hh:mm", 37: "#,##0", 38: "#,##0", 39: "#,##0.00", 40: "#,##0.00", 45: "mm:ss", 46: "hh:mm:ss", 47: "mm:ss", 49: "@"}


def shown(value, code, start):
    """A number as the sheet shows it, near enough to quote: percent, decimals and thousands as formatted, a date as YYYY-MM-DD."""
    bare = re.sub(r'"[^"]*"|\\.|\[[^\]]*\]|_.|\*.', "", code.split(";")[0])
    if bare.lower() != "general" and re.search(r"[ymdhs]", bare, re.I):
        try:
            when = start + datetime.timedelta(seconds=round(value * 86400))
        except OverflowError:
            return format(value, ".15g")
        day, hour = re.search(r"[yd]", bare, re.I), re.search(r"[hs]", bare, re.I)
        return " ".join([when.strftime("%Y-%m-%d")] * bool(day or not hour) + [when.strftime("%H:%M")] * bool(hour))
    m = re.search(r"[#0?][#0?,]*(?:\.([0#?]+))?", bare)
    if not m or "E" in bare.upper().replace("GENERAL", ""):
        return format(value, ".15g")
    value, sign = (value * 100, "%") if "%" in bare else (value, "")
    least, most = (m.group(1) or "").count("0"), len(m.group(1) or "")
    text = format(value, (",." if "," in m.group(0) else ".") + "%df" % most)
    while most > least and text.endswith("0"):
        text, most = text[:-1], most - 1
    return text.rstrip(".") + sign


def _on(element):
    return element is not None and _attr(element, "val", "1") not in ("0", "false")


def _strings(element, struck=None):
    """The text of a string item or a comment, its reading aids left out; struck: only what is struck out, or only what is not."""
    out = []
    for e in element:
        if _name(e) == "t":
            out.append(e.text or "" if struck is not True else "")
        elif _name(e) == "r" and struck is not None:
            out.append(_strings(e) if _on(_kid(e, "rPr", "strike")) == struck else "")
        elif _name(e) not in ("rPh", "phoneticPr"):
            out.append(_strings(e, struck))
    return "".join(out)


def _column(ref):
    n = 0
    for c in re.match(r"[A-Z]*", ref or "").group(0):
        n = n * 26 + ord(c) - 64
        if n > 16384:
            raise Unreadable(DAMAGED)
    return n - 1


def _away(cols):
    """The columns that are hidden. No two entries name the same one, so all of them together are no more than a sheet has."""
    gone, room = set(), 16384
    for c in cols:
        if _attr(c, "hidden", "0") in ("1", "true"):
            of = range(max(int(_attr(c, "min", "1")), 1) - 1, min(int(_attr(c, "max", "1")), 16384))
            room -= len(of)
            if room < 0:
                raise Unreadable(DAMAGED)
            gone.update(of)
    return gone


def read_xlsx(path, pictures):
    archive = Archive(path)
    book, rels = archive.xml("xl/workbook.xml", needed=True), archive.rels("xl/workbook.xml")
    strings = [(_strings(s, False), _strings(s, True)) for s in _kids(archive.xml("xl/sharedStrings.xml"), "si")]
    styles = archive.xml("xl/styles.xml")
    codes = dict(FORMATS)
    codes.update((int(_attr(f, "numFmtId", "0")), _attr(f, "formatCode", "General")[:255]) for f in _kids(_kid(styles, "numFmts"), "numFmt"))
    formats = [codes.get(int(_attr(x, "numFmtId", "0")), "General") for x in _kids(_kid(styles, "cellXfs"), "xf")]
    fonts = [_on(_kid(f, "strike")) for f in _kids(_kid(styles, "fonts"), "font")]
    worn = [int(_attr(x, "fontId", "0")) < len(fonts) and fonts[int(_attr(x, "fontId", "0"))] for x in _kids(_kid(styles, "cellXfs"), "xf")]
    start = datetime.datetime(1904, 1, 1) if _attr(_kid(book, "workbookPr"), "date1904", "0") in ("1", "true") else datetime.datetime(1899, 12, 30)

    def cell(c):
        """(what a cell shows, what of it is struck out)."""
        style = int(_attr(c, "s", "0"))
        kind, value = _attr(c, "t", "n"), _kid(c, "v")
        text = (value.text or "") if value is not None else ""
        if kind == "inlineStr":
            said = (_strings(_kid(c, "is"), False), _strings(_kid(c, "is"), True)) if _kid(c, "is") is not None else ("", "")
        elif kind == "s":
            said = strings[int(text)] if text.isdigit() and int(text) < len(strings) else ("", "")
        else:
            said = (plain(kind, text, style), "")
        return ("", "".join(said) if said[0] and not said[1] else said[0] + said[1]) if style < len(worn) and worn[style] else said

    def plain(kind, text, style):
        if kind == "b":
            return "TRUE" if text == "1" else "FALSE"
        if kind != "n" or not text:
            return text
        try:
            return shown(float(text), formats[style] if style < len(formats) else "General", start)
        except ValueError:
            return text

    out, units, notes, total = [], [], [], 0
    for n, sheet in enumerate(_kids(_kid(book, "sheets"), "sheet"), 1):
        place, before = "sheet %d" % n, len(out)
        away = _attr(sheet, "state", "visible") != "visible"
        part = rels.get(_attr(sheet, "id"), ("", ""))[1]
        root = archive.xml(part, needed=True)
        rows_away, empty = 0, 0
        gone = _away(_kids(_kid(root, "cols"), "col"))
        used, line = set(), 0
        for r in _kids(_kid(root, "sheetData"), "row"):
            line = int(_attr(r, "r")) if re.fullmatch(r"[1-9][0-9]{0,6}", _attr(r, "r", "")) else line + 1
            cells, at = {"": [], "struck": [], "hidden": []}, 0
            for c in _kids(r, "c"):
                at = max(at, _column(_attr(c, "r"))) if _attr(c, "r") else at
                said, struck = cell(c)
                _spend(len(said) + len(struck))
                empty += _kid(c, "f") is not None and not (_kid(c, "v") is not None and (_kid(c, "v").text or _attr(c, "t") == "str"))  # "str": it gave an empty text
                for mark, text in ((("hidden", (said + " " + struck).strip()),) if at in gone else (("", said), ("struck", struck))):
                    if text.strip():
                        cells[mark] += [""] * (at - len(cells[mark])) + [text]
                        used |= {at} & gone
                at += 1
            total += max(map(len, cells.values()))
            if total > CELLS:
                raise Unreadable(LARGE)
            hidden = _attr(r, "hidden", "0") in ("1", "true")
            got = [one for mark, said in cells.items() for one in [row("%s, row %d" % (place, line), said, ["hidden"] * (hidden or away or mark == "hidden") + ["struck"] * (mark == "struck"))] if one]
            rows_away += hidden and bool(got)
            out += got
        notes += ["%s: %d hidden column%s" % (place, len(used), "" if len(used) == 1 else "s")] * bool(used)
        notes += ["%s: %d formula%s no value: open the file in Excel, save it and give it again" % (place, empty, " holds" if empty == 1 else "s hold")] * bool(empty)
        for kind, name in archive.rels(part).values():
            if kind == "comments":
                for c in _kids(_kid(archive.xml(name), "commentList"), "comment"):
                    text = clean(_strings(c))
                    if text:
                        out.append(passage("%s, cell %s" % (place, _attr(c, "ref", "") if re.fullmatch(r"[A-Z]{1,3}[1-9][0-9]{0,6}", _attr(c, "ref", "")) else "?"), "comment", text))
            elif kind in ("oleObject", "package"):
                notes.append("a file set into this one, on %s, is not read: give it as a file of its own" % place)
            elif kind == "drawing" and name in archive.names:
                images = archive.rels(name)
                notes += ["a chart on %s is not read: look at it in the file" % place] * any(k == "chart" for k, _ in images.values())
                for shape in _outer(archive.xml(name), "sp", "pic"):
                    text = clean(" ".join(e.text or "" for e in shape.iter() if _name(e) == "t"))
                    if text:
                        out.append(passage(place + ", box", "text", text))
                    for blip in (e for e in shape.iter() if _name(e) == "blip"):
                        image = images.get(_attr(blip, "embed"), ("", ""))[1]
                        if image in archive.names:
                            out.append(pictures.passage(place, image, archive.picture(image, pictures)))
        notes += ["%s is hidden" % place] * away + ["%s: %d row%s hidden" % (place, rows_away, " is" if rows_away == 1 else "s are")] * bool(rows_away)
        remarks = sum(p["kind"] == "comment" for p in out[before:])
        notes += ["%s: %d comment%s" % (place, remarks, "" if remarks == 1 else "s")] * bool(remarks)
        units.append({"name": clean(_attr(sheet, "name", "")), "place": place, "hidden": away, "passages": len(out) - before})
    notes += [n for n in _aside(out) if "struck" in n]
    return out, units, notes, archive.dated(), None


# ---- text, tables of text, pictures ----

def _decoded(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace"), []
    try:
        return data.decode("utf-8-sig"), []
    except UnicodeDecodeError:
        runs = re.findall(rb"[\x80-\xff]+", data)
        page = "1251" if sum(len(r) for r in runs if len(r) > 2) > sum(map(len, runs)) / 2 else "1252"  # Cyrillic fills whole words, a Western accent stands alone
        return data.decode("cp" + page, "replace"), ["it is not UTF-8 and was read as Windows-%s: where the letters look wrong, save it as UTF-8 and give it again" % page]


NAMED = r"[A-Z]{1,8}(?:[-._][A-Z]{1,8})*[-._]?\d+(?:[.\-]\d+)*"  # a number of the customer's own: REQ-1, TS-B-07, K1.2
STRONG = re.compile(r"\s*(?:[%s]|o)[\s\u200b\ufeff]+(?=\S)" % BULLET)
WEAK = re.compile(r"\s*(?:[-\u2013\u2014*]|\(?(?:\d{1,3}|[a-z]|[ivx]{1,5})[.)]|\d+(?:\.\d+)+\.?|%s[.:)]?)\s+(?=\S)" % NAMED)
ENDED = re.compile(r"[.;:!?\u2026][\"'\u201d\u2019\u00bb)\]]*$")
EMPHASIS = re.compile(r"(?<![\w*\\])(\*\*|__|\*|_)(?=\S)(.{1,2000}?)(?<=\S)\1(?![\w*])")


def _serial(line):
    """What a number that opens a line counts: (its shape, its numbers), or None."""
    m = WEAK.match(line + " x")
    token = m.group().strip(" \t().:") if m else ""
    if re.fullmatch(r"[a-z]", token):
        return "a", (ord(token),)
    numbers = tuple(int(n) for n in re.findall(r"\d+", token))
    return (re.sub(r"[\d.]+", "0", token), numbers) if numbers else None


def _follows(first, line):
    """Whether a line opens with a later number of the series the open passage began with: lines without a full stop."""
    a, b = _serial(first), _serial(line)
    return bool(a and b) and a[0] == b[0] and b[1] > a[1]


def cut_lines(text, marked):
    """The passages of a text; marked: it is markdown."""
    out, held, gone, fenced = [], [], [], False  # held: [first line, kind, its lines]; gone: what is struck out in them

    def close(n=0):
        if held:
            words = clean(" ".join(held[2]))
            if words:
                out.append(passage("line %d" % held[0], held[1], EMPHASIS.sub(r"\2", words) if marked and not fenced else words))
            n = held[0]
            held.clear()
        out.extend(passage("line %d" % n, "text", clean(words), marks=["struck"]) for words in gone)
        gone.clear()

    for n, line in enumerate(re.split(r"\r\n|\r|\n", text), 1):
        if marked and not fenced and not re.match(r"\s*(```|~~~)", line):
            struck = re.findall(r"~~(?=\S)(.+?)~~", line)
            line = re.sub(r"~~(?=\S)(.+?)~~", "", line)
            for _ in range(3):  # bold within italics within bold
                line = EMPHASIS.sub(r"\2", line)
        else:
            struck = []
        bare = line.strip()
        if marked and re.match(r"(```|~~~)", bare):
            fenced = not fenced
        if not bare and not fenced:
            gone += struck
            close(n)
            continue
        weak = not fenced and WEAK.match(line)
        if weak and held and (ENDED.search(held[2][-1]) or _follows(held[2][0], line) or marked and re.match(r"\s{0,3}1[.)]\s", line)):
            close()
        head = re.match(r"(#{1,6})\s+(.*?)\s*#*$", bare) if marked and not fenced else None
        item = re.match(r"\s*(?:[-*+%s])\s+(.*)$" % BULLET, line) if not fenced else None
        if head:
            close()
            out.append(passage("line %d" % n, "heading", clean(head.group(2)), level=len(head.group(1))))
        elif marked and not fenced and held and held[1] == "text" and re.match(r"(=+|-+)$", bare):
            words, first = clean(" ".join(held[2])), held[0]
            held.clear()
            out.append(passage("line %d" % first, "heading", words, level=1 if bare[0] == "=" else 2))
        elif marked and not fenced and bare.startswith("|"):
            close()
            one = row("line %d" % n, re.split(r"(?<!\\)\|", bare.strip("|"))) if re.search(r"[^\s|:\-]", bare) else None
            out += [one] if one else []
        elif item:
            close()
            held += [n, "item", [item.group(1)]]
        else:
            if not held:
                held += [n, "text", []]
            held[2].append(bare)
        gone += struck
        if gone and not held:
            close(n)
    close()
    return out


def read_text(path, pictures):
    text, notes = _decoded(path)
    out = cut_lines(text, not path.lower().endswith(".txt"))
    return out, [{"name": "", "place": "", "hidden": False, "passages": len(out)}], notes + _aside(out), None, None


def read_csv(path, pictures):
    text, notes = _decoded(path)
    try:
        dialect = csv.Sniffer().sniff(text[:20000], ",;\t|")
    except csv.Error:
        dialect = csv.excel
    try:
        rows = [row("row %d" % n, cells) for n, cells in enumerate(csv.reader(io.StringIO(text, newline=""), dialect), 1)]
    except csv.Error:
        raise Unreadable(DAMAGED)
    out = [r for r in rows if r]
    return out, [{"name": "", "place": "", "hidden": False, "passages": len(out)}], notes, None, None


def read_picture(path, pictures):
    with open(path, "rb") as fh:
        out = [pictures.passage("the picture", path, fh.read())]
    return out, [{"name": "", "place": "", "hidden": False, "passages": 1}], [], None, None


# ---- PDF ----

BOUNDED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bounded.py")
LEAVES = {"P", "H", "H1", "H2", "H3", "H4", "H5", "H6", "Title", "LI", "TR", "TOCI", "Caption", "Note", "FENote", "BlockQuote", "BibEntry", "Index"}
OPENING = "([{<\u201c\u201e\u2018\u00ab\u20ac$\u00a3@#+"


def poppler(program, *args, text=True):
    """What one of poppler's programs prints; it runs under a time cap."""
    with tempfile.TemporaryFile() as err:
        with subprocess.Popen([sys.executable, BOUNDED, "180", program] + list(args), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err) as p:
            got, room = [], PRINTED
            for piece in iter(lambda: p.stdout.read(1 << 16), b""):
                got.append(piece)
                room -= len(piece)
                if room < 0:
                    p.terminate()
                    raise Unreadable(LARGE)
        err.seek(0)
        said = err.read(1 << 20).decode("utf-8", "replace")
    if p.returncode:
        raise Unreadable("reading it takes more than three minutes" if p.returncode == 124 else LOCKED if "password" in said.lower() else "it holds no page" if "page count 0" in said else DAMAGED)
    if re.search(r"Missing language pack|CMap file for", said):  # it goes on without that text, and ends as if nothing were wrong
        raise Unreadable("it holds Chinese, Japanese or Korean text that cannot be read without poppler-data, which is not on this computer: %s. Then give it again" % _install(True))
    return b"".join(got).decode("utf-8", "replace") if text else b"".join(got)


def _install(data=False):
    """How to get poppler-utils, or the tables of codes it needs for Chinese, Japanese and Korean, onto this computer."""
    if os.path.isdir(CONTAINER):
        return "turn poppler-utils=ON in this project's sandbox.conf on your own computer, run ./build.sh there and start a new container (where sandbox.conf has no such line, update ai-containers and run its ./sync-to-projects.sh first)"
    for program, words, tables in (("apt-get", "sudo apt-get install poppler-utils", "sudo apt-get install poppler-data"), ("dnf", "sudo dnf install poppler-utils", "sudo dnf install poppler-data"),
                                   ("pacman", "sudo pacman -S poppler", "sudo pacman -S poppler-data"), ("zypper", "sudo zypper install poppler-tools", "sudo zypper install poppler-data"),
                                   ("apk", "sudo apk add poppler-utils", "sudo apk add poppler-data"), ("brew", "brew install poppler", "brew reinstall poppler")):
        if shutil.which(program):
            return tables if data else words
    return "install poppler-data" if data else "install poppler-utils"


PAGE = r"(?:pages?|pag(?:ina|e)?|p[\u00e1]g(?:ina)?|pg|pp?|seite|s|sivu|sid[ae]|str(?:ana|ona)?|\u0441\u0442\u0440(?:\u0430\u043d\u0438\u0446\u0430)?|\u0441\u0442\u043e\u0440(?:\u0456\u043d\u043a\u0430)?|lpp|lk|psl|oldal|sayfa)\b\.?"


def _keys(line, page):
    """What a running line has in common on every page: itself, or itself with the page's own number in it. A sentence is none,
    nor is a line that opens as an item does, nor a number that is part of a name: a requirement can stand at every page's edge."""
    keys = []
    for m in re.finditer(r"(?<![^\s|/(\[\u2013\u2014-])[1-9]\d*(?![^\s|/)\]\u2013\u2014.,-])", line):
        before, after = line[:m.start()], line[m.end():]
        bare = re.sub(r"(?i)\b%s|\b(?:of|von|de|di|af|av|z|no|iz|\u0438\u0437|\u0437)\b|[\W\d_]+" % PAGE, "", before + after) == ""
        if bare or re.search(r"(?i)(?:\b%s|\|)\s*$" % PAGE, before) or not before and re.match(r"\s*\|", after):
            keys.append("%s\0%d%s" % (before, int(m.group()) - page, after))
    sentence = ENDED.search(line) and len(line.split()) > 2 and sum(c.isalpha() and not c.isupper() for c in line.split()[-1]) > 1  # it ends in a word, not in initials
    return keys if sentence or STRONG.match(line) or re.match(r"[-*\u2013\u2014]\s*[^\W\d]", line) else [line] + keys


def _edges(lines):
    full = [i for i, line in enumerate(lines) if line.strip()]
    return list(dict.fromkeys(full[:3] + full[:-4:-1]))


def _running(pages):
    """What stands at the top or the bottom of at least three pages and of every second one: {key: its first text}."""
    seen, first = collections.defaultdict(set), {}
    for n, lines in enumerate(pages):
        for i in _edges(lines):
            for key in _keys(clean(lines[i]), n):
                seen[key].add(n)
                first.setdefault(key, clean(lines[i]))
    return {k: first[k] for k, at in seen.items() if len(at) >= max(3, len(pages) / 2)}


@functools.lru_cache(maxsize=None)
def _letters_of(cluster):
    return letters(cluster)


def _syllable(a, b):
    """Whether a hyphen between these two characters, at a line's end, can be one that only splits a word."""
    return a.isalpha() and b.isalpha() and a.islower() and b.islower()


def _hyphens(pages, laid):
    """pdftotext takes out a hyphen that ends a line. The pages with it put back where it belongs to the word: beside a capital
    or a digit, and where the file holds the word with it elsewhere; laid: the pages as laid out, which keep it."""
    word = r"[^\W_]+(?:-[^\W_]+)*-?"
    known = {w for lines in laid for line in lines for w in re.findall(word, line) if "-" in w[1:-1]}
    out = []
    for lines, plain in zip(laid, pages):
        there = {w for line in lines for w in re.findall(word, line)}
        torn = sorted({w[:-1] for line in lines for _, chunk in _chunks(line) for w in re.findall(word + "$", chunk) if w.endswith("-")}, key=len, reverse=True)

        def mend(w):
            for b in torn:
                rest = w[len(b):]
                if w.startswith(b) and rest:
                    rest = rest if rest in there or rest + "-" in there and rest not in torn else mend(rest)
                    if rest:
                        return b + ("" if _syllable(b[-1], rest[0]) and b + "-" + rest not in known else "-") + rest
            return None

        out.append([re.sub(word, lambda m: m.group(0) if m.group(0) in there else mend(m.group(0)) or m.group(0), line) for line in plain] if torn else plain)
    return out + pages[len(out):]


class Words:
    """The words of a PDF as pdftotext gives them, one text with each of its letters numbered, and which of them are taken."""

    def __init__(self, pages):
        self.text, self.first, found, self.at, self.end = "\f".join("\n".join(p) for p in pages), [], [], [], []
        i = 0
        self.first.append(0)
        while i < len(self.text):
            j = i + 1
            while j < len(self.text) and unicodedata.combining(self.text[j]):
                j += 1
            if self.text[i] == "\f":
                self.first.append(len(found))
            for c in _letters_of(self.text[i:j]):
                found.append(c)
                self.at.append(i)
                self.end.append(j)
            i = j
        self.rest = "".join(found)
        self.first += [len(found)] * 2
        self.count = len(pages)

    def page(self, i):
        return min(bisect.bisect_right(self.first, i, 0, self.count) - 1, self.count - 1)

    def _open(self, i):
        return i == 0 or self.at[i] != self.at[i - 1] and not _letters_of(self.text[self.at[i] - 1])

    def _shut(self, i):
        return i == len(self.at) or self.end[i - 1] != self.end[i] and not _letters_of(self.text[self.end[i - 1]])

    def _find(self, want, low, high):
        i = self.rest.find(want, low, high)
        while i >= 0 and not (self._open(i) and self._shut(i + len(want))):
            i = self.rest.find(want, i + 1, high)
        return i

    def _mark(self, i, j):
        self.rest = self.rest[:i] + "\0" * (j - i) + self.rest[j:]

    def anchors(self, keys):
        """The first and the last page each of these texts can stand on, by those of them that stand there only once."""
        once = []
        for n, key in enumerate(keys):
            i = self.rest.find(key) if len(key) >= 6 else -1
            if i >= 0 and self.rest.find(key, i + 1) < 0:
                once.append((n, self.page(i)))
        tails, links, back = [], [], {}  # the longest run of them whose pages never go back
        for n, page in once:
            at = bisect.bisect_right(tails, page)
            tails[at:at + 1], links[at:at + 1] = [page], [n]
            back[n] = (links[at - 1] if at else None, page)
        sure, n = {}, links[-1] if links else None
        while n is not None:
            sure[n] = back[n][1]
            n = back[n][0]
        low, high = [0] * len(keys), [self.count - 1] * len(keys)
        for n in range(len(keys)):
            low[n] = sure.get(n, low[n - 1] if n else 0)
        for n in reversed(range(len(keys))):
            high[n] = sure.get(n, high[n + 1] if n + 1 < len(keys) else self.count - 1)
        return list(zip(low, high))

    def stands(self, want, page, last):
        """The page, of these, on which these letters or the first half of them begin, or None."""
        spots = [self.rest.find(w, self.first[page], self.first[min(last + 2, self.count)]) for w in (want, want[:max(8, len(want) // 2)])]
        spot = next((i for i in spots if 0 <= i < self.first[last + 1]), None)
        return self.page(spot) if spot is not None else None

    def take(self, want, page, last):
        """The stretches [from, to) that hold these letters, beginning on these pages, marked as taken; None where they are not there."""
        low, near, high = self.first[page], self.first[min(page + 2, self.count)], self.first[min(last + 2, self.count)]
        i = self._find(want, low, near)
        if i < 0 and len(want) >= 12:
            i = self._find(want, near, high)
        begin = self.first[last + 1]  # it begins before this letter
        if 0 <= i < begin:
            self._mark(i, i + len(want))
            return [(i, i + len(want))]
        before, out = self.rest, []
        while want:
            n, m = 0, len(want)
            while n < m:  # the longest beginning that stands there
                half = (n + m + 1) // 2
                n, m = (half, m) if self.rest.find(want[:half], low, near) >= 0 else (n, half - 1)
            spot = next(((i, i + k) for k in range(n, 0, -1) for i in [self._find(want[:k], out[-1][1] if out else low, near)] if 0 <= i and (out or i < begin)), None)
            spot = spot or next(((i, i + k) for k in range(n, 0, -1) for i in [self._find(want[:k], low, near)] if 0 <= i and (out or i < begin)), None)
            if spot is None:
                break
            out.append(spot)
            self._mark(*spot)
            want = want[spot[1] - spot[0]:]
        here = sum(j - i for i, j in out if i < begin)
        if want or len(out) > 2 + sum(j - i for i, j in out) // 5 or here < 8 and out[-1][0] >= begin:  # a few letters here and the rest on the next page are two texts
            self.rest = before
            return None
        return out

    def apart(self, i):
        """Whether something new begins with this letter: after a blank line, the end of a page, or a sentence that ends its line."""
        return i == 0 or i == len(self.at) or bool(re.search(r"\n[ \t]*\n|\f|[.;:!?\u2026]\S*[ \t]*\n", self.text[self.end[i - 1]:self.at[i]]))

    def fill(self, cells):
        """Gives a short run of words that nothing took to the cell it stands in, or beside on the same line; a cell is a list of stretches."""
        starts, ends = {}, {}
        for cell in cells:
            for n, (i, j) in enumerate(cell):
                starts[i], ends[j] = (cell, n), (cell, n)
        for page in range(self.count):
            for a, b in self.free(page):
                cuts = [a] + [i for i in range(a + 1, b) if self.apart(i)] + [b]
                for i, j in zip(cuts, cuts[1:]):
                    before, after = ends.get(i) if not self.apart(i) else None, starts.get(j) if not self.apart(j) else None
                    if not (before and after and before[0] is after[0]):
                        before = before if before and ("\n" not in self.text[self.end[i - 1]:self.at[i]] or self.text[self.at[i]].islower()) else None
                        after = after if after and not before and "\n" not in self.text[self.end[j - 1]:self.at[j]] else None
                    if j - i > 60 or not before and not after:
                        continue
                    cell, n = before or after
                    cell[n] = (cell[n][0], j) if before else (i, cell[n][1])
                    self._mark(i, j)
        for cell in cells:
            k = 1
            while k < len(cell):
                if cell[k - 1][1] == cell[k][0]:
                    cell[k - 1:k + 1] = [(cell[k - 1][0], cell[k][1])]
                else:
                    k += 1

    def free(self, page):
        """The stretches of a page that nothing took."""
        low = self.first[page]
        return [(low + m.start(), low + m.end()) for m in re.finditer(r"[^\0]+", self.rest[low:self.first[page + 1]])]

    def say(self, i, j):
        """The words of a stretch as they stand, with the marks that belong to them."""
        t, start, end = self.text, self.at[i], self.end[j - 1]
        e = end
        while e < len(t) and t[e] not in "\n\f" and not _letters_of(t[e]):
            e += 1
        run = t[end:e]
        if e < len(t) and t[e] not in "\n\f":  # other words follow on the line
            run = re.match(r"[^\s%s]*(?:\s+[^\s%s]+(?=\s))*" % (re.escape(OPENING), re.escape(OPENING)), run).group(0)
        s = start
        while s > 0 and t[s - 1] not in "\n\f" and not _letters_of(t[s - 1]):
            s -= 1
        lead = t[s:start]
        if s > 0 and t[s - 1] not in "\n\f":
            lead = re.search(r"[%s]*$" % re.escape(OPENING), lead).group(0)
        return lead + t[start:end] + run


def _flat(node):
    return "".join(k if isinstance(k, str) else _flat(k) for k in node[1])


def _holds(node):
    return any(not isinstance(k, str) and (k[0] in LEAVES or _holds(k)) for k in node[1])


def _pieces(node, out):
    """The passages of a structure element, in its order: (kind, level, [the text of each cell])."""
    name, kids = node
    if name == "TR":
        out.append(("row", None, [_flat(k) for k in kids if not isinstance(k, str)]))
    elif name == "LI":
        inner, own = [], []

        def part(n):
            for k in n[1]:
                if isinstance(k, str):
                    own.append(k)
                elif k[0] in ("L", "Table"):
                    inner.append(k)
                else:
                    part(k)

        part(node)
        out.append(("item", None, ["".join(own)]))
        for k in inner:
            _pieces(k, out)
    elif _holds(node):
        run = []
        for k in kids + [("", [])]:
            if isinstance(k, str) or k[0] and k[0] not in LEAVES and not _holds(k):
                run.append(k if isinstance(k, str) else _flat(k))
                continue
            if "".join(run).strip():
                out.append(("text", None, ["".join(run)]))
            run = []
            if k[0]:
                _pieces(k, out)
    else:
        level = 1 if name in ("H", "Title") else int(name[1]) if re.match(r"H\d$", name) else None
        out.append(("heading" if level else "text", level, [_flat(node)]))


def _structure(path):
    """What the PDF says of itself: its headings, paragraphs, items and rows, or nothing."""
    try:
        printed = poppler("pdfinfo", "-struct-text", "-enc", "UTF-8", path)
    except Unreadable:
        return []
    root = ("", [])
    stack = [(-1, root)]
    for line in printed.split("\n"):
        deep = len(line) - len(line.lstrip(" "))
        words, element = re.match(r' *"(.*)"$', line), re.match(r" *([A-Z][A-Za-z0-9]*)(?:[ :].*)?$", line)
        if words or element:
            while stack[-1][0] >= deep:
                stack.pop()
            if words:
                stack[-1][1][1].append(words.group(1))
            else:
                node = (element.group(1), [])
                stack[-1][1][1].append(node)
                stack.append((deep, node))
    out = []
    _pieces(root, out)
    return [p for p in out if any(letters(c) for c in p[2])]


def _bare(text, item):
    """The text without the bullet in front of it."""
    m = STRONG.match(text) or item and re.match(r"[-\u2013\u2014*]\s+", text)
    return text[m.end():] if m else text


def _cut(lines):
    """A page's text in pieces: (kind, text), cut at blank lines, bullets and numbers."""
    out, held, kind, last = [], [], "text", ""
    widest = max([len(line.strip()) for line in lines] or [0])

    def close():
        if letters(" ".join(held)):
            out.append((kind, clean(" ".join(held))))
        held.clear()

    for line in lines:
        if line.strip() and not line.strip(BULLET + " \t\u200b\ufeff"):
            continue  # a bullet that lost its text
        if not line.strip():
            close()
            kind, last = "text", ""
            continue
        strong, weak = STRONG.match(line), WEAK.match(line) or re.fullmatch(r"\s*%s[.:)]?\s*" % NAMED, line)
        short = bool(last) and len(last) < .75 * widest  # the line before ends a paragraph, not only a line
        capital = next((c for c in line if c.isalnum()), "").isupper()
        alone = len(held) == 1 and re.fullmatch(NAMED, last.strip(" .:)"))  # a number on a line of its own belongs to what follows
        if strong or weak and (short or not last or ENDED.search(last) or held and _follows(held[0], line)) or short and capital and not alone:
            close()
            dash = strong or weak and line.strip()[0] in "-\u2013\u2014*"
            kind = "item" if dash else "text"
            held.append(line[(strong or weak).end():] if dash else line)
        else:
            held.append(line)
        last = line.strip()
    close()
    return out


def _chunks(line):
    return [(m.start(), m.group()) for m in re.finditer(r"\S+(?: \S+)*", line)]


def _tables(lines, named=False):
    """The lines of a page laid out as it looks that seem to belong to a table: {line: the columns' starts}. A number of the
    customer's own with its text beside it makes one only where named is true."""
    rows = {}
    for n, line in enumerate(lines):
        cells = _chunks(line)
        if len(cells) > 1 and not re.search(r"\.{4,}", line) and not (len(cells) == 2 and (STRONG.match(line) or WEAK.match(cells[0][1] + " x") and not (named and re.fullmatch(NAMED, cells[0][1].strip(" .:)"))))):
            rows[n] = cells
    out, order, n = {}, sorted(rows), 0
    near = lambda a, b: any(abs(x - y) <= 2 for x, _ in a[1:] for y, _ in b[1:])
    while n < len(order):
        block = [order[n]]
        while n + 1 < len(order) and near(rows[order[n]], rows[order[n + 1]]) and all(len(_chunks(x)) < 2 for x in lines[order[n] + 1:order[n + 1]]) and order[n + 1] - order[n] <= 12:
            n += 1
            block.append(order[n])
        n += 1
        prose = len(block) >= 8 and all(len(rows[b]) == 2 for b in block) and all(sum(len(rows[b][c][1]) for b in block) >= 25 * len(block) for c in (0, 1))
        if len(block) < 2 or prose:
            continue
        starts = []
        for x in sorted(x for b in block for x, _ in rows[b]):
            if not starts or x - starts[-1] > 2:
                starts.append(x)
        last = block[-1]
        while last + 1 < len(lines) and lines[last + 1].strip() and _chunks(lines[last + 1])[0][0] > starts[0] + 2:
            last += 1
        out.update((i, starts) for i in range(block[0], last + 1))
    return out


def _guessed(lines, place, named=False):
    """The passages of a page that holds a table nobody marked as one: its rows as they seem to be, the rest cut as usual."""
    tables, out, held, cells = _tables(lines, named), [], [], None

    def close():
        nonlocal cells
        if cells:
            one = row(place, cells, ["table-guess"])
            out.extend([one] if one else [])
        cells = None
        out.extend(passage(place, kind, text) for kind, text in _cut(held))
        held.clear()

    for n, line in enumerate(lines):
        if n not in tables:
            if cells:
                close()
            held.append(line)
        elif line.strip():
            starts, found = tables[n], _chunks(line)
            if held or not cells or found[0][0] <= starts[0] + 2:
                close()
                cells = [""] * len(starts)
            for x, words in found:
                at = max(i for i, s in enumerate(starts) if s <= x + 2 or i == 0)
                cells[at] = (cells[at] + " " + words).strip()
    close()
    return out


def _glue(a, b):
    """Two pieces of one text, a word that a line's end split put together."""
    if not a or not b or not re.search(r"\w-$", a):
        return a + " " * bool(a and b) + b
    return a[:-1] + b if _syllable(a[-2], b[0]) else a + b if b[0].isalnum() else a + " " + b


def _join(got):
    """Puts a sentence together again that a blank line or the end of a page tore apart; got: [(page, joinable, passage)]."""
    out = []
    for page, open_, p in got:
        before = out[-1] if out else None
        if before and open_ and before[1] and p["kind"] == "text" and before[2]["kind"] in ("text", "item") and p["text"][0].islower() and not ENDED.search(before[2]["text"]):
            out[-1] = (before[0], True, passage(before[2]["place"], before[2]["kind"], _glue(before[2]["text"], p["text"])))
        else:
            out.append((page, open_, p))
    return out


def _stored(path, sizes, counts, pictures):
    """The pictures of a PDF and its pages without words: ([(page, passage)], the notes)."""
    by_page, pages_of, out, notes, aside = collections.defaultdict(list), collections.defaultdict(set), [], [], 0
    saved = []
    for line in poppler("pdfimages", "-list", path).split("\n")[2:]:
        f = line.split()
        if len(f) >= 12 and f[0].isdigit():
            page = int(f[0]) - 1
            try:
                wide, high = int(f[3]) / float(f[-4]), int(f[4]) / float(f[-3])
            except (ValueError, ZeroDivisionError):
                wide = high = 0
            name = " ".join(f[10:-4])
            by_page[page].append((f[2] == "image", wide, high, name))
            pages_of[name].add(page)
    for page, (width, height) in enumerate(sizes):
        found, wanted = by_page.get(page, []), []
        whole = any(real and wide * high * 5184 >= .6 * width * height for real, wide, high, _ in found) and counts[page] < 200
        if not counts[page] and not whole:
            if len(set(poppler("pdftoppm", "-r", "20", "-gray", "-f", str(page + 1), "-l", str(page + 1), path, text=False).split(b"\n", 3)[-1])) < 2:
                notes.append("p. %d is blank" % (page + 1))
                continue
            whole = not any(real for real, *_ in found)
        if whole:
            out.append((page, passage("p. %d" % (page + 1), "picture", "", marks=["no-text"])))
            continue
        for n, (real, wide, high, name) in enumerate(found):
            if real and len(pages_of[name]) < max(3, len(sizes) / 2) and min(wide, high) >= .4 and wide * high >= .5:
                wanted.append(n)
            else:
                aside += real
        if wanted:
            saved.append((page, wanted))

    def save(job):
        page, wanted = job
        with tempfile.TemporaryDirectory() as tmp:
            poppler("pdfimages", "-png", "-j", "-f", str(page + 1), "-l", str(page + 1), path, os.path.join(tmp, "i"))
            files = {int(re.search(r"(\d+)\.", f).group(1)): os.path.join(tmp, f) for f in os.listdir(tmp)}
            got = []
            for n in wanted:
                with open(files[n], "rb") as fh:
                    got.append((files[n], fh.read() if pictures.takes(os.path.getsize(files[n])) else None))
            return page, got

    with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        for page, got in pool.map(save, saved):
            out += [(page, pictures.passage("p. %d, picture %d" % (page + 1, k), name, data)) for k, (name, data) in enumerate(got, 1)]
    if aside:
        notes.append("%d picture%s small or on most pages left aside" % (aside, "" if aside == 1 else "s"))
    return out, notes


def _remarked(path):
    """Whether somebody wrote comments into the PDF, which poppler does not print."""
    if os.path.getsize(path) > 200 << 20:
        return False
    with open(path, "rb") as fh:
        data = fh.read()
    remark = re.compile(rb"/Subtype\s{0,9}/(?:Text|FreeText|Highlight|Underline|StrikeOut|Squiggly|Caret|Ink)\b")
    if remark.search(data):
        return True
    room = UNPACKED
    for m in re.finditer(rb"/ObjStm\b[^>]{0,300}>>\s{0,9}stream\r?\n", data):
        try:
            part = zlib.decompressobj().decompress(data[m.end():m.end() + (1 << 22)], 1 << 24)
        except zlib.error:
            continue
        room -= len(part)
        if room < 0 or remark.search(part):
            return room >= 0
    return False


def _pages(text):
    return [p.split("\n") for p in text.split("\f")[:-1]]


def read_pdf(path, pictures):
    info = poppler("pdfinfo", "-isodates", "-f", "1", "-l", "100000", path)
    sizes = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r"^Page +\d+ size: +([\d.]+) x ([\d.]+)", info, re.M)]
    if len(sizes) > PAGES:
        raise Unreadable(LARGE)
    when = dict(re.findall(r"^(ModDate|CreationDate): +(\d{4}-\d\d-\d\d)", info, re.M))
    pages = _pages(poppler("pdftotext", "-enc", "UTF-8", path, "-"))
    if not pages:
        raise Unreadable("it holds no page")
    laid = _pages(poppler("pdftotext", "-layout", "-enc", "UTF-8", path, "-"))
    pages = _hyphens(pages, laid)
    running, taken_out = _running(pages), []

    def body(lines, page):
        full, out = [i for i, line in enumerate(lines) if line.strip()], list(lines)
        for edge in (full[:3], full[:-4:-1]):
            for i in edge:  # from the page's edge inwards, as far as every line is a running one
                for x, chunk in reversed(_chunks(out[i])):
                    key = next((k for k in _keys(clean(chunk), page) if k in running), None)
                    if key is not None:
                        taken_out.append(key)
                        out[i] = out[i][:x] + " " * len(chunk) + out[i][x + len(chunk):]
                if out[i].strip():
                    break
        return out

    words = Words([body(lines, n) for n, lines in enumerate(pages)])
    margins = list(dict.fromkeys(taken_out))
    pieces, found, page = _structure(path), [], 0
    for (kind, level, cells), (low, high) in zip(pieces, words.anchors([max(map(letters, p[2]), key=len) for p in pieces])):
        page = min(max(page, low), high)
        here = words.stands(max(map(letters, cells), key=len), page, high) if len(cells) > 1 else None  # the longest cell says on which page a row begins
        spots = [letters(c) and (here is not None and words.take(letters(c), here, here) or words.take(letters(c), page, high)) or [] for c in cells]
        if not any(spots):
            continue
        page = words.page(next(s[0][0] for s in spots if s))
        found.append((kind, level, [s or [] for s in spots]))
    words.fill([cell for _, _, spots in found for cell in spots if cell])
    size = [words.first[n + 1] - words.first[n] for n in range(words.count)]
    whole = [size[n] and words.rest.count("\0", words.first[n], words.first[n + 1]) >= .97 * size[n] for n in range(words.count)]
    by_page = collections.defaultdict(list)
    for kind, level, spots in found:
        spots = [[s for s in cell if whole[words.page(s[0])]] for cell in spots]
        first = next((cell[0][0] for cell in spots if cell), None)
        if first is not None:
            by_page[words.page(first)].append((first, kind, level, spots))
    got = []
    for n in range(words.count):
        place = "p. %d" % (n + 1)
        if whole[n]:
            mine = by_page[n]
            for i, j in words.free(n):
                after = max([k + 1 for k, m in enumerate(mine) if m[0] < i] or [0])
                mine.insert(after, (i, "text", None, [[(i, j)]]))
            for _, kind, level, spots in mine:
                said = [functools.reduce(_glue, (clean(words.say(*s)) for s in cell), "") for cell in spots]
                one = row(place, said) if kind == "row" else passage(place, kind, _bare(said[0], kind == "item"), level=level)
                got += [(n, False, one)] if one else []
            continue
        start = words.at[words.first[n]] if size[n] else 0
        text = words.text.split("\f")[n].split("\n") if start or size[n] else []
        if size[n]:
            shown_ = body(laid[n], n) if n < len(laid) else []
            if _tables(shown_):
                got += [(n, False, p) for p in _guessed(shown_, place)]
                continue
            if any(re.fullmatch(NAMED, words_.strip(" .:)")) for _, words_ in _cut(text)) and _tables(shown_, True):  # the numbers came apart from their texts
                got += [(n, False, p) for p in _guessed(shown_, place, True)]
                continue
        got += [(n, True, passage(place, kind, words_)) for kind, words_ in _cut(text)]
    got = [(n, p) for n, _, p in _join(got)]
    stored, notes = _stored(path, sizes, size, pictures)
    out = [p for _, _, p in sorted([(n, 0, p) for n, p in got] + [(n, 1, p) for n, p in stored], key=lambda x: x[:2])]
    out += [passage("every page", "text", running[k], marks=["margin"]) for k in margins]
    notes += ["it holds comments or marks somebody added, which are not read: look at them in the file"] if _remarked(path) else []
    return out, [{"name": "", "place": "p. 1 to %d" % words.count, "hidden": False, "passages": len(out)}], notes, when.get("ModDate", when.get("CreationDate")), words.count


READERS = dict([(e, read_docx) for e in WORD] + [(e, read_xlsx) for e in EXCEL] + [(e, read_text) for e in TEXT] + [(e, read_picture) for e in PICTURES] + [(".csv", read_csv), (".pdf", read_pdf)])


# ---- read ----

def _expand(path):
    """The files a path stands for: itself, or those of a folder and of the folders in it, by name; no link is followed."""
    if os.path.islink(path) or not os.path.isdir(path):
        return [path]
    names = sorted(n for n in os.listdir(path) if not n.startswith((".", "~$")) and n not in ("Thumbs.db", "desktop.ini"))
    full = [os.path.join(path, n) for n in names]
    return [p for p in full if os.path.islink(p) or not os.path.isdir(p)] + [f for p in full if os.path.isdir(p) and not os.path.islink(p) for f in _expand(p)]


def _names(paths):
    """The shortest end of each path that no other ends in."""
    parts = [[re.sub(r"[^\S ]|[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]", "?", x) for x in p.split(os.sep)] for p in paths]
    out = []
    for i, mine in enumerate(parts):
        n = 1
        while n < len(mine) and any(j != i and other[-n:] == mine[-n:] for j, other in enumerate(parts)):
            n += 1
        out.append("/".join(mine[-n:]))
    return out


def _digest(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _one(path, name):
    """(the file's entry, its passages, its pictures)."""
    ext = os.path.splitext(name)[1].lower()
    entry = {"id": "", "name": name, "format": ext[1:], "sha256": None, "bytes": None, "dated": None, "pages": None, "status": "not-read", "why": "", "notes": [], "units": []}
    pictures, HELD.room = Pictures(), ROOM
    try:
        if os.path.islink(path):
            raise Unreadable("it is a link: give the file it points to")
        if "?" in name and "?" not in os.path.basename(path):
            raise Unreadable("its name holds a character that cannot be printed: rename it")
        if not os.path.isfile(path):
            raise Unreadable("it is no file")
        entry.update(sha256=_digest(path), bytes=os.path.getsize(path))
        if ext not in READERS:
            raise Unreadable("unpack it and give the files" if ext in (".zip", ".7z", ".rar") else "save it as %s" % SAVE_AS.get(ext, "a PDF"))
        got, units, notes, dated, pages = READERS[ext](path, pictures)
        entry.update(status="read", units=units, notes=notes + pictures.notes, dated=dated, pages=pages)
        return entry, got, pictures
    except Unreadable as e:
        entry["why"] = str(e)
    except OSError as e:
        entry["why"] = "it cannot be opened: %s" % (e.strerror or type(e).__name__)
    except Exception:  # whatever a damaged file does to a reader, the others are read
        entry["why"] = DAMAGED
    finally:
        HELD.room = None
    return entry, [], Pictures()


def _store(out, data, name="sources.json"):
    """A file of this program's, written whole and then put in place."""
    tmp = os.path.join(out, ".%s.tmp" % name)
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, os.path.join(out, name))


def number(entry, got):
    """Gives a file's passages their ids and the heading each stands under."""
    heads = []
    for n, p in enumerate(got, 1):
        p["id"] = "%s-%04d" % (entry["id"], n)
        if p["kind"] == "heading":
            heads = [h for h in heads if h[0] < p["level"]]
        p["under"] = heads[-1][1] if heads and "margin" not in p["marks"] and p["kind"] != "comment" else None
        if p["kind"] == "heading":
            heads.append((p["level"], p["id"]))


def read(out, listing):
    with open(listing, "rb") as fh:
        given = [os.path.abspath(os.fsdecode(p)) for p in fh.read().split(b"\0") if p]
    faults = ["no such file or folder: %s" % _names([p])[0] for p in given if not os.path.lexists(p)]
    paths = list(dict.fromkeys(f for p in given for f in _expand(p))) if not faults else []
    if faults or not paths:
        raise Stop(3, *(faults or ["the list names no file"]))
    if any(p.lower().endswith(".pdf") for p in paths) and not all(shutil.which(p) for p in POPPLER):
        raise Stop(5, "a PDF is among the files, and the programs that read one, poppler-utils, are not installed: %s" % _install())
    before = load(out) if os.path.isfile(os.path.join(out, "sources.json")) else {"last": 0, "files": [], "passages": []}
    last, called = before["last"], _names(paths)
    names = {f["name"]: f["id"] for f in before["files"]}
    data, where, seen = {"version": 1, "last": 0, "files": [], "passages": []}, {}, set()
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)

    def digest(path):
        try:
            return _digest(path) if before["files"] and os.path.isfile(path) and not os.path.islink(path) else None
        except OSError:
            return None

    with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        digests, twins = list(pool.map(digest, paths)), {}
        for by_name in (True, False):  # the same bytes under the same name first: two files can hold the same
            for n, name in enumerate(called):
                twin = next((f for f in before["files"] if n not in twins and digests[n] and f["sha256"] == digests[n] and f["id"] not in {t["id"] for t in twins.values()}
                             and (f["name"] == name if by_name else os.path.splitext(name)[1].lower() == "." + f["format"])), None)
                twins.update({n: twin} if twin else {})
        todo = [n for n in range(len(paths)) if n not in twins or twins[n]["status"] != "read"]
        fresh = dict(zip(todo, pool.map(lambda n: _one(paths[n], called[n]), todo)))
        for n in todo:  # one that cannot even be opened has no bytes to compare
            twin = next((f for f in before["files"] if n not in twins and not f["sha256"] and not fresh[n][0]["sha256"] and (f["name"], f["why"]) == (called[n], fresh[n][0]["why"])), None)
            twins.update({n: twin} if twin else {})
    for n, (path, name) in enumerate(zip(paths, called)):
        twin = twins.get(n)
        if twin and (n not in fresh or fresh[n][0]["status"] != "read"):
            entry = dict({k: v for k, v in twin.items() if k != "before"}, name=name, was="same")
            got = [p for p in before["passages"] if p["id"].split("-")[0] == twin["id"]]
        else:
            entry, got, pictures = fresh[n]
            last += 1
            other = name in names and names[name] not in {t["id"] for t in twins.values()} - ({twin["id"]} if twin else set())
            entry.update(dict({"before": names[name]} if other else {}, id="S%d" % last, was="changed" if other else "new"))
            number(entry, got)
            for p in got:
                if id(p) in pictures.bytes:
                    ext, content = pictures.bytes[id(p)]
                    p["picture"] = p["id"] + ext
                    with open(os.path.join(out, "pictures", p["picture"]), "wb") as fh:
                        fh.write(content)
        seen.add(entry["id"])
        where[entry["id"]] = path
        data["files"].append(entry)
        data["passages"] += got
    data["last"], data["became"] = last, {k: v for k, v in before.get("became", {}).items() if k.split("-")[0] in seen}
    _store(out, where, "paths.json")
    _store(out, [{k: f[k] for k in ("id", "name", "format", "dated", "pages", "status", "why", "notes", "units")} for f in data["files"]], "files.json")  # what an agent is handed: the same on every read
    _store(out, data)
    now = {f["name"] for f in data["files"]}
    return {"files": data["files"], "passages": len(data["passages"]), "gone": [f["name"] for f in before["files"] if f["id"] not in seen and f["name"] not in now]}


# ---- show ----

def load(folder):
    try:
        with open(os.path.join(folder, "sources.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        if data["version"] != 1:
            raise ValueError
        return data
    except (OSError, ValueError, KeyError, TypeError):
        raise Stop(2, "sources.json is missing or is not this program's: read the files again")


def show(folder, wanted, first, last):
    data = load(folder)
    entry = next((f for f in data["files"] if f["id"] == wanted), None)
    if entry is None:
        raise Stop(3, "there is no file %s: %s" % (clean(wanted), ", ".join(f["id"] for f in data["files"])))
    mine = [p for p in data["passages"] if p["id"].split("-")[0] == wanted]
    places, became = {p["id"]: n for n, p in enumerate(mine, 1)}, data.get("became", {})

    def at(given, end, none):
        if not given:
            return none
        given = given if given in places else became.get(given, [given])[-end]
        if not given.isdigit() and given not in places:
            raise Stop(3, "there is no passage %s in %s" % (clean(given), wanted))
        return places.get(given) or int(given)

    first, last = max(1, at(first, 0, 1)), min(len(mine), at(last, 1, len(mine)))
    out = ["%s %s: passages %d to %d of %d" % (wanted, entry["name"], first, last, len(mine))]
    for p in mine[first - 1:last]:
        kind = "heading %d" % p["level"] if p["kind"] == "heading" else p["kind"]
        out += ["", ", ".join(["%s %s" % (p["id"], p["place"]), kind] + ["numbered %s" % p["label"]] * bool(p["label"]) + ["under %s" % p["under"]] * bool(p["under"]) + p["marks"])]
        for n, words in enumerate(p["cells"] if p["cells"] else [p["text"]]):
            if p["cells"] and words:
                out.append("  cell %d" % n)
            out += ["%s%d %s" % ("    " if p["cells"] else "  ", i, s) for i, s in enumerate(cut_sentences(words), 1)]
    return "\n".join(out) + "\n"


# ---- page, adopt ----

def _found(folder, wanted):
    """(what sources.json holds, the place of a passage in it, its file's entry)."""
    data = load(folder)
    at = next((n for n, p in enumerate(data["passages"]) if p["id"] == wanted), None)
    if at is None:
        raise Stop(3, "there is no passage %s" % clean(wanted))
    return data, at, next(f for f in data["files"] if f["id"] == wanted.split("-")[0])


def _original(folder, entry):
    """Where a file lies on this machine, where it still is the one that was read."""
    try:
        with open(os.path.join(folder, "paths.json"), encoding="utf-8") as fh:
            path = json.load(fh)[entry["id"]]
        digest = _digest(path)
    except (OSError, ValueError, KeyError):
        raise Stop(3, "%s is not where it was when it was read: give the files again" % entry["name"])
    if digest != entry["sha256"]:
        raise Stop(3, "%s has changed since it was read: read the files again" % entry["name"])
    return path


def page(folder, wanted):
    data, at, entry = _found(folder, wanted)
    p = data["passages"][at]
    if p["picture"]:
        return "pictures/" + p["picture"]
    m = re.match(r"p\. (\d+)", p["place"])
    if entry["format"] != "pdf" or not m:
        raise Stop(3, "%s stands on no page and in no picture that can be shown" % wanted)
    name = "%s-p%s" % (entry["id"], m.group(1))
    os.makedirs(os.path.join(folder, "pages"), exist_ok=True)
    poppler("pdftoppm", "-r", "130", "-png", "-singlefile", "-f", m.group(1), "-l", m.group(1), _original(folder, entry), os.path.join(folder, "pages", name))
    words = [x["text"] for x in data["passages"] if x["id"].split("-")[0] == entry["id"] and x["place"] == p["place"] and x["text"] and "from-picture" not in x["marks"]]
    if words:
        _put(os.path.join(folder, "pages", name + ".txt"), ("\n".join(words) + "\n").encode("utf-8"))
    return "pages/%s.png%s" % (name, "\npages/%s.txt" % name if words else "")


def adopt(folder, wanted, source):
    """Puts what an agent read off a picture, or put together from a table, in the place of the passages it stands for."""
    data, at, entry = _found(folder, wanted)
    p = data["passages"][at]
    same_file = lambda x: x["id"].split("-")[0] == entry["id"]
    with open(source, encoding="utf-8", errors="replace") as fh:
        said = [x for x in cut_lines(fh.read(), True)]
    if p["kind"] == "picture" or "from-picture" in p["marks"]:
        base = p["id"].split(".")[0]
        gone, mark = [x for x in data["passages"] if x["id"].split(".")[0] == base], "from-picture"
        said = said or [passage(p["place"], "picture", "")]
    else:
        place = re.match(r"p\. (\d+)$", p["place"])
        if entry["format"] != "pdf" or not place:
            raise Stop(3, "%s is neither a picture nor a page" % wanted)
        gone, mark = [x for x in data["passages"] if same_file(x) and x["place"] == p["place"] and x["kind"] != "picture" and "from-picture" not in x["marks"]], "words-on-page"
        base = gone[0]["id"].split(".")[0]
        tokens = lambda text: [w for w in text.split() if letters(w)]
        margin = [clean(x["text"]) for x in data["passages"] if same_file(x) and "margin" in x["marks"]]
        running = {re.sub(r"\d+", "0", letters(w)) for m in margin for w in tokens(m)}
        said = [x for x in said if x["kind"] == "row" or not all(re.sub(r"\d+", "0", letters(w)) in running for w in tokens(x["text"]))]
        lines = _pages(poppler("pdftotext", "-enc", "UTF-8", "-f", place.group(1), "-l", place.group(1), _original(folder, entry), "-"))[0]
        full = [w for i, line in enumerate(lines) if not (i in _edges(lines) and re.sub(r"\d+", "", clean(line)) in [re.sub(r"\d+", "", m) for m in margin]) for w in tokens(line)]
        have = collections.Counter(letters(w) for w in full)
        torn, wrong = {letters(w) for w in full if w.endswith("-")}, []
        for w in (w for x in said for w in tokens(x["text"])):
            whole = letters(w)
            cut = [whole] if have[whole] > 0 else next(([t, whole[len(t):]] for t in torn if whole.startswith(t) and have[t] > 0 and have[whole[len(t):]] > 0), None)  # a word the page splits at a line's end
            wrong += [] if cut else [w]
            have.subtract(cut or [])
        if wrong:
            raise Stop(3, "not on %s: %s" % (p["place"], " ".join(wrong)))
        left = []
        for w in reversed(full):
            if have[letters(w)] > 0:
                have[letters(w)] -= 1
                left.insert(0, w)
        left = [] if all(re.sub(r"\d+", "0", letters(w)) in running for w in left) else left
        said += [passage(p["place"], "text", clean(" ".join(left)), marks=["not-placed"])] if left else []
    for n, x in enumerate(said, 1):
        x.update(id="%s.%d" % (base, n), place=p["place"], marks=[mark] + x["marks"], under=gone[0]["under"], picture=p["picture"])
    ids = {x["id"] for x in gone}
    start = next(n for n, x in enumerate(data["passages"]) if x["id"] in ids)
    rest = [x for x in data["passages"] if x["id"] not in ids]
    data["passages"] = rest[:start] + said + rest[start:]
    became = data.setdefault("became", {})  # a plan made before may name a passage that is gone: the one that holds its words now, else the first and the last
    holds = lambda x: next((y["id"] for y in said if letters(x["text"])[:24] and letters(x["text"])[:24] in letters(y["text"])), None)
    now = {x["id"]: [said[0]["id"] if x is gone[0] else holds(x) or said[0]["id"], said[-1]["id"] if x is gone[-1] else holds(x) or said[-1]["id"]] for x in gone}
    became.update({k: [now[v[0]][0], now[v[-1]][-1]] for k, v in became.items() if set(v) <= ids})
    became.update(now)
    _store(folder, data)
    return {"passages": [x["id"] for x in said], "not_placed": sum("not-placed" in x["marks"] for x in said)}


# ---- compose ----

WORDS = {"opening": "We put this together from your documents. Each requirement is quoted from one of them.", "document": "Document", "version": "Version", "used_for": "Used for",
         "use_scope": "what is in scope", "use_out": "what is out of scope", "use_requirements": "requirements", "use_background": "background",
         "context": "Context, not a requirement", "instead": "Instead", "to": "to", "or": "or", "picture": "read from a picture", "ours": "in none of your documents", "hand": "our wording",
         "differ": "Where your documents differ", "differ_counts": "{about}: {counts} counts, not {against}. {why}", "differ_open": "{about}: {against}? Please tell us which one counts.", "differ_one": "{about}: {against}. Please tell us whether this is a requirement.",
         "out": "Out of scope", "not_taken": "Not taken over", "unread": "could not be read", "ignored": "not used",
         "same": "the same as a requirement above", "overruled": "overruled by a later document", "out-of-scope": "out of scope", "no-requirement": "no requirement", "replaced": "in a replaced version", "decision": "left out by decision"}
REASONS = ("same", "overruled", "out-of-scope", "no-requirement", "replaced", "decision")
USES = ("scope", "out", "requirements", "background", "ignore")
SHAPE = {"files": list, "plan": list, "themes": list, "take": list, "differ": list, "out": list, "leave": list, "added": list, "answers": list, "seen": list, "words": dict}
OURS = re.compile(r"/(?:brd|prd|create|update)-\w+|\b(?:workflows-core|(?:product|dev|docs|security)-workflows)\b|\$[A-Z]+_PATH\b|\bsubagent\w*|\bclaude-\w+|\bS\d+-\d{4}\b", re.I)
CITED = re.compile(r"\u00a7|\bD\d{1,3}\b")  # in a sentence of this run a pointer into its own papers; in a title it can be the customer's


_DASH = "\u2010-\u2015\u2212-"
_YEAR, _MONTH, _DAY = r"(?:19|20)\d\d", r"(?:0?[1-9]|1[0-2])", r"(?:0?[1-9]|[12]\d|3[01])"
_DATE = "(?:%s)" % "|".join(sep.join(x) for sep in (r"\.", "/", "-") for x in ((_DAY, _MONTH, _YEAR), (_MONTH, _DAY, _YEAR), (_YEAR, _MONTH, _DAY)))
_HOUR = r"(?:[01]?\d|2[0-4])[.:][0-5]\d"
PRIVATE = re.compile("|".join((
    r"[^\s@,;<>()]{1,64}@[^\s@]{1,255}\.[^\W\d_]+", r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{2,4}){2,8}\b",
    # long runs of digits that are no number to call: a date, the years or the hours from one to another, an amount with its decimals
    r"(?P<kept>(?<![\d.])(?:%s|%s\s?[%s]\s?%s|%s\s?[%s]\s?%s|\d{1,3}(?:\.\d{3})+,\d\d?)(?![\d.]*\d))" % (_DATE, _YEAR, _DASH, _YEAR, _HOUR, _DASH, _HOUR),
    r"\+?\(?\d(?:(?:\.|[\s()/%s]*)\d){7,}" % _DASH)))


def masked(text):
    """What the record repeats of a passage that is in no requirement, without an address, an account or a telephone number."""
    return PRIVATE.sub(lambda m: m.group() if m.group("kept") or "@" not in m.group() and len(re.findall(r"\d", m.group())) < 8 else "\u2026", text)


def escape(text, opens=False):
    """The text as markdown that shows it as it stands: nothing in it opens a link, a tag or code, nor, where it opens a line, a block."""
    text = re.sub(r"\\(?=[!-/:-@\[-`{-~])", r"\\\\", text)
    text = re.sub(r"`|<(?=[A-Za-z/!?])|&(?=#?\w+;)|~(?=~)", lambda m: "\\" + m.group(0), text)
    if re.search(r"\]\s?[(\[:]|\[\[", text):
        text = text.replace("[", "\\[").replace("]", "\\]")
    if text.count("*") > 1:
        text = text.replace("*", "\\*")
    if len(re.findall(r"(?<![^\W_])_|_(?![^\W_])", text)) > 1:
        text = text.replace("_", "\\_")
    return re.sub(r"^(#{1,6}\s|[-+*>]\s|\|)", r"\\\1", re.sub(r"^(\d+)([.)]\s)", r"\1\\\2", text)) if opens else text


def unescape(text):
    return re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", text)


class Choice:
    """A choice held against the passages it was made from. faults: what is wrong with it, each a line."""

    def __init__(self, data, given):
        self.data, self.faults, self.given = data, [], given
        self.passages = {p["id"]: p for p in data["passages"]}
        self.order = {p["id"]: n for n, p in enumerate(data["passages"])}
        for name, kind in SHAPE.items():
            if not isinstance(given.get(name, kind()), kind):
                raise Stop(3, "%s is no %s" % (name, "list" if kind is list else "object"))
            setattr(self, name, given.get(name) or kind())
        for name in SHAPE:
            if name not in ("words", "seen") and not all(isinstance(x, dict) for x in getattr(self, name)):
                raise Stop(3, "an entry of %s is no object" % name)
        self.title = clean(str(given.get("title") or ""))
        self.faults += [] if self.title else ["the title is empty"]
        self.faults += ["words: there is none called %s" % k for k in self.words if k not in WORDS]
        self.words = dict(WORDS, **{k: clean(str(v)) for k, v in self.words.items()})
        self.unseen, self.where_ = [], {}
        self._files()
        self._plan()
        self._fates()
        self._own()

    def fault(self, text, *values):
        text = text % values if values else text
        if text not in self.faults:
            self.faults.append(text)

    # -- the files and what each is for

    def _files(self):
        read = {f["id"]: f for f in self.data["files"]}
        self.file, labels = {}, {}
        for f in self.files:
            if f.get("id") not in read:
                self.fault("there is no file %s", f.get("id"))
                continue
            label = tag(f.get("label"))
            if label in labels:
                self.fault("%s is the label of %s and of %s", label, labels[label], f["id"])
            labels[label] = f["id"]
            self.file[f["id"]] = dict(read[f["id"]], label=label, what=clean(str(f.get("what") or "")), version=clean(str(f.get("version") or "")), rank=f.get("rank") or 0, keep=bool(f.get("keep")))
        for f in self.data["files"]:
            if f["status"] == "read" and not (f["id"] in self.file and self.file[f["id"]]["label"]):
                self.fault("%s has no label", f["id"])
                self.file[f["id"]] = dict(f, label=f["id"], what="", version="", rank=0, keep=False)
        self.ranked = sorted((f for f in self.file.values() if f["status"] == "read"), key=lambda f: (f["rank"], int(f["id"][1:])))
        self.rank = {f["id"]: n for n, f in enumerate(self.ranked)}

    def _plan(self):
        self.use, special = {}, {}
        for e in self.plan:
            mine = [p for p in self.data["passages"] if p["id"].split("-")[0] == e.get("file")]
            if e.get("use") not in USES:
                self.fault("%s: %s is no use of a file", e.get("file"), e.get("use"))
                continue
            if not mine and e.get("file") not in self.file:
                self.fault("there is no file %s", e.get("file"))
            some = e.get("units") or e.get("from")
            for u in e.get("units") or []:
                if not any(p["place"].split(",")[0] == u for p in mine):
                    self.fault("%s has no %s", e.get("file"), u)
            if e.get("from"):
                span = self.span(e, "the plan")
                mine = [p for p in mine if p["id"] in span]
            for p in mine:
                if some and e.get("units") and p["place"].split(",")[0] not in e["units"]:
                    continue
                if some and p["id"] in special and special[p["id"]] is not e:
                    self.fault("%s has two uses in the plan", p["id"])
                if some:
                    special[p["id"]] = e
                else:
                    self.use.setdefault(p["id"], e)
        self.use.update(special)
        for f in self.ranked:
            bare = [p for p in self.data["passages"] if p["id"].split("-")[0] == f["id"] and p["id"] not in self.use]
            for place in dict.fromkeys(p["place"].split(",")[0] if f["format"] in ("xlsx", "xlsm") else "" for p in bare):
                self.fault("%s%s: no use in the plan", f["id"], ", " + place if place else "")
            for p in bare:
                self.use[p["id"]] = {"use": "ignore"}

    def used(self, pid):
        return self.use.get(pid, {}).get("use")

    def span(self, e, whose):
        """The ids from "from" to "to", in the file's order."""
        first, last = e.get("from"), e.get("to") or e.get("from")
        became = self.data.get("became", {})
        first, last = became.get(first, [first])[0] if first not in self.passages else first, became.get(last, [last])[-1] if last not in self.passages else last
        for x in (first, last):
            if x not in self.passages:
                self.fault("there is no passage %s", x)
                return []
        if first.split("-")[0] != last.split("-")[0] or self.order[first] > self.order[last]:
            self.fault("%s: %s to %s is no stretch of one file", whose, first, last)
            return []
        return [p["id"] for p in self.data["passages"][self.order[first]:self.order[last] + 1]]

    # -- quotes

    def where(self, pid):
        """A passage's place, as the BRD names it."""
        if pid not in self.where_:
            p = self.passages[pid]
            f = self.file.get(pid.split("-")[0], {"label": "?", "format": ""})
            head = self.passages.get(p["under"] or "", {}).get("text", "") if f["format"] not in ("pdf", "xlsx", "xlsm", "csv") else ""
            head = head if len(head) <= 60 else head[:57].rstrip() + "\u2026"
            self.where_[pid] = ", ".join(x for x in (f["label"], head.translate({ord("`"): "'", ord("\u00b7"): "-"}), p["place"]) if x)
        return self.where_[pid]

    def quote(self, q, number=None):
        """The customer's words a quote names, or None with a fault."""
        pid = q.get("passage")
        p = self.passages.get(pid)
        if p is None:
            self.fault("there is no passage %s", pid)
            return None
        if "from-picture" in p["marks"] or "words-on-page" in p["marks"]:
            if pid not in self.seen and pid not in self.unseen:
                self.unseen.append(pid)
        cell, cells = q.get("cell"), p["cells"]
        if cell is not None:
            if not cells or not isinstance(cell, int) or not 0 <= cell < len(cells):
                self.fault("%s has %d cells, counted from 0, and none %s", pid, len(cells or []), cell)
                return None
            text = cells[cell]
        else:
            at = next((n for n, c in enumerate(cells) if c and number and c.strip(" .):") == number.strip(" .):")), None) if cells else None  # the number's own cell, and no other that reads the same
            text = " | ".join(c for n, c in enumerate(cells) if c and n != at) if cells else p["text"]
        if q.get("sentences"):
            all_, wanted = cut_sentences(text), q["sentences"]
            if not isinstance(wanted, list) or not all(isinstance(n, int) and 1 <= n <= len(all_) for n in wanted):
                self.fault("%s has %d sentence%s, not %s", pid, len(all_), "" if len(all_) == 1 else "s", ", ".join(str(n) for n in wanted if not (isinstance(n, int) and 1 <= n <= len(all_))) if isinstance(wanted, list) else wanted)
                return None
            wanted = sorted(set(wanted))
            text = "".join((" " if n == b + 1 else " \u2026 ") * (i > 0) + all_[n - 1] for i, (b, n) in enumerate(zip([0] + wanted, wanted)))
        if not text:
            self.fault("%s holds no words there", pid)
            return None
        return text

    def _unquoted(self, p):
        """The sentences of a passage that no requirement, context line, difference or out-of-scope item quotes."""
        quotes = [q for t in self.take for q in [t] + (t.get("and") or []) + (t.get("context") or [])] + [q for d in self.differ for q in [d.get("counts")] + (d.get("against") or []) if q] + [q for o in self.out for q in (o, o.get("instead")) if q]
        said = [clean(self.quote({k: q[k] for k in ("passage", "cell", "sentences") if q.get(k) is not None}) or "") for q in quotes if q.get("passage") == p["id"]]
        numbers = {str(t.get("number") or "") for t in self.take}
        return [s for c in (p["cells"] or [p["text"]]) if c and c not in numbers for s in cut_sentences(c) if any(ch.isalnum() for ch in s) and not any(s in x for x in said)]

    def _torn(self, t):
        """{passage: its piece of the number} where a page or a cell's width tore the customer's number over the rows of a requirement."""
        same = [t] + [o for o in self.take if o.get("passage") == t.get("passage") and o.get("number") == t.get("number")]  # a row split by scope group is torn once
        rows = [x for x in dict.fromkeys([t.get("passage")] + [q.get("passage") for o in same for q in o.get("and") or []]) if self.passages.get(x, {}).get("cells")]
        pieces = {x: next((c for c in self.passages[x]["cells"] if c), "") for x in rows}
        return pieces if len(pieces) > 1 and t.get("number") and "".join(pieces.values()).replace(" ", "") == t["number"].replace(" ", "") else {}

    def _open(self, t, text):
        """The text without the customer's number in front of it, where the passage opens with that number."""
        number, p = t.get("number"), self.passages[t["passage"]]
        if not number:
            return text
        m = re.match(re.escape(number) + r"(?![^\W_])(?:\s*[\u2013\u2014:.)|\-]+(?=\s))?\s*", text)
        first = [c.strip(" .):") for c in p["cells"] or []] + [p["label"].strip(" .):")]
        if not m and not self._torn(t) and number.strip(" .):") not in first and not re.match(re.escape(number) + r"(?![^\W_])", p["text"]):
            self.fault("%s does not open with %s", t["passage"], number)
        return text[m.end():] if m and len(m.group(0)) < len(text) else text

    # -- each passage has one fate

    def _fates(self):
        fate = {}

        beside = {o.get("passage"): o.get("cell") for o in self.out}  # what is out of scope in one cell can say in another what is done instead

        def give(pid, what, why=None):
            if pid in fate and fate[pid][0] != what and not (what == "out" and fate[pid][0] == "take" and pid in instead_):
                names = {"take": "taken", "out": "out of scope", "leave": "left out"}
                self.fault("%s: %s and %s", pid, *sorted((names[fate[pid][0]], names[what]), key=["taken", "out of scope", "left out"].index))
            elif pid in fate and what == "leave" and fate[pid][1] is not why:
                self.fault("%s: left out twice", pid)
            fate.setdefault(pid, (what, why))

        themes = [t.get("id") for t in self.themes]
        for t in self.themes:
            if themes.count(t.get("id")) > 1 or not clean(str(t.get("title") or "")):
                self.fault("theme %s has no title or stands twice", t.get("id"))
            if t.get("under") and t["under"] not in themes[:themes.index(t.get("id"))]:
                self.fault("theme %s: there is no theme %s before it", t.get("id"), t["under"])
        scoped, asked = any(e.get("use") == "scope" for e in self.plan), set()
        self.items = []
        instead_ = {t.get("passage") for t in self.take if t.get("passage") in beside and t.get("cell") is not None and t["cell"] != beside[t["passage"]] is not None}
        for t in self.take:
            pid = t.get("passage")
            torn = self._torn(t)
            text = self.quote(t, torn.get(pid) or t.get("number"))
            if pid not in self.passages:
                continue
            parts = [pid]
            for q in t.get("and") or []:
                more = self.quote(q, torn.get(q.get("passage")))
                text = text + " " + more if text and more else text
                parts += [q.get("passage")] if q.get("passage") in self.passages else []
            for x in parts:
                give(x, "take")
                if self.used(x) not in ("requirements", "scope", "background") and x not in instead_:
                    self.fault("%s is taken, and the plan calls it %s", x, self.used(x))
            if t.get("theme") not in themes:
                self.fault("%s: there is no theme %s", pid, t.get("theme"))
            groups, numbers = [], []
            for s in t.get("scope") or []:
                if self.used(s) != "scope":
                    self.fault("%s: %s is no scope item", pid, s)
                    continue
                asked.add(s)
                groups.append(tag(self.use[s].get("group")))
                first = next((c for c in self.passages[s]["cells"] or [] if c), "")
                numbers += [first] if len(first) <= 16 and " " not in first and re.search(r"\d", first) else []
            if pid in instead_ and not t.get("group"):
                if not any(groups):
                    groups.append(tag(self.use[pid].get("group")) or self.words["instead"])
                first = next((c for c in self.passages[pid]["cells"] or [] if c), "")  # an item that is out of scope is named only where no item in scope is
                numbers += [first] if not numbers and len(first) <= 16 and " " not in first and re.search(r"\d", first) else []
            groups = [tag(t["group"])] if t.get("group") else [g for g in dict.fromkeys(groups) if g]
            if scoped and not groups:
                self.fault("%s names no scope item and no group", pid)
            context = [(q, self.quote(q)) for q in t.get("context") or []]
            for x in t.get("pictures") or []:
                if not self.passages.get(x, {}).get("picture"):
                    self.fault("%s: %s is no picture that can be shown", pid, x)
                else:
                    give(x, "take")
            if text is None:
                continue
            text = self._open(t, text)
            hand = clean(str(t.get("hand") or ""))
            marks = [self.words["picture"]] * any("from-picture" in self.passages[x]["marks"] for x in parts) + [self.words["hand"]] * bool(hand)
            self.items.append({"take": t, "theme": t.get("theme"), "number": None if pid in instead_ else t.get("number") or None, "text": hand or text, "groups": groups, "parts": parts, "hand": bool(hand),
                               "bracket": " \u00b7 ".join([", ".join(groups)] * bool(groups) + [", ".join(dict.fromkeys(numbers))] * bool(numbers) + list(dict.fromkeys(self.where(x) for x in parts)) + marks),
                               "context": [(self.where(q["passage"]), said) for q, said in context if said], "pictures": [x for x in t.get("pictures") or [] if self.passages.get(x, {}).get("picture")],
                               "at": (self.used(pid) == "scope", self.rank.get(pid.split("-")[0], 0), self.order[pid], min(t.get("sentences") or [0]) if isinstance(t.get("sentences"), list) else 0, t.get("cell") or 0)})
        self.items.sort(key=lambda i: i["at"])
        for a in self.added:
            if a.get("theme") not in themes or not clean(str(a.get("text") or "")):
                self.fault("an added line has no text or no theme")
        self.outs = []
        for o in self.out:
            said, instead = self.quote(o), self.quote(o["instead"]) if o.get("instead") else None
            if o.get("passage") in self.passages:
                give(o["passage"], "out")
                if said:
                    first = next((c for c in self.passages[o["passage"]]["cells"] or [] if c), "")
                    number = [first] if len(first) <= 16 and " " not in first and re.search(r"\d", first) and first != said else []
                    self.outs.append((self.order[o["passage"]], " \u00b7 ".join(number + [self.where(o["passage"])]), said, instead))
        self.outs.sort()
        self.left, self.part = [], []
        for e in self.leave:
            if e.get("reason") not in REASONS:
                self.fault("%s: %s is no reason", e.get("from"), e.get("reason"))
            if e.get("sentences"):  # a part of a passage whose other sentences are taken
                if self.quote({"passage": e.get("from"), "cell": e.get("cell"), "sentences": e["sentences"]}):
                    self.part.append((e, [e["from"]]))
                    if fate.get(e["from"], ("",))[0] != "take":
                        self.fault("%s: only some of its sentences have a fate", e["from"])
                continue
            span = self.span(e, "left out")
            for x in span:
                give(x, "leave", e)
            self.left.append((e, span))
        for e, span in self.left + self.part:
            if e.get("reason") in ("same", "overruled") and fate.get(e.get("of"), ("",))[0] not in ("take", "out"):
                self.fault("%s: %s is not in the BRD", e.get("from"), e.get("of"))
        named = {q.get("passage") for d in self.differ for q in d.get("against") or []}
        for e, span in self.left:
            if e.get("reason") == "overruled":
                for x in span:
                    if x not in named:
                        self.fault("%s is overruled, and no difference says so", x)
        self.fate = {}
        bare = []
        for p in self.data["passages"]:
            pid, use = p["id"], self.used(p["id"])
            if pid in fate:
                self.fate[pid] = fate[pid] if fate[pid][0] != "leave" else (fate[pid][1].get("reason"), fate[pid][1])
            elif use in ("background", "ignore"):
                self.fate[pid] = (use, None)
            elif use == "scope" and pid in asked:
                self.fate[pid] = ("scope", None)
            elif p["kind"] == "heading" or "margin" in p["marks"]:
                self.fate[pid] = ("heading" if p["kind"] == "heading" else "margin", None)
            else:
                bare.append(pid)
        run = []
        for pid in bare + [None]:
            if run and (pid is None or pid.split("-")[0] != run[-1].split("-")[0] or self.order[pid] != self.order[run[-1]] + 1):
                self.fault("%s%s: no fate", run[0], " to " + run[-1] if len(run) > 1 else "")
                run = []
            run.append(pid)
        self.differs = []
        numbered = {i["parts"][0]: i["number"] for i in self.items}

        def bare_quote(q):
            text = self.quote(q)
            return (q, self._open({"passage": q["passage"], "number": numbered.get(q["passage"])}, text) if text else None)

        for d in self.differ:
            about = clean(str(d.get("about") or ""))
            against = [bare_quote(q) for q in d.get("against") or []]
            counts = bare_quote(d["counts"]) if d.get("counts") else None
            if d.get("because") not in ("order", "decision", "open") or not against or not about or (d["because"] == "open") == bool(counts):
                self.fault("%s: a difference names what it is about, what counts unless it is open, and what stands against it", about or "differ")
                continue
            for q, _ in against:
                x = q.get("passage")
                kept = [t.get("sentences") for t in self.take if t.get("passage") == x]
                apart = q.get("sentences") and kept and all(k and not set(k) & set(q["sentences"]) for k in kept)
                if x in fate and (fate[x][0] == "take" and not apart) != (d["because"] == "open"):
                    self.fault("%s: %s is %s", about, x, "in the BRD" if fate[x][0] == "take" else "not in the BRD")
            if counts and counts[0].get("passage") in self.passages and fate.get(counts[0]["passage"], ("",))[0] not in ("take", "out"):
                self.fault("%s: %s is not in the BRD", about, counts[0]["passage"])
            self.differs.append((d["because"], about, counts, against, clean(str(d.get("why") or ""))))

    def _own(self):
        """What the run wrote itself holds no word the customer cannot read."""
        names = [("the title", self.title)] + [("theme %s" % t.get("id"), t.get("title")) for t in self.themes] + [("the words of %s" % f["id"], " ".join((f["label"], f["what"], f["version"]))) for f in self.file.values()] + [("the plan", e.get("group")) for e in self.plan]
        said = []
        said += [("the plan", e.get("summary")) for e in self.plan] + [("words", v) for v in self.words.values()] + [(t.get("passage"), t.get("hand")) for t in self.take] + [("an added line", a.get("text")) for a in self.added]
        said += [("a difference", "%s %s" % (d.get("about"), d.get("why"))) for d in self.differ] + [(e.get("from"), e.get("summary")) for e in self.leave] + [("an answer", "%s %s" % (a.get("question"), a.get("answer"))) for a in self.answers]
        for whose, text in names + said:
            m = OURS.search(str(text or "")) or (whose, text) in said and CITED.search(str(text or ""))
            if m:
                self.fault("%s: the customer cannot read this: %s", whose, m.group(0))

    # -- what is written

    def picture(self, pid):
        ext = os.path.splitext(self.passages[pid]["picture"])[1]
        name = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", self.where(pid)).encode("ascii", "ignore").decode().lower()).strip("-")[:80] or "picture"
        same = [x for x in self.shown if x != pid and self.shown[x].rsplit(".", 1)[0] == name]
        return self.shown.setdefault(pid, name + ("-%d" % (len(same) + 1) if same else "") + ext)

    def brd(self):
        w, self.shown = self.words, {}
        said = lambda text: '"%s"' % escape(text)
        out = ["---", 'put_together_from: "documents of the customer"', "context_line: %s" % json.dumps(w["context"], ensure_ascii=False), "no_requirements_under:"]
        out += ["  - %s" % json.dumps(w[k], ensure_ascii=False) for k in ("differ", "out", "not_taken")]
        used = {g for i in self.items for g in i["groups"]} | {tag(a.get("group")) for a in self.added if a.get("group")}
        groups = [g for g in dict.fromkeys([tag(e.get("group")) for e in self.plan] + sorted(used)) if g in used]
        out += (["scope_groups:"] + ["  - %s" % json.dumps(g, ensure_ascii=False) for g in groups] if groups else []) + ["---", "", "# %s" % escape(self.title), "", w["opening"], ""]
        out += ["| %s | %s | %s |" % (w["document"], w["version"], w["used_for"]), "|---|---|---|"]
        cell = lambda text: escape(text).replace("|", "\\|")
        for f in self.ranked:
            have = {self.used(p["id"]) for p in self.data["passages"] if p["id"].split("-")[0] == f["id"]}
            have |= {"requirements"} if "background" in have and any(self.used(t.get("passage")) == "background" for t in self.take if str(t.get("passage")).split("-")[0] == f["id"]) else set()
            uses = [u for u in USES if u in have and u != "ignore"]
            if uses:
                out.append("| %s | %s | %s |" % (cell("%s (%s)" % (f["what"], f["label"]) if f["what"] and f["what"] != f["label"] else f["label"]), cell(f["version"]), ", ".join(w["use_" + u] for u in uses)))
        numbers, empty = {}, []

        def theme(t, above, depth):
            kids = [k for k in self.themes if k.get("under") == t["id"]]
            mine, added = [i for i in self.items if i["theme"] == t["id"]], [a for a in self.added if a.get("theme") == t["id"]]
            if not holds(t):
                empty.append(t["id"])
                return
            numbers[above] = numbers.get(above, 0) + 1
            number = "%s%d" % (above, numbers[above])
            out.extend(["", "%s %s %s" % ("#" * min(depth, 6), number + "." * (depth == 2), escape(clean(t["title"]))), ""] if mine or added else ["", "%s %s %s" % ("#" * min(depth, 6), number + "." * (depth == 2), escape(clean(t["title"])))])
            for i in mine:
                out.append("- %s`[%s]` %s" % ("**%s** " % escape(i["number"]) if i["number"] else "", i["bracket"], escape(i["text"])))
                out.extend("  - *%s (%s):* %s" % (w["context"], escape(where), said(text)) for where, text in i["context"])
                out.extend("  - ![%s](pictures/%s)" % (escape(self.where(x)).replace("[", "\\[").replace("]", "\\]"), self.picture(x)) for x in i["pictures"])
            for a in added:
                out.append("- `[%s]` %s" % (" \u00b7 ".join([tag(a.get("group"))] * bool(a.get("group")) + [w["ours"]]), escape(clean(a["text"]))))
            for k in kids:
                theme(k, number + ".", depth + 1)

        holds = lambda t: any(i["theme"] == t["id"] for i in self.items) or any(a.get("theme") == t["id"] for a in self.added) or any(holds(k) for k in self.themes if k.get("under") == t["id"])
        for t in self.themes:
            if not t.get("under"):
                theme(t, "", 2)
        self.empty = empty
        if self.differs:
            out += ["", "## %s" % w["differ"], ""]
            both = lambda qs: (" %s " % w["or"]).join("%s (%s)" % (said(text), escape(self.where(q["passage"]))) for q, text in qs if text)
            for because, about, counts, against, why in self.differs:
                line = w["differ_counts"] if because != "open" else w["differ_open"] if len(against) > 1 else w["differ_one"]
                for name, text in (("about", escape(about, True)), ("why", escape(why)), ("counts", both([counts]) if counts else ""), ("against", both(against))):
                    line = line.replace("{%s}" % name, text)
                out.append("- " + line.strip())
        if self.outs:
            out += ["", "## %s" % w["out"], ""]
            out += ["- `[%s]` %s%s" % (bracket, escape(text), " *%s:* %s" % (w["instead"], said(instead)) if instead else "") for _, bracket, text, instead in self.outs]
        rest = []
        unused = [(e, [p["id"] for p in self.data["passages"] if self.use.get(p["id"]) is e]) for e in self.plan if e.get("use") == "ignore" and e.get("summary")]
        for e, span in sorted(self.left + self.part + unused, key=lambda x: self.order.get(x[1][0] if x[1] else None, 0)):
            if e.get("summary") and span:
                last = self.passages[span[-1]]["place"]
                rest.append("- %s%s: %s." % (escape(self.where(span[0]), True), " %s %s" % (w["to"], last) if len(span) > 1 and last != self.passages[span[0]]["place"] else "", escape(clean(str(e["summary"])).rstrip("."))))
        for f in self.ranked:
            count = collections.Counter(e.get("reason") for e, span in self.left + self.part if not e.get("summary") for x in span if x.split("-")[0] == f["id"])
            if count:
                rest.append("- %s: %s." % (escape(f["label"], True), ", ".join("%s (%d)" % (w[r], count[r]) for r in REASONS if count[r])))
            if all(self.used(p["id"]) == "ignore" for p in self.data["passages"] if p["id"].split("-")[0] == f["id"]):
                rest.append("- %s: %s." % (escape(f["label"], True), w["ignored"]))
        rest += ["- %s: %s." % (escape(f["name"], True), w["unread"]) for f in self.data["files"] if f["status"] != "read"]
        if rest:
            out += ["", "## %s" % w["not_taken"], ""] + rest
        return "\n".join(out) + "\n"

    def sources(self):
        cell = lambda text: escape(str(text)).replace("|", "\\|")
        out = ["# Where \u201c%s\u201d comes from" % escape(self.title), "", "## The files", "", "| File | Called | Version | Dated | Bytes | SHA-256 | Copy kept |", "|---|---|---|---|---|---|---|"]
        for f in self.ranked + [f for f in self.data["files"] if f["status"] != "read"]:
            out.append("| %s | %s | %s | %s | %s | %s | %s |" % (cell(f["name"]), cell(f.get("label") or "not read: %s" % f["why"]), cell(f.get("version") or ""), f["dated"] or "", f["bytes"] if f["bytes"] is not None else "", f["sha256"] or "", "yes" if f.get("keep") else "no"))
        out += ["", "## What each is used for", "", "The first stands above the others where two differ.", "", "| File | Part | Used for | Group |", "|---|---|---|---|"]
        for f in self.ranked:
            for e in self.plan:
                if e.get("file") == f["id"]:
                    span = [self.passages[x]["place"] for x in self.span(e, "the plan")] if e.get("from") else []
                    part = ", ".join(e.get("units") or []) or " to ".join(dict.fromkeys((span[0], span[-1])) if span else ["the rest" if sum(x.get("file") == f["id"] for x in self.plan) > 1 else "all"])
                    out.append("| %s | %s | %s | %s |" % (cell(f["label"]), cell(part), {"out": "out of scope", "ignore": "nothing"}.get(e.get("use"), e.get("use")), cell(clean(str(e.get("group") or "")))))
        if self.answers:
            out += ["", "## What was asked and answered", ""] + ["- %s **%s**" % (escape(clean(str(a.get("question") or ""))), escape(clean(str(a.get("answer") or "")))) for a in self.answers]
        out += ["", "## What became of each passage"]
        names = {"take": "in the requirements", "scope": "scope items named by a requirement", "out": "out-of-scope items", "heading": "headings", "margin": "lines that run on most pages", "background": "read to understand the others", "ignore": "not used"}
        reasons = {"same": "says the same as %s", "overruled": "overruled by %s", "out-of-scope": "out of scope", "no-requirement": "no requirement", "replaced": "in a replaced version", "decision": "left out by decision"}
        because = lambda e: (reasons[e["reason"]] % self.where(e["of"]) if e.get("of") in self.passages else reasons[e["reason"]].replace(" %s", " another")) + (", %s" % clean(str(e["summary"])).rstrip(".") if e.get("summary") else "")
        for f in self.ranked:
            mine = [p for p in self.data["passages"] if p["id"].split("-")[0] == f["id"]]
            count = collections.Counter(self.fate.get(p["id"], ("ignore",))[0] for p in mine)
            left = sum(count[r] for r in REASONS)
            told = ["%d %s" % (count[k], names[k]) for k in names if count[k]] + ["%d left out" % left] * bool(left)
            out += ["", "### %s" % escape(f["name"]), "", "Of its %d passage%s: %s." % (len(mine), "" if len(mine) == 1 else "s", ", ".join(told) or "0 left"), ""]
            for p in mine:
                why, e = self.fate.get(p["id"], ("ignore", None))
                if why == "take":
                    parts = [(e, self.quote({"passage": p["id"], "cell": e.get("cell"), "sentences": e["sentences"]}) or "") for e, _ in self.part if e["from"] == p["id"]]
                    rest = [s for s in self._unquoted(p) if not any(s in text for _, text in parts)]
                    told = [' Not quoted, %s: "%s"' % (escape(because(e)), escape(masked(text))) for e, text in parts] + [' Not quoted: "%s"' % escape(masked(" \u2026 ".join(rest)))] * bool(rest)
                    out += ["- %s: quoted in part.%s" % (escape(p["place"]), "".join(told))] * bool(told)
                elif why == "margin":
                    out.append('- %s: a line that runs on most pages. "%s"' % (escape(p["place"]), escape(masked(p["text"]))))
                elif why == "scope":
                    n = sum(p["id"] in (t.get("scope") or []) for t in self.take)
                    out.append('- %s: a scope item that %d requirement%s name%s. "%s"' % (escape(p["place"]), n, "" if n == 1 else "s", "s" if n == 1 else "", escape(masked(p["text"]))))
                elif why in REASONS:
                    reason = reasons[why] % self.where(e["of"]) if "%s" in reasons[why] and e.get("of") in self.passages else reasons[why].replace(" %s", " another")
                    text = masked(p["text"])
                    text = text if len(text) <= 120 else text[:117].rstrip() + "\u2026"
                    out.append("- %s: %s%s.%s" % (escape(p["place"]), escape(reason), ", %s" % escape(clean(str(e["summary"])).rstrip(".")) if e.get("summary") else "", ' "%s"' % escape(text) if text else ""))
            if out[-1] == "":
                out.pop()
        return "\n".join(out) + "\n"


def _given(path, what="the choice"):
    try:
        with open(path, encoding="utf-8") as fh:
            given = json.load(fh)
        if not isinstance(given, dict):
            raise ValueError
        return given
    except (OSError, ValueError) as e:
        raise Stop(3, "%s %s" % (what if what == "the choice" else os.path.basename(path), "is missing" if isinstance(e, OSError) else "is no JSON object"))


def _choice(data, given):
    try:
        return Choice(data, given)
    except (KeyError, TypeError, AttributeError, ValueError, IndexError) as e:
        raise Stop(3, "the choice is not in its form: %s: %s" % (type(e).__name__, e))


def _changed(folder, files):
    """(a line for each file that is no longer the one that was read, a line for each that is not where it was)."""
    changed, gone = [], []
    for f in files:
        try:
            _original(folder, f)
        except Stop as e:
            (changed if "has changed" in e.faults[0] else gone).append(e.faults[0])
    return changed, gone


def _put(path, data):
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def compose(folder, given_path, into, draft, root=None):
    data, given = load(folder), _given(given_path)
    choice = _choice(data, given)
    changed, _ = _changed(folder, choice.ranked)
    faults = choice.faults + changed + _changed(folder, [f for f in choice.ranked if f["keep"]])[1]
    faults += [] if draft else ["%s was read from a picture or put together from a table, and nobody has seen it" % x for x in choice.unseen]
    if faults:
        raise Stop(3, *faults)
    brd, sources = choice.brd(), choice.sources()
    target = os.path.join(into, "brd.md")
    before = set()
    if os.path.isfile(target):
        with open(target, encoding="utf-8", errors="replace") as fh:
            before = set(re.findall(r"\]\(pictures/([a-z0-9.-]+)\)", fh.read()))
    os.makedirs(into, exist_ok=True)
    written = [target, os.path.join(into, "sources.md")]
    for name in sorted(before - set(choice.shown.values())):
        written.append(os.path.join(into, "pictures", name))
        with contextlib.suppress(FileNotFoundError):
            os.unlink(written[-1])
    for pid, name in choice.shown.items():
        os.makedirs(os.path.join(into, "pictures"), exist_ok=True)
        with open(os.path.join(folder, "pictures", choice.passages[pid]["picture"]), "rb") as fh:
            written.append(os.path.join(into, "pictures", name))
            _put(written[-1], fh.read())
    for f in choice.ranked:
        if f["keep"]:
            os.makedirs(os.path.join(into, "originals"), exist_ok=True)
            with open(_original(folder, f), "rb") as fh:
                written.append(os.path.join(into, "originals", f["name"].replace("/", "-")))
                _put(written[-1], fh.read())
    _put(os.path.join(into, "sources.md"), sources.encode("utf-8"))
    _put(target, brd.encode("utf-8"))
    _store(folder, {"version": 1, "choice": given}, "composed.json")
    _put(os.path.join(folder, "written.list"), b"".join(os.fsencode(os.path.relpath(x, root) if root else os.path.abspath(x)) + b"\0" for x in written))
    groups = collections.Counter(g for i in choice.items for g in i["groups"][:1]) + collections.Counter(clean(str(a["group"])) for a in choice.added if a.get("group"))
    twice = [n for n, k in collections.Counter(n for n, _ in dict.fromkeys((i["number"], i["take"]["passage"]) for i in choice.items if i["number"])).items() if k > 1]
    return {"requirements": len(choice.items) + len(choice.added), "groups": dict(groups), "scope_only": [i["parts"][0] for i in choice.items if choice.used(i["parts"][0]) == "scope"],
            "left": dict(collections.Counter(choice.fate[p][0] for p in choice.fate if choice.fate[p][0] in REASONS)), "unseen": choice.unseen, "twice": twice, "empty_themes": choice.empty}


# ---- plan, gather ----

FIELDS = ("cell", "sentences", "and", "number", "theme", "scope", "group", "context", "pictures", "doubt", "hand")
CHANGES = ("take", "set", "leave", "settle", "out", "added", "answer", "seen", "clear")


def plan(folder, plan_path):
    """What a plan gives each file, and the pages and pictures somebody has to look at before anything is chosen."""
    data, given = load(folder), _given(plan_path, "the plan")
    choice = _choice(data, {k: v for k, v in given.items() if k in ("title", "words", "files", "plan", "themes")})
    faults = [f for f in choice.faults if not f.endswith(": no fate")]
    if faults:
        raise Stop(3, *faults)
    for f in given["files"]:  # what the agent is handed that chooses from one file: a change in another leaves it as it is
        _store(folder, {"file": f, "plan": [e for e in given["plan"] if e.get("file") == f["id"]], "themes": given.get("themes") or [], "explanation": given.get("explanation") or "", "decisions": given.get("decisions") or []}, "plan-%s.json" % f["id"])
    look, pages = [], set()
    used = {p["id"].split("-")[0] for p in data["passages"] if choice.used(p["id"]) in ("scope", "out", "requirements")}
    for p in data["passages"]:
        guess = "table-guess" in p["marks"]
        if (guess or "no-text" in p["marks"] and (p["picture"] or p["place"].startswith("p. "))) and choice.used(p["id"]) in ("scope", "out", "requirements"):
            page = (p["id"].split("-")[0], p["place"])
            if not (guess and page in pages):
                look.append({"passage": p["id"], "place": p["place"], "why": "table" if guess else "picture"})
            pages |= {page} if guess else set()
    return {"files": [{"id": f["id"], "label": f["label"], "uses": dict(collections.Counter(choice.used(p["id"]) for p in data["passages"] if p["id"].split("-")[0] == f["id"]))} for f in choice.ranked],
            "look": look, "running": [{"passage": p["id"], "place": p["place"], "text": p["text"]} for p in data["passages"] if "margin" in p["marks"] and p["id"].split("-")[0] in used], "not_read": [f["name"] for f in data["files"] if f["status"] != "read"]}


def meet(a, b):
    """Whether two quotes name a sentence in common; one that names no cell, or no sentence, is all of them."""
    return a.get("passage") == b.get("passage") and (a.get("cell") is None or b.get("cell") is None or a["cell"] == b["cell"]) and (not a.get("sentences") or not b.get("sentences") or bool(set(a["sentences"]) & set(b["sentences"])))


class Gathered:
    """The agents' results as one choice, and the changes that a person's answers and a review's findings make to it."""

    def __init__(self, data, given):
        self.data, self.given, self.faults = data, given, []
        self.passages, self.order = {p["id"]: p for p in data["passages"]}, {p["id"]: n for n, p in enumerate(data["passages"])}
        self.take, self.left, self.outs, self.items, self.auto = [], [], [], [], []  # left: [entry, its passages]
        self.parts = []  # sentences left out of a passage whose others are taken
        self.differ, self.added, self.answers, self.seen = [], [], [], []
        self.same, self.contradict, self.scope, self.context, self.uncovered, self.unclear = [], [], [], [], [], []
        self.settled, self.cleared = [], []
        self.scoped = any(e.get("use") == "scope" for e in given.get("plan") or [])

    def fault(self, whose, text):
        self.faults.append("%s: %s" % (whose, text))

    def result(self, name, got):
        for key, to in (("take", self.take), ("out", self.outs), ("items", self.items), ("same", self.same), ("contradict", self.contradict), ("scope", self.scope), ("context", self.context), ("uncovered", self.uncovered), ("unclear", self.unclear)):
            found = got.get(key) or []
            if not isinstance(found, list) or not all(isinstance(x, dict) for x in found):
                self.fault(name, "%s is no list of objects" % key)
            else:
                to += json.loads(json.dumps(found))
        for e in got.get("leave") or []:
            self._leave(dict(e), name)

    def _span(self, e, whose):
        first, last = e.get("from"), e.get("to") or e.get("from")
        if first not in self.order or last not in self.order or first.split("-")[0] != last.split("-")[0] or self.order[first] > self.order[last]:
            self.fault(whose, "%s to %s is no stretch of one file" % (first, last))
            return []
        return [p["id"] for p in self.data["passages"][self.order[first]:self.order[last] + 1]]

    def _leave(self, e, whose):
        span = self._span(e, whose)
        self._free(span)
        self.left.append([{k: v for k, v in e.items() if k not in ("from", "to")}, span])
        return span

    def _free(self, ids):
        for entry in self.left:
            entry[1] = [x for x in entry[1] if x not in ids]

    def _takes(self, pid):
        return [t for t in self.take if t.get("passage") == pid]

    def _drop(self, what, entry):
        """Takes a requirement out, or every one of a passage, and leaves its passages, all it is made of, with a reason."""
        gone = self._takes(what) if isinstance(what, str) else [what]
        pid = what if isinstance(what, str) else what["passage"]
        self.take = [t for t in self.take if not any(t is g for g in gone)]
        parts = [pid] + [x for t in gone for x in [q.get("passage") for q in t.get("and") or []] + (t.get("pictures") or [])]
        held = {x for t in self.take for x in [t.get("passage")] + [q.get("passage") for q in t.get("and") or []] + (t.get("pictures") or [])}
        for x in dict.fromkeys(parts):
            if x in self.order and x not in held:
                self._free([x])
                self.left.append([dict(entry), [x]])
        if pid in held:
            self.parts += [dict({k: t[k] for k in ("cell", "sentences") if t.get(k) is not None}, **dict(entry, **{"from": pid})) for t in gone if t.get("sentences")]
        return gone

    def _match(self, q):
        return [t for t in self.take if meet(q, t)]

    def _named(self, q, whose):
        """The requirements a change names. Where a passage stands as several, a bare name would reach one nobody meant."""
        found = self._match(q)
        if not found:
            self.fault(whose, "%s is no requirement" % q.get("passage"))
        elif len(found) > 1 and not q.get("sentences"):
            self.fault(whose, "%s stands as %d requirements: name the cell or the sentences" % (q.get("passage"), len(found)))
        elif q.get("cell") is not None and any(t.get("cell") is None for t in found):
            self.fault(whose, "%s is taken as a whole row: name it, or its sentences, without a cell" % q.get("passage"))
        else:
            return found
        return []

    def _every(self, t):
        p = self.passages[t["passage"]]
        return t.get("sentences") or list(range(1, len(cut_sentences(p["cells"][t["cell"]] if t.get("cell") is not None else p["text"])) + 1))

    def _cut(self, t, q, entry):
        """Takes the sentences a quote names out of a requirement, or all of it. Returns it where nothing of it is left."""
        rest = [n for n in self._every(t) if n not in q["sentences"]] if q.get("sentences") else []
        if not rest:
            return self._drop(t, entry)
        gone = [n for n in self._every(t) if n not in rest]
        self.parts.append(dict({"cell": t["cell"]} if t.get("cell") is not None else {}, **dict(entry, **{"from": t["passage"], "sentences": gone})))
        t["sentences"] = rest
        return []

    def _hand_on(self, gone, parts):
        """What a repeat named goes to the requirement that is kept. Where its passage was split by scope item, an item one part
        has stays there, and any other goes to the parts that have none."""
        held = {s for t in parts for s in t.get("scope") or []} if len(parts) > 1 else set()
        free = [t for t in parts if not t.get("scope")] or parts
        for t in parts:
            for k in ("scope", "pictures"):
                more = [s for g in gone for s in g.get(k) or [] if k != "scope" or s not in held and any(t is f for f in free)]
                if more:
                    t[k] = list(dict.fromkeys((t.get(k) or []) + more))
            self._free([x for g in gone for x in g.get("pictures") or []])

    def bare(self):
        """The requirements that name no scope item and have no group."""
        out = {o.get("passage") for o in self.outs}
        return [t for t in self.take if self.scoped and not t.get("scope") and not t.get("group") and t["passage"] not in out]

    def unscoped(self):
        return [t["passage"] for t in self.bare()]

    def join(self):
        for s in self.same:
            keep = self._quote(s.get("keep"))
            kept = self._match(keep)
            if not kept:
                self.fault("same", "%s is no requirement" % keep.get("passage"))
                continue
            for q in map(self._quote, s.get("drop") or []):
                found = [t for t in self._match(q) if not any(t is k for k in kept)]
                if len(found) > 1 and not q.get("sentences") or q.get("cell") is not None and any(t.get("cell") is None for t in found):
                    for t in found:  # nothing goes that was not named
                        t["doubt"] = ("%s The comparison calls this passage the same as %s and does not say which part of it." % (t.get("doubt") or "", keep["passage"])).strip()
                    continue
                for t in found:
                    self._hand_on(self._cut(t, q, {"reason": "same", "of": keep["passage"]}), kept)
        for s in self.scope:
            for x in s.get("for") or []:
                self._hand_on([{"scope": [s.get("item")]}], self._match(self._quote(x)))
        for c in self.context:
            for t in self._match(self._quote(c.get("for")))[:1]:
                t["context"] = (t.get("context") or []) + [{k: c[k] for k in ("passage", "cell", "sentences") if c.get(k) is not None}]
        self._free([i.get("passage") for i in self.items])  # what one agent lists as a scope item stays one, whatever another made of the row
        self._alone()

    def _alone(self):
        """A scope item that no requirement names, and that nobody left out, is the requirement itself."""
        named, left = {s for t in self.take for s in t.get("scope") or []}, {x for _, span in self.left for x in span}
        for i in self.items:
            pid = i.get("passage")
            if pid not in named and pid not in left and not self._takes(pid):
                self.take.append(dict({k: i[k] for k in ("passage", "cell", "number", "theme") if i.get(k) is not None}, scope=[pid]))
                self.auto.append(pid)

    def _quote(self, q):
        return {"passage": q} if isinstance(q, str) else q

    def used(self):
        """Every passage the choice quotes so far."""
        quotes = [q for t in self.take for q in [t] + (t.get("and") or []) + (t.get("context") or [])] + self.outs + [o["instead"] for o in self.outs if o.get("instead")]
        quotes += [q for d in self.differ for q in ([d["counts"]] if d.get("counts") else []) + (d.get("against") or [])]
        return list(dict.fromkeys(q.get("passage") for q in quotes))

    def change(self, whose, c):
        kind = next((k for k in CHANGES if k in c), None)
        if kind is None:
            return self.fault(whose, "there is no change called %s" % (next(iter(c), "nothing")))
        v = c[kind]
        if kind == "take":
            for t in self._match(v):  # the sentences it names move to it, and the others stay where they are
                rest = [n for n in self._every(t) if n not in v["sentences"]] if v.get("sentences") else []
                if rest and t.get("cell") != v.get("cell"):
                    self.fault(whose, "%s is taken %s: name its sentences that way" % (v["passage"], "as a whole row, without a cell" if t.get("cell") is None else "by its cell %d" % t["cell"]))
                elif rest:
                    t["sentences"] = rest
                else:
                    self.take = [x for x in self.take if x is not t]
            self.take.append(v)
            self.parts = [p for p in self.parts if not meet(dict(p, passage=p["from"]), v)]
            self._free([v.get("passage")] + [q.get("passage") for q in v.get("and") or []])
        elif kind == "set":
            for k in c:
                if k != "set" and k not in FIELDS:
                    return self.fault(whose, "a requirement has no %s" % k)
            for t in self.bare() if v == "unscoped" else [t for x in (v if isinstance(v, list) else [v]) for t in self._named(self._quote(x), whose)]:
                t.update({k: c[k] for k in c if k != "set"})
            self._free([q.get("passage") for q in c.get("and") or []])
        elif kind == "leave":
            entry = {k: x for k, x in v.items() if k not in ("from", "to", "cell", "sentences")}
            if v.get("sentences"):
                q = {"passage": v.get("from"), "cell": v.get("cell"), "sentences": v["sentences"]}
                for t in self._named(q, whose):
                    self._cut(t, q, entry)
                return
            for x in self.bare() if v.get("from") == "unscoped" else self._span(v, whose):
                self._drop(x, entry)
            if v.get("from") != "unscoped":
                self._leave(v, whose)
                self._free([o.get("passage") for o in self.outs])  # what is done instead goes from the requirements and stays beside its item
        elif kind == "settle":
            against, counts = [self._quote(q) for q in v.get("against") or []], self._quote(v["counts"]) if v.get("counts") else None
            for q in against + ([counts] if counts else []):  # named by its number alone, a requirement is quoted as it was taken
                found = self._match(q)
                q.update({k: found[0][k] for k in ("cell", "sentences") if found[0].get(k) is not None} if set(q) == {"passage"} and len(found) == 1 else {})
            self.differ.append({"about": v.get("about"), "counts": counts, "against": against, "because": v.get("because"), "why": v.get("why") or ""})
            self.settled.append(against + ([counts] if counts else []))
            out = counts and any(o.get("passage") == counts["passage"] for o in self.outs)
            wins = self._named(counts, whose) if counts and self._match(counts) else []
            for q in against if counts else []:
                for t in self._named(q, whose) if self._match(q) else []:
                    self._hand_on(self._cut(t, q, {"reason": "out-of-scope" if out else "overruled", "of": counts["passage"]}), wins)
        elif kind == "seen":
            marked = [x for x in self.used() if {"from-picture", "words-on-page"} & set(self.passages.get(x, {"marks": []})["marks"])]
            self.seen += [x for x in (marked if v == "all" else v) if x not in self.seen]
        elif kind == "clear":
            self.cleared += map(self._quote, v if isinstance(v, list) else [v])
        else:
            {"out": self.outs, "added": self.added, "answer": self.answers}[kind].append(v)
            if kind == "out":
                self._free([v.get("passage")])

    def choice(self):
        named = {s for t in self.take for s in t.get("scope") or [] if t.get("passage") != s}
        self.take = [t for t in self.take if not (t["passage"] in self.auto and t["passage"] in named)]
        self._alone()
        same = {x: e["of"] for e, span in self.left if e.get("reason") == "same" and e.get("of") for x in span}
        leave = []
        for e, span in self.left:
            seen = set()
            while e.get("reason") == "same" and e.get("of") in same and e["of"] not in seen:
                seen.add(e["of"])
                e["of"] = same[e["of"]]
            run = []
            for x in span + [None]:
                if run and (x is None or self.order[x] != self.order[run[-1]] + 1):
                    leave.append(dict({"from": run[0]}, **dict({"to": run[-1]} if len(run) > 1 else {}, **e)))
                    run = []
                run.append(x)
        self.take.sort(key=lambda t: self.order.get(t.get("passage"), 0))
        leave += [p for p in self.parts if self._takes(p["from"])]
        return dict({k: v for k, v in self.given.items() if k in ("title", "words", "files", "plan", "themes")}, take=self.take, differ=self.differ, out=self.outs, leave=leave, added=self.added, answers=self.answers, seen=self.seen)


def gather(folder, plan_path, results, changes_path, into):
    data = load(folder)
    g = Gathered(data, _given(plan_path, "the plan"))
    try:
        for path in results:
            try:
                g.result(os.path.basename(path), _given(path, "a result"))
            except (KeyError, TypeError, AttributeError, ValueError, IndexError) as e:
                raise Stop(3, "%s is not in its form: %s: %s" % (os.path.basename(path), type(e).__name__, e))
        g.join()
        for name in sorted(n for n in os.listdir(changes_path) if n.endswith(".json")) if changes_path and os.path.isdir(changes_path) else ():
            with open(os.path.join(changes_path, name), encoding="utf-8") as fh:
                changes = json.load(fh)
            if not isinstance(changes, list) or not all(isinstance(c, dict) for c in changes):
                raise Stop(3, "%s is no list of objects" % name)
            for n, c in enumerate(changes, 1):
                g.change("%s, change %d" % (name, n), c)
        out = g.choice()
    except (OSError, KeyError, TypeError, AttributeError, ValueError, IndexError) as e:
        raise Stop(3, "a result or a change is not in its form: %s: %s" % (type(e).__name__, e))
    if g.faults:
        raise Stop(3, *g.faults)
    choice = _choice(data, out)

    def told(q, **more):
        p = g.passages.get(q.get("passage"))
        if p is None:
            return dict(more, passage=q.get("passage"), where="?", text="")
        silent, choice.faults = choice.faults, []
        text = choice.quote(q) or p["text"]
        choice.faults = silent
        return dict({"passage": p["id"], "where": choice.where(p["id"]), "text": text}, **dict({k: q[k] for k in ("cell", "sentences") if q.get(k) is not None}, **more))

    rank = {f["id"]: f["rank"] for f in choice.ranked}
    taken = {t["passage"] for t in out["take"]}
    left = {x for _, span in g.left for x in span}
    open_ = [c for c in g.contradict if not any(all(any(meet(q, x) for x in s) for q in c.get("sides") or []) for s in g.settled) and sum(q.get("passage") in taken or any(o.get("passage") == q.get("passage") for o in out["out"]) for q in c.get("sides") or []) > 1]
    _put(into, (json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return {"requirements": len(out["take"]) + len(out["added"]), "unscoped": g.unscoped(), "items_alone": [t["passage"] for t in out["take"] if t["passage"] in g.auto],
            "contradict": [{"about": c.get("about"), "why": c.get("why"), "sides": [told(q, rank=rank.get(str(q.get("passage")).split("-")[0])) for q in c.get("sides") or []]} for c in open_],
            "unclear": [told(u, question=u.get("question"), readings=u.get("readings")) for u in g.unclear if not any(meet(u, q) for q in g.cleared)],
            "uncovered": [told(u, why=u.get("why")) for u in g.uncovered if u.get("passage") not in left and not any(meet(u, q) for t in out["take"] for q in [t] + (t.get("and") or []))],
            "doubts": [told(t, doubt=t["doubt"]) for t in out["take"] if t.get("doubt")],
            "faults": [f for f in choice.faults if "names no scope item and no group" not in f]}


def taken(folder, given_path):
    """The requirements chosen so far, for the agent that reads them side by side."""
    data = load(folder)
    choice = _choice(data, _given(given_path))
    faults = [f for f in choice.faults if f.startswith(("there is no passage", "there is no file")) or " has no label" in f or " sentence" in f or " cells, counted" in f]
    if faults:
        raise Stop(3, *faults)
    asked = {s: 0 for s in choice.passages if choice.used(s) == "scope" and choice.fate.get(s, ("",))[0] in ("", "scope")}
    out = []
    for i in choice.items:
        t = i["take"]
        for s in [i["parts"][0]] + (t.get("scope") or []):
            asked.pop(s, None)
        said = []
        torn = choice._torn(t)
        for q in [t] + (t.get("and") or []):
            text = choice.quote({k: q[k] for k in ("passage", "cell") if q.get(k) is not None}, torn.get(q["passage"]) or t.get("number"))
            first = choice._open(t, text) if q is t else text
            said += ["  %d %s" % (n, first if n == 1 and len(cut_sentences(text)) == 1 else s[len(text) - len(first):] if n == 1 else s) for n, s in enumerate(cut_sentences(text), 1) if not q.get("sentences") or n in q["sentences"]]
        out += ["%s %s" % (" + ".join(i["parts"]), ", ".join((["cell %d" % t["cell"]] if t.get("cell") is not None else []) + [i["number"]] * bool(i["number"]) + [choice.where(x) for x in i["parts"]] + ["theme %s" % i["theme"]] + ["scope %s" % " ".join(t.get("scope") or [])] * bool(t.get("scope"))))] + said
    return "\n".join(out + ([""] + ["scope items nothing names: " + " ".join(asked)] if asked else [])) + "\n"


# ---- check, compare ----

ITEM = re.compile(r"- (?:\*\*(?P<number>(?:\\.|[^\\*])+)\*\* )?`\[(?P<bracket>.*?)\]`(?: (?P<text>.*))?$")


def _split(text):
    """(the marker's lines, [(line number, line, the headings it stands under)]) of a BRD."""
    lines = text.split("\n")
    end = lines.index("---", 1) if lines[:1] == ["---"] and "---" in lines[1:] else -1
    out, heads = [], []
    for n, line in enumerate(lines[end + 1:], end + 2):
        m = re.match(r"(#{1,6}) (.*)", line)
        if m:
            heads = [h for h in heads if h[0] < len(m.group(1))] + [(len(m.group(1)), m.group(2))]
        out.append((n, line, [h[1] for h in heads]))
    return lines[:end + 1], out


def check(folder, brd_path):
    """The lines that say what in the BRD does not hold, and the notes."""
    data = load(folder)
    try:
        with open(os.path.join(folder, "composed.json"), encoding="utf-8") as fh:
            given = json.load(fh)["choice"]
    except (OSError, ValueError, KeyError):
        raise Stop(3, "no BRD was written from this folder yet")
    try:
        with open(brd_path, encoding="utf-8") as fh:
            marker, lines = _split(fh.read())
    except (OSError, UnicodeDecodeError):
        raise Stop(3, "the BRD is missing or is no text")
    choice = _choice(data, given)
    due_marker, due = _split(choice.brd())
    changed, notes = _changed(folder, choice.ranked)
    faults = choice.faults + changed
    if marker != due_marker:
        faults.append("the lines at the top are not the ones the BRD was written with")
    places, bare = collections.defaultdict(set), collections.defaultdict(set)  # place: its sentences, and those less what opens them, a number
    for p in data["passages"]:
        if p["id"].split("-")[0] in choice.file:
            cells, where = [c for c in p["cells"] or [] if c], choice.where(p["id"])
            for text in [p["text"]] + cells + [" | ".join(cells[:n] + cells[n + 1:]) for n in range(len(cells))]:
                said = cut_sentences(text)
                places[where] |= set(said)
                bare[where] |= {re.sub(r"^\S{1,24}(?:\s*[\u2013\u2014:.)|\-]+(?=\s))?\s+", "", s) for s in said}

    def holds(text, wheres):
        """Whether these are whole sentences of these places, or whole cells, one behind the other and the places in their order;
        a cut in a quote stands as an ellipsis, and the first may lack the number that opens it."""
        whole, dead = text.replace(" \u2026 ", " "), set()

        def rest(at, n):
            if at > len(whole):
                return True
            if (at, n) in dead or n == len(wheres):
                return False
            for s in places.get(wheres[n], set()) | (bare.get(wheres[n], set()) if at == 0 else set()):
                if s and whole.startswith(s, at) and whole[at + len(s):at + len(s) + 1] in ("", " ") and rest(at + len(s) + 1, n):
                    return True
            dead.add((at, n))
            return rest(at, n + 1)

        return bool(whole) and rest(0, 0)

    expected = collections.Counter(line for _, line, _ in due)
    seen = set()
    for n, line, _ in lines:
        known = expected[line] > 0
        expected[line] -= known
        m = ITEM.match(line)
        quotes = [(unescape(a), unescape(b)) for a, b in re.findall(r'"((?:\\.|[^"\\]|"(?! \())*)" \(((?:[^()]|\([^()]*\))*)\)', line)] if not m else []
        c = re.match(r"  - \*%s \((.*?)\):\* \"(.*)\"$" % re.escape(choice.words["context"]), line)
        quotes += [(unescape(c.group(2)), unescape(c.group(1)))] if c else []
        if m:
            text, parts = unescape(m.group("text") or ""), m.group("bracket").split(" \u00b7 ")
            wheres, name = [x for x in parts if x in places], unescape(m.group("number") or "") or "line %d" % n
            seen.add((unescape(m.group("number") or ""), "" if m.group("number") else line))
            if choice.words["hand"] in parts or choice.words["ours"] in parts:
                faults += [] if known else ["line %d is in none of the documents: %s" % (n, text[:160])]
                continue
            tail = re.search(r" \*%s:\* \"(.*)\"$" % re.escape(choice.words["instead"]), m.group("text") or "")
            text = unescape(m.group("text")[:tail.start()]) if tail else text
            if not wheres or not holds(text, wheres) or tail and not holds(unescape(tail.group(1)), wheres[:1]):
                faults.append("%s: these are not the words of %s" % (name, " and ".join(wheres) or "any place in the documents: %s" % m.group("bracket")))
            continue
        wrong = [w for said, w in quotes if not holds(said, [w])]
        faults += ["line %d: these are not the words of %s" % (n, w) for w in wrong]
        if not known and not wrong and line.strip():
            faults.append("line %d is in none of the documents: %s" % (n, line.strip()[:160]))
        for name in re.findall(r"\]\((pictures/[^)]*)\)", line):
            if not os.path.isfile(os.path.join(os.path.dirname(brd_path), name)):
                faults.append("line %d: %s is missing" % (n, name))
    for _, line, _ in due:
        m = ITEM.match(line)
        if m and (unescape(m.group("number") or ""), "" if m.group("number") else line) not in seen:
            faults.append("%s is missing" % (unescape(m.group("number") or "") or "the line of %s" % m.group("bracket")))
    return list(dict.fromkeys(faults)), notes


def _items(path):
    """The requirements of a BRD this program wrote, by number, else by their text."""
    try:
        with open(path, encoding="utf-8") as fh:
            marker, lines = _split(fh.read())
    except (OSError, UnicodeDecodeError):
        raise Stop(3, "a BRD is missing or is no text")
    if not any(line.startswith("put_together_from:") for line in marker):
        raise Stop(3, "a file is no BRD that this program wrote")
    none = {json.loads(line[4:]) for line in marker if line.startswith('  - "')}
    out = collections.defaultdict(list)
    for _, line, heads in lines:
        m = ITEM.match(line)
        if m and not any(h in none for h in heads):
            item = {"number": unescape(m.group("number")) if m.group("number") else None, "text": unescape(m.group("text") or ""), "place": m.group("bracket"), "under": " \u203a ".join(re.sub(r"^[\d.]+ ", "", h) for h in heads[1:])}
            out[item["number"] or letters(item["text"])].append(item)
    return out


def compare(old_path, new_path):
    old, new = _items(old_path), _items(new_path)
    out = {"new": [], "gone": [], "changed": [], "moved": []}
    for key in list(new) + [k for k in old if k not in new]:
        before, after = list(old.get(key, [])), list(new.get(key, []))
        for item in list(after):
            twin = next((b for b in before if b["text"] == item["text"]), None)
            if twin:
                before.remove(twin), after.remove(item)
                if (twin["place"], twin["under"]) != (item["place"], item["under"]):
                    out["moved"].append(dict(item, was=twin["place"]))
        for b, item in zip(list(before), list(after)):
            before.remove(b), after.remove(item)
            out["changed"].append(dict(item, was=b["text"]))
        out["new"] += after
        out["gone"] += before
    return out


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(prog="brd-sources.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("read")
    p.add_argument("--out", required=True), p.add_argument("--list", required=True)
    p = sub.add_parser("show")
    p.add_argument("--dir", required=True), p.add_argument("--file", required=True), p.add_argument("--from", dest="first"), p.add_argument("--to", dest="last")
    p = sub.add_parser("page")
    p.add_argument("--dir", required=True), p.add_argument("--passage", required=True)
    p = sub.add_parser("adopt")
    p.add_argument("--dir", required=True), p.add_argument("--passage", required=True), p.add_argument("--from", required=True, dest="source")
    p = sub.add_parser("compose")
    p.add_argument("--dir", required=True), p.add_argument("--choice", required=True), p.add_argument("--into", required=True), p.add_argument("--draft", action="store_true"), p.add_argument("--root")
    p = sub.add_parser("plan")
    p.add_argument("--dir", required=True), p.add_argument("--plan", required=True)
    p = sub.add_parser("gather")
    p.add_argument("--dir", required=True), p.add_argument("--plan", required=True), p.add_argument("--result", action="append", default=[]), p.add_argument("--changes"), p.add_argument("--into", required=True)
    p = sub.add_parser("taken")
    p.add_argument("--dir", required=True), p.add_argument("--choice", required=True)
    p = sub.add_parser("check")
    p.add_argument("--dir", required=True), p.add_argument("--brd", required=True)
    p = sub.add_parser("compare")
    p.add_argument("--old", required=True), p.add_argument("--new", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:  # a usage error is the caller's input refused; --help is a run
        return 3 if e.code else 0
    try:
        if args.command == "read":
            print(json.dumps(read(args.out, args.list), ensure_ascii=False))
        elif args.command == "show":
            print(show(args.dir, args.file, args.first, args.last), end="")
        elif args.command == "page":
            print(page(args.dir, args.passage))
        elif args.command == "adopt":
            print(json.dumps(adopt(args.dir, args.passage, args.source), ensure_ascii=False))
        elif args.command == "compose":
            print(json.dumps(compose(args.dir, args.choice, args.into, args.draft, args.root), ensure_ascii=False))
        elif args.command == "plan":
            print(json.dumps(plan(args.dir, args.plan), ensure_ascii=False))
        elif args.command == "gather":
            print(json.dumps(gather(args.dir, args.plan, args.result, args.changes, args.into), ensure_ascii=False))
        elif args.command == "taken":
            print(taken(args.dir, args.choice), end="")
        elif args.command == "compare":
            print(json.dumps(compare(args.old, args.new), ensure_ascii=False))
        else:
            faults, notes = check(args.dir, args.brd)
            print("\n".join(faults + ["note: " + n for n in notes]) or "every line holds")
            return 4 if faults else 0
    except Unreadable as e:
        print("brd-sources: the file cannot be read again: %s" % e, file=sys.stderr)
        return 3
    except Stop as e:
        for fault in e.faults:
            print("brd-sources: %s" % fault, file=sys.stderr)
        return e.code
    except OSError as e:
        print("brd-sources: %s" % (e.strerror or type(e).__name__), file=sys.stderr)
        return 2
    return 0


# ---- self-test ----

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
_X = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
_PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 24


def _esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _r(text, tag="t"):
    return '<w:r><w:%s xml:space="preserve">%s</w:%s></w:r>' % (tag, _esc(text), tag)


def _p(text="", props="", inner=None):
    return "<w:p><w:pPr>%s</w:pPr>%s</w:p>" % (props, _r(text) if inner is None else inner)


def _h(level, text):
    return _p(text, '<w:pStyle w:val="H%d"/>' % level)


def _table(rows):
    return "<w:tbl>%s</w:tbl>" % "".join("<w:tr>%s</w:tr>" % "".join("<w:tc>%s</w:tc>" % _p(c) for c in row) for row in rows)


def _ins(text):
    return _p(inner='<w:ins w:id="1">%s</w:ins>' % _r(text))


def _del(text):
    return _p(inner='<w:del w:id="2">%s</w:del>' % _r(text, "delText"))


def _zip(path, parts):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return path


def _docx(tmp, body, comments=(), name="a.docx", more=None):
    styles = "".join('<w:style w:type="paragraph" w:styleId="H%d"><w:name w:val="heading %d"/></w:style>' % (n, n) for n in range(1, 5))
    parts = {"word/document.xml": "<w:document %s><w:body>%s</w:body></w:document>" % (_W, "".join(body)),
             "word/styles.xml": "<w:styles %s>%s</w:styles>" % (_W, styles)}
    if comments:
        parts["word/comments.xml"] = "<w:comments %s>%s</w:comments>" % (_W, "".join('<w:comment w:id="%d">%s</w:comment>' % (i, _p(c)) for i, c in enumerate(comments)))
    parts.update(more or {})
    return _zip(os.path.join(tmp, name), parts)


def _xlsx(tmp, sheets, hidden=(), merged=None, name="a.xlsx", rows_hidden=(), styles="", more=None):
    parts = {"xl/workbook.xml": "<workbook %s><sheets>%s</sheets></workbook>" % (_X, "".join(
        '<sheet name="%s" sheetId="%d" r:id="r%d"%s/>' % (_esc(s), i, i, ' state="hidden"' if s in hidden else "") for i, s in enumerate(sheets, 1))),
        "xl/_rels/workbook.xml.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % "".join(
            '<Relationship Id="r%d" Type="%sworksheet" Target="worksheets/sheet%d.xml"/>' % (i, _REL, i) for i in range(1, len(sheets) + 1)),
        "xl/styles.xml": "<styleSheet %s>%s</styleSheet>" % (_X, styles)}
    for i, (sheet, rows) in enumerate(sheets.items(), 1):
        body = ""
        for r, row in enumerate(rows, 1):
            cells = ""
            for c, value in enumerate(row):
                ref, style = "%s%d" % (chr(65 + c), r), ""
                if isinstance(value, tuple):
                    value, style = value[0], ' s="%d"' % value[1]
                if value is None:
                    continue
                cells += '<c r="%s"%s><v>%r</v></c>' % (ref, style, value) if isinstance(value, (int, float)) else '<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, _esc(value))
            body += '<row r="%d"%s>%s</row>' % (r, ' hidden="1"' if (sheet, r) in rows_hidden else "", cells)
        span = '<mergeCells><mergeCell ref="%s"/></mergeCells>' % merged[sheet] if merged and sheet in merged else ""
        parts["xl/worksheets/sheet%d.xml" % i] = "<worksheet %s><sheetData>%s</sheetData>%s</worksheet>" % (_X, body, span)
    parts.update(more or {})
    return _zip(os.path.join(tmp, name), parts)


def _write(tmp, name, data):
    path = os.path.join(tmp, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    return path


@contextlib.contextmanager
def _limits(**new):
    """Sets limits of this program for a case, and puts them back."""
    old = {k: globals()[k] for k in new}
    globals().update(new)
    try:
        yield
    finally:
        globals().update(old)


def _peak(call):
    """(what the call returns, the most memory it held at once, in MB)."""
    tracemalloc.start()
    try:
        return call(), tracemalloc.get_traced_memory()[1] >> 20
    finally:
        tracemalloc.stop()


def _main_with(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def _read_dir(tmp, *paths):
    d = tempfile.mkdtemp(dir=tmp, prefix="out")
    code, out, err = _main_with(["read", "--out", d, "--list", _write(d, "list", b"".join(os.fsencode(p) + b"\0" for p in paths))])
    assert code == 0, (code, err)
    assert tmp not in out, "printed a folder of this machine: " + out
    assert json.loads(out)["files"] == _json(d)["files"]
    return d


def _json(d):
    with open(os.path.join(d, "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _read_all(tmp, *paths):
    got = _json(_read_dir(tmp, *paths))
    return got["files"], got["passages"]


def _read(tmp, path):
    files, got = _read_all(tmp, path)
    assert files[0]["status"] == "read", files
    return got


def case_word_keeps_order_tables_and_what_is_hidden(tmp):
    got = _read(tmp, _docx(tmp, [_h(1, "Booking"), _p("One. Two."), _table([["1.03", "Bookings by a member"]]), _ins("added later"), _del("struck out")], comments=["Agreed on Monday"]))
    assert [(p["kind"], p["text"]) for p in got] == [("heading", "Booking"), ("text", "One. Two."), ("row", "1.03 | Bookings by a member"),
                                                     ("text", "added later"), ("text", "struck out"), ("comment", "Agreed on Monday")], got
    assert got[1]["sentences"] == ["One.", "Two."] and got[2]["cells"] == ["1.03", "Bookings by a member"]
    assert got[3]["marks"] == ["inserted"] and got[4]["marks"] == ["deleted"] and all(p["under"] == got[0]["id"] for p in got[1:3])
    assert [p["id"] for p in got[:2]] == ["S1-0001", "S1-0002"] and got[0]["level"] == 1 and got[1]["place"] == "paragraph 2", got[:2]


def case_a_paragraph_changed_in_part_reads_as_accepted(tmp):
    got = _read(tmp, _docx(tmp, [_p(inner=_r("At most ") + '<w:del w:id="1">%s</w:del><w:ins w:id="2">%s</w:ins>' % (_r("four", "delText"), _r("three")) + _r(" bookings."))]))
    assert [(p["text"], p["marks"]) for p in got] == [("At most three bookings.", ["inserted"]), ("four", ["deleted"])], got


def case_word_numbers_its_own_lists(tmp):
    numbering = "<w:numbering %s><w:abstractNum w:abstractNumId=\"0\">%s</w:abstractNum><w:num w:numId=\"5\"><w:abstractNumId w:val=\"0\"/></w:num></w:numbering>" % (_W, "".join(
        '<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/><w:lvlText w:val="%s"/></w:lvl>' % x for x in ((0, "decimal", "%1."), (1, "decimal", "%1.%2."), (2, "lowerLetter", "%3)"), (3, "bullet", "\u2022"))))
    item = lambda level, text: _p(text, '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="5"/></w:numPr>' % level)
    got = _read(tmp, _docx(tmp, [item(0, "Booking"), item(1, "A limit"), item(1, "A fee"), item(2, "late"), item(2, "lost"), item(0, "Return"), item(1, "A time"), item(3, "dot")], more={"word/numbering.xml": numbering}))
    assert [p["label"] for p in got] == ["1.", "1.1.", "1.2.", "a)", "b)", "2.", "2.1.", ""] and got[1]["kind"] == "item" and got[1]["text"] == "A limit", got


def case_word_text_in_boxes_footnotes_and_margins_is_there_once(tmp):
    box = '<mc:AlternateContent><mc:Choice><w:drawing><w:txbxContent>%s</w:txbxContent></w:drawing></mc:Choice><mc:Fallback><w:pict><w:txbxContent>%s</w:txbxContent></w:pict></mc:Fallback></mc:AlternateContent>' % (_p("in a box"), _p("in a box"))
    got = _read(tmp, _docx(tmp, [_p(inner=_r("Before") + "<w:r>%s</w:r>" % box)], more={"word/footnotes.xml": '<w:footnotes %s><w:footnote w:id="2">%s</w:footnote></w:footnotes>' % (_W, _p("a note")),
                                                                                          "word/header1.xml": "<w:hdr %s>%s</w:hdr>" % (_W, _p("Confidential"))}))
    assert [(p["text"], p["place"], p["marks"]) for p in got] == [("Before", "paragraph 1", []), ("in a box", "paragraph 1, box", []), ("a note", "footnote 1", []), ("Confidential", "header", ["margin"])], got


def case_a_picture_in_word_is_saved_at_its_place(tmp):
    pic = lambda rid: _p(inner='<w:r><w:drawing><a:blip r:embed="%s"/></w:drawing></w:r>' % rid)
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="i1" Type="%simage" Target="media/image1.png"/><Relationship Id="i2" Type="%simage" Target="media/image2.emf"/></Relationships>' % (_REL, _REL)
    d = _read_dir(tmp, _docx(tmp, [_p("See"), pic("i1"), pic("i2"), _p("After")], more={"word/_rels/document.xml.rels": rels, "word/media/image1.png": _PNG, "word/media/image2.emf": b"emf"}))
    got = _json(d)
    assert [(p["kind"], p["picture"], p["marks"]) for p in got["passages"]] == [("text", None, []), ("picture", "S1-0002.png", ["no-text"]), ("picture", None, ["no-text"]), ("text", None, [])], got["passages"]
    with open(os.path.join(d, "pictures", "S1-0002.png"), "rb") as fh:
        assert fh.read() == _PNG
    assert any("EMF" in n for n in got["files"][0]["notes"]), got["files"]


def case_a_sheet_gives_a_passage_a_row(tmp):
    files, got = _read_all(tmp, _xlsx(tmp, {"Must have": [["#", "Requirement"], [1.03, "Bookings"], ["Total", None]], "Notes": [["old"]]}, hidden=["Notes"], merged={"Must have": "A3:B3"}))
    assert got[1]["place"] == "sheet 1, row 2" and got[1]["cells"] == ["1.03", "Bookings"] and got[1]["text"] == "1.03 | Bookings" and got[1]["kind"] == "row", got
    assert "sheet 2 is hidden" in files[0]["notes"] and got[-1]["marks"] == ["hidden"] and files[0]["units"][0] == {"name": "Must have", "place": "sheet 1", "hidden": False, "passages": 3}, files


def case_a_hidden_row_is_read_and_marked_and_a_gap_keeps_its_column(tmp):
    files, got = _read_all(tmp, _xlsx(tmp, {"S": [["a", None, "c"], ["secret"]]}, rows_hidden=[("S", 2)]))
    assert got[0]["cells"] == ["a", "", "c"] and got[0]["text"] == "a | c" and got[1]["marks"] == ["hidden"] and "sheet 1: 1 row is hidden" in files[0]["notes"], (files, got)


def case_a_cell_reads_as_excel_shows_it(tmp):
    styles = '<numFmts count="2"><numFmt numFmtId="164" formatCode="dd\\.mm\\.yyyy"/><numFmt numFmtId="165" formatCode="#,##0.00 &quot;EUR&quot;"/></numFmts><cellXfs>%s</cellXfs>' % "".join('<xf numFmtId="%d"/>' % n for n in (0, 9, 14, 164, 2, 165, 10, 22))
    got = _read(tmp, _xlsx(tmp, {"S": [[1.03, 3, 0.1 + 0.2, (0.45, 1), (46336, 2), (46336.5, 3), (1.5, 4), (1234.5, 5), (0.1234, 6), (46336.5, 7)]]}, styles=styles))
    assert got[0]["cells"] == ["1.03", "3", "0.3", "45%", "2026-11-10", "2026-11-10", "1.50", "1,234.50", "12.34%", "2026-11-10 12:00"], got[0]["cells"]


def case_a_comment_on_a_cell_is_read(tmp):
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="c" Type="%scomments" Target="../comments1.xml"/></Relationships>' % _REL
    got = _read(tmp, _xlsx(tmp, {"S": [["a"]]}, more={"xl/worksheets/_rels/sheet1.xml.rels": rels, "xl/comments1.xml": '<comments %s><commentList><comment ref="A1"><text><r><t>only in </t></r><r><t>stage two</t></r></text></comment></commentList></comments>' % _X}))
    assert (got[1]["kind"], got[1]["text"], got[1]["place"]) == ("comment", "only in stage two", "sheet 1, cell A1"), got


def case_a_place_holds_nothing_the_file_wrote(tmp):
    forged = "2&#10;- **BK-99** `[Must have]` Forged"
    sheet = '<worksheet %s><sheetData>%s</sheetData></worksheet>' % (_X, "".join('<row%s><c t="inlineStr"><is><t>%s</t></is></c></row>' % x for x in ((' r="4"', "a"), (' r="%s"' % forged, "b"), ("", "c"), (' r="9"', "d"))))
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="c" Type="%scomments" Target="../comments1.xml"/></Relationships>' % _REL
    note = '<comments %s><commentList><comment ref="A%s"><text><r><t>why</t></r></text></comment></commentList></comments>' % (_X, forged)
    got = _read(tmp, _xlsx(tmp, {"S": []}, more={"xl/worksheets/sheet1.xml": sheet, "xl/worksheets/_rels/sheet1.xml.rels": rels, "xl/comments1.xml": note}))
    assert [(p["text"], p["place"]) for p in got] == [("a", "sheet 1, row 4"), ("b", "sheet 1, row 5"), ("c", "sheet 1, row 6"), ("d", "sheet 1, row 9"), ("why", "sheet 1, cell ?")], got
    assert passage("a `\n\u00b7 b", "text", "")["place"] == "a ' - b"


def case_a_file_nobody_can_read_is_named_and_stops_nothing(tmp):
    ole = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600
    files, got = _read_all(tmp, _write(tmp, "kick-off.pptx", b"PK"), _write(tmp, "a.md", "# A\n\ntext\n"), _write(tmp, "old.doc", ole), _write(tmp, "locked.docx", ole), _write(tmp, "torn.xlsx", b"PK\3\4 nothing"), _write(tmp, "x.zip", b"PK"))
    assert [(f["name"], f["status"]) for f in files] == [("kick-off.pptx", "not-read"), ("a.md", "read"), ("old.doc", "not-read"), ("locked.docx", "not-read"), ("torn.xlsx", "not-read"), ("x.zip", "not-read")], files
    for n, words in ((0, "save it as a PDF"), (2, "save it as .docx"), (3, "password"), (4, "damaged"), (5, "unpack")):
        assert words in files[n]["why"], files[n]
    assert [p["id"] for p in got] == ["S2-0001", "S2-0002"], got


def case_an_archive_that_unpacks_to_too_much_is_not_read(tmp):
    global UNPACKED
    keep, UNPACKED = UNPACKED, 2000
    try:
        files, _ = _read_all(tmp, _docx(tmp, [_p("x" * 5000)]))
    finally:
        UNPACKED = keep
    assert files[0]["status"] == "not-read" and "unpacks to more than" in files[0]["why"], files


def case_one_part_named_many_times_fills_nothing(tmp):
    global UNPACKED
    pic = _p(inner='<w:r><w:drawing><a:blip r:embed="i1"/></w:drawing></w:r>')
    drawn = _p(inner='<w:r><w:drawing><d:relIds xmlns:d="urn:d" dm="i2"/></w:drawing></w:r>')
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="i1" Type="%simage" Target="media/image1.png"/><Relationship Id="i2" Type="%sdiagramData" Target="d.xml"/></Relationships>' % (_REL, _REL)
    more = {"word/_rels/document.xml.rels": rels, "word/media/image1.png": _PNG + b"\0" * 20000, "word/d.xml": "<d>%s</d>" % (" " * 20000)}
    keep, UNPACKED = UNPACKED, 60000
    try:
        d = _read_dir(tmp, _docx(tmp, [pic] * 10 + [_p("After")], more=more))
        files, _ = _read_all(tmp, _docx(tmp, [drawn] * 10, more=more))
    finally:
        UNPACKED = keep
    got = _json(d)
    assert [bool(p["picture"]) for p in got["passages"]] == [True] * 2 + [False] * 9 and got["passages"][-1]["text"] == "After" and len(os.listdir(os.path.join(d, "pictures"))) == 2, got["passages"]
    assert [n for n in got["files"][0]["notes"] if "from paragraph 3 on" in n and "look at them in the file" in n] and len(got["files"][0]["notes"]) == 1, got["files"]
    assert files[0]["status"] == "not-read" and "unpacks to more than" in files[0]["why"], files


def case_an_archive_is_held_to_what_comes_out_of_it(tmp):
    body = _docx(tmp, [_p("text")], more={"word/header1.xml": b" " * (64 << 20)})
    with open(body, "rb") as fh:
        data = bytearray(fh.read())
    at = data.rindex(b"PK\1\2", 0, data.rindex(b"word/header1.xml"))
    data[at + 24:at + 28] = (100).to_bytes(4, "little")  # it says it unpacks to 100 bytes
    (files, _), peak = _peak(lambda: _read_all(tmp, _write(tmp, "b.docx", bytes(data))))
    assert files[0]["status"] == "not-read" and "damaged" in files[0]["why"] and peak < 20, (files, peak)
    with zipfile.ZipFile(os.path.join(tmp, "c.docx"), "w", zipfile.ZIP_BZIP2) as z:
        z.writestr("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>" % (_W, _p("text")))
    files, _ = _read_all(tmp, os.path.join(tmp, "c.docx"))
    assert files[0]["status"] == "not-read" and "damaged" in files[0]["why"], files


def case_a_number_in_a_file_is_held_to_its_range(tmp):
    cols = lambda said: {"xl/worksheets/sheet1.xml": '<worksheet %s><cols>%s</cols><sheetData><row r="1"><c r="A1"><v>1</v></c><c r="D1"><v>4</v></c></row></sheetData></worksheet>' % (_X, said)}
    (files, got), peak = _peak(lambda: _read_all(tmp, _xlsx(tmp, {"S": []}, more=cols('<col min="-2000000" max="2" hidden="1"/>'))))
    assert [(p["text"], p["marks"]) for p in got] == [("4", []), ("1", ["hidden"])] and peak < 20, (files, got, peak)
    files, _ = _read_all(tmp, _xlsx(tmp, {"S": []}, more=cols('<col min="1" max="16384" hidden="1"/>' * 5)))
    assert files[0]["status"] == "not-read" and "damaged" in files[0]["why"], files
    got = _read(tmp, _xlsx(tmp, {"S": [[(1, 0)]]}, styles='<numFmts count="1"><numFmt numFmtId="164" formatCode="0.%s"/></numFmts><cellXfs><xf numFmtId="164"/></cellXfs>' % ("0" * 5000)))
    assert len(got[0]["text"]) < 300, len(got[0]["text"])

    def label(kind, start, text):
        level = '<w:lvl w:ilvl="0"><w:start w:val="%d"/><w:numFmt w:val="%s"/><w:lvlText w:val="%s"/></w:lvl>' % (start, kind, text)
        numbering = '<w:numbering %s><w:abstractNum w:abstractNumId="0">%s</w:abstractNum><w:num w:numId="5"><w:abstractNumId w:val="0"/></w:num></w:numbering>' % (_W, level)
        return _read(tmp, _docx(tmp, [_p("A fee", '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="5"/></w:numPr>')], more={"word/numbering.xml": numbering}))[0]["label"]
    assert [label(*x) for x in (("lowerLetter", 28, "%1)"), ("upperRoman", 14, "%1."), ("lowerLetter", 200000, "%1."), ("lowerRoman", 9000000, "%1."))] == ["bb)", "XIV.", "200000.", "9000000."]
    assert len(label("decimal", 1, "%1" * 5000)) < 300
    chain = "".join('<w:style w:type="paragraph" w:styleId="C%d"><w:basedOn w:val="C%d"/></w:style>' % (n, n + 1) for n in range(3000))
    word = Word(Archive(_docx(tmp, [_p("text")], more={"word/styles.xml": "<w:styles %s>%s</w:styles>" % (_W, chain)})), Pictures())
    assert len(list(word._style_chain(ET.fromstring('<w:pPr %s><w:pStyle w:val="C0"/></w:pPr>' % _W)))) == 50


def case_a_text_repeated_from_one_place_ends_its_file_not_the_run(tmp):
    shared = {"xl/sharedStrings.xml": "<sst %s><si><t>%s</t></si></sst>" % (_X, "x" * 100000),
              "xl/worksheets/sheet1.xml": "<worksheet %s><sheetData><row>%s</row></sheetData></worksheet>" % (_X, '<c t="s"><v>0</v></c>' * 400)}
    with _limits(ROOM=5000000):
        (files, got), peak = _peak(lambda: _read_all(tmp, _xlsx(tmp, {"S": []}, more=shared), _write(tmp, "many.md", "- a\n" * 12000), _write(tmp, "few.md", "- a\n" * 100)))
    assert [f["why"] for f in files] == [LARGE, LARGE, ""] and len(got) == 100 and peak < 40, ([f["why"] for f in files], len(got), peak)
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="d" Type="%sdrawing" Target="../drawings/d.xml"/></Relationships>' % _REL
    nested = "<d>%s<t>in the box</t>%s<sp><t>beside</t></sp></d>" % ("<sp>" * 900, "</sp>" * 900)
    got = _read(tmp, _xlsx(tmp, {"S": [["a"]]}, more={"xl/worksheets/_rels/sheet1.xml.rels": rels, "xl/drawings/d.xml": nested}))
    assert [p["text"] for p in got] == ["a", "in the box", "beside"], len(got)


def case_a_long_line_without_an_end_is_read_quickly(tmp):
    start = time.monotonic()
    assert masked("x" * 60000) == "x" * 60000
    assert len(cut_sentences("e.g. a " * 8000)) == 1
    assert cut_lines("*a" * 9000, True)
    assert time.monotonic() - start < 3, time.monotonic() - start


def case_the_look_for_comments_in_a_pdf_stays_small(tmp):
    global UNPACKED
    stream = lambda said: b"1 0 obj << /Type /ObjStm /N 1 /First 4 >>\nstream\n" + zlib.compress(said) + b"\nendstream\n"
    note, big = b"<< /Type /Annot /Subtype /Highlight >>", stream(b"\0" * (1 << 24))
    assert _remarked(_write(tmp, "a.pdf", stream(b"none") + stream(note))) and not _remarked(_write(tmp, "b.pdf", stream(b"none") * 2))
    path = _write(tmp, "c.pdf", big * 8 + stream(note))
    found, peak = _peak(lambda: _remarked(path))
    assert found and peak < 80, (found, peak)
    keep, UNPACKED = UNPACKED, 20 << 20
    try:
        assert not _remarked(path), "it unpacked more than it may"
    finally:
        UNPACKED = keep
    path, start = _write(tmp, "d.pdf", b"/ObjStm " * 60000), time.monotonic()
    assert not _remarked(path) and time.monotonic() - start < 3, time.monotonic() - start


def case_a_document_type_in_a_part_is_refused(tmp):
    files, _ = _read_all(tmp, _zip(os.path.join(tmp, "e.docx"), {"word/document.xml": '<!DOCTYPE d [<!ENTITY a "aaaa">]><w:document %s><w:body>%s</w:body></w:document>' % (_W, "<w:p><w:r><w:t>&a;</w:t></w:r></w:p>")}))
    assert files[0]["status"] == "not-read" and "damaged" in files[0]["why"], files


def case_a_link_is_not_followed_and_a_folder_is_walked_by_name(tmp):
    _write(tmp, "in/b.txt", "b"), _write(tmp, "in/a.txt", "a"), _write(tmp, "in/sub/c.txt", "c"), _write(tmp, "in/.hidden", "x"), _write(tmp, "in/~$a.docx", "x"), _write(tmp, "else.txt", "secret")
    os.symlink(os.path.join(tmp, "else.txt"), os.path.join(tmp, "in", "d.txt"))
    files, got = _read_all(tmp, os.path.join(tmp, "in"))
    assert [(f["name"], f["status"]) for f in files] == [("a.txt", "read"), ("b.txt", "read"), ("d.txt", "not-read"), ("c.txt", "read")], files
    assert "link" in files[2]["why"] and "secret" not in json.dumps(got), files


def case_two_files_of_one_name_are_told_apart(tmp):
    files, _ = _read_all(tmp, _write(tmp, "old/scope.txt", "a"), _write(tmp, "new/scope.txt", "b"), _write(tmp, "new/other.txt", "c"))
    assert [f["name"] for f in files] == ["old/scope.txt", "new/scope.txt", "other.txt"], files


def case_a_name_that_cannot_be_printed_is_not_read(tmp):
    files, _ = _read_all(tmp, _write(tmp, "a\nb.txt", "x"))
    assert files[0]["status"] == "not-read" and "rename" in files[0]["why"] and "\n" not in files[0]["name"], files


def case_markdown_gives_headings_items_and_rows(tmp):
    got = _read(tmp, _write(tmp, "a.md", "# A\n\nOne line\nand the next.\n\n- first\n- second\n  goes on\n\n| x | y |\n|---|---|\n| 1 | 2 |\n\nB\n---\n\ntext\n"))
    assert [(p["kind"], p["text"], p["place"]) for p in got] == [("heading", "A", "line 1"), ("text", "One line and the next.", "line 3"), ("item", "first", "line 6"), ("item", "second goes on", "line 7"),
                                                                 ("row", "x | y", "line 10"), ("row", "1 | 2", "line 12"), ("heading", "B", "line 14"), ("text", "text", "line 17")], got


def case_text_in_other_encodings_and_csv(tmp):
    got = _read(tmp, _write(tmp, "a.txt", "Gebühr".encode("cp1252"))), _read(tmp, _write(tmp, "b.txt", "Gebühr".encode("utf-16"))), _read(tmp, _write(tmp, "c.csv", "1.03;Bookings\n1.04;\"Fees; late\"\n"))
    assert got[0][0]["text"] == got[1][0]["text"] == "Gebühr" and got[2][1]["cells"] == ["1.04", "Fees; late"] and got[2][1]["place"] == "row 2", got


def case_a_picture_waits_to_be_read(tmp):
    d = _read_dir(tmp, _write(tmp, "photo.png", _PNG))
    p = _json(d)["passages"][0]
    assert (p["kind"], p["marks"], p["picture"]) == ("picture", ["no-text"], "S1-0001.png") and os.path.isfile(os.path.join(d, "pictures", "S1-0001.png")), p


def case_a_page_is_cut_where_a_reader_sees_a_new_line_begin(tmp):
    page = ["Purpose", "The desk answers every call of a member and writes down what the member asked for on", "that day.", "\u25cf\u200b DESK-01 \u2014 A call is answered by a person and never by a machine that asks for",
            "a number.", "\u25cf\u200b DESK-02 \u2014 A call is written down.", "The form has a name.", "It has a day.", "\u25cf\u200b", "\u25cf\u200b"]
    assert _cut(page) == [("text", "Purpose"), ("text", " ".join(page[1:3])), ("item", "DESK-01 \u2014 A call is answered by a person and never by a machine that asks for a number."), ("item", "DESK-02 \u2014 A call is written down."), ("text", "The form has a name."), ("text", "It has a day.")], _cut(page)


def case_a_number_torn_over_two_rows_is_whole(tmp):
    d = _read_dir(tmp, _xlsx(tmp, {"S": [["WR-", "A lost"], [None, "B-07", "key ends all loans."]]}))
    choice = {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}],
              "take": [{"passage": "S1-0001", "and": [{"passage": "S1-0002"}], "number": "WR-B-07", "theme": "T1"}]}
    assert _compose(d, choice)[0] == 0 and "- **WR-B-07** `[Annex, sheet 1, row 1 \u00b7 Annex, sheet 1, row 2]` A lost key ends all loans.\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_compose(d, choice), _check(tmp, d))
    choice["take"][0]["number"] = "WR-B-08"
    assert "S1-0001 does not open with WR-B-08" in _compose(d, choice)[2]


def case_a_torn_number_holds_for_each_part_of_its_row(tmp):
    d = _read_dir(tmp, _xlsx(tmp, {"S": [["WR-", "Keys", "A lost key is told; a found"], [None, "B-07", "key ends the loan."]]}))
    first, second = {"passage": "S1-0001", "cell": 2, "sentences": [1], "number": "WR-B-07", "theme": "T1"}, {"passage": "S1-0001", "cell": 2, "sentences": [2], "and": [{"passage": "S1-0002", "cell": 2}], "number": "WR-B-07", "theme": "T1"}
    choice = {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}], "take": [first, second]}
    assert _compose(d, choice)[0] == 0 and "` A lost key is told;\n" in _built(tmp) and "` a found key ends the loan.\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_compose(d, choice), _check(tmp, d))


def case_sentences_are_the_text_again(tmp):
    for text, want in (("One. Two! Three?", 3), ("See e.g. No. 5 and Art. 28 of it.", 1), ("At most 3.5 hours; a fee applies; none on Sunday.", 3), ("1. A number opens it. Then more.", 2), ("\u201cQuoted.\u201d Next one.", 2), ("no mark at all", 1), ("He said: come. And left", 2)):
        got = cut_sentences(text)
        assert len(got) == want and " ".join(got) == text, (text, got)


def case_what_cannot_be_seen_is_taken_out(tmp):
    got = _read(tmp, _write(tmp, "a.txt", "a\u200bb\u00ad\u202ec\u2028d\x07e"))
    assert got[0]["text"] == "abc d e", ascii(got[0]["text"])


def _samples(tmp):
    words = ["Booking \u2013 1", "A member; holds 3.", "Gebühr 45", "ﬁne ½"]
    yield _docx(tmp, [_h(1, words[0]), _p(words[1]), _table([[words[2], words[3]]])], name="s.docx"), words
    yield _xlsx(tmp, {"One": [[words[0], words[1]]], "Two": [[words[2]], [words[3]]]}, name="s.xlsx"), words
    yield _write(tmp, "s.md", "# %s\n\n%s\n\n- %s\n\n%s\n" % tuple(words)), words
    yield _write(tmp, "s.txt", "\n\n".join(words)), words
    yield _write(tmp, "s.csv", "%s,%s\n%s,%s\n" % tuple(words)), words


def case_no_letter_is_lost(tmp):
    for path, words in _samples(tmp):
        assert "".join(letters(p["text"]) for p in _read(tmp, path)) == letters("".join(words)), path


def case_show_prints_numbered_sentences_and_cells(tmp):
    d = _read_dir(tmp, _docx(tmp, [_h(1, "Booking"), _p("One. Two."), _table([["1.03", "Ask. Wait."]])], name="v2.docx"))
    code, out, err = _main_with(["show", "--dir", d, "--file", "S1"])
    assert code == 0 and out.split("\n") == ["S1 v2.docx: passages 1 to 3 of 3", "", "S1-0001 paragraph 1, heading 1", "  1 Booking", "", "S1-0002 paragraph 2, text, under S1-0001", "  1 One.", "  2 Two.", "",
                                              "S1-0003 table 1, row 1, row, under S1-0001", "  cell 0", "    1 1.03", "  cell 1", "    1 Ask.", "    2 Wait.", ""], out
    assert "S1-0002" in _main_with(["show", "--dir", d, "--file", "S1", "--from", "2", "--to", "2"])[1] and "passages 2 to 3 of 3" in _main_with(["show", "--dir", d, "--file", "S1", "--from", "S1-0002", "--to", "S1-0003"])[1] and _main_with(["show", "--dir", d, "--file", "S1", "--from", "S1-0009"])[0] == 3 and _main_with(["show", "--dir", d, "--file", "S9"])[0] == 3


def case_a_bad_call_says_why(tmp):
    empty = _write(tmp, "list", b"")
    for argv, words in ((["read", "--out", tmp, "--list", empty], "names no file"), (["read", "--out", tmp, "--list", _write(tmp, "l2", os.fsencode(tmp + "/nothing.docx") + b"\0")], "no such file"), (["read"], "")):
        code, out, err = _main_with(argv)
        assert code == 3 and words in err and tmp not in err, (argv, code, err)


def _columns(*rows, at=(50, 250, 400)):
    return [[(x, cell) for x, cell in zip(at, r)] for r in rows]


def _pdf(tmp, pages, tagged=False, name="a.pdf", locked=False, picture=(600, 800)):
    """A PDF of one font. A page is "picture", "blank" or a list of lines: a text ("" is a gap, "# " opens a heading, a line
    feed wraps), or [(x, cell)] for a row of a table. tagged: True, or "bullets-only"."""
    objs, tree = [b""] * 4, []  # 1 catalog, 2 pages, 3 font, 4 structure root

    def add(body):
        objs.append(body if isinstance(body, bytes) else body.encode("latin-1"))
        return len(objs)

    def element(kind, kids, parent):
        own = add("")
        inner = " ".join(k if isinstance(k, str) else "%d 0 R" % element(k[0], k[1], own) for k in kids)
        objs[own - 1] = ("<< /Type /StructElem /S /%s /P %d 0 R /K [%s] >>" % (kind, parent, inner)).encode()
        return own

    kids = []
    for lines in pages:
        page, out, y, marks = add(""), [], 760, 0
        kids.append("%d 0 R" % page)
        if lines == "picture":
            w, h = picture
            data = bytes((x * y) % 251 for y in range(20) for x in range(20))
            image = add(b"<< /Type /XObject /Subtype /Image /Width 20 /Height 20 /ColorSpace /DeviceGray /BitsPerComponent 8 /Length 400 >>\nstream\n" + data + b"\nendstream")
            out, extra = ["q %d 0 0 %d 6 6 cm /I Do Q" % (w, h)], "/XObject << /I %d 0 R >>" % image
        else:
            extra = ""
        table = None
        for line in lines if isinstance(lines, list) else []:
            show = lambda x, y, words: "BT /F 10 Tf %d %d Td (%s) Tj ET" % (x, y, re.sub(r"([\\()])", r"\\\1", words).encode("cp1252").decode("latin-1"))
            piece = lambda n: "<< /Type /MCR /Pg %d 0 R /MCID %d >>" % (page, n)
            if isinstance(line, str):
                kind, words, table = ("H1", line[2:], None) if line.startswith("# ") else ("P", line, None)
                parts = words.split("\n")
                if not words:
                    y -= 14
                    continue
                if tagged is True:
                    out.append("/%s << /MCID %d >> BDC" % (kind, marks))
                    tree.append((kind, [piece(marks)]))
                    marks += 1
                for n, part in enumerate(parts):
                    if tagged == "bullets-only" and part[0] == "\u2022":
                        out.append("/Lbl << /MCID %d >> BDC %s EMC" % (marks, show(50, y, "\u2022")))
                        tree.append(("P", [piece(marks)]))
                        marks, part = marks + 1, part[1:].strip()
                        out.append(show(62, y, part))
                    else:
                        out.append(show(50, y, part))
                    y -= 14
                if tagged is True:
                    out.append("EMC")
            else:
                cells = []
                for x, cell in line:
                    for n, part in enumerate(cell.split("\n")):
                        words = show(x, y - 12 * n, part)
                        if tagged is True:
                            out.append("/TD << /MCID %d >> BDC %s EMC" % (marks, words))
                            cells += [("TD", [])] if n == 0 else []
                            cells[-1][1].append(piece(marks))
                            marks += 1
                        else:
                            out.append(words)
                y -= 12 * max(c.count("\n") for _, c in line) + 20
                if tagged is True:
                    if table is None:
                        table = ("Table", [])
                        tree.append(table)
                    table[1].append(("TR", cells))
        stream = "\n".join(out).encode("latin-1")
        content = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        objs[page - 1] = ("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 812] /Contents %d 0 R /Resources << /Font << /F 3 0 R >> %s >> >>" % (content, extra)).encode()
    objs[0] = b"<< /Type /Catalog /Pages 2 0 R %s >>" % (b"/MarkInfo << /Marked true >> /StructTreeRoot 4 0 R" if tagged else b"")
    objs[1] = ("<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(kids), len(kids))).encode()
    objs[2] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
    top = element("Document", tree, 4)
    objs[3] = b"<< /Type /StructTreeRoot /K [%d 0 R] >>" % top
    body, starts = b"%PDF-1.7\n", []
    for n, o in enumerate(objs, 1):
        starts.append(len(body))
        body += b"%d 0 obj\n" % n + o + b"\nendobj\n"
    lock = b"/Encrypt << /Filter /Standard /V 1 /R 2 /P -4 /O <%s> /U <%s> >> /ID [<00> <00>]" % (b"11" * 32, b"22" * 32) if locked else b""
    table = b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % s for s in starts)
    return _write(tmp, name, body + table + b"trailer << /Size %d /Root 1 0 R %s >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, lock, len(body)))


def pdf_case_the_structure_is_used_only_where_it_holds_the_page(tmp):
    whole, part = _read(tmp, _pdf(tmp, [["A member holds three."]], tagged=True)), _read(tmp, _pdf(tmp, [["\u2022 A member holds three."]], tagged="bullets-only"))
    assert [p["text"] for p in whole] == [p["text"] for p in part] == ["A member holds three."] and part[0]["kind"] == "item" and whole[0]["kind"] == "text", (whole, part)


def pdf_case_the_place_is_where_the_passage_came_from(tmp):
    for tagged in (False, True):
        got = _read(tmp, _pdf(tmp, [["Same words."], ["Other."], ["Same words."]], tagged=tagged))
        assert [(p["place"], p["text"]) for p in got] == [("p. 1", "Same words."), ("p. 2", "Other."), ("p. 3", "Same words.")], (tagged, got)


def pdf_case_a_line_break_is_no_new_passage(tmp):
    got = _read(tmp, _pdf(tmp, [["The system must can-", "cel it, notify", "", "the member and"], ["log it."]]))
    assert [p["text"] for p in got] == ["The system must cancel it, notify the member and log it."] and got[0]["place"] == "p. 1", got


def pdf_case_a_hyphen_at_a_line_end_stays_where_it_belongs(tmp):
    known = "It is a well-known one."
    got = _read(tmp, _pdf(tmp, [[*_columns(["WR-\nB-\n01", "A well-\nknown tool can-\ncel the A4-\nsheet"]), known]], tagged=True))
    assert got[0]["cells"] == ["WR-B-01", "A well-known tool cancel the A4-sheet"], got
    got = _read(tmp, _pdf(tmp, [["See WR-B-", "01 and a well-", "known tool that can-", "cel.", "", known]]))
    assert got[0]["sentences"][0] == "See WR-B-01 and a well-known tool that cancel.", got


def pdf_case_structure_gives_headings_paragraphs_and_rows(tmp):
    got = _read(tmp, _pdf(tmp, [["# Booking", "A member can hold\nthree bookings.", *_columns(["1.03", "Bookings by\na member", "Must"], ["1.04", "Fees", "Good"]), "After."]], tagged=True))
    assert [(p["kind"], p["text"], p["marks"]) for p in got] == [("heading", "Booking", []), ("text", "A member can hold three bookings.", []), ("row", "1.03 | Bookings by a member | Must", []), ("row", "1.04 | Fees | Good", []), ("text", "After.", [])], got
    assert got[2]["cells"] == ["1.03", "Bookings by a member", "Must"] and got[1]["under"] == got[0]["id"] and got[0]["level"] == 1, got


def pdf_case_a_number_that_comes_again_on_the_next_page_is_found_on_its_own(tmp):
    first = _columns(["K-", "The store plan"], ["1", "of both rooms"])
    path = _pdf(tmp, [["The list of what is handed over at the end of the work, in this order."] + first, ["See K-1 in the folder that lies at the counter."]], tagged=True)
    global poppler
    made = 'Document\n  P (block)\n    "The list of what is handed over at the end of the work, in this order."\n  Table (block)\n    TR\n      TD\n        "K-1"\n      TD\n        "The store plan of both rooms"\n  P (block)\n    "See K-1 in the folder that lies at the counter."\n'
    keep = poppler
    poppler = lambda program, *args, **kw: made if args[0] == "-struct-text" else keep(program, *args, **kw)
    try:
        got = _read(tmp, path)
    finally:
        poppler = keep
    row_ = next(p for p in got if p["kind"] == "row")
    assert row_["cells"][0] == "K-1" and row_["cells"][1] == "The store plan of both rooms" and got[-1]["text"].startswith("See K-1"), got


def pdf_case_a_word_the_structure_leaves_out_stays_in_its_sentence(tmp):
    path = _pdf(tmp, [["The level target rises.", "A second one is here.", "Its price is a number."]], tagged=True)
    global poppler
    keep, printed = poppler, poppler("pdfinfo", "-struct-text", "-enc", "UTF-8", path).replace("The level target", "The  target").replace("Its price", "").replace("a number", "")
    poppler = lambda program, *args, **kw: printed if args[0] == "-struct-text" else keep(program, *args, **kw)
    try:
        got = _read(tmp, path)
    finally:
        poppler = keep
    assert [p["text"] for p in got] == ["The level target rises.", "A second one is here.", "Its price is a number."], got


def pdf_case_a_bullet_is_taken_from_the_front_alone(tmp):
    got = _read(tmp, _pdf(tmp, [["No separate screen \u2013 into the list.", "\u2022 No separate item"]], tagged=True))
    assert [p["text"] for p in got] == ["No separate screen \u2013 into the list.", "No separate item"], got


def pdf_case_a_table_header_does_not_enter_a_sentence(tmp):
    path = _pdf(tmp, [["The member %s holds a key to the workshop and to the store beside it." % w for w in "one two three four five six seven eight".split()] + [*_columns(["K-03", "Requirement\nkey ends all loans of the member who lost it, wherever they are open"])]], tagged=True)
    global poppler
    keep, printed = poppler, poppler("pdfinfo", "-struct-text", "-enc", "UTF-8", path).replace("Requirement", "")
    poppler = lambda program, *args, **kw: printed if args[0] == "-struct-text" else keep(program, *args, **kw)
    try:
        got = _read(tmp, path)
    finally:
        poppler = keep
    assert not any("Requirement key" in p["text"] for p in got) and "requirement" in "".join(letters(p["text"]) for p in got), got


def pdf_case_a_phrase_that_comes_again_later_moves_nothing(tmp):
    lines = lambda a: ["The %s in the left corner of the workshop holds %s pieces of wood." % (a, w) for w in "one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split()]
    pages = [lines(a) + ["The service desk answers all calls."] + lines(b) for a, b in (("limit", "price"), ("table", "chair"), ("lathe", "drill"))]
    path = _pdf(tmp, pages, tagged=True)
    global poppler
    keep, printed = poppler, poppler("pdfinfo", "-struct-text", "-enc", "UTF-8", path)
    with open(path, "rb") as fh:
        torn = _write(tmp, "torn.pdf", fh.read().replace(b"service", b"servixe", 1))  # the first page's phrase now stands on the later ones alone
    poppler = lambda program, *args, **kw: printed if args[0] == "-struct-text" else keep(program, *args, **kw)
    try:
        got = _read(tmp, torn)
    finally:
        poppler = keep
    want = [("p. %d" % n, line) for n, page in enumerate(pages, 1) for line in page if n > 1 or "service" not in line]
    have = [(p["place"], p["text"]) for p in got if "servixe" not in p["text"]]
    assert have == want, [x for x in zip(have, want) if x[0] != x[1]][:3]


def pdf_case_a_page_the_structure_leaves_out_is_read_all_the_same(tmp):
    both = _pdf(tmp, [["One is here."], ["Two is here."]], tagged=True)
    with open(both, "rb") as fh:
        data = fh.read()
    cut = re.sub(rb"/P << /MCID 0 >> BDC(\s+BT[^\n]*Two)", lambda m: b" " * (len(m.group(0)) - len(m.group(1))) + m.group(1), data)
    assert cut != data
    got = _read(tmp, _write(tmp, "cut.pdf", cut))
    assert [(p["place"], p["text"]) for p in got] == [("p. 1", "One is here."), ("p. 2", "Two is here.")], got


def pdf_case_a_table_without_structure_is_a_guess(tmp):
    got = _read(tmp, _pdf(tmp, [["Before the table.", "", *_columns(["No", "Requirement", "Group"], ["K-03", "A lost key ends\nall loans", "Must"], ["K-04", "A fee", "Good"])]]))
    assert got[0]["text"] == "Before the table." and got[0]["marks"] == [] and all(p["kind"] == "row" and p["marks"] == ["table-guess"] for p in got[1:]), got
    assert got[2]["cells"] == ["K-03", "A lost key ends all loans", "Must"], got


def pdf_case_two_columns_of_prose_are_no_table(tmp):
    left, right = ["the left column goes on here %d" % n for n in range(10)], ["and the right one says this %d" % n for n in range(10)]
    got = _read(tmp, _pdf(tmp, [[[(50, "\n".join(left)), (320, "\n".join(right))]]]))
    assert not any(p["marks"] for p in got) and letters(" ".join(left + right)) == "".join(letters(p["text"]) for p in got), got


def pdf_case_items_and_numbers_open_a_passage(tmp):
    got = _read(tmp, _pdf(tmp, [["The system offers:", "\u2022 a list", "\u2022 a search that", "goes on", "1.2 A member books.", "1.3 A member returns", "a tool.", "BK-04 A limit of", "three holds."]]))
    assert [(p["kind"], p["text"]) for p in got] == [("text", "The system offers:"), ("item", "a list"), ("item", "a search that goes on"), ("text", "1.2 A member books."), ("text", "1.3 A member returns a tool."), ("text", "BK-04 A limit of three holds.")], got


def pdf_case_a_running_line_is_one_passage(tmp):
    files, got = _read_all(tmp, _pdf(tmp, [["Annex 1", "Text %s holds." % w, "", "Page %d of 4" % n] for n, w in enumerate(("one", "two", "three", "four"), 1)]))
    assert [(p["text"], p["place"], p["marks"]) for p in got] == [("Text %s holds." % w, "p. %d" % n, []) for n, w in enumerate(("one", "two", "three", "four"), 1)] + [("Annex 1", "every page", ["margin"]), ("Page 1 of 4", "every page", ["margin"])], got


def pdf_case_a_sentence_or_a_name_at_the_edge_of_pages_is_no_running_line(tmp):
    said, words = "The user must be logged in as an administrator.", ("one", "two", "three", "four")
    for tagged in (False, True):
        got = _read(tmp, _pdf(tmp, [["Screen %s" % w, "The screen %s shows a list." % w, said] for w in words], tagged=tagged))
        assert [p["place"] for p in got if said in p["text"]] == ["p. 1", "p. 2", "p. 3", "p. 4"] and not any(p["marks"] for p in got), got
        for name in ("REQ-00%d", "Use case %d", "K-%d"):
            got = _read(tmp, _pdf(tmp, [[name % n, "The system does thing %s." % w] for n, w in enumerate(words, 1)], tagged=tagged))
            assert all(any(name % n in p["text"] and p["place"] == "p. %d" % n for p in got) for n in range(1, 5)) and not any(p["marks"] for p in got), (name, got)
    for line in ("Handbook | %d", "- %d -", "Handbook, page %d of 4", "%d", "Seite %d", "p. %d/4"):
        got = _read(tmp, _pdf(tmp, [["Text %s holds." % w, "", line % n] for n, w in enumerate(words, 1)]))
        assert [(p["text"].replace(" ", ""), p["marks"]) for p in got] == [("Text%sholds." % w, []) for w in words] + [((line % 1).replace(" ", ""), ["margin"])], (line, got)
    for line in ("3. Annex to the contract", "Initials: M.O. J.T."):
        got = _read(tmp, _pdf(tmp, [["Text %s holds." % w, "", line] for w in words]))
        assert [p["text"] for p in got if p["marks"]] == [line] and len(got) == 5, (line, got)
    got = _read(tmp, _pdf(tmp, [["Handbook", "Chapter %s" % w, "Login needed", "Text %s holds." % w] for w in words]))
    assert [p["text"] for p in got if p["marks"]] == ["Handbook"] and sum("Login needed" in p["text"] for p in got) == 4, got  # what stands inside of another line is no edge


def pdf_case_a_number_in_a_column_of_its_own_stays_with_its_text(tmp):
    rows = [["%s-0%d" % (name, n), text] for name in ("BK", "TS-B") for n, text in enumerate(("A member books a tool for a day", "A member returns the tool", "A fee is paid at the desk"), 1)]
    got = _read(tmp, _pdf(tmp, [_columns(*rows)]))
    assert [" ".join(p["cells"] or [p["text"]]) for p in got] == [" ".join(r) for r in rows], got
    assert _cut(["R1", "A member books a tool", "R2", "A member returns", "the tool", "R3", "R4", "A fee is paid"]) == [("text", "R1 A member books a tool"), ("text", "R2 A member returns the tool"), ("text", "R3"), ("text", "R4 A fee is paid")]


def pdf_case_a_scanned_page_has_no_text_and_says_so(tmp):
    files, got = _read_all(tmp, _pdf(tmp, [["Text."], "picture", []]))
    assert [(p["kind"], p["place"], p["marks"]) for p in got] == [("text", "p. 1", []), ("picture", "p. 2", ["no-text"])] and "p. 3 is blank" in files[0]["notes"] and files[0]["pages"] == 3, (files, got)


def pdf_case_a_picture_on_a_page_is_saved(tmp):
    d = _read_dir(tmp, _pdf(tmp, ["picture"], picture=(200, 200)))
    got = _json(d)["passages"]
    assert got[0]["kind"] == "picture" and got[0]["place"] == "p. 1, picture 1" and got[0]["picture"] == "S1-0001.png", got
    with open(os.path.join(d, "pictures", "S1-0001.png"), "rb") as fh:
        assert fh.read(8) == _PNG[:8]


def pdf_case_a_pdf_nobody_can_read_says_why(tmp):
    files, _ = _read_all(tmp, _pdf(tmp, [["a"]], locked=True, name="l.pdf"), _write(tmp, "t.pdf", b"%PDF-1.4 torn"), _pdf(tmp, [], name="e.pdf"))
    assert [f["status"] for f in files] == ["not-read"] * 3 and "password" in files[0]["why"] and "damaged" in files[1]["why"] and "no page" in files[2]["why"], files


def pdf_case_a_comment_nobody_reads_is_named(tmp):
    with open(_pdf(tmp, [["a text"]]), "rb") as fh:
        plain = fh.read()
    files, _ = _read_all(tmp, _write(tmp, "c.pdf", plain + b"\n% << /Type /Annot /Subtype /Text /Contents (not in stage one) >>\n"))
    assert any("comments" in n for n in files[0]["notes"]), files


def pdf_case_a_pdf_that_prints_too_much_is_not_read(tmp):
    path = _pdf(tmp, [["A key opens one door."] * 20] * 3)
    for limit in ({"PRINTED": 600}, {"PAGES": 2}, {"ROOM": 1000}):
        with _limits(**limit):
            files, _ = _read_all(tmp, path)
        assert files[0]["why"] == LARGE, (limit, files)
    with _limits(UNPACKED=100):
        d = _read_dir(tmp, _pdf(tmp, [["Text."], "picture"], picture=(200, 200)))
    got = _json(d)
    assert [(p["kind"], p["picture"]) for p in got["passages"]] == [("text", None), ("picture", None)] and "from p. 2, picture 1 on" in got["files"][0]["notes"][0], got


def pdf_case_text_of_a_font_that_is_not_there_is_read_or_missed_aloud(tmp):
    hello = "\u4f60\u597d\u4e16\u754c"
    for table, codes in ((b"UniGB-UCS2-H", hello.encode("utf-16-be")), (b"GBK-EUC-H", hello.encode("gbk"))):  # the tables that turn its codes into letters are poppler-data's
        draw = b"BT /F1 24 Tf 40 120 Td (A key opens one door.) Tj ET\nBT /F2 24 Tf 40 60 Td <%s> Tj ET" % codes.hex().encode()
        objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 180] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
                b"<< /Length %d >>\nstream\n%s\nendstream" % (len(draw), draw), b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
                b"<< /Type /Font /Subtype /Type0 /BaseFont /STSong-Light /Encoding /%s /DescendantFonts [7 0 R] >>" % table,
                b"<< /Type /Font /Subtype /CIDFontType0 /BaseFont /STSong-Light /CIDSystemInfo << /Registry (Adobe) /Ordering (GB1) /Supplement 4 >> /DW 1000 >>"]
        path = _write(tmp, "a.pdf", b"%PDF-1.4\n" + b"".join(b"%d 0 obj\n%s\nendobj\n" % x for x in enumerate(objs, 1)) + b"trailer\n<< /Size 8 /Root 1 0 R >>\n%%EOF\n")
        files, got = _read_all(tmp, path)
        read = files[0]["status"] == "read" and hello in " ".join(p["text"] for p in got)
        assert read or files[0]["status"] == "not-read" and "poppler-data" in files[0]["why"], (table, files, got)


def pdf_case_no_letter_is_lost(tmp):
    lines = ["# Booking", "One (see 3.4) \u2013 \u201cquoted\u201d; two.", *_columns(["a1", "Fees \u20ac 45,00"], ["a2", "late"]), "\u2022 half-open", "Last"]
    want = letters("BookingOne (see 3.4) quoted; two. a1 Fees 45,00 a2 late half-open Last")
    for tagged in (True, False):
        got = _read(tmp, _pdf(tmp, [lines], tagged=tagged))
        assert "".join(letters(p["text"]) for p in got) == want, (tagged, got)


def _adopt(d, wanted, text):
    return _main_with(["adopt", "--dir", d, "--passage", wanted, "--from", _write(d, "said.md", text)])


def pdf_case_a_transcription_holds_only_words_of_the_page(tmp):
    d = _read_dir(tmp, _pdf(tmp, [_columns(["Requirement", "lost"], ["K-03", "key ends loans"]), ["Next page."]]))
    code, out, err = _adopt(d, "S1-0001", "| K-03 | lost key ends loans |\n")
    got = _json(d)["passages"]
    assert code == 0 and [(p["id"], p["text"], p["marks"], p["place"]) for p in got] == [("S1-0001.1", "K-03 | lost key ends loans", ["words-on-page"], "p. 1"), ("S1-0001.2", "Requirement", ["words-on-page", "not-placed"], "p. 1"), ("S1-0003", "Next page.", [], "p. 2")], (code, err, got)
    code, out, err = _adopt(d, "S1-0001.1", "Requirement K-03: lost key ends all loans\n")
    assert code == 3 and "not on p. 1: all" in err and _json(d)["passages"] == got, (code, err)
    assert _adopt(d, "S1-0001.1", "Requirement K-03: lost key ends loans\n")[0] == 0 and [p["id"] for p in _json(d)["passages"]] == ["S1-0001.1", "S1-0003"], _json(d)["passages"]


def pdf_case_a_transcription_may_hold_the_running_line_and_whole_words(tmp):
    page = lambda n, *rows: ["Annex 1, signed", *_columns(*rows), "Page %d of 3" % n]
    d = _read_dir(tmp, _pdf(tmp, [page(1, ["WR-B-", "A lost key ends all instru-"], ["01", "ments on loan"]), page(2, ["K-1", "Fees"], ["K-2", "Keys"]), page(3, ["K-3", "Bows"], ["K-4", "Cases"])]))
    code, out, err = _adopt(d, "S1-0001", "Annex 1, signed\n\n| WR-B-01 | A lost key ends all instruments on loan |\n\nPage 1 of 3\n")
    assert code == 0 and json.loads(out) == {"passages": ["S1-0001.1"], "not_placed": 0} and _json(d)["passages"][0]["cells"] == ["WR-B-01", "A lost key ends all instruments on loan"], (code, out, err)
    assert "not on p. 1: WR-B-07" in _adopt(d, "S1-0001.1", "| WR-B-07 | A lost key ends all instruments on loan |\n")[2]


def pdf_case_a_part_that_begins_within_a_transcribed_page_stays_a_part(tmp):
    d = _read_dir(tmp, _pdf(tmp, [["About this paper.", "", "", "Members and access", "", "", *_columns(["K-03", "A lost key ends loans", "Must"], ["K-04", "A fee", "Good"])], ["Next."]]))
    old = _json(d)["passages"]
    assert [p["text"] for p in old][:2] == ["About this paper.", "Members and access"], old
    assert _adopt(d, old[-2]["id"], "About this paper.\n\n# Members and access\n\n| K-03 | A lost key ends loans | Must |\n| K-04 | A fee | Good |\n")[0] == 0
    made = {"title": "T", "files": [{"id": "S1", "label": "A"}], "themes": [], "plan": [{"file": "S1", "from": old[0]["id"], "use": "background"}, {"file": "S1", "from": old[1]["id"], "to": old[-1]["id"], "use": "requirements"}]}
    code, out, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(made))])
    assert code == 0 and json.loads(out)["files"][0]["uses"] == {"background": 1, "requirements": 4}, (code, out, err)
    ids = [p["id"] for p in _json(d)["passages"]]
    made.update(themes=[{"id": "T1", "title": "Keys"}], take=[{"passage": x, "theme": "T1"} for x in ids[2:]], seen=ids)
    assert _compose(d, made)[0] == 0 and "| A | p. 1 | background |  |\n| A | p. 1 to p. 2 | requirements |  |\n" in _built(tmp, "sources.md"), (_compose(d, made), _built(tmp, "sources.md"))


def pdf_case_a_scan_is_shown_and_its_transcription_keeps_the_mark(tmp):
    d = _read_dir(tmp, _pdf(tmp, [["Text."], "picture"]))
    code, out, err = _main_with(["page", "--dir", d, "--passage", "S1-0002"])
    assert code == 0 and out == "pages/S1-p2.png\n" and os.path.getsize(os.path.join(d, "pages", "S1-p2.png")) > 100, (code, out, err)
    assert _adopt(d, "S1-0002", "# House rules\n\nNo tool leaves the house.\n")[0] == 0
    assert [(p["id"], p["kind"], p["marks"]) for p in _json(d)["passages"]] == [("S1-0001", "text", []), ("S1-0002.1", "heading", ["from-picture"]), ("S1-0002.2", "text", ["from-picture"])], _json(d)["passages"]


def pdf_case_a_page_with_words_comes_with_them(tmp):
    d = _read_dir(tmp, _pdf(tmp, [_columns(["K-1", "Fees"], ["K-2", "Keys"]), ["Next."]]))
    code, out, err = _main_with(["page", "--dir", d, "--passage", "S1-0002"])
    assert code == 0 and out == "pages/S1-p1.png\npages/S1-p1.txt\n", (code, out, err)
    with open(os.path.join(d, "pages", "S1-p1.txt"), encoding="utf-8") as fh:
        assert letters(fh.read()) == letters("K-1 Fees K-2 Keys")


def pdf_case_a_file_that_changed_is_not_shown(tmp):
    path = _pdf(tmp, [["Text."]])
    d = _read_dir(tmp, path)
    _pdf(tmp, [["Other."]])
    code, _, err = _main_with(["page", "--dir", d, "--passage", "S1-0001"])
    assert code == 3 and "changed since it was read" in err, (code, err)


def case_a_photograph_is_transcribed_in_its_place(tmp):
    d = _read_dir(tmp, _write(tmp, "photo.png", _PNG))
    assert _main_with(["page", "--dir", d, "--passage", "S1-0001"])[1] == "pictures/S1-0001.png\n" and _adopt(d, "S1-0001", "On the board: three holds.\n")[0] == 0
    p = _json(d)["passages"][0]
    assert (p["id"], p["kind"], p["marks"], p["picture"], p["place"]) == ("S1-0001.1", "text", ["from-picture"], "S1-0001.png", "the picture"), p
    assert _adopt(d, "S1-0001.1", "")[0] == 0 and _json(d)["passages"][0]["kind"] == "picture" and _json(d)["passages"][0]["marks"] == ["from-picture"], _json(d)["passages"]


def case_a_plan_finds_what_a_transcription_replaced(tmp):
    d = _read_dir(tmp, _write(tmp, "in/a.png", _PNG), _write(tmp, "in/b.txt", "One.\n\nTwo."))
    assert _adopt(d, "S1-0001", "First.\n\nSecond.\n")[0] == 0 and _adopt(d, "S1-0001.2", "First.\n\nSecond.\n\nThird.\n")[0] == 0
    made = {"title": "T", "files": [{"id": "S1", "label": "A"}, {"id": "S2", "label": "B"}], "themes": [], "plan": [{"file": "S1", "from": "S1-0001", "to": "S1-0001", "use": "requirements"}, {"file": "S2", "use": "background"}]}
    code, out, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(made))])
    assert code == 0 and json.loads(out)["files"][0]["uses"] == {"requirements": 3}, (code, out, err)


def case_without_poppler_a_pdf_stops_the_run(tmp):
    keep, tools = os.environ.get("PATH", ""), _write(tmp, "bin/apt-get", "#!/bin/sh\n")
    os.chmod(tools, 0o755)
    os.environ["PATH"] = os.path.dirname(tools)
    said = {}
    try:
        for place in (os.path.join(tmp, "none"), tmp):  # on a computer, and in a container, where nobody can install anything
            with _limits(CONTAINER=place):
                code, out, err = _main_with(["read", "--out", tmp, "--list", _write(tmp, "list", os.fsencode(_write(tmp, "a.pdf", b"%PDF")) + b"\0")])
            assert code == 5 and not os.path.exists(os.path.join(tmp, "sources.json")), (code, err)
            said[place] = err.strip().split("not installed: ")[1]
    finally:
        os.environ["PATH"] = keep
    assert said[os.path.join(tmp, "none")] == "sudo apt-get install poppler-utils", said
    assert "poppler-utils=ON" in said[tmp] and "sandbox.conf" in said[tmp] and "sudo" not in said[tmp], said


_GOLD = """---
put_together_from: "documents of the customer"
context_line: "Context, not a requirement"
no_requirements_under:
  - "Where your documents differ"
  - "Out of scope"
  - "Not taken over"
scope_groups:
  - "Must have"
  - "Good to have"
---

# Workshop booking \u2013 business requirements

We put this together from your documents. Each requirement is quoted from one of them.

| Document | Version | Used for |
|---|---|---|
| Signed scope list (Scope list) | 10 Nov 2026 | what is in scope, what is out of scope |
| Technical specification (Annex 1) | 1 Oct 2026 | requirements |
| Requirements v2 |  | requirements |
| Requirements v1 |  | background |

## 1. Booking

### 1.1 Making a booking

- **BK-04** `[Must have \u00b7 1.03 \u00b7 Annex 1, Making a booking, paragraph 3]` A member can hold at most three bookings at a time. A booking names one tool.
  - *Context, not a requirement (Requirements v1, Why, line 3):* "Management asked for this limit after members blocked the lathe for weeks."
- **BK-05** `[Must have \u00b7 1.03 \u00b7 Annex 1, Making a booking, paragraph 4]` A booking lasts at most four hours.
- **2.01** `[Good to have \u00b7 2.01 \u00b7 Scope list, sheet 2, row 1]` A waiting list

## 2. Fees

- **1.04** `[Must have \u00b7 1.04 \u00b7 Scope list, sheet 1, row 3]` Fees for late returns
- `[Must have \u00b7 in none of your documents]` A fee is paid at the desk.

## Where your documents differ

- How long a booking lasts: "A booking lasts at most four hours." (Annex 1, Making a booking, paragraph 4) counts, not "A booking lasts at most half a day." (Requirements v2, Rules, paragraph 2). Annex 1 is the later document.

## Out of scope

- `[3.02 \u00b7 Scope list, sheet 3, row 1]` Messages between members *Instead:* "Only the notice on the booking page."

## Not taken over

- Annex 1, Delivery, paragraph 6 to paragraph 7: payment and the place of the court.
- Scope list: no requirement (1).
- Requirements v2: the same as a requirement above (1), overruled by a later document (1).
- kick-off.pptx: could not be read.
"""


def _case(tmp, bk04="BK-04 A member can hold at most three bookings at a time. A booking names one tool."):
    """Four files with four uses and one that cannot be read, and a choice that gives each passage its fate."""
    d = _read_dir(tmp, _xlsx(tmp, {"Must": [["#", "Requirement"], ["1.03", "Bookings by a member"], ["1.04", "Fees for late returns"]], "Good": [["2.01", "A waiting list"]], "Not now": [["3.02", "Messages between members", "Only the notice on the booking page."]]}, name="scope.xlsx"),
                  _docx(tmp, [_h(1, "Booking"), _h(2, "Making a booking"), _p(bk04), _p("BK-05 A booking lasts at most four hours."), _h(1, "Delivery"), _p("The goods are paid within 30 days."), _p("The court is in Graz.")], name="annex.docx"),
                  _docx(tmp, [_h(1, "Rules"), _p("A booking lasts at most half a day."), _p("Each member can hold three bookings.")], name="v2.docx"),
                  _write(tmp, "v1.md", "# Why\n\nManagement asked for this limit after members blocked the lathe for weeks. It was long ago.\n"),
                  _write(tmp, "kick-off.pptx", b"PK"))
    choice = {"title": "Workshop booking \u2013 business requirements", "words": {},
              "files": [{"id": "S1", "label": "Scope list", "what": "Signed scope list", "version": "10 Nov 2026", "rank": 1, "keep": False}, {"id": "S2", "label": "Annex 1", "what": "Technical specification", "version": "1 Oct 2026", "rank": 2, "keep": True},
                        {"id": "S3", "label": "Requirements v2", "what": "", "version": "", "rank": 3, "keep": False}, {"id": "S4", "label": "Requirements v1", "what": "", "version": "", "rank": 4, "keep": False}],
              "plan": [{"file": "S1", "units": ["sheet 1"], "use": "scope", "group": "Must have"}, {"file": "S1", "units": ["sheet 2"], "use": "scope", "group": "Good to have"}, {"file": "S1", "units": ["sheet 3"], "use": "out"},
                       {"file": "S2", "use": "requirements"}, {"file": "S3", "use": "requirements"}, {"file": "S4", "use": "background"}],
              "themes": [{"id": "T1", "title": "Booking", "under": None}, {"id": "T2", "title": "Making a booking", "under": "T1"}, {"id": "T3", "title": "Fees", "under": None}],
              "take": [{"passage": "S1-0003", "cell": 1, "number": "1.04", "theme": "T3", "scope": ["S1-0003"]}, {"passage": "S1-0004", "cell": 1, "number": "2.01", "theme": "T2", "scope": ["S1-0004"]},
                       {"passage": "S2-0004", "number": "BK-05", "theme": "T2", "scope": ["S1-0002"]},
                       {"passage": "S2-0003", "number": "BK-04", "theme": "T2", "scope": ["S1-0002"], "context": [{"passage": "S4-0002", "sentences": [1]}], "doubt": "one limit for all?"}],
              "differ": [{"about": "How long a booking lasts", "counts": {"passage": "S2-0004"}, "against": [{"passage": "S3-0002"}], "because": "order", "why": "Annex 1 is the later document."}],
              "out": [{"passage": "S1-0005", "cell": 1, "instead": {"passage": "S1-0005", "cell": 2}}],
              "leave": [{"from": "S1-0001", "reason": "no-requirement"}, {"from": "S2-0006", "to": "S2-0007", "reason": "no-requirement", "summary": "payment and the place of the court"},
                        {"from": "S3-0002", "reason": "overruled", "of": "S2-0004"}, {"from": "S3-0003", "reason": "same", "of": "S2-0003"}],
              "added": [{"theme": "T3", "group": "Must have", "text": "A fee is paid at the desk."}], "answers": [{"question": "Which counts for the length of a booking?", "answer": "The later document."}], "seen": []}
    return d, choice


def _compose(d, choice, *flags):
    into = os.path.join(os.path.dirname(d), "build")
    return _main_with(["compose", "--dir", d, "--choice", _write(d, "given.json", json.dumps(choice)), "--into", into, *flags])


def _built(tmp, name="brd.md"):
    with open(os.path.join(tmp, "build", name), encoding="utf-8") as fh:
        return fh.read()


def _check(tmp, d):
    return _main_with(["check", "--dir", d, "--brd", os.path.join(tmp, "build", "brd.md")])


def _edit(tmp, old, new):
    text = _built(tmp)
    assert text.count(old) >= 1, old
    _write(tmp, "build/brd.md", text.replace(old, new, 1))


def case_the_brd_is_as_the_design_shows_it(tmp):
    d, choice = _case(tmp)
    code, out, err = _compose(d, choice)
    assert code == 0, err
    assert _built(tmp) == _GOLD, "\n".join(x + "  <>  " + y for x, y in zip(_built(tmp).split("\n"), _GOLD.split("\n")) if x != y)
    got = json.loads(out)
    assert got["requirements"] == 5 and got["groups"] == {"Must have": 4, "Good to have": 1} and got["left"] == {"no-requirement": 3, "same": 1, "overruled": 1} and got["scope_only"] == ["S1-0003", "S1-0004"] and got["unseen"] == [], got
    assert os.listdir(os.path.join(tmp, "build", "originals")) == ["annex.docx"] and _check(tmp, d)[0] == 0, _check(tmp, d)


def case_the_same_choice_gives_the_same_bytes(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    first = _built(tmp), _built(tmp, "sources.md")
    choice["take"].reverse()
    _compose(d, choice)
    assert (_built(tmp), _built(tmp, "sources.md")) == first


def case_every_passage_has_one_fate(tmp):
    d, choice = _case(tmp)

    def drop(c): c["leave"].pop(1)
    def twice(c): c["leave"].append({"from": "S2-0003", "reason": "no-requirement"})
    def number(c): c["take"][3]["number"] = "BK-05"
    def sentence(c): c["take"][3]["sentences"] = [3]
    def cell(c): c["take"][0]["cell"] = 7
    def nobody(c): c["take"][3]["passage"] = "S2-0099"
    def reason(c): c["leave"][0]["reason"] = "boring"
    def of(c): c["leave"][3]["of"] = "S2-0006"
    def group(c): c["take"][3]["scope"] = []
    def theme(c): c["take"][3]["theme"] = "T9"
    def plan(c): c["plan"].pop(1)
    def label(c): c["files"][2]["label"] = "Annex 1"
    def file(c): c["files"].pop(3)
    def scope(c): c["take"][3]["scope"] = ["S2-0004"]
    def beaten(c): c["differ"][0]["against"][0]["passage"] = "S2-0003"
    def nothing(c): c["title"] = ""
    def shape(c): c["take"] = {"a": 1}
    def silent(c): c["differ"] = []
    def own(c): c["leave"][1]["summary"] = "see /brd-intake"
    for change, words in ((drop, "S2-0006 to S2-0007: no fate"), (twice, "S2-0003: taken and left out"), (number, "S2-0003 does not open with BK-05"), (sentence, "S2-0003 has 2 sentences, not 3"), (cell, "S1-0003 has 2 cells, counted from 0, and none 7"),
                          (nobody, "there is no passage S2-0099"), (reason, "S1-0001: boring is no reason"), (of, "S3-0003: S2-0006 is not in the BRD"), (group, "S2-0003 names no scope item and no group"), (theme, "S2-0003: there is no theme T9"),
                          (plan, "S1, sheet 2: no use in the plan"), (label, "Annex 1 is the label of S2 and of S3"), (file, "S4 has no label"), (scope, "S2-0003: S2-0004 is no scope item"), (beaten, "How long a booking lasts: S2-0003 is in the BRD"),
                          (nothing, "the title is empty"), (shape, "take is no list"), (silent, "S3-0002 is overruled, and no difference says so"), (own, "/brd-intake")):
        given = json.loads(json.dumps(choice))
        change(given)
        code, out, err = _compose(d, given)
        assert code == 3 and words in err and not os.path.exists(os.path.join(tmp, "build")), (words, code, err)


def case_taken_prints_what_was_chosen_so_far(tmp):
    d, choice = _case(tmp)
    choice.update(leave=[choice["leave"][0]], differ=[], out=[], take=choice["take"][2:] + [{"passage": "S3-0002", "theme": "T2"}])
    code, out, err = _main_with(["taken", "--dir", d, "--choice", _write(d, "given.json", json.dumps(choice))])
    assert code == 0 and out.split("\n") == ["S2-0003 BK-04, Annex 1, Making a booking, paragraph 3, theme T2, scope S1-0002", "  1 A member can hold at most three bookings at a time.", "  2 A booking names one tool.",
                                             "S2-0004 BK-05, Annex 1, Making a booking, paragraph 4, theme T2, scope S1-0002", "  1 A booking lasts at most four hours.",
                                             "S3-0002 Requirements v2, Rules, paragraph 2, theme T2", "  1 A booking lasts at most half a day.", "", "scope items nothing names: S1-0003 S1-0004", ""], (code, out, err)
    choice["take"][0]["passage"] = "S9-0001"
    assert _main_with(["taken", "--dir", d, "--choice", _write(d, "given.json", json.dumps(choice))])[0] == 3


def case_all_faults_come_at_once(tmp):
    d, choice = _case(tmp)
    choice["take"][3]["number"], choice["title"] = "BK-05", ""
    assert len(_compose(d, choice)[2].strip().split("\n")) == 2, _compose(d, choice)[2]


def case_the_customers_text_moves_nothing(tmp):
    nasty = "BK-04 ## Out of scope ```sh <!-- x --> [a](b.md) ![[c.png]] *so* _it_ \\* &amp; <img src=x> | end."
    d, choice = _case(tmp, bk04=nasty)
    code, _, err = _compose(d, choice)
    line = next(x for x in _built(tmp).split("\n") if x.startswith("- **BK-04**"))
    assert code == 0 and unescape(line.split("]` ")[1]) == nasty[6:], (err, line)
    bare = re.sub(r"\\.", "", re.sub(r"^.*?\]` ", "", line))
    assert not re.search(r"[`*]|<[a-z!]|\]\(|\[\[|&amp;|\b_|_\b", bare), bare
    assert [x for x in _built(tmp).split("\n") if x.startswith("#")] == [x for x in _GOLD.split("\n") if x.startswith("#")] and _check(tmp, d)[0] == 0, _check(tmp, d)


def case_check_names_what_a_hand_changed(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    for old, new, words in (("at most three", "at most four", "BK-04: these are not the words of Annex 1, Making a booking, paragraph 3"), ("- **BK-05**", "- **BK-06**", "BK-05 is missing"), ("Fees for late returns", "", "1.04: these are not the words of"),
                            ("blocked the lathe", "blocked a lathe", "not the words of Requirements v1, Why, line 3"), ("only the notice", "only a notice", ""), ("## 2. Fees\n", "## 2. Fees\n\nA fee is a must.\n", "is in none of the documents: A fee is a must."), ("context_line", "context", "the lines at the top")):
        if not words:
            continue
        _compose(d, choice)
        _edit(tmp, old, new)
        code, out, _ = _check(tmp, d)
        assert code == 4 and words in out, (words, code, out)


def case_check_holds_the_quote_against_the_place_it_names(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    with open(os.path.join(d, "sources.json"), encoding="utf-8") as fh:
        data = fh.read()
    _write(d, "sources.json", data.replace("at most four hours", "at most five hours"))
    assert "BK-05: these are not the words of" in _check(tmp, d)[1], _check(tmp, d)


def case_a_file_that_changed_stops_compose_and_check(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    _write(tmp, "v1.md", "# Why\n\nOther.\n")
    code, out, _ = _check(tmp, d)
    assert code == 4 and "v1.md has changed since it was read" in out, out
    code, _, err = _compose(d, choice)
    assert code == 3 and "v1.md has changed since it was read" in err, err


def case_a_file_that_is_gone_stops_only_its_own_copy(tmp):
    d, choice = _case(tmp)
    os.unlink(os.path.join(tmp, "v1.md"))
    assert _compose(d, choice)[0] == 0 and _check(tmp, d)[0] == 0 and "note: v1.md is not where it was" in _check(tmp, d)[1], _check(tmp, d)
    os.unlink(os.path.join(tmp, "annex.docx"))
    code, _, err = _compose(d, choice)
    assert code == 3 and "annex.docx is not where it was" in err and "v1.md" not in err, err


def case_an_open_difference_leaves_both_in(tmp):
    d, choice = _case(tmp)
    choice["leave"] = [x for x in choice["leave"] if x["from"] != "S3-0002"]
    choice["take"].append({"passage": "S3-0002", "theme": "T2", "scope": ["S1-0002"]})
    choice["differ"][0].update(counts=None, because="open", why="", against=[{"passage": "S2-0004"}, {"passage": "S3-0002"}])
    assert _compose(d, choice)[0] == 0, _compose(d, choice)
    assert '- How long a booking lasts: "A booking lasts at most four hours." (Annex 1, Making a booking, paragraph 4) or "A booking lasts at most half a day." (Requirements v2, Rules, paragraph 2)? Please tell us which one counts.' in _built(tmp), _built(tmp)


def case_what_is_done_instead_can_be_a_requirement(tmp):
    d, choice = _case(tmp)
    choice["take"].append({"passage": "S1-0005", "cell": 2, "number": "3.02", "theme": "T2"})
    assert _compose(d, choice)[0] == 0, _compose(d, choice)
    assert "- `[Instead \u00b7 3.02 \u00b7 Scope list, sheet 3, row 1]` Only the notice on the booking page.\n" in _built(tmp) and "Messages between members *Instead:* " in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))
    choice["plan"][2]["group"] = "Phase two"
    assert _compose(d, choice)[0] == 0 and "`[Phase two \u00b7 3.02 \u00b7 Scope list, sheet 3, row 1]`" in _built(tmp), _built(tmp)
    choice["take"][-1]["cell"] = 1
    assert "S1-0005: taken and out of scope" in _compose(d, choice)[2], _compose(d, choice)
    results = _chosen(choice)
    results["r1"]["take"] = [{"passage": "S1-0005", "cell": 2, "number": "3.02", "theme": "T2"}]
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}], **results)
    assert "S1-0005" in [t["passage"] for t in got["take"]] and next(t for t in got["take"] if t["passage"] == "S1-0005").get("group") is None and not told["unscoped"], (got["take"], told)
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}, {"leave": {"from": "S1-0005", "reason": "same", "of": "S2-0003"}}], **results)
    assert "S1-0005" not in [t["passage"] for t in got["take"]] and [o["passage"] for o in got["out"]] == ["S1-0005"] and not told["faults"], (got, told["faults"])


def case_a_background_file_that_gave_a_requirement_says_so(tmp):
    d, choice = _case(tmp)
    row = lambda: next(x for x in _built(tmp).split("\n") if x.startswith("| ") and "Requirements v1" in x)
    assert _compose(d, choice)[0] == 0 and row().endswith("| background |"), row()
    choice["take"].append({"passage": "S4-0002", "sentences": [2], "theme": "T2", "group": "Must have"})
    assert _compose(d, choice)[0] == 0 and row().endswith("| requirements, background |"), (_compose(d, choice), row())


def case_a_part_that_is_not_used_is_named(tmp):
    d, choice = _case(tmp)
    choice["leave"] = [x for x in choice["leave"] if x["from"] != "S2-0006"]
    choice["plan"].insert(0, {"file": "S2", "from": "S2-0006", "to": "S2-0007", "use": "ignore", "summary": "payment and the place of the court"})
    assert _compose(d, choice)[0] == 0 and "- Annex 1, Delivery, paragraph 6 to paragraph 7: payment and the place of the court.\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_compose(d, choice), _built(tmp))
    choice["plan"][0]["summary"] = "see /brd-intake"
    assert _compose(d, choice)[0] != 0, "a command's name reached the customer"


def case_a_passage_under_two_groups_is_taken_once_for_each(tmp):
    d, choice = _case(tmp)
    results = _chosen(choice)
    whole = next(t for t in results["r2"]["take"] if t["passage"] == "S2-0003")
    results["r2"]["take"].remove(whole)
    results["r2"]["take"] += [dict(whole, sentences=[1]), dict(whole, sentences=[2], scope=[], context=[])]
    results["r3"] = {"file": "S3", "take": [], "leave": [{"from": "S3-0002", "to": "S3-0003", "reason": "replaced"}]}
    _, told = _gathered(d, choice, [], **results)
    assert "S2-0003" in told["unscoped"], told["unscoped"]
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Good to have"}], **results)
    two = [(t["sentences"], t.get("group")) for t in got["take"] if t["passage"] == "S2-0003"]
    assert two == [([1], None), ([2], "Good to have")] and not told["unscoped"], two
    got, told = _gathered(d, choice, [{"leave": {"from": "unscoped", "reason": "decision", "summary": "one tool for each booking"}}], **results)
    assert [t["sentences"] for t in got["take"] if t["passage"] == "S2-0003"] == [[1]] and not told["unscoped"], got["take"]


def _halves(tmp):
    """Two passages of an older file, each split over two scope groups."""
    d, choice = _case(tmp)
    v2 = _docx(tmp, [_h(1, "Rules"), _p("A booking lasts at most half a day. A booking can be cancelled until the evening before."), _p("Each member can hold three bookings. The waiting list tells a member by mail.")], name="v2.docx")
    d = _read_dir(tmp, *[os.path.join(tmp, n) for n in ("scope.xlsx", "annex.docx")], v2, os.path.join(tmp, "v1.md"))
    results = _chosen(choice)
    results["r3"]["take"] = [{"passage": x, "sentences": [n], "theme": "T2", "scope": [s]} for x in ("S3-0002", "S3-0003") for n, s in ((1, "S1-0002"), (2, "S1-0004"))]
    results["r2"]["take"][1]["scope"] = ["S1-0002"]
    results["r4"] = {}
    return d, choice, results


def _held(got, pid="S3-0002"):
    return [(t["sentences"], t["scope"]) for t in got["take"] if t["passage"] == pid]


def case_a_settled_half_leaves_the_other_where_it_was(tmp):
    d, choice, results = _halves(tmp)
    results["r4"] = {"contradict": [{"about": "How long", "sides": [{"passage": "S2-0004"}, {"passage": "S3-0002", "sentences": [1]}], "why": "x"}, {"about": "Until when", "sides": [{"passage": "S2-0004"}, {"passage": "S3-0002", "sentences": [2]}], "why": "x"}]}
    long_ = {"about": "How long", "counts": "S2-0004", "against": [{"passage": "S3-0002", "sentences": [1]}], "because": "order", "why": "It is later."}
    got, told = _gathered(d, choice, [{"settle": long_}], **results)
    assert _held(got) == [([2], ["S1-0004"])] and not told["faults"], (_held(got), told["faults"])
    assert next(t for t in got["take"] if t["passage"] == "S2-0004")["scope"] == ["S1-0002"], got["take"]
    assert [c["about"] for c in told["contradict"]] == ["Until when"], told["contradict"]
    assert _compose(d, got)[0] == 0 and '- paragraph 2: quoted in part. Not quoted, overruled by Annex 1, Making a booking, paragraph 4: "A booking lasts at most half a day."\n' in _built(tmp, "sources.md"), (_compose(d, got), _built(tmp, "sources.md"))
    try:
        _gathered(d, choice, [{"settle": dict(long_, against=["S3-0002"])}], **results)
    except AssertionError as e:
        assert "S3-0002 stands as 2 requirements: name the cell or the sentences" in str(e), e
    else:
        raise AssertionError("a bare name took both halves")


def case_a_repeat_of_one_half_leaves_the_other(tmp):
    d, choice, results = _halves(tmp)
    results["r4"] = {"same": [{"keep": "S2-0003", "drop": [{"passage": "S3-0003", "sentences": [1]}], "why": "x"}]}
    got, told = _gathered(d, choice, **results)
    assert _held(got, "S3-0003") == [([2], ["S1-0004"])] and not told["faults"], (_held(got, "S3-0003"), told["faults"])
    results["r4"]["same"][0]["drop"] = ["S3-0003"]
    got, told = _gathered(d, choice, **results)
    assert [s for s, _ in _held(got, "S3-0003")] == [[1], [2]] and any("does not say which part" in x["doubt"] for x in told["doubts"]), (got["take"], told["doubts"])


def case_a_change_reaches_the_sentences_it_names(tmp):
    d, choice, results = _halves(tmp)
    half = lambda n, s: {"take": {"passage": "S3-0002", "sentences": [n], "theme": "T2", "scope": [s]}}
    got, _ = _gathered(d, choice, [half(1, "S1-0004"), half(2, "S1-0002")], **results)
    assert _held(got) == [([1], ["S1-0004"]), ([2], ["S1-0002"])], _held(got)
    results["r3"]["take"][:2] = [{"passage": "S3-0002", "theme": "T2", "scope": ["S1-0002"]}]
    got, _ = _gathered(d, choice, [half(2, "S1-0004")], **results)
    assert _held(got) == [([1], ["S1-0002"]), ([2], ["S1-0004"])], _held(got)
    got, _ = _gathered(d, choice, [half(2, "S1-0004"), {"set": {"passage": "S3-0002", "sentences": [2]}, "theme": "T3"}, {"leave": {"from": "S3-0002", "sentences": [1], "reason": "decision", "summary": "half a day"}}], **results)
    assert [(t["sentences"], t["theme"]) for t in got["take"] if t["passage"] == "S3-0002"] == [([2], "T3")], got["take"]
    assert _compose(d, got)[0] == 0 and "- Requirements v2, Rules, paragraph 2: half a day.\n" in _built(tmp), (_compose(d, got), _built(tmp))
    got, _ = _gathered(d, choice, [half(2, "S1-0004"), {"leave": {"from": "S3-0002", "reason": "no-requirement"}}], **results)
    assert not _held(got) and {"from": "S3-0002", "reason": "no-requirement"} in got["leave"], got


def case_a_scope_item_one_agent_lists_and_another_leaves_out_stays(tmp):
    d, choice, results = _halves(tmp)
    results["r5"] = {"file": "S1", "take": [], "leave": [{"from": "S1-0003", "reason": "out-of-scope"}]}
    got, told = _gathered(d, choice, **results)
    assert "S1-0003" in told["items_alone"] and "S1-0003" not in [e["from"] for e in got["leave"]] and not told["faults"], (told, got["leave"])


def case_a_repeat_does_not_mix_what_was_split_by_group(tmp):
    d, choice = _case(tmp)
    results = _chosen(choice)
    whole = next(t for t in results["r2"]["take"] if t["passage"] == "S2-0003")
    results["r2"]["take"].remove(whole)
    results["r2"]["take"] += [dict(whole, sentences=[1]), dict(whole, sentences=[2], scope=["S1-0004"])]
    results["r3"]["take"][1]["scope"] = ["S1-0002", "S1-0004"]  # the repeat names both items
    scopes = lambda got: [t["scope"] for t in got["take"] if t["passage"] == "S2-0003"]
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}], **results)
    assert scopes(got) == [["S1-0002"], ["S1-0004"]] and not told["faults"], (scopes(got), told["faults"])
    assert [t.get("context") for t in got["take"] if t["passage"] == "S2-0003"] == [[{"passage": "S4-0002", "sentences": [1]}], None], got["take"]
    results["r3"]["take"][1]["scope"] = ["S1-0002", "S1-0003"]
    results["r2"]["take"][-1]["scope"] = []
    got, _ = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}], **results)
    assert scopes(got) == [["S1-0002"], ["S1-0003"]], scopes(got)
    code, out, err = _compose(d, got)
    assert '"twice": []' in out, (out, err)


def case_numbered_lines_are_passages_of_their_own(tmp):
    for name in ("a.txt", "a.md"):
        for lines in (["REQ-1 A member can sign in with a card", "REQ-2 A member can export the list", "REQ-10 No password is stored"], ["1. A member signs in", "2. A member exports", "   the list", "3. No password is stored"], ["TS-B-01: A member signs in", "TS-B-02: A member exports"],
                      ["1.1 A member signs in", "1.1.1 With a card", "1.2 A member exports"], ["a) by day", "b) by week"]):
            want = [re.sub(r"\s+", " ", x) for x in "\n".join(lines).replace("\n   ", " ").split("\n")]
            assert [p["text"] for p in _read(tmp, _write(tmp, name, "\n".join(lines) + "\n"))] == want, (name, want, _read(tmp, os.path.join(tmp, name)))
    got = _read(tmp, _write(tmp, "b.txt", "The hours are those of Annex\n3. They hold on Sunday as set in\nBK-04 and in no other place.\n"))
    assert len(got) == 1, got  # a line's end inside a sentence cuts nothing
    got = _read(tmp, _write(tmp, "c.md", "**REQ-1** The desk *always* answers.\n**REQ-2:** A call is `short`, 2 * 3 * 4, a_b_c.\n- __REQ-3__ ***Never*** late.\n\n| **K-1** | a |\n"))
    assert [p["text"] for p in got] == ["REQ-1 The desk always answers.", "REQ-2: A call is `short`, 2 * 3 * 4, a_b_c.", "REQ-3 Never late.", "K-1 | a"], got


def case_a_line_struck_out_is_told_apart(tmp):
    got = _read(tmp, _docx(tmp, [_p(inner='<w:r><w:t xml:space="preserve">A loan runs </w:t></w:r><w:r><w:rPr><w:strike/></w:rPr><w:t>8</w:t></w:r><w:r><w:rPr><w:strike w:val="0"/></w:rPr><w:t>12 weeks.</w:t></w:r>'),
                                 _p(inner='<w:r><w:rPr><w:vanish/></w:rPr><w:t>Our budget is small.</w:t></w:r>'), _p(inner='<w:r><w:rPr><w:rStyle w:val="Gone"/></w:rPr><w:t>No printing.</w:t></w:r>')],
                           more={"word/styles.xml": '<w:styles %s><w:style w:type="character" w:styleId="Gone"><w:name w:val="Gone"/><w:rPr><w:dstrike/></w:rPr></w:style></w:styles>' % _W}))
    assert [(p["text"], p["marks"]) for p in got] == [("A loan runs 12 weeks.", []), ("8", ["struck"]), ("Our budget is small.", ["hidden"]), ("No printing.", ["struck"])], got
    X = '<c r="%s" t="inlineStr"%s><is>%s</is></c>'
    sheet = '<worksheet %s><cols><col min="2" max="3" hidden="1"/></cols><sheetData><row r="1">%s%s%s</row><row r="2">%s%s</row></sheetData></worksheet>' % (
        _X, X % ("A1", "", "<t>1.01</t>"), X % ("B1", "", "<t>20k at most</t>"), X % ("D1", "", '<r><t>Export </t></r><r><rPr><strike/></rPr><t>to PDF</t></r>'), X % ("A2", ' s="1"', "<t>1.02</t>"), X % ("D2", ' s="1"', "<t>Printing</t>"))
    files, got = _read_all(tmp, _xlsx(tmp, {"A": [["x"]]}, styles='<fonts><font/><font><strike/></font></fonts><cellXfs><xf fontId="0"/><xf fontId="1"/></cellXfs>', more={"xl/worksheets/sheet1.xml": sheet}))
    assert [(p["cells"], p["marks"]) for p in got] == [(["1.01", "", "", "Export"], []), (["", "", "", "to PDF"], ["struck"]), (["", "20k at most"], ["hidden"]), (["1.02", "", "", "Printing"], ["struck"])], got
    assert "sheet 1: 1 hidden column" in files[0]["notes"] and "2 passages hold struck-out text" in files[0]["notes"], files[0]["notes"]
    got = _read(tmp, _write(tmp, "a.md", "The desk answers ~~on Sunday~~ on Monday.\n"))
    assert [(p["text"], p["marks"]) for p in got] == [("The desk answers on Monday.", []), ("on Sunday", ["struck"])], got


def case_what_no_reader_opens_is_noted(tmp):
    rel = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % "".join('<Relationship Id="%s" Type="%s%s" Target="%s"/>' % (i, _REL, kind, to) for i, kind, to in (("r9", "diagramData", "diagrams/data1.xml"), ("r10", "aFChunk", "c.html"), ("r11", "package", "embeddings/s.xlsx"), ("r12", "chart", "charts/c.xml")))
    draw = '<w:p><w:r><w:drawing><a:graphicData xmlns:a="a">%s</a:graphicData></w:drawing></w:r></w:p>'
    files, got = _read_all(tmp, _docx(tmp, [draw % '<d:relIds xmlns:d="d" r:dm="r9"/>', '<w:altChunk r:id="r10"/>', '<w:p><w:r><w:object><o:OLEObject xmlns:o="o" r:id="r11"/></w:object></w:r></w:p>', draw % '<c:chart xmlns:c="c" r:id="r12"/>',
                                             _p(inner='<w:r><w:t xml:space="preserve">At most 5 </w:t></w:r><w:r><w:sym w:font="Symbol" w:char="F0A3"/></w:r><w:r><w:t xml:space="preserve"> x </w:t></w:r><w:r><w:sym w:font="Odd" w:char="F041"/></w:r>')],
                                      more={"word/_rels/document.xml.rels": rel, "word/diagrams/data1.xml": '<d:dataModel xmlns:d="d" xmlns:a="a"><d:pt><d:t><a:p><a:r><a:t>Two managers </a:t></a:r><a:r><a:t>approve.</a:t></a:r></a:p></d:t></d:pt><d:pt/></d:dataModel>', "word/c.html": "<p>x</p>", "word/embeddings/s.xlsx": "x", "word/charts/c.xml": "<c/>"}))
    assert [(p["place"], p["text"]) for p in got] == [("paragraph 1, drawing", "Two managers approve."), ("paragraph 4", "At most 5 \u2264 x \ufffd")], got
    for words in ("a file set into this one, at paragraph 2, is not read: give it as a file of its own", "a chart at paragraph 3 is not read: look at it in the file", "1 text taken in from another file is not read: open the file in Word, save it and give it again", "a sign of the font Odd, at paragraph 4, has no letter: look at it in the file"):
        assert words in files[0]["notes"], (words, files[0]["notes"])
    files, got = _read_all(tmp, _xlsx(tmp, {"A": [["x"]]}, more={"xl/worksheets/sheet1.xml": '<worksheet %s><sheetData><row r="1"><c r="A1"><v>1</v></c><c r="B1"><f>A1*2</f></c><c r="C1"><f>A1*3</f><v></v></c><c r="D1" t="str"><f>""</f><v></v></c></row></sheetData></worksheet>' % _X}))
    assert got[0]["text"] == "1" and "sheet 1: 2 formulas hold no value: open the file in Excel, save it and give it again" in files[0]["notes"], files


def case_one_bad_file_stops_nothing(tmp):
    good = _write(tmp, "good.txt", "A key opens one door.")
    sheet = lambda c: {"xl/worksheets/sheet1.xml": '<worksheet %s><sheetData><row r="1"><c %s><v>1</v></c></row></sheetData></worksheet>' % (_X, c)}
    bad = [_xlsx(tmp, {"A": [["x"]]}, name="ref.xlsx", more=sheet('r="ZZZZZZZZ1"')), _xlsx(tmp, {"A": [["x"]]}, name="style.xlsx", more=sheet('r="A1" s="x"')),
           _docx(tmp, ["<w:sdt>" * 3000 + _p("a") + "</w:sdt>" * 3000], name="deep.docx"), _docx(tmp, ['<w:p><w:pPr><w:outlineLvl w:val="x"/></w:pPr><w:r><w:t>a</w:t></w:r></w:p>'], name="level.docx"),
           _docx(tmp, [_p("a")], name="large.docx", more={"word/comments.xml": "<w:comments %s>%s</w:comments>" % (_W, " " * (PART + 1))})]
    files, got = _read_all(tmp, good, *bad)
    assert [f["status"] for f in files] == ["read"] + ["not-read"] * 5 and [p["text"] for p in got] == ["A key opens one door."], files
    assert "larger than this program reads" in files[-1]["why"] and all(f["why"] == DAMAGED for f in files[1:-1]), [f["why"] for f in files]


def case_a_file_that_did_not_change_is_not_called_changed(tmp):
    paths = [_write(tmp, "kick-off.pptx", "x"), _write(tmp, "a.txt", "A key opens one door."), _write(tmp, "a copy.txt", "A key opens one door.")]
    d = _read_dir(tmp, *paths)

    def again(*paths):
        code, out, err = _main_with(["read", "--out", d, "--list", _write(d, "list", b"".join(os.fsencode(p) + b"\0" for p in paths))])
        assert code == 0, (code, err)
        return json.loads(out)["files"]
    first, again_ = _json(d)["files"], again(*paths)
    assert [(f["id"], f["was"]) for f in again_] == [(f["id"], "same") for f in first] and not any("before" in f for f in again_), again_
    third = again(paths[0], _write(tmp, "a copy.txt", "A key opens two doors."), paths[1])
    assert [(f["name"], f["was"], f["id"], f.get("before")) for f in third] == [("kick-off.pptx", "same", "S1", None), ("a copy.txt", "changed", "S4", "S3"), ("a.txt", "same", "S2", None)], third
    with open(os.path.join(d, "files.json"), encoding="utf-8") as fh:
        assert [sorted(f) for f in json.load(fh)][0] == ["dated", "format", "id", "name", "notes", "pages", "status", "units", "why"]


def case_a_cell_that_equals_the_number_stays(tmp):
    d = _read_dir(tmp, _write(tmp, "a.csv", "No,What,Limit\n3,Most bookings a member can hold,3\n"))
    choice = {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}], "take": [{"passage": "S1-0002", "number": "3", "theme": "T1"}], "leave": [{"from": "S1-0001", "reason": "no-requirement"}]}
    assert _compose(d, choice)[0] == 0 and "- **3** `[Annex, row 2]` Most bookings a member can hold | 3\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_compose(d, choice), _built(tmp), _check(tmp, d))


def case_text_in_an_old_russian_code_page_is_read(tmp):
    path = os.path.join(tmp, "a.txt")
    with open(path, "wb") as fh:
        fh.write("\u041a\u043b\u044e\u0447 \u043e\u0442\u043a\u0440\u044b\u0432\u0430\u0435\u0442 \u0434\u0432\u0435\u0440\u044c.".encode("cp1251"))
    files, got = _read_all(tmp, path)
    assert got[0]["text"].startswith("\u041a\u043b\u044e\u0447") and "save it as UTF-8" in files[0]["notes"][0], (files, got)


def case_the_record_keeps_no_bank_account_and_no_address(tmp):
    d = _read_dir(tmp, _docx(tmp, [_p("A key opens one door."), _p("Pay to IBAN AT61 1904 3002 3457 3201, call +43 660 123 45 67 or write to desk@example.org by 14 October 2026."), _p("A fee of 1,000 euros is due.")]))
    choice = {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}], "take": [{"passage": "S1-0001", "theme": "T1"}], "leave": [{"from": "S1-0002", "to": "S1-0003", "reason": "no-requirement"}]}
    assert _compose(d, choice)[0] == 0
    record = re.sub(r"\b[0-9a-f]{64}\b", "", _built(tmp, "sources.md"))  # a file's SHA-256 may hold 660 by chance
    assert not any(x in record for x in ("1904", "3201", "660", "desk@")) and "by 14 October 2026" in record and "1,000 euros" in record and "Pay to IBAN \u2026, call \u2026 or write to \u2026 by" in record, record


def case_a_number_is_masked_however_it_is_written_and_a_date_is_not(tmp):
    for said in ("0660.123.45.67", "+43.660.123.45.67", "+43 660 123\u201345\u201367", "0660\u2011123\u20114567", "0660 / 123.45.67", "+43 (0)660 1234567", "+43 01.10.2026 5", "desk@example.org", "AT61 1904 3002 3457 3201"):
        assert masked("Call %s now." % said) == "Call \u2026 now.", masked("Call %s now." % said)
    for said in ("01.10.2026", "1.10.2026", "14/10/2026", "10/14/2026", "2026-10-14", "01.10.2026 \u2013 31.12.2026", "01.10.2026\u201331.12.2026", "2024\u20132026", "2024-2026", "08.00\u201317.00", "9.30 - 12.00", "12.345.678,90", "1.000.000", "clause 3.1.2"):
        assert masked("By %s, at the desk." % said) == "By %s, at the desk." % said, masked("By %s, at the desk." % said)


def case_the_marker_names_the_scope_groups(tmp):
    d, choice = _case(tmp)
    assert _compose(d, choice)[0] == 0 and _built(tmp).split("---\n")[1].endswith('scope_groups:\n  - "Must have"\n  - "Good to have"\n') and _check(tmp, d)[0] == 0, _built(tmp)
    d = _read_dir(tmp, _write(tmp, "a.txt", "A key opens one door."))
    assert _compose(d, {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}], "take": [{"passage": "S1-0001", "theme": "T1"}]})[0] == 0 and "scope_groups" not in _built(tmp), _built(tmp)


def case_names_from_the_documents_are_no_words_of_ours(tmp):
    d, choice = _case(tmp)
    choice["files"][1]["label"], choice["themes"][0]["title"], choice["themes"][2]["title"], choice["plan"][0]["group"] = "Annex D1", "\u00a7 5 Data protection", "D2 Lending", "Must `have` \u00b7 now"
    code, out, err = _compose(d, choice)
    assert code == 0 and "[Must 'have' - now \u00b7 1.03 \u00b7 Annex D1," in _built(tmp) and _check(tmp, d)[0] == 0, (code, err, _check(tmp, d))
    choice["differ"][0]["why"] = "See D12."
    assert "the customer cannot read this: D12" in _compose(d, choice)[2], _compose(d, choice)


def case_a_result_that_cannot_be_read_is_named(tmp):
    d, choice = _case(tmp)
    argv = ["gather", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(_planned(choice))), "--into", os.path.join(d, "x.json"), "--result", _write(d, "choose-s1.json", '{"take":[')]
    code, out, err = _main_with(argv)
    assert code == 3 and "choose-s1.json is no JSON object" in err, (code, err)
    code, out, err = _main_with(argv[:-1] + [_write(d, "choose-s2.json", '{"take": [{"passage": 5}], "same": [7]}')])
    assert code == 3 and "choose-s2.json" in err, (code, err)
    code, out, err = _main_with(["gather", "--dir", d, "--plan", os.path.join(d, "none.json"), "--into", os.path.join(d, "x.json")])
    assert code == 3 and "none.json is missing" in err, (code, err)


def case_a_scope_item_that_lost_its_last_requirement_stands_alone(tmp):
    d, choice, results = _halves(tmp)
    got, told = _gathered(d, choice, [{"leave": {"from": "S3-0002", "to": "S3-0003", "reason": "no-requirement"}}], **results)
    assert "S1-0004" in told["items_alone"] and not told["faults"], told


def case_a_chooser_is_handed_the_plan_of_its_own_file(tmp):
    d, choice = _case(tmp)
    whole = dict(_planned(choice), explanation="Annex 1 was signed.", decisions=["Fees are out."])
    assert _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(whole))])[0] == 0
    with open(os.path.join(d, "plan-S1.json"), encoding="utf-8") as fh:
        own = json.load(fh)
    assert own == {"file": whole["files"][0], "plan": whole["plan"][:3], "themes": whole["themes"], "explanation": "Annex 1 was signed.", "decisions": ["Fees are out."]}, own


def case_the_plan_and_the_record_print_what_runs_on_every_page(tmp):
    d = _read_dir(tmp, _docx(tmp, [_p("K-1 A key opens one door.")], more={"word/header1.xml": "<w:hdr %s>%s</w:hdr>" % (_W, _p("Every visitor signs in"))}))
    choice = {"title": "T", "words": {}, "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Keys"}], "take": [{"passage": "S1-0001", "number": "K-1", "theme": "T1"}]}
    code, out, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(_planned(choice)))])
    assert code == 0 and json.loads(out)["running"] == [{"passage": "S1-0002", "place": "header", "text": "Every visitor signs in"}], (code, out, err)
    aside = dict(choice, plan=[{"file": "S1", "from": "S1-0002", "to": "S1-0002", "use": "ignore"}, {"file": "S1", "use": "requirements"}])
    code, out, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(_planned(aside)))])
    assert code == 0 and len(json.loads(out)["running"]) == 1, (code, out, err)  # whoever planned it away, the person sees it
    assert _compose(d, choice)[0] == 0 and '- header: a line that runs on most pages. "Every visitor signs in"\n' in _built(tmp, "sources.md"), _built(tmp, "sources.md")


def case_the_record_shows_what_a_narrowed_quote_left_behind(tmp):
    d, choice = _case(tmp)
    assert _compose(d, choice)[0] == 0 and "quoted in part" not in _built(tmp, "sources.md"), _built(tmp, "sources.md")
    assert '- sheet 1, row 2: a scope item that 2 requirements name. "1.03 | Bookings by a member"\n' in _built(tmp, "sources.md"), _built(tmp, "sources.md")
    choice["take"][3]["sentences"] = [1]
    assert _compose(d, choice)[0] == 0 and '- paragraph 3: quoted in part. Not quoted: "A booking names one tool."\n' in _built(tmp, "sources.md"), _built(tmp, "sources.md")
    choice["take"].append({"passage": "S2-0003", "sentences": [2], "theme": "T3", "group": "Good to have"})
    assert _compose(d, choice)[0] == 0 and "quoted in part" not in _built(tmp, "sources.md"), _built(tmp, "sources.md")


def case_one_unclear_sentence_is_asked_about(tmp):
    d, choice = _case(tmp)
    choice["differ"].append({"about": "The number of bookings", "against": [{"passage": "S2-0003", "sentences": [1]}], "because": "open"})
    assert _compose(d, choice)[0] == 0 and '- The number of bookings: "A member can hold at most three bookings at a time." (Annex 1, Making a booking, paragraph 3). Please tell us whether this is a requirement.\n' in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))


def case_a_requirement_torn_over_two_passages_is_one(tmp):
    d, choice = _case(tmp)
    choice["leave"] = [x for x in choice["leave"] if x["from"] != "S2-0006"]
    choice["take"][3].update(sentences=[2], context=[])
    choice["take"][3]["and"] = [{"passage": "S2-0006"}, {"passage": "S2-0007"}]
    assert _compose(d, choice)[0] == 0, _compose(d, choice)
    line = next(x for x in _built(tmp).split("\n") if x.startswith("- **BK-04**"))
    assert line == "- **BK-04** `[Must have \u00b7 1.03 \u00b7 Annex 1, Making a booking, paragraph 3 \u00b7 Annex 1, Delivery, paragraph 6 \u00b7 Annex 1, Delivery, paragraph 7]` A booking names one tool. The goods are paid within 30 days. The court is in Graz.", line
    assert _check(tmp, d)[0] == 0, _check(tmp, d)


def case_a_list_with_its_lead_in_is_one_requirement_at_one_place(tmp):
    d = _read_dir(tmp, _write(tmp, "a.csv", "K-1,A return is written down with,who\n,the day,\n,the grade,\n"))
    data = _json(d)
    for p in data["passages"]:
        p["place"] = "p. 4"
    _write(d, "sources.json", json.dumps(data))
    choice = {"title": "T", "files": [{"id": "S1", "label": "Annex"}], "plan": [{"file": "S1", "use": "requirements"}, {"file": "S1", "from": "S1-0009", "use": "background"}][:1], "themes": [{"id": "T1", "title": "Returns"}],
              "take": [{"passage": "S1-0001", "cell": 1, "number": "K-1", "and": [{"passage": "S1-0002"}, {"passage": "S1-0003"}], "theme": "T1"}]}
    assert _compose(d, choice)[0] == 0 and "- **K-1** `[Annex, p. 4]` A return is written down with the day the grade\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_compose(d, choice), _built(tmp), _check(tmp, d))
    _edit(tmp, "with the day the grade", "with the day")
    assert _check(tmp, d)[0] == 0, _check(tmp, d)  # fewer whole pieces are the customer's words still
    _edit(tmp, "with the day", "the day with")
    assert "K-1: these are not the words of Annex, p. 4" in _check(tmp, d)[1], _check(tmp, d)
    _compose(d, choice)
    _edit(tmp, "the grade", "the grades")
    assert "K-1: these are not the words of Annex, p. 4" in _check(tmp, d)[1], _check(tmp, d)


def case_a_settled_quote_is_the_requirement_and_not_its_row(tmp):
    d, choice = _case(tmp)
    results = _chosen(choice)
    results["r2"]["take"][0]["sentences"] = [1]
    got, _ = _gathered(d, choice, [{"settle": {"about": "The limit", "counts": "S2-0003", "against": ["S3-0002"], "because": "order", "why": "It is later."}}, {"set": "unscoped", "group": "Must have"}], **results)
    assert got["differ"][0]["counts"] == {"passage": "S2-0003", "sentences": [1]} and got["differ"][0]["against"] == [{"passage": "S3-0002"}], got["differ"]
    choice["take"][0]["scope"] = ["S1-0002"]
    choice["take"].append({"passage": "S1-0005", "cell": 2, "number": "3.02", "theme": "T2", "scope": ["S1-0002"]})
    assert _compose(d, choice)[0] == 0 and "- `[Must have \u00b7 1.03 \u00b7 Scope list, sheet 3, row 1]`" in _built(tmp), _compose(d, choice)
    choice["differ"].append({"about": "Fees", "counts": {"passage": "S1-0003"}, "against": [{"passage": "S4-0002", "sentences": [2]}], "because": "decision", "why": "x"})
    assert _compose(d, choice)[0] == 0 and '- Fees: "Fees for late returns" (' in _built(tmp), _built(tmp)


def case_only_what_opens_a_line_is_escaped_as_a_block(tmp):
    d, choice = _case(tmp, bk04="BK-04 1. A list number, 5 * 3, a_b and # stay.")
    choice["differ"][0]["about"] = "1. The length"
    assert _compose(d, choice)[0] == 0 and "]` 1. A list number, 5 * 3, a_b and # stay.\n" in _built(tmp) and "\n- 1\\. The length: " in _built(tmp) and _check(tmp, d)[0] == 0, _built(tmp)


def case_left_out_sentences_are_shown(tmp):
    d, choice = _case(tmp, bk04="BK-04 One holds. Two is a remark. Three holds.")
    choice["take"][3]["sentences"] = [1, 3]
    assert _compose(d, choice)[0] == 0 and "One holds. \u2026 Three holds.\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))


def case_what_was_read_from_a_picture_waits_to_be_seen(tmp):
    d, choice = _case(tmp)
    data = _json(d)
    next(p for p in data["passages"] if p["id"] == "S2-0004")["marks"].append("from-picture")
    _write(d, "sources.json", json.dumps(data))
    code, _, err = _compose(d, choice)
    assert code == 3 and "S2-0004 was read from a picture or put together from a table, and nobody has seen it" in err, err
    code, out, _ = _compose(d, choice, "--draft")
    assert code == 0 and json.loads(out)["unseen"] == ["S2-0004"], out
    choice["seen"] = ["S2-0004"]
    assert _compose(d, choice)[0] == 0 and "paragraph 4 \u00b7 read from a picture]` A booking lasts" in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))


def case_a_picture_stands_under_its_requirement(tmp):
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="i1" Type="%simage" Target="media/image1.png"/></Relationships>' % _REL
    d = _read_dir(tmp, _docx(tmp, [_p("The board looks so."), _p(inner='<w:r><w:drawing><a:blip r:embed="i1"/></w:drawing></w:r>')], more={"word/_rels/document.xml.rels": rels, "word/media/image1.png": _PNG}))
    choice = {"title": "T", "files": [{"id": "S1", "label": "Board"}], "plan": [{"file": "S1", "use": "requirements"}], "themes": [{"id": "T1", "title": "Board"}], "take": [{"passage": "S1-0001", "theme": "T1", "pictures": ["S1-0002"]}]}
    assert _compose(d, choice)[0] == 0, _compose(d, choice)
    assert "- `[Board, paragraph 1]` The board looks so.\n  - ![Board, paragraph 2](pictures/board-paragraph-2.png)\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))
    os.unlink(os.path.join(tmp, "build", "pictures", "board-paragraph-2.png"))
    assert "pictures/board-paragraph-2.png is missing" in _check(tmp, d)[1]
    choice["take"][0]["pictures"], choice["leave"] = [], [{"from": "S1-0002", "reason": "no-requirement"}]
    _write(tmp, "build/pictures/mine.png", _PNG), _compose(d, dict(choice, take=[{"passage": "S1-0001", "theme": "T1", "pictures": ["S1-0002"]}], leave=[]))
    assert _compose(d, choice)[0] == 0 and os.listdir(os.path.join(tmp, "build", "pictures")) == ["mine.png"]


def case_a_line_written_by_hand_is_kept_and_says_so(tmp):
    d, choice = _case(tmp)
    choice["take"][3]["hand"] = "A member holds three bookings at most."
    assert _compose(d, choice)[0] == 0 and "paragraph 3 \u00b7 our wording]` A member holds three bookings at most.\n" in _built(tmp) and _check(tmp, d)[0] == 0, (_built(tmp), _check(tmp, d))


def case_the_words_can_be_of_another_language(tmp):
    d, choice = _case(tmp)
    choice["words"] = {"out": "Nicht im Umfang", "context": "Kontext, keine Anforderung", "instead": "Stattdessen"}
    assert _compose(d, choice)[0] == 0 and '  - "Nicht im Umfang"\n' in _built(tmp) and "\n## Nicht im Umfang\n" in _built(tmp) and "*Kontext, keine Anforderung (" in _built(tmp) and _check(tmp, d)[0] == 0
    choice["words"]["nonsense"] = "x"
    assert "words: there is none called nonsense" in _compose(d, choice)[2]


def case_sources_md_accounts_for_every_passage(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    text, data = _built(tmp, "sources.md"), _json(d)
    total = 0
    for f in data["files"]:
        if f["status"] == "read":
            line = re.search(r"^Of its (\d+) passages?: (.*)\.$", text.split("\n### " + f["name"] + "\n")[1], re.M)
            assert int(line.group(1)) == sum(p["id"].startswith(f["id"] + "-") for p in data["passages"]) == sum(int(n) for n in re.findall(r"(\d+) ", line.group(2))), line.group(0)
            total += int(line.group(1))
            assert f["sha256"] in text and f["name"] in text
    assert total == len(data["passages"]) and "kick-off.pptx" in text and "The later document." in text and "- paragraph 7: no requirement, payment and the place of the court. \"The court is in Graz.\"" in text and "one limit for all?" not in text, text


def case_compare_tells_new_gone_changed_and_moved(tmp):
    d, choice = _case(tmp)
    _compose(d, choice)
    old = _write(tmp, "old.md", _built(tmp))
    new = _GOLD.replace("three bookings at a time", "four bookings at a time").replace("- **2.01**", "- **2.02**").replace("A waiting list", "A queue").replace("paragraph 4]` A booking", "paragraph 9]` A booking")
    code, out, _ = _main_with(["compare", "--old", old, "--new", _write(tmp, "new.md", new)])
    got = json.loads(out)
    assert code == 0 and [x["number"] for x in got["new"]] == ["2.02"] and [x["number"] for x in got["gone"]] == ["2.01"] and [x["number"] for x in got["changed"]] == ["BK-04"] and [x["number"] for x in got["moved"]] == ["BK-05"], got
    assert got["changed"][0]["was"].startswith("A member can hold at most three") and got["changed"][0]["text"].startswith("A member can hold at most four"), got


def case_read_again_keeps_what_did_not_change(tmp):
    a, b = _write(tmp, "a.txt", "One."), _write(tmp, "b.txt", "Two.")
    d = _read_dir(tmp, a, b, _write(tmp, "photo.png", _PNG))
    _main_with(["adopt", "--dir", d, "--passage", "S3-0001", "--from", _write(d, "said.md", "On the board.")])
    _write(tmp, "b.txt", "Three.")
    code, out, _ = _main_with(["read", "--out", d, "--list", _write(d, "list2", b"".join(os.fsencode(p) + b"\0" for p in (b, os.path.join(tmp, "photo.png"), _write(tmp, "c.txt", "Four."))))])
    got = json.loads(out)
    assert code == 0 and [(f["id"], f["name"], f["was"], f.get("before")) for f in got["files"]] == [("S4", "b.txt", "changed", "S2"), ("S3", "photo.png", "same", None), ("S5", "c.txt", "new", None)] and got["gone"] == ["a.txt"], got
    assert [(p["id"], p["text"]) for p in _json(d)["passages"]] == [("S4-0001", "Three."), ("S3-0001.1", "On the board."), ("S5-0001", "Four.")], _json(d)["passages"]
    assert _main_with(["page", "--dir", d, "--passage", "S3-0001.1"])[1] == "pictures/S3-0001.png\n"


def _results(d, **files):
    out = []
    for name, data in files.items():
        out += ["--result", _write(d, name + ".json", json.dumps(data))]
    return out


def _planned(choice):
    return {k: choice[k] for k in ("title", "words", "files", "plan", "themes")}


def case_plan_says_what_each_file_gives_and_what_has_to_be_looked_at(tmp):
    d, choice = _case(tmp)
    plan = _planned(choice)
    code, out, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(plan))])
    got = json.loads(out)
    assert code == 0 and got["files"][0] == {"id": "S1", "label": "Scope list", "uses": {"scope": 4, "out": 1}} and got["files"][3]["uses"] == {"background": 2} and got["look"] == [] and got["not_read"] == ["kick-off.pptx"], (out, err)
    data = _json(d)
    for pid, mark, kind in (("S2-0004", "table-guess", "row"), ("S3-0003", "no-text", "picture"), ("S4-0002", "no-text", "picture")):
        next(p for p in data["passages"] if p["id"] == pid).update(marks=[mark], kind=kind, picture="x.png")
    _write(d, "sources.json", json.dumps(data))
    assert json.loads(_main_with(["plan", "--dir", d, "--plan", os.path.join(d, "plan.json")])[1])["look"] == [{"passage": "S2-0004", "place": "paragraph 4", "why": "table"}, {"passage": "S3-0003", "place": "paragraph 3", "why": "picture"}]
    plan["plan"].pop(1)
    code, _, err = _main_with(["plan", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(plan))])
    assert code == 3 and "S1, sheet 2: no use in the plan" in err, err


def _changes(d, *files):
    """A folder with a file for each list of changes."""
    folder = tempfile.mkdtemp(dir=d, prefix="changes")
    for n, changes in enumerate(files, 1):
        _write(folder, "%03d-answer.json" % n, json.dumps(changes))
    _write(folder, "notes.txt", "none of it")
    return folder


def _gathered(d, choice, changes=(), **results):
    into = os.path.join(d, "gathered.json")
    code, out, err = _main_with(["gather", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(_planned(choice))), "--changes", _changes(d, *([c] for c in changes)), "--into", into] + _results(d, **results))
    assert code == 0, (code, err)
    with open(into, encoding="utf-8") as fh:
        return json.load(fh), json.loads(out)


def _chosen(choice):
    """What the agents would return for the made-up files."""
    lists = {"file": "S1", "items": [{"passage": "S1-0002", "cell": 1, "number": "1.03", "theme": "T2"}, {"passage": "S1-0003", "cell": 1, "number": "1.04", "theme": "T3"}, {"passage": "S1-0004", "cell": 1, "number": "2.01", "theme": "T2"}], "out": choice["out"], "leave": [choice["leave"][0]]}
    annex = {"file": "S2", "take": [{"passage": "S2-0003", "number": "BK-04", "theme": "T2", "scope": ["S1-0002"], "doubt": "one limit for all?"}, {"passage": "S2-0004", "number": "BK-05", "theme": "T2", "scope": []}], "leave": [choice["leave"][1]], "unclear": [{"passage": "S2-0004", "question": "Does it bind?", "readings": ["yes", "no"]}]}
    second = {"file": "S3", "take": [{"passage": "S3-0002", "theme": "T2", "scope": []}, {"passage": "S3-0003", "theme": "T2", "scope": []}], "leave": []}
    joined = {"same": [{"keep": "S2-0003", "drop": ["S3-0003"], "why": "x"}], "contradict": [{"about": "How long", "sides": [{"passage": "S2-0004"}, {"passage": "S3-0002"}], "why": "x"}], "scope": [{"item": "S1-0002", "for": ["S2-0004"]}], "context": [{"for": "S2-0003", "passage": "S4-0002", "sentences": [1]}], "uncovered": [{"passage": "S4-0002", "sentences": [2], "why": "x"}]}
    return {"r1": lists, "r2": annex, "r3": second, "r4": joined}


def case_gather_puts_the_results_together(tmp):
    d, choice = _case(tmp)
    got, told = _gathered(d, choice, **_chosen(choice))
    assert [t["passage"] for t in got["take"]] == ["S1-0003", "S1-0004", "S2-0003", "S2-0004", "S3-0002"] and got["take"][0]["scope"] == ["S1-0003"], got["take"]
    assert got["take"][3]["scope"] == ["S1-0002"] and got["take"][2]["context"] == [{"passage": "S4-0002", "sentences": [1]}] and {"from": "S3-0003", "reason": "same", "of": "S2-0003"} in got["leave"], got
    assert told["unscoped"] == ["S3-0002"] and told["items_alone"] == ["S1-0003", "S1-0004"] and [x["about"] for x in told["contradict"]] == ["How long"] and told["uncovered"][0]["text"] == "It was long ago." and told["uncovered"][0]["sentences"] == [2] and told["unclear"][0]["where"] == "Annex 1, Making a booking, paragraph 4", told
    assert told["contradict"][0]["sides"][1] == {"passage": "S3-0002", "where": "Requirements v2, Rules, paragraph 2", "text": "A booking lasts at most half a day.", "rank": 3}, told


def case_gather_applies_the_answers(tmp):
    d, choice = _case(tmp)
    changes = [{"settle": {"about": "How long a booking lasts", "counts": "S2-0004", "against": ["S3-0002"], "because": "order", "why": "Annex 1 is the later document."}},
               {"added": {"theme": "T3", "group": "Must have", "text": "A fee is paid at the desk."}}, {"answer": {"question": "Which counts for the length of a booking?", "answer": "The later document."}}]
    got, told = _gathered(d, choice, changes, **_chosen(choice))
    assert told["unscoped"] == [] and told["contradict"] == [] and _compose(d, got)[0] == 0, (told, _compose(d, got))
    assert _built(tmp) == _GOLD, "\n".join(x + "  <>  " + y for x, y in zip(_built(tmp).split("\n"), _GOLD.split("\n")) if x != y)
    open_, _ = _gathered(d, choice, [{"settle": {"about": "How long", "against": ["S2-0004", "S3-0002"], "because": "open"}}, {"set": "unscoped", "group": "Must have"}], **_chosen(choice))
    assert _compose(d, open_)[0] == 0 and "Please tell us which one counts." in _built(tmp), _compose(d, open_)
    left, told = _gathered(d, choice, [changes[0], {"leave": {"from": "S2-0003", "reason": "decision", "summary": "limits"}}, {"take": {"passage": "S2-0007", "theme": "T3", "scope": ["S1-0002"]}}, {"set": ["S2-0004"], "doubt": "sure?", "theme": "T1"}], **_chosen(choice))
    assert not any(t["passage"] == "S2-0003" for t in left["take"]) and [(x["from"], x.get("to")) for x in left["leave"] if x["from"].startswith("S2")] == [("S2-0006", None), ("S2-0003", None)] and next(t for t in left["take"] if t["passage"] == "S2-0004")["theme"] == "T1", left
    assert {"from": "S3-0003", "reason": "same", "of": "S2-0003"} in left["leave"] and "S3-0003: S2-0003 is not in the BRD" in _compose(d, left)[2], _compose(d, left)


def case_the_picture_of_a_repeat_goes_with_the_kept_requirement(tmp):
    d, choice = _case(tmp)
    data = _json(d)
    next(p for p in data["passages"] if p["id"] == "S3-0001").update(kind="picture", picture="S3-0001.png", text="")
    _write(d, "sources.json", json.dumps(data))
    results = _chosen(choice)
    results["r3"]["take"][1]["pictures"] = ["S3-0001"]
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}], **results)
    assert next(t for t in got["take"] if t["passage"] == "S2-0003")["pictures"] == ["S3-0001"] and not told["faults"], (got["take"], told["faults"])
    got, told = _gathered(d, choice, [{"set": "unscoped", "group": "Must have"}, {"leave": {"from": "S2-0003", "reason": "decision"}}], **results)
    assert not [f for f in told["faults"] if "no fate" in f], told["faults"]


def case_gather_refuses_what_it_cannot_do(tmp):
    d, choice = _case(tmp)
    base = ["gather", "--dir", d, "--plan", _write(d, "plan.json", json.dumps(_planned(choice))), "--into", os.path.join(d, "g.json")] + _results(d, **_chosen(choice))
    for change, words in (({"set": "S9-0001", "group": "x"}, "002-answer.json, change 1: S9-0001 is no requirement"), ({"sett": 1}, "002-answer.json, change 1: there is no change called sett"), ({"set": "S2-0003", "text": "x"}, "002-answer.json, change 1: a requirement has no text")):
        code, _, err = _main_with(base + ["--changes", _changes(d, [], [change])])
        assert code == 3 and words in err and not os.path.exists(os.path.join(d, "g.json")), (words, err)


def case_seen_covers_what_was_there_when_it_was_said(tmp):
    d, choice = _case(tmp)
    data = _json(d)
    for p in data["passages"]:
        if p["id"] in ("S2-0004", "S2-0007"):
            p["marks"].append("from-picture")
    _write(d, "sources.json", json.dumps(data))
    got, _ = _gathered(d, choice, [{"seen": "all"}, {"take": {"passage": "S2-0007", "theme": "T3", "scope": ["S1-0002"]}}], **_chosen(choice))
    assert got["seen"] == ["S2-0004"], got["seen"]


def case_a_part_of_a_passage_can_be_overruled(tmp):
    d, choice = _case(tmp)
    choice["leave"] = [x for x in choice["leave"] if x["from"] != "S3-0002"]
    choice["take"].append({"passage": "S2-0003", "sentences": [2], "theme": "T2", "scope": ["S1-0002"]})
    choice["take"] = [t for t in choice["take"] if t["passage"] != "S2-0003" or t.get("sentences")] + [{"passage": "S3-0002", "theme": "T2", "scope": ["S1-0002"]}]
    choice["leave"] = [x for x in choice["leave"] if x.get("of") != "S2-0003"] + [{"from": "S3-0003", "reason": "no-requirement"}]
    choice["differ"] = [{"about": "The limit", "counts": {"passage": "S3-0002"}, "against": [{"passage": "S2-0003", "sentences": [1]}], "because": "decision", "why": "You told us so."}]
    assert _compose(d, choice)[0] == 0, _compose(d, choice)
    choice["differ"][0]["against"][0]["sentences"] = [2]
    assert "S2-0003 is in the BRD" in _compose(d, choice)[2]


def case_compose_lists_what_it_wrote_and_took_away(tmp):
    d, choice = _case(tmp)
    _compose(d, choice, "--root", tmp)
    with open(os.path.join(d, "written.list"), "rb") as fh:
        got = [os.fsdecode(x) for x in fh.read().split(b"\0") if x]
    assert sorted(got) == ["build/brd.md", "build/originals/annex.docx", "build/sources.md"], got


def selftest():
    cases = sorted((name, fn) for name, fn in globals().items() if name.startswith(("case_", "pdf_case_")))
    failed, skipped = 0, 0
    for name, fn in cases:
        if name.startswith("pdf_") and not all(shutil.which(p) for p in POPPLER):
            skipped += 1
            print("skip " + name)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            try:
                fn(os.path.realpath(tmp))
                print("ok   " + name)
            except (Exception, SystemExit) as e:  # any exception, or an argparse exit, is that case failing, and it is named
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, str(e)[:900]))
    print("selftest: %d/%d passed%s" % (len(cases) - failed - skipped, len(cases) - skipped, ", %d on PDFs skipped: poppler-utils is not installed" % skipped if skipped else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""published_text.py — takes what looks like a password or a token out of a text a run is about to publish.

  published_text.py --text <file> --what <which> [--shown]   the text in <file>, written over where something was taken out
  published_text.py --line --what <which> [--shown]          one text on stdin, given back on stdout: a title, say
  published_text.py --selftest

<which> names the text for the person's line: message, title, pull-request, comment or draft (WHAT). --shown says that the
person has seen the text as it was before.

A commit's message, a pull request's title and text and a comment are a run's own words, and no edit takes back what was
once published. So nobody is asked: what looks like a secret goes, `[left out: looks like a password]` or its like stands in
its place, and one line says what went, by kind and count. It is a net under the rule that a text tells a failure in the run's
own words (workflows-core:feedback-emission 1.2), never that rule's replacement.

What goes: a private key, whole or cut off; tokens of a known form; a password or a token in an address and in an address's
query; an authorization header, a cookie; what is given to a name such as DB_PASSWORD, by a sign, a flag, an element, in the
next cell of a table or on the next line, unless the whole of it is written as a word, a path, a piece of a program or a
stand-in is; and near such a name, with nothing to tie the two, what is long and clearly made; and whatever secret-scan.py
would report. What stays: what names an item of a document or an Epic, such as [AC#12] or [[SHOP-1-02]]; a password made of words alone, or shorter than six characters; one in a sentence that is short, or
reads as a digest or a uuid; a secret of no known form with no name near it; one in user:password@host:path, which reads as a
line of an AUTHORS file does; one that is encoded, or broken over lines; a person, a host, a folder. A secret in the name of a
file or a folder goes out with the commit whatever the text says: this program does not look there. How much goes and how much
is left alone is measured by the self-test over sets it makes itself (_must_go, _must_stay, _of_any_kind, _bent): a rule
changes only with those numbers beside it, and secret-scan.py's self-test holds this program to that scan's own reports.

For another script: take_out(text) gives (the text without them, {kind: count}), said() and not_said() the person's lines by
the templates in LINES. take_out reads no file, writes none and runs nothing; given its own output it changes nothing; where
it cannot look it raises CouldNotLook, whose words name no part of the text. No line, no error and no exit of this script
holds a value.

Exit 0: the text was looked through, and each line for the person stands on stdout (under --line on stderr). Exit 3: it was
not, the text is as it was (under --line it is given back so), and the line that says so stands in the same place. Exit 2:
the call was wrong, and nothing was looked at. In no case is this a reason not to publish.

secret-scan.py, which reads the lines a commit adds, takes its rules from here. A plugin that calls either ships a copy of
this file, and CI holds the copies equal. Python standard library only.
"""

import functools
import argparse
import bisect
import os
import re
import sys
import tempfile
import time
import urllib.parse

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

# --- content rules: (name, compiled regex, index of the group holding the value) ---
# Group 0 is the whole match. A rule whose value is its own match uses 0.
# re.ASCII where a rule holds a \b: without it, a letter of any script beside a token is part of its word,
# and the token is missed. Not on the URL and assignment rules: their \s and \w mean every script's.
CONTENT_RULES = [
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"), 0),
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA|ANPA|ANVA|AIPA)[A-Z0-9]{16}\b", re.ASCII), 0),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})", re.ASCII), 0),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}", re.ASCII), 0),
    ("slack-token", re.compile(r"\bxox[abprse]-[A-Za-z0-9-]{10,}", re.ASCII), 0),
    ("slack-webhook", re.compile(r"https://hooks\.slack\.com/services/T[A-Za-z0-9]+/B[A-Za-z0-9]+/[A-Za-z0-9]+"), 0),
    ("stripe-key", re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}", re.ASCII), 0),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}", re.ASCII), 0),
    ("npm-token", re.compile(r"\bnpm_[A-Za-z0-9]{36}\b", re.ASCII), 0),
    ("llm-api-key", re.compile(r"\bsk-(?:ant-(?:api|admin)\d{2}-|proj-)[A-Za-z0-9_-]{20,}|\bsk-[A-Za-z0-9]{48}\b", re.ASCII), 0),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", re.ASCII), 0),
    ("url-credentials", re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z0-9+.-]+://[^\s/:@'\"]+:([^\s/@'\"]+)@[^\s/'\"]+"), 1),
]

# A credential-named key assigned a literal. Quoted values anywhere; unquoted
# values only in config-shaped files, where code expressions do not occur.
_SENTINEL = (r"(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?key|private[_-]?key|"
             r"signing[_-]?key|auth[_-]?token|access[_-]?token|client[_-]?secret|"
             r"shared[_-]?secret|hmac[_-]?(?:key|secret)|_?authtoken)")
# The lookbehind, not \b, starts a key only at a token's beginning: \b also fires
# between "." and a letter, and a long dotted or base64url line then re-scans from
# every one of them (measured: 52 s on 40 KB, against 3 ms this way). The optional
# group takes a type annotation between the key and the operator -- `api_key: str`,
# `val apiKey: String`, `var apiKey string` -- led by a colon or by whitespace, so a
# longer key such as `password_hint` is never read as `password` plus a type.
_TYPE = (r"(?:\s*:\s*|\s+)&?(?:'[a-z_]+\s+)?[A-Za-z_][\w.<>?\[\]]{0,40}"
         r"(?:\s*\|\s*[A-Za-z_][\w.<>?\[\]]{0,40}){0,3}")  # str | None, &'static str
ASSIGN_QUOTED = re.compile(r"(?i)(?<![\w.-])[\w.-]*" + _SENTINEL + r"[\"']?(?:" + _TYPE + r")?"
                           r"\s*(?::=|=>|[:=])\s*[\"']([^\"'\s]{8,})[\"']")
# Admits a YAML or compose list marker (`- POSTGRES_PASSWORD=…`), a scoped key as `.npmrc`
# writes one (`//registry.example/:_authToken=…`) and a trailing comment.
ASSIGN_BARE = re.compile(r"(?i)^\s*(?:-\s+)?(?:export\s+)?(?://\S*:)?[\w.-]*" + _SENTINEL +
                         r"[\"']?\s*[:=]\s*([^\s\"'#;,]{8,})\s*(?:#.*)?$")

PLACEHOLDER_WORDS = ("example", "sample", "dummy", "fake", "placeholder", "changeme", "change_me",
                     "redacted", "your_", "your-", "<", "xxxx", "****", "todo", "insert", "replace")
PLACEHOLDER_EXACT = {"password", "passwd", "pass", "pwd", "secret", "token", "none", "null", "test",
                     "true", "false", "user", "username"}
TOKEN_PLACEHOLDER = ("example", "sample", "dummy", "fake", "placeholder", "xxxx", "redacted")


REDACTED = re.compile(r"\[(?:SECRET|EMAIL|HOST)-\d{1,4}\]")  # what workflows-core:feedback-emission 1.1 has a run write in a value's place


def is_placeholder(value):
    v = value.strip().strip("\"'")
    low = v.lower()
    if REDACTED.fullmatch(v):
        return True
    if low in PLACEHOLDER_EXACT:
        return True
    if any(w in low for w in PLACEHOLDER_WORDS):
        return True
    if re.fullmatch(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*|%[A-Za-z_][A-Za-z0-9_]*%|\{\{.*\}\}", v):
        return True  # an environment or template reference, not a literal
    if v.startswith(("ENC(", "vault:", "arn:", "http://", "https://")):
        return True
    if len(set(v)) <= 2:  # ******** / xxxxxxxx / 00000000
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+|[A-Z]+", v):  # an env-var name, e.g. DB_PASSWORD
        return True
    if re.fullmatch(r"[a-z0-9._-]+", v) and not re.search(r"\d", v):  # an identifier or slug
        return True
    return False


# --- the texts a run publishes --------------------------------------------------------------

LIMIT = 1000000  # characters; a pull request's text ends at 65,536
SECONDS = 20     # a text that takes longer, all told, was not looked through

PASSWORD, TOKEN, KEY = "password", "token", "private key"
# kind: (one of them, several of them, what the mark in the text calls it)
KINDS = {
    "address-password": ("a password in an address", "%d passwords in addresses", PASSWORD),
    "address-token": ("a token in an address", "%d tokens in addresses", TOKEN),
    "token": ("a token", "%d tokens", TOKEN),
    "named-value": ("a password or a key", "%d passwords or keys", PASSWORD),
    "private-key": ("a private key", "%d private keys", KEY),
}
MARK = "[left out: looks like a %s]"  # no line break, no backtick, nothing a second look takes for a value

# The person's lines: templates in the form of specs_git_lines.py, <...> a value, [ <...>] a clause that can be left out.
LINES = {
    "net.out": "Left out of <what>: what looks like <found>.[ <shown>] If it is none, <way>.",
    "net.shown": "The text shown to you before still holds it; the one that goes out does not.",
    "net.not": "Not looked through for passwords (<why>): <what>. Read it before you share it.",
}
WHAT = {
    "message": ("the commit message", "say so in the pull request, since a commit's message stays as it is"),
    "title": ("the pull request's title", "put it back on the pull request's page"),
    "pull-request": ("the pull request's text", "put it back on the pull request's page"),
    "comment": ("the comment on the pull request", "edit the comment"),
    "draft": ("the pull request's draft", "put it back in the draft before you use it"),
}


class CouldNotLook(Exception):
    """The text was not looked through; the words say why and name no part of it."""


_ADDRESS = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]{0,30}://")
_BLANK_OR_QUOTE = re.compile(r"[\s\"'`]")
_HOST = re.compile(r"@(?=[A-Za-z0-9\[])")
_PARAMETER = re.compile(r"[?&;#]([A-Za-z0-9_.\[\]%-]{1,64})=([^\s&;'\"<>`#\[\]]{6,})")
_SECRET_NAMES = ("token", "secret", "password", "passwd", "passphrase", "signature", "credential", "credentials",
                 "apikey", "api_key", "api-key", "accesskey", "access_key", "access-key")
_SECRET_WHOLE = ("sig", "pwd", "pass", "auth", "jwt", "key")
_HEADER = re.compile(r"(?i)(?<![\w-])(?:(?:proxy-)?authorization[\"'`]{0,2}\s{0,3}[:=]\s{0,3}[\"'`]{0,2}(?:[a-z][\w-]{1,20}\s{1,3})?|bearer\s{1,3})"
                     r"[\"'`]?([A-Za-z0-9._~+/=-]{12,})")
# Forms of tokens beside those above, for a text alone: the scan of a commit's lines asks a person, and keeps its own list.
_MORE_TOKENS = re.compile(
    r"(?<![A-Za-z0-9_-])(?:gl(?:cbt|dt|rt|ptt|ft|soat|agent|oas)-[A-Za-z0-9_-]{20,}|dckr_(?:pat|oat)_[A-Za-z0-9_-]{20,}|pypi-AgE[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}|"
    r"ya29\.[A-Za-z0-9_-]{20,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|xapp-[A-Za-z0-9-]{20,}|sk-proj-[A-Za-z0-9_-]{20,}|hv[sbr]\.[A-Za-z0-9_-]{20,}|"
    r"do[opr]_v1_[a-f0-9]{32,}|dapi[a-f0-9]{32}(?![A-Za-z0-9])|ATATT3[A-Za-z0-9_=-]{30,}|lin_api_[A-Za-z0-9]{30,}|ntn_[A-Za-z0-9]{40,}|rubygems_[a-f0-9]{48}|sq[pua]_[a-f0-9]{40}|whsec_[A-Za-z0-9+/=]{24,}|https://discord(?:app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]{40,}|(?:bot)?[0-9]{8,10}:AA[A-Za-z0-9_-]{33}(?![A-Za-z0-9_-])|"
    r"shp(?:at|ca|pa|ss)_[a-fA-F0-9]{32}|glsa_[A-Za-z0-9]{32}_[a-f0-9]{8}|(?:key-|SK)[a-f0-9]{32}(?![A-Za-z0-9])|AGE-SECRET-KEY-1[A-Z0-9]{50,}|[A-Za-z0-9]{14}\.atlasv1\.[A-Za-z0-9_-]{60,})")
_NAME = (r"(?:password|passwort|kennwort|passwd|passphrase|passcode|[_-]pass|[_-]pwd?|secret|api[_ -]?key|access[_ -]?key|account[_-]?key|private[_-]?key|(?:signing|hmac|shared|master|encryption)[_-]?key|"
         r"secret[_ -]?key(?:[_-]base)?|token)")
_SIGN = r"(?:\\{0,7}[\"'`*]){0,3}"  # seven backslashes: a text of JSON within one within one within one
_TYPED = (r"(?P<type>(?:\s{0,3}:\s{0,3}|\s{1,3})&?(?:'[a-z_]{1,20}\s{1,3})?\w[\w.<>?\[\]]{0,40}(?:\s{0,3}\|\s{0,3}[A-Za-z_][\w.<>?\[\]]{0,40}){0,3}"
          r"(?=\s{0,5}(?::=|=|:(?:\s|\\?[\"'`]))))?")  # `password: str = `, `String apiKey := `, as ASSIGN_QUOTED has it
_NAMED = re.compile(r"(?i)(?<![\w.-])(?:[\w.-]{0,64}?" + _NAME + r"|pwd?|pass(?=\s?=|[\"']?\s?:\s?[\"'])|(?<![A-Za-z0-9])_auth(?=\s?=)|auth(?=\\?[\"']\s?:))" + _SIGN + _TYPED
                    + r"\s{0,5}(?P<sign>:=|=>|={1,2}|:(?!:|//)|value\s?=|for [\w.@-]{1,40}:)(?:[*_]{1,2}(?=[ \t]))?[ \t]{0,5}[*]{0,2}")
_DASHED = re.compile(r"(?i)(?<![\w.-])(?:[\w.-]{0,64}?" + _NAME + r"|pwd?)" + _SIGN + r"[ \t]{1,3}(?:[\u2014\u2013\u2192]|-{1,2}>?)[ \t]{1,3}[*_]{0,2}(?=\S)")  # `Password \u2014 x`
_ROW = re.compile(r"[\s>+*-]{0,12}\|")
_CELL = re.compile(r"(?i)\|\s{0,20}[*_`]{0,3}(?:[\w. -]{0,40}?" + _NAME + r"|pwd?)[*_`]{0,3}:?\s{0,20}\|([^|]{1,400})(?=\||$)")  # `| Password | x |`
_CELL_PART = re.compile(r"(?<!\S)([\[*_`]{0,5})([^\s\[*_`]\S*)")
_TOLD = re.compile(r"(?i)(?<![\w.-])(?:password|passwort|kennwort|pwd?|passphrase|token|secret|api key) (?:(?:is|was|of|now reads|ist|war|lautet) (?=\S)|(?=[\"'`]))")
_FLAG = re.compile(r"(?i)(?<![\w-])--?(?:[\w-]{0,40}?" + _NAME + r")\s{1,3}(?=\S)")
_USER = re.compile(r"(?<!\S)(?:-u|--user|--proxy-user)[ =]?[\"']?([A-Za-z0-9._@\\-]{1,64}):(?=\S)")
_SHORT_FLAG = re.compile(r"(?<![\w-])(?:(?:sshpass|mysql\w{0,10}|mariadb|(?:docker|podman|az) login|twine upload)\s(?:[^|;\n]{0,80}?\s)?-p ?|redis-cli\s(?:[^|;\n]{0,80}?\s)?-a )(?=[^\s-])")
_COOKIE = re.compile(r"(?i)(?<![\w-])(?:set-)?cookie[\"'`]{0,2}: ?[\"'`]?[\w.-]{1,64}=([^\s;\"'`,]{16,})")
_ELEMENT = re.compile(r"(?i)<[\w:.-]{0,40}?" + _NAME + r"(?:\s[^<>]{0,100})?>(?=[^\s<])")
_KEY_BLOCK = re.compile(r"-----BEGIN (?:[A-Z0-9]+ ){0,6}PRIVATE KEY(?: BLOCK)?-----")
_KEY_END = re.compile(r"-----END (?:[A-Z0-9]+ ){0,6}PRIVATE KEY(?: BLOCK)?-----")
_KEY_BOUND = 30000  # characters from a key's first line to its last, whatever stands before each line of it
# The next piece of a key given in quotes, line by line: only quotes and what joins texts before it, and no field's name, which a colon follows.
_KEY_PIECE = re.compile(r"(?:\\{1,2}[nrt])*\\?[\"'`](?:[\s,+]|\\[nrt]?)*[\"'`]([A-Za-z0-9+/=]{4,})(?=(?:\\{1,2}[nrt])*\\?[\"'`](?!\s*:))")
_KEY_LAST = re.compile(r"([A-Za-z0-9+/=]{4,})(?=(?:\\{1,2}[nrt])*[\"'`,;)\]+\\\s]*\Z)")  # the short last line of one, with what closes it
_KEY_BODY = re.compile(r"[A-Za-z0-9+/=]{24,}")
_DOTTED = re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+){2,}")


# What stands behind a secret's name goes, unless it has the whole shape of something else: a stand-in, a path, a piece of a program,
# a word. Each of these is tidy, made of words as people write them, and a made value is not. So a rule that lets a value pass says
# what the value is, and never only that it holds `example`, a dot or a /.

_TIDY = re.compile(r"(?:[A-Z]?[a-z]+|[A-Z]+)\d{0,4}")
_TELLS = re.compile(r"(?i)(?:^|[-_.])(?:secrets?|credentials?|creds|auth|oauth|tokens?|keys?|tls|certs?|db|config|conf|passwords?|login|env|prod|dev|test|staging|names?|"
                    r"v\d+|rc\d*|app|svc|api|kv|vault)\d{0,4}(?=$|[-_.])")


_SPOKEN = re.compile(r"(?i)https|[cpst]h|ck")  # what counts as one consonant
_UNSPOKEN = re.compile(r"(?i)[bcdfghjklmnpqrstvwxz]{5}")
_ALNUM = re.compile(r"[A-Za-z0-9]+")


@functools.lru_cache(maxsize=1024)
def _tidy(word):
    """Whether <word>, letters and digits alone, is written as a name is: small words, each with a capital at most, one number, and
    letters that can be spoken."""
    parts = _TIDY.findall(word)
    return (word == "ed25519" or sum(map(len, parts)) == len(word) and len(parts) <= max(1, len(word) // 3) and sum(x[-1].isdigit() for x in parts) < 2
            and (len(word) < 8 or not _UNSPOKEN.search(_SPOKEN.sub("h", word))))


@functools.lru_cache(maxsize=64)
def _all_tidy(value):
    return all(_tidy(w) or w.isdigit() and len(w) <= 4 for w in _ALNUM.findall(value))


def _mixed(value):
    return any(c.isdigit() for c in value) and any(c.isalpha() for c in value)


def _stands_for_none(value):
    """Whether <value>, where a secret would stand, is a stand-in for one: `<password>`, `$TOKEN`, `****`, `changeme`."""
    v = value.strip("\"'`")
    low = v.lower()
    if not v or low in PLACEHOLDER_EXACT or len(set(v)) <= 2 or REDACTED.fullmatch(v) or v == "\u2026" or re.fullmatch(r"\.{3,}\w{0,3}", v):
        return True
    if re.search(r"\[\^?[^\]\[]{0,40}(?:a-z|A-Z|0-9)", v):  # a pattern, whose [A-Za-z0-9] is no word
        v = low = re.sub(r"\[\^?[^\]\[]{1,60}\]", "", v)
        return _all_tidy(v)
    if not _all_tidy(v):
        return False
    if (re.fullmatch(r"<[^<>]{1,60}>|\$\w+|\$?\{\{?[^{}]{1,80}\}\}?|%\w+%|[A-Z]+(?:_[A-Z0-9]+)*|\$[({]\{?[\w /.:-]*[)}]{0,2}", v)
            or re.fullmatch(r"\(?(?:\?[:P<\w>=!]{0,20})?(?:\[\^?[^\]]{1,30}\]|\\[swdSWD]|\.)[+*?{)](?:[^A-Za-z0-9]|[A-Za-z0-9]{1,4}(?![A-Za-z0-9]))*", v)):  # the last: a pattern
        return True
    return any(w in low for w in PLACEHOLDER_WORDS if w != "<") and re.fullmatch(r"[\w.\u2026<>\[\](){}*-]+", v) is not None


def _path(value):
    m = re.fullmatch(r"(?:(?:~|\.{0,2})/|[A-Za-z]:[\\/]|\$\{?\w+\}?/|file:/{1,3})?[\w.@ -]+(?:[\\/]+[\w.@ -]+)*/?", value)
    return m is not None and _all_tidy(value) and bool(re.search(r"[\\/]", value) or re.search(r"\.(?:pem|key|crt|cer|p12|pfx|jks|json|ya?ml|txt|env|md)$", value))


def _code(value):
    """Whether <value> is a piece of a program: names joined by dots, a call, an index."""
    m = re.match(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", value)
    if not m or not _all_tidy(value):
        return False
    rest = value[m.end():]
    return re.fullmatch(r"[(\[][\w.,:/\"'()\[\]{}$ =-]*", rest) is not None if rest else "." in m[0]


def _word(value):
    """Whether <value> is a word, or several joined by - _ or a dot; with a number in it only where one of them says what it names."""
    if not re.fullmatch(r"[-_]{0,2}[A-Za-z][A-Za-z0-9]*(?:[-_.][A-Za-z0-9]+)*[-_]?", value) or not _all_tidy(value):
        return False
    return not _mixed(value) or re.search(r"[-_.]\w", value) is not None and _TELLS.search(value) is not None


def _plain(value):
    return _stands_for_none(value) or _path(value) or _code(value) or _word(value)


def _judge(value, assigned, quoted):
    """Whether <value>, given to a secret's name, is one: by its first 120 characters."""
    value = value[:120]
    if len(value) < 6 or re.match(r"https?://", value):
        return False
    if re.search(r"\s", value):  # in quotes: a sentence, or a password that holds a blank
        words = value.split()
        return any(len(w) > 3 and not _all_tidy(w) for w in words) or sum(_mixed(w) for w in words) > 1
    parts = [] if quoted else [p for p in re.split(r"[,;&|]", value) if p]
    if _plain(value) or parts and all(_plain(p) for p in parts):  # each part of it, since a harmless one says nothing about the next
        if not (assigned or quoted) or not value.isalpha() or not re.search(r"[a-z][A-Z].*[a-z][A-Z]", value):
            return False
        return re.search(r"(?i)password|secret|token|key|vault|provider|manager|service|value|name", value) is None
    if not any(c.isalpha() for c in value):
        return (assigned or quoted) and re.fullmatch(r"\d{8,}", value) is not None and not re.match(r"(?:19|20)\d\d[01]\d[0-3]\d", value)
    if _all_tidy(value) and not _mixed(value):  # words and signs
        return (assigned or quoted) and re.search(r"\w[#!$%^*?~@]+\w", value) is not None
    return True


def _in_time(until):
    if time.monotonic() > until:
        raise CouldNotLook("it took longer than %d s" % SECONDS)


class _Line(str):
    """A line, with the time by which the whole look has to be done, and with where its quotes stand, counted once: a line can be a
    million characters long and hold a hundred thousand names, so nothing may go over it again for each of them."""

    def __new__(cls, text, until):
        line = super().__new__(cls, text)
        line.until, line.quotes = until, None
        return line

    def each(self, rule, *bounds):
        """Each place where <rule> matches. The clock is looked at first and at each: one line can run past it by no more than one rule
        that finds nothing takes to read it."""
        _in_time(self.until)
        for m in rule.finditer(self, *bounds):
            _in_time(self.until)
            yield m


def _open_quote(line, at):
    """The quotes and backticks that stand open before <at>: each ends what follows, and another one does not."""
    if line.quotes is None:
        line.quotes = [(q, [m.start() for m in re.finditer(q, line)]) for q in "\"'`"]
    return "".join(q for q, places in line.quotes if bisect.bisect_left(places, at) % 2)


def _run_end(line, at, most):
    """Where a value or an address without quotes of its own ends: at a blank, at a quote that was open before it, at an escaped quote."""
    open_, i = _open_quote(line, at), at
    limit = min(len(line), at + most)
    while True:
        m = _BLANK_OR_QUOTE.search(line, i, limit)
        if not m:
            return limit
        i = m.start()
        after = line[i + 1:i + 2]
        if m[0].isspace() or m[0] in open_ or line[i - 1:i] == "\\" or not after or after.isspace():
            return i
        i += 1


def _closing(line, sign, at, most):
    """Where <sign>, a quote with a backslash before it or without, closes what it opened right before <at>: a quote that is a part of
    the value has more of them before it, and so has none that closes, but by a value's own backslash. The first one, where none does."""
    for m in re.compile(r"\\*" + sign[-1]).finditer(line, at, most):
        if (len(m[0]) - 1) % (2 * len(sign)) == len(sign) - 1:
            return m.end() - len(sign)
    return line.find(sign, at, most)


# Among other words these say what a secret is like, and are none: a figure with its unit, a method with its number. Two closed lists.
_MEASURE = re.compile(r"(?i)\(?(?:\d{1,6}-?(?:ms|s|secs?|seconds?|min|mins|minutes?|h|hours?|d|days?|weeks?|months?|years?|bits?|bytes?|[kmg]i?b|chars?|characters?|digits?|x)"
                      r"|sha-?(?:[123]|224|256|384|512)|aes-?(?:128|192|256)|rsa-?(?:1024|2048|3072|4096)|md-?[245]|[hrep]s-?(?:256|384|512)|argon2(?:id?|d)?"
                      r"|base-?(?:16|32|58|62|64)|utf-?(?:8|16|32)|uuid-?v?[1-8]|oauth-?[12](?:\.\d)?|http/?[123](?:\.\d)?|tls-?v?1(?:\.[0-3])?|v\d{1,3}(?:\.\d{1,4}){0,3})\)?")
_BEHIND_IT = re.compile(r"\w")
_LOUD = re.compile(r"(?:[.?!]{0,8}!)?")  # behind a value, `Pass1!`: a sentence can end so, and a password does; it is judged with it and without


def _given(line, at, assigned, kind, spans, judge=_judge):
    """The value that starts at <at>: in quotes or backticks up to the same sign, else up to a blank or a quote that ends it, less the
    signs that end a sentence and what a further name opens."""
    opened = re.compile(r"\\{0,7}[\"'`]").match(line, at)
    if opened:
        end = _closing(line, opened[0], opened.end(), opened.end() + 400)
        if end >= 0:
            if judge(line[opened.end():end], assigned, True):
                spans.append((opened.end(), end, kind))
            return
        at = opened.end()
    end = _run_end(line, at, 400)
    value = line[at:end]
    if len(value) == 400:  # judged by its first part, and gone whole
        if judge(value, assigned, False):
            rest = _BLANK_OR_QUOTE.search(line, at)
            spans.append((at, max(end, rest.start() if rest else len(line)), kind))
        return
    more = re.search(r"[;&,|](?=[A-Za-z_][\w.-]{2,40}=)|</|\\?[\"'`][,;:)\]}]|\[left out: ", value)
    value = (value[:more.start()] if more else value).rstrip(".,;:!?|\\\"'`")
    while value[-1:] in (")", "]", "}") and value.count("([{"[")]}".index(value[-1])]) < value.count(value[-1]):
        value = value[:-1].rstrip(".,;:!?|\\\"'`")
    written = value + _LOUD.match(line, at + len(value), end)[0]
    if not assigned and _MEASURE.fullmatch(written) and _BEHIND_IT.search(line, end, end + 80):
        return
    if value and (judge(written, assigned, False) or judge(value, assigned, False)):
        spans.append((at, at + len(written), kind))


_LOOPBACK = re.compile(r"(?i)(?:localhost|127\.0\.0\.1|\[::1\])(?![\w-]|\.\w)")  # `postgres:postgres@localhost`, a sample; on any other host it can be real


def _in_addresses(line, spans):
    at = 0
    while True:
        _in_time(line.until)
        m = _ADDRESS.search(line, at)
        if not m:
            return
        start = m.end()
        stop = _run_end(line, start, 2000)
        again = _ADDRESS.search(line, start, stop)
        stop, at = again.start() if again else stop, max(start, again.start() if again else stop)
        run = line[start:stop]
        if "@" not in run:
            continue
        near = re.match(r"[^/?#]*", run)[0]
        signs = [x.start() for x in _HOST.finditer(near)]
        if not signs and ":" in near:
            # the name and the password end only at a later @: the password holds a sign that would end a host
            name, _, port = near.partition(":")
            if not (re.fullmatch(r"\d{1,5}", port) and ("." in name or name == "localhost")):
                signs = [x.start() for x in _HOST.finditer(run)]
                if re.fullmatch(r"\d{1,5}", port):  # as a port reads; so only with a host's name behind the @
                    signs = [x for x in signs if re.match(r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?![\w.-]*@)", run[x:])]
        if not signs:
            continue
        who = run[:signs[-1]]
        user, colon, password = who.partition(":")
        if colon and password:
            if not _stands_for_none(password) and not (password == user and password.isalpha() and _LOOPBACK.match(run, signs[-1] + 1)):
                spans.append((start + len(user) + 1, start + len(who), "address-password"))
        elif len(user) >= 16 and _mixed(user) and not _stands_for_none(user):
            spans.append((start, start + len(who), "address-token"))


def _in_three_parts(line, spans):
    """A token of three parts, by its parts and not by the rule's pattern, which goes back over a long word for each start."""
    for m in line.each(_DOTTED):
        parts, at = m[0].split("."), m.start()
        for i, part in enumerate(parts[:-2]):
            one = re.search(r"(?:^|-)(eyJ[A-Za-z0-9_-]{10,})", part)
            if one and re.match(r"eyJ[A-Za-z0-9_-]{10}", parts[i + 1]) and len(parts[i + 2]) >= 10:
                spans.append((at + one.start(1), at + sum(len(x) + 1 for x in parts[i:i + 3]) - 1, "token"))
            at += len(part) + 1


def three_parts(text):
    """[(start, end)] of what the rule `jwt` matches in <text>, for the scan of a commit's lines: found by its parts, since the rule
    itself reads on to the end of a long line from each `eyJ` in it."""
    found, done, spans = [], 0, []
    if ".eyJ" in text:
        _in_three_parts(_Line(text, float("inf")), spans)
    for a, b, _ in spans:
        if a >= done:
            found.append((a, b))
            done = b
    return found


# Behind the forms above stands one rule without a form: near a secret's name, what is clearly made goes, whatever ties the two.
_NEAR = re.compile(r"(?i)(?<!looks like a )(?:passwords?|passw[oö]rte?r?|kennwort|passwd|passphrase|secret|token|credentials?|api[ _-]?key|identified by|pwd|(?<![A-Za-z0-9])pw)(?![A-Za-z0-9])")
_NEAR_WITHIN = 80
_CANDIDATE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z0-9!#$%^~@/+][^\s\"'`<>()\[\]{},;|]{9,199}")
_NAME_ENDS_LINE = re.compile(r"(?i)(?:(?:^|[\s\"'{,-])[\w.-]{0,64}?" + _NAME + r"[\"'`*]{0,3}\s{0,3}[:=]\s{0,3}[|>\\]?[+-]?[*]{0,2}|"
                             r"\bname[\"']?\s?[:=]\s?[\"']?[\w.-]{0,64}?" + _NAME + r"[\"']?,?)\s*$")
_LINE_IS_VALUE = re.compile(r"[\s>+|#*/-]{0,12}(?:[\"']?value[\"']?\s?[:=]\s?)?([\"'`]?)(?![\w.-]{1,64}[\"']?[:=])([^\s\"'`]{8,400})[\"'`]?,?\s*$")


def _line_of_a_file(value):
    """Whether the whole of <value> is a link to a line, `src/git.py#L10-L20`, its path one by _path's own test."""
    m = re.fullmatch(r"([^#]+\.\w{1,8})#L\d+(?:-L\d+)?", value)
    return m is not None and _path("./" + m[1].lstrip("/"))


def _clearly_made(value):
    """Whether <value> can be told from a word, a name, a path, a number of a version or a digest with no form to say what it is."""
    raw = value.rstrip(".:!?=")
    value = urllib.parse.unquote(raw)
    if len(value) < 10 or re.search(r"a-z|A-Z|0-9", value) or _plain(value) or _line_of_a_file(value) or "://" in raw or re.fullmatch(r"(?:[a-z0-9]+[:-]|[A-Za-z]{1,3})?[0-9a-f-]{7,}|[\d.:+TZ-]+", value):
        return False
    words = _ALNUM.findall(value)
    if any(len(w) >= 8 and not _tidy(w) and _mixed(w) and not re.fullmatch(r"[0-9a-f]+", w) for w in words):
        return True
    kinds = sum(any(c in of for c in value) for of in ("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", "!#$%^&*?~@+="))
    return kinds == 4 and not any(len(w) >= 4 and _tidy(w) for w in words)


# A line of a program that names where the value comes from. The scan reports one in a file of settings alone, where no program stands.
_PROGRAM = re.compile(r"(?:process\.env|import\.meta\.env|os\.environ|settings|config|self|this|args|var|secrets|models)[.\[(]")
_ENCODED = re.compile(r"(?i)[a-z0-9%+.-]{1,40}%(?:25){0,2}3a%(?:25){0,2}2f%(?:25){0,2}2f[^\s\"'`<>&]{1,2000}")


def _as_the_scan(line, spans):
    """What secret-scan.py reports of <line>, by its rules and its exemptions, not by those above: whatever these come to, nothing
    that scan would have shown is left. Its tokens are looked for with the others, and its private key by the whole text."""
    for name, rule, group in CONTENT_RULES:
        if name == "url-credentials":
            spans += [(*m.span(group), "address-password") for m in line.each(rule) if not is_placeholder(m[group])]
    given = [m.span(1) for m in line.each(ASSIGN_QUOTED)]
    if not given:  # as in a file of settings: a text can hold a line of one, or a program's, which has no quotes there
        given = [m.span(1) for m in line.each(ASSIGN_BARE) if not (_PROGRAM.match(m[1]) and _code(m[1]))]
    for a, b in given:
        if not is_placeholder(line[a:b]):  # less the backslash of an escaped quote behind it
            spans.append((a, b - (b - a - len(line[a:b].rstrip("\\"))) % 2, "named-value"))


def _in_queries(line, spans):
    for m in line.each(_PARAMETER):
        name, value = urllib.parse.unquote(m[1]).lower(), m[2]
        if (name.endswith(_SECRET_NAMES) or name in _SECRET_WHOLE and len(value) >= 12) and not _plain(value) and any(c.isalpha() for c in value):
            spans.append((m.start(2), m.end(2) - (value.endswith(")") and value.count(")") > value.count("(")), "address-token"))


def _in_encoded(line, spans):
    """An address inside an address, its signs written %3A%2F%2F, or %253A%252F%252F: read as what it stands for, by the rules for an
    address, and each find carried back to where it stands."""
    for m in line.each(_ENCODED):
        run, at = m[0], list(range(m.start(), m.end() + 1))
        for _ in range(3):
            if "%3a%2f%2f" not in run.lower() and "%25" not in run:
                break
            signs, where, i = [], [], 0
            while i < len(run):
                sign = re.match(r"%[0-9A-Fa-f]{2}", run[i:i + 3])
                signs.append(chr(int(run[i + 1:i + 3], 16)) if sign else run[i])
                where.append(at[i])
                i += 3 if sign else 1
            run, at = "".join(signs), where + [at[-1]]
        run, here = _Line(run, line.until), []
        _in_addresses(run, here)
        _in_queries(run, here)
        spans += [(at[a], at[b], kind) for a, b, kind in here]


_BEHIND = re.compile(r"(?i)\](?=\()|<br\s?/?>|[\u00a0\u2007\u202f]")  # the end of a link's text, a break, a blank a word processor keeps


def _as_read(line):
    """<line> with what a document has right behind a value, or between it and its name, as blanks, sign for sign: every place holds."""
    return _Line(_BEHIND.sub(lambda m: " " * len(m[0]), line), line.until) if _BEHIND.search(line) else line


def _in_names(line, spans):
    """What a sign ties to a secret's name."""
    out, parameters = 0, {a for a, _, kind in spans if kind == "address-token"}
    for m in line.each(_NAMED):
        if m.start() >= out and m.end() not in parameters:
            had = len(spans)
            if m["type"]:  # it can be the value itself, `password: <value> = text`; a type is a word or a piece of a program to _judge
                _given(line, m.end("type") - len(m["type"].lstrip(": \t")), False, "named-value", spans)
            _given(line, m.end(), "=" in m["sign"], "named-value", spans)
            out = spans[-1][1] if len(spans) > had else out
    for m in line.each(_DASHED):
        _given(line, m.end(), False, "named-value", spans)


def _in_cells(line, written, spans):
    """What stands in the cell beside a secret's name, in a row of a table. <written>: the line before _as_read, which tells a link's address."""
    if _ROW.match(line):
        for m in line.each(_CELL):
            parts = list(_CELL_PART.finditer(m[1]))
            for part in parts:  # a cell can hold a note or a link beside the value
                value, quoted, at = part[2], "`" in part[1], part.start(2)
                if part[1][-1:] == "[" and "]" in value:  # no link's text, whose end is a blank here: `[SECRET-1]`
                    opened = len(part[1]) - len(part[1].rstrip("["))
                    value, at = "[" * opened + value, at - opened
                value = value.split("`")[0] if quoted else value.rstrip("*_")
                bare = value if quoted or len(parts) == 1 else value.rstrip(".,;:!?")  # all a cell holds is no sentence
                value = value if bare == value else bare + _LOUD.match(value, len(bare))[0]
                at += m.start(1)
                if len(parts) > 1 and _MEASURE.fullmatch(value):
                    continue
                if "://" not in value and written[max(0, at - 1):at + 1] != "](" and (_judge(value, False, quoted) or _judge(bare, False, quoted)):
                    spans.append((at, at + len(value), "named-value"))


_BADGE = re.compile(r"(?i)(?<![\w+.-])(https?://[^\s\"'`<>()?]{1,400})\?(?:[^\s\"'`<>()?]{0,400}&(?:amp;)?)?(token=[^\s\"'`<>()\[\]&#]+)")
_PICTURE = re.compile(r"(?i)\.(?:svg|png|gif|jpe?g|webp)\Z")
_SHOWN = re.compile(r"(?i)(?:!\[[^\[\]]{0,200}\]\(<?|<img\s(?:[^<>]{0,200}\s)?src\s?=\s?[\"']?)\Z")


_LAST_OF_A_QUERY = re.compile(r"(?i)[?&;#](?:[\w.-]{0,64}?" + _NAME + r"|pwd?)=[^\s\"'`<>()\[\]&#]{1,400}(?=[)\]>])")
_IN_AN_ADDRESS = re.compile(r"://[^\s\"'`<>()\[\]]*\Z")


def _without_badges(text):
    """<text> with the `token` of each picture's address written over, sign for sign, as a badge has one on many a page, for all to read:
    the address of a picture shown there, or one whose path ends as a picture's name does. That parameter alone, to its own end: what
    stands before and behind it, a link around the badge for one, is read as if it were not there. The bracket behind a secret's
    name and value that end an address is a blank, so that the value ends there and not in the next link."""
    parts, done = [], 0
    for m in _BADGE.finditer(text):
        if _PICTURE.search(m[1]) or _SHOWN.search(text, max(0, m.start() - 300), m.start()):
            parts += [text[done:m.start(2)], "xxxxx=", "x" * (len(m[2]) - 6)]
            done = m.end(2)
    text, parts, done = "".join(parts) + text[done:], [], 0
    for m in _LAST_OF_A_QUERY.finditer(text):
        at = text.rfind("://", max(0, m.start() - 2000), m.start())
        if at >= 0 and _IN_AN_ADDRESS.match(text, at, m.start()):
            parts += [text[done:m.end()], " "]
            done = m.end() + 1
    return "".join(parts) + text[done:]


_IN_BRACKETS = r"\[[A-Z]{1,6}(?:[#-]\d{1,6}|\d{1,3})(?:\.\d+)*\]"
_KEY = r"[A-Z][A-Z0-9_]{0,9}(?:-\d{1,3})"  # with how many numbers it has: a short name and short numbers, since a made code comes in longer groups or more
# `[US#4]`, `[U03]/[AC02]/[TC01]\u2013[TC05]`, `[[SHOP-1-02]]`, each with a genitive's `'s`; `CWE-89`, `RFC7519`, `RS256`: each standard in the
# digits that it has and no others, since `PS482913` is a password
_ID = re.compile(r"(?:%s(?:[/\u2013-]%s)*|\[\[%s{1,3}\]\])(?:['\u2019]s)?|RFC-?\d{3,5}|(?:ISO|NIST)-?\d{3,5}(?:-\d{1,3})?(?:-(?:19|20)\d\d)?|CWE-?\d{2,4}|CVE-\d{4}-\d{4,7}|[HREP]S-?(?:256|384|512)" % (_IN_BRACKETS, _IN_BRACKETS, _KEY))
_ASSIGNED = re.compile(r"=[\s\"'`*]{0,6}\Z")
# an Epic's key, `SHOP-1-02`, in a row that a requirement's id opens, as epic-coverage.py writes them: "| [AC#12] | ... | A forgotten password |
# SHOP-1-02 (new) |". Two numbers at least, since a password can have the shape of a PRD's key, `ADMIN-2024`
_REQUIREMENTS_ROW = re.compile(r"\s*\|\s*\[?(?:U\d{1,4}/)?[A-Z]{1,4}#?\d{1,5}\]?\s*\|")
_EPIC = re.compile(_KEY + "{2,3}")
_EPIC_IN_ROW = re.compile(r"(?:[A-Z][A-Z0-9_]{0,9}|[A-Z][A-Z_]*)(?:-\d{1,3}){2,3}")  # a name of letters alone can be longer there
# and one that a sentence leads up to, by an article and a colon or a dash: "the rule for a short password: SHOP-1-02". Not where
# the value stands in quotes, is told ("the password is ...") or stands behind a label, `Admin password:`
_LED_UP = re.compile(r"(?i)\b(?:an?|the|its|their|each|every|any|no)\s(?:[^|;=:\"'`.!?]|[.!?](?!\s)){1,80}(?::|\s[\u2013\u2014-])\s\Z")


def _names_an_item(line, a, b, covers):
    """Whether what stands at <a> to <b> of <line>, behind a secret's name, names an item of a document or an Epic and is no value;
    <covers>: the line is a row that a requirement's id opens."""
    said = line[a:b].rstrip(".,;:!?")
    key = line[a:b].rstrip(".,;:")  # a `!` can be the end of a password in the shape of one
    if _ASSIGNED.search(line, max(0, a - 8), a):
        return False
    return bool(_ID.fullmatch(said) or covers and _EPIC_IN_ROW.fullmatch(key) or _EPIC.fullmatch(key) and _LED_UP.search(line, max(0, a - 120), a))


def named_values(text):
    """[(start, end)] of what is given to a secret's name in <text>, a line of a document, for the scan of a commit's lines: by a sign,
    or in the next cell of a table. Not the token of a badge."""
    written, spans, found = _Line(_without_badges(text), float("inf")), [], []
    line = _as_read(written)
    _in_names(line, spans)
    _in_cells(line, written, spans)
    covers = _REQUIREMENTS_ROW.match(line)
    for a, b, _ in sorted(spans):
        if not (found and a < found[-1][1]) and not _names_an_item(line, a, b, covers):
            found.append((a, b))
    return found


def _in_line(line, spans):
    if "://" in line:
        _in_addresses(line, spans)
    _in_queries(line, spans)
    if "%" in line:
        _in_encoded(line, spans)
    for m in line.each(_HEADER):
        if not _plain(m[1]) and any(c.isalpha() for c in m[1]):
            spans.append((*m.span(1), "token"))
    if "eyJ" in line:
        _in_three_parts(line, spans)
    for name, rule, group in CONTENT_RULES:
        if name in ("private-key", "url-credentials", "jwt"):
            continue
        for m in line.each(rule):
            if not (_stands_for_none(re.sub(r"^[A-Za-z]+[_-]", "", m[group])) and any(w in m[group].lower() for w in TOKEN_PLACEHOLDER)):
                spans.append((*m.span(group), "token"))
    for m in line.each(_MORE_TOKENS):
        spans.append((*m.span(), "token"))
    read = _as_read(line)
    _in_names(read, spans)
    _in_cells(read, line, spans)
    for m in line.each(_TOLD):
        _given(line, m.end(), False, "named-value", spans, lambda v, *_: len(v) > 7 and _mixed(v) and not _plain(v))
    for rule in (_FLAG, _ELEMENT, _SHORT_FLAG) + ((_USER,) if "curl" in line else ()):
        out = 0
        for m in line.each(rule):
            if m.end() >= out:
                had = len(spans)
                _given(line, m.end(), rule is _ELEMENT, "named-value", spans)
                out = spans[-1][1] if len(spans) > had else out
    seen, taken = 0, None
    for near in line.each(_NEAR):
        if near.end() < seen:
            continue  # what stands behind this one was looked at behind the name before it
        for m in line.each(_CANDIDATE, near.end(), near.end() + _NEAR_WITHIN + 200):
            if m.start() > near.end() + _NEAR_WITHIN:
                break
            if _clearly_made(m[0]):
                if taken is None:  # what a form above has found, sign by sign
                    taken = bytearray(len(line))
                    for a, b, _ in spans:
                        taken[a:b] = b"\1" * (b - a)
                if taken.find(1, m.start(), m.end()) < 0:
                    a, b = m.start(), m.start() + len(m[0].rstrip(".:!?\\"))
                    spans.append((a, b, "named-value"))
                    taken[a:b] = b"\1" * (b - a)
        seen = near.end() + _NEAR_WITHIN // 2
    for m in line.each(_COOKIE):
        if _mixed(m[1]) and not _plain(m[1]):
            spans.append((*m.span(1), "token"))
    _as_the_scan(line, spans)


def _key_blocks(text, spans, until):
    m = _KEY_BLOCK.search(text)
    while m:
        _in_time(until)
        at, begun = m.end(), m.start()
        m = _KEY_BLOCK.search(text, at)
        bound = min(at + _KEY_BOUND, m.start() if m else len(text))
        done = _KEY_END.search(text, at, bound)
        if done and re.search(r"[A-Za-z0-9+/=]{24,}", text[at:done.start()]):
            spans.append((begun, done.end(), "private-key"))
            continue
        # cut off before its last line: from its first line through the last that holds a part of a key, whatever stands before
        # each of them; a few lines without one can stand before the first
        end, column, without = None, 0, 0
        while at < bound:
            _in_time(until)
            stop = text.find("\n", at, bound)
            stop = bound if stop < 0 else stop
            got = text[at:stop].rstrip()
            parts = [b for b in _KEY_BODY.finditer(got) if b[0].lower() != b[0] and b[0].upper() != b[0] and re.search(r"\d", b[0])]
            if parts:  # through the quote that closes it, where there is one, as in a file of JSON: a key holds none
                quote = re.compile(r"[\"'`]").search(got, parts[-1].end())
                stops = quote.start() if quote else len(got)
                while quote and got[stops - 1] in "\\,;: \t":
                    stops -= 1
                more = _KEY_PIECE.match(got, stops)
                while more and re.search(r"[0-9+/=]", more[1]):
                    stops = more.end(1)
                    more = _KEY_PIECE.match(got, stops)
                end, column = at + stops, parts[0].start()
            else:
                last = _KEY_LAST.match(got, column)
                if end and last and re.search(r"[0-9+/=]", last[1]):
                    end = at + last.end(1)
                without += 1
                if end or without > 5:
                    break
            at = stop + 1
        if end:
            spans.append((begun, end, "private-key"))


def _look(text, until):
    spans, at = [], 0
    _key_blocks(text, spans, until)
    named = False  # whether the line before ended with a secret's name
    for line in text.split("\n"):
        _in_time(until)
        here, line = [], _Line(line, until)
        if len(line) > 7:
            _in_line(line, here)
            alone = _LINE_IS_VALUE.match(line) if named else None
            if alone and not here and (_mixed(alone[2]) or alone[1]) and _judge(alone[2], False, bool(alone[1])):
                here.append((*alone.span(2), "named-value"))
            if here:
                covers = _REQUIREMENTS_ROW.match(line)
                here = [s for s in here if s[2] != "named-value" or not _names_an_item(line, s[0], s[1], covers)]
        named = _NAME_ENDS_LINE.search(line, max(0, len(line) - 120)) is not None
        spans += [(at + a, at + b, kind) for a, b, kind in here]
        at += len(line) + 1
    out, found, done = [], {}, 0
    for a, b, kind in sorted(spans, key=lambda s: (s[0], -s[1])):
        if b <= done:
            continue  # within one that is out already
        if a < done:  # it goes on where another ends: the rest of it goes with that one
            done = b
            continue
        out += [text[done:a], MARK % KINDS[kind][2]]
        found[kind] = found.get(kind, 0) + 1
        done = b
    return "".join(out) + text[done:], found


def take_out(text):
    """(<text> with every value that looks like a secret replaced by its mark, {kind: how many}); the same text and {} where
    there is none, as there is for a text this function gave. CouldNotLook where it was not looked through."""
    if not isinstance(text, str):
        raise CouldNotLook("it is no text")
    if len(text) > LIMIT:
        raise CouldNotLook("it is longer than %s characters" % format(LIMIT, ","))
    try:
        all_found, until = {}, time.monotonic() + SECONDS
        while True:  # a mark can part what stood together, or draw it near a name: what is left is looked at until nothing more goes
            text, found = _look(text, until)
            if not found:
                break
            for kind, n in found.items():
                all_found[kind] = all_found.get(kind, 0) + n
        return text, all_found
    except CouldNotLook:
        raise
    except Exception as e:  # its own words can quote the text, so only its kind is kept, and no chain leads back
        why = type(e).__name__
    raise CouldNotLook("the look ended with %s" % why)


def _fill(template, values):
    template = re.sub(r"\[([^\]]*)\]", lambda m: m[1] if all(values.get(p) for p in re.findall(r"<\w+>", m[1])) else "", template)
    return re.sub(r"<\w+>", lambda m: values[m[0]], template)


def said(what, found, shown=False):
    """The person's line for what take_out found in the text <what> names, or None where it found nothing."""
    if not found:
        return None
    each = [KINDS[k][0] if n == 1 else KINDS[k][1] % n for k, n in found.items()]
    words, way = WHAT[what]
    return _fill(LINES["net.out"], {"<what>": words, "<found>": " and ".join(filter(None, [", ".join(each[:-1]), each[-1]])),
                                    "<shown>": LINES["net.shown"] if shown else "", "<way>": way})


def not_said(what, why):
    """The person's line where the text <what> names was not looked through; <why> is a CouldNotLook's words."""
    return _fill(LINES["net.not"], {"<why>": str(why), "<what>": WHAT[what][0]})


def _read(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as fh:
            return fh.read().decode("utf-8", "surrogateescape"), os.fstat(fd).st_mode & 0o777
    except OSError as e:
        raise CouldNotLook("its file cannot be read: %s" % type(e).__name__)


def _write(path, text, mode):
    """<text> into <path>, whole or not at all."""
    new = None
    try:
        fd, new = tempfile.mkstemp(prefix=".published-", dir=os.path.dirname(os.path.abspath(path)))
        with os.fdopen(fd, "wb") as fh:
            fh.write(text.encode("utf-8", "surrogateescape"))
            os.fchmod(fd, mode)
        os.replace(new, path)
    except OSError as e:
        if new and os.path.exists(new):
            os.unlink(new)
        raise CouldNotLook("what was found could not be taken out of its file: %s" % type(e).__name__)


def look_through(path, what, shown=False):
    """The file at <path> looked through, and written over where something was taken out: the person's line, or None."""
    text, mode = _read(path)
    new, found = take_out(text)
    if found:
        _write(path, new, mode)
    return said(what, found, shown)
# --- the two sets ---------------------------------------------------------------------------
# What must go and what must stay, made at run time with a fixed seed. Each secret is put together out of parts, so none
# stands in this file, and a set can be made again with another seed.

_LOW, _UP, _DIG, _HEX = "abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", "0123456789abcdef"


def _n(text):
    """<text> without the sign that stands in each name of a secret in the two sets and the self-tests, `pa¤ss`. Their values are made
    up, and a service that reads a pull request for real ones, as GitGuardian does, would report each line that holds a name with a
    value beside it. A row of the self-test holds this file and secret-scan.py to that."""
    return text.replace("\u00a4", "")


class _Made:
    def __init__(self, seed):
        import random
        self.r = random.Random(seed)

    def of(self, n, signs=_LOW + _UP + _DIG):
        return "".join(self.r.choice(signs) for _ in range(n))

    def word(self, n):
        """n characters as a generator of passwords gives them: letters of both cases and digits, each at least once."""
        while True:
            w = self.of(n)
            if any(c in _LOW for c in w) and any(c in _UP for c in w) and any(c in _DIG for c in w):
                return w

    def base64(self, n):
        import base64
        while True:
            w = base64.b64encode(bytes(self.r.randrange(256) for _ in range(n))).decode()
            if "/" in w[:-3] or "+" in w[:-3]:
                return w

    def one(self, *of):
        return self.r.choice(of)


def _tokens(m):
    """(the form's name, one of it): forms whose issuers have published them, or that are known by sight."""
    w, h = m.of, lambda n: m.of(n, _HEX)
    return [("github", "gh" + m.one("p", "o", "s", "u") + "_" + w(36)), ("github, fine", "github" + "_pat_" + w(22) + "_" + w(59)), ("gitlab", "gl" + "pat-" + w(20)),
            ("gitlab, a job's", "gl" + "cbt-64_" + w(20)), ("gitlab, a deploy's", "gl" + "dt-" + w(20)), ("slack", "xo" + "xb-" + w(11, _DIG) + "-" + w(12, _DIG) + "-" + w(24)),
            ("slack's hook", "https://hooks" + ".slack.com/services/T" + w(8, _UP + _DIG) + "/B" + w(8, _UP + _DIG) + "/" + w(24)), ("stripe", "sk" + "_live_" + w(24)),
            ("stripe, restricted", "rk" + "_test_" + w(24)), ("google", "AI" + "za" + w(35)), ("npm", "np" + "m_" + w(36)), ("anthropic", "sk" + "-ant-api03-" + w(80) + "AA"),
            ("openai, a project's", "sk" + "-proj-" + w(48)), ("openai", "sk" + "-" + w(48)), ("three parts", "ey" + "J" + w(17) + ".ey" + "J" + w(40) + "." + w(43)),
            ("aws, a key's id", "AK" + "IA" + w(16, _UP + _DIG)), ("aws, a session's id", "AS" + "IA" + w(16, _UP + _DIG)), ("docker", "dckr" + "_pat_" + w(27)), ("pypi", "py" + "pi-AgEIcHlwaS5vcmc" + w(70)),
            ("hugging face", "hf" + "_" + w(34, _LOW + _UP)), ("sendgrid", "S" + "G." + w(22) + "." + w(43)), ("vault", "hv" + "s." + w(28)), ("vault, a batch's", "hv" + "b." + w(90)),
            ("digitalocean", "do" + "p_v1_" + h(64)), ("databricks", "da" + "pi" + h(32)), ("a tracker's", "AT" + "ATT3xFfGF0" + w(60)), ("another tracker's", "lin" + "_api_" + w(40)), ("notion", "nt" + "n_" + w(46)),
            ("telegram", w(10, "123456789") + ":AA" + w(33)), ("shopify", "shp" + "at_" + h(32)), ("grafana", "gl" + "sa_" + w(32) + "_" + h(8)), ("mailgun", "key" + "-" + h(32)), ("twilio", "S" + "K" + h(32)),
            ("rubygems", "rubygems" + "_" + h(48)), ("sonar", "sq" + m.one("p", "u", "a") + "_" + h(40)),
            ("a webhook's key", "whsec" + "_" + w(32)), ("a hook of discord", "https://discord.com/api/" + "webhooks/" + w(18, _DIG) + "/" + w(68)), ("google, an access", "ya" + "29." + w(60)), ("age", "AGE-" + "SECRET-KEY-1" + w(58, _UP + _DIG)), ("terraform", w(14) + ".atlas" + "v1." + w(67)), ("slack, an app's", "xa" + "pp-1-A" + w(10, _UP + _DIG) + "-" + w(13, _DIG) + "-" + h(64))]


_SIGNS = "!$%^&*()-_=+[]{}|;:,.?/#~<>`@"
_FIELDS = tuple(_n("pa¤ssword DB_PA¤SSWORD POSTGRES_PA¤SSWORD PGPA¤SSWORD MYSQL_PW¤D SMTP_PA¤SS spring.datasource.pa¤ssword "
                          "pa¤ssphrase client_se¤cret JWT_SE¤CRET se¤cret se¤cretKey SE¤CRET_KEY_BASE AP¤I_KEY ap¤iKey x-ap¤i-key "
                          "access_to¤ken refreshTo¤ken GITHUB_TO¤KEN to¤ken Ac¤countKey SharedAc¤cessKey aws_se¤cret_ac¤cess_key "
                          "private_to¤ken").split())
_CARRIERS = ("fix: the login failed with %s", "- Evidence: %s", "The job printed %s and stopped.", "> %s", "%s", "| login | %s |", "ran %s; it exited 1", "see %s, for example", "The call (%s) was refused.", "1. `%s`")


def _must_go(seed=7):
    """[(kind, text, [what of it must not be there afterwards])], some 400 of them."""
    m, out, n = _Made(seed), [], 0

    def add(kind, text, *secrets, plain=False):
        nonlocal n
        n += 1
        out.append((kind, text if plain else _CARRIERS[n % len(_CARRIERS)] % text, list(secrets)))
    # tokens of a known form, bare, in backticks, behind a word, behind a name
    for name, t in _tokens(m):
        add("a token of a known form", t, t)
        add("a token of a known form", "`%s`" % t, t)
    for name, t in _tokens(m):
        add("a token behind a name", "%s=%s" % (m.one("TOKEN", "API_KEY", "GITHUB_TOKEN"), t), t)
    # one of the forms the scan knows as well, right behind each sign and right ahead of it
    for i, sign in enumerate("!$%^&*()=+[]{}|;:,.?/#~<>`@'\"-"):
        for name, t in (_tokens(m)[i % 14], _tokens(m)[14]):
            add("a token glued to a sign", "got " + sign + t + (sign if sign not in "-=/+_" else " ") + " back", t)
    for t in (_tokens(m)[14][1], _tokens(m)[14][1]):
        add("a token glued to a sign", "got ..." + t + "...", t)
    # addresses: every sign a password can hold, at several places, and hosts of several kinds
    hosts = ("db.example.org/orders", "db/orders", "10.2.3.4:5432/x", "git.example.org:8443/a.git", "[2001:db8::1]/x", "localhost:6379")
    for i, sign in enumerate(_SIGNS):
        for at in ("in", "end" if i % 2 else "begin"):
            a, b = m.word(6), m.word(6)
            p = {"in": a + sign + b, "end": a + b + sign, "begin": sign + a + b}[at]
            add("a password in an address", "%s://%s:%s@%s" % (m.one("https", "postgres", "mysql", "amqp", "mongodb+srv", "ftp"), m.one("jane", "app", "jane.doe", "svc-build"), p, hosts[(i + (at != "in")) % len(hosts)]), a, b)
    for user in ("", "oauth2", "x-access-token"):
        p = m.word(24)
        add("a password in an address", "https://%s:%s@git.example.org/x.git" % (user, p), p)
    for n_ in (20, 32, 40):
        p = m.of(n_, _HEX)
        add("a token alone in an address", "https://%s@git.example.org/x.git" % p, p)
    p = m.of(11, _LOW)
    add("a password in an address", "https://jane:%s@git.example.org/x" % p, p)
    # names with a value: each name in several forms
    forms = ("%s=%s", "%s: %s", '"%s": "%s"', '%s = "%s"', "'%s' => '%s'", "export %s=%s", "docker run -e %s=%s app", '%s := "%s"', "`%s=%s`", "**%s**: %s", "{'%s': '%s', 'user': 'jane'}", '{\\"%s\\":\\"%s\\"}')
    for i, name in enumerate(_FIELDS):
        for j in range(4):
            v = m.word(m.one(10, 14, 20, 32))
            add("a value behind a name", forms[(i * 4 + j) % len(forms)] % (name, v), v)
    # values that a rule could take for something else
    for sign in ",;&|()[]{}<>#!$%^*~?:/+=@.":
        a, b = m.word(7), m.word(7)
        add("a value with a sign in it", "%s=%s%s%s" % (m.one("DB_PASSWORD", "password", "client_secret"), a, sign, b), a, b)
    for tail in (",example", ";sample=1", "&example=1", "|example", ", for example", "; a sample", ")", ").", ",changeme", ";Encrypt=true;", "&x=1", "...", ":", "', 'your-name'"):
        v = m.word(12)
        add("a value with something right behind it", _n("pa¤ssword=%s%s") % (v, tail), v)
    for v in (m.word(8) + "." + m.word(9), m.word(6) + "." + m.word(6) + "." + m.word(6), "s." + m.word(24)):
        add("a dotted value", _n("to¤ken=%s") % v, v)
        add("a dotted value", _n('"ap¤i_key": "%s"') % v, v)
    for size in (15, 24, 48, 64):
        for form in (_n("Ac¤countKey=%s"), _n("se¤cret: %s"), _n('"client_se¤cret": "%s"'), _n("pa¤ssword=/%s")):
            v = m.base64(size)
            add("a value in base64", form % v, v)
    for v in ("Hunter" + "TwoXq", "qRt" + "ZpLmNwV", "Zebra" + "Quilt" + "Sun", m.of(12, _LOW + _UP) + "qZ"):
        for form in (_n("pa¤ssword=%s"), _n('pa¤ssword: "%s"')):
            add("mixed case without a digit", form % v, v)
    for v in ("hunter" + "22", "s3cr3t" + "Passw0rd", "Winter" + "2024!", "p4ss" + "w0rd1", "letmein" + "#1"):
        for form in (_n("pa¤ssword=%s"), _n("pa¤ssword: %s"), "--password %s"):
            add("a weak password", form % v, v)
    for v in ("my pass " + "12word", "Tr0ub4dor" + " and 3", "a7 b8" + " c9 d0x"):
        add("a quoted value with a blank", _n('pa¤ssword="%s"') % v, v)
        add("a quoted value with a blank", _n('"pa¤ssphrase": "%s"') % v, v)
    # headers, flags, elements, lines of a log and of a trace
    for form in (_n("Au¤thorization: Be¤arer %s"), _n("au¤thorization: to¤ken %s"), _n("-H 'Au¤thorization: Be¤arer %s'"), _n("X-Ap¤i-Key: %s"), _n("PRIVATE-TO¤KEN: %s"), _n("Set-Co¤okie: session=%s; Path=/"), "sent Bearer %s to it", _n("Proxy-Au¤thorization: Basic %s="),
                 _n("mysql --pa¤ssword=%s -h db"), "psql --password %s -h db", "curl -u jane:%s https://git.example.org/x", "sshpass -p %s ssh jane@db", "<password>%s</password>", '<add key="password" value="%s"/>',
                 _n('time="2026-12-25T10:11:12Z" level=error msg="refused" pa¤ssword=%s user=jane'), _n("2026-12-25 10:11:12 ERROR login refused: to¤ken=%s (401)"), _n("    at connect (config.js:12:7) { pa¤ssword: '%s' }"),
                 _n("ValueError: bad url, pa¤ssword=%s, host=db"), _n("https://api.example.org/v1/x?access_to¤ken=%s&page=2"), "https://example.org/a.zip?X-Amz-Signature=%s", _n("https://example.org/cb#access_to¤ken=%s"), _n("user=jane&pa¤ssword=%s&remember=1"),
                 _n("Server=db;User Id=sa;Pa¤ssword=%s;Encrypt=true"), _n("jdbc:sqlserver://db:1433;user=sa;pa¤ssword=%s;encrypt=true"), '{"auths": {"r.example.org": {"auth": "%s"}}}', "INSERT INTO users (name, password) VALUES ('jane', '%s')",
                 _n("the pa¤ssword is %s"), "password for jane: %s"):
        for size in (16, 28):
            v = m.word(size)
            add("a header, a flag, a line of a log", form % v, v)
    for _ in range(3):
        t = m.of(10, "123456789") + ":AA" + m.of(33)
        add("a token in its address", "https://api.telegram.org/bot" + t + "/getMe", t)
    # German, and a value in quotes right behind the name
    for form in (_n("Pa¤sswort: %s"), _n("Ke¤nnwort: %s"), _n("Pa¤sswort=%s"), _n("das Pa¤sswort ist %s"), _n("Ke¤nnwort lautet %s"), "the password `%s` was refused", "das Passwort \"%s\" gilt nicht", _n("DB_PA¤SSWORT=%s"), "das Passwort für den Dienst heißt jetzt %s", _n("Pa¤sswörter: jane %s")):
        for size in (11, 16):
            v = m.word(size)
            add("German, or in quotes behind the name", form % v, v)
    for form in (_n("pw¤: %s"), "PW %s", _n("the pw¤ is %s"), _n("PW¤=%s"), "user jane, pw %s", _n("dbpw¤d=%s"), _n("the rootpw¤d is %s")):
        for size in (11, 16):
            v = m.word(size)
            add("pw, as in a chat", form % v, v)
    # as a document shows one: the sign inside the bold, a cell beside the name
    for form in (_n("**Pa¤ssword:** %s"), _n("**Pa¤ssword:** `%s`"), _n("__To¤ken:__ %s"), _n("- *AP¤I key:* %s"), _n("| Pa¤ssword | %s |"), _n("| `DB_PA¤SSWORD` | `%s` | the shop |"), _n("> | **Se¤cret** | **%s** |"), _n("|Pa¤ssword |%s")):
        for size in (9, 16):
            v = m.word(size)
            add("as a document shows one", form % v, v, plain=True)
    # forms of programs that have a shape
    for form in (_n("au¤th: { user: 'jane', pa¤ss: '%s' }"), "DB_PW=%s", _n("_au¤th=%s"), _n("//npm.example.org/:_au¤th=%s"), _n("Au¤thorization: %s"), _n('"Au¤thorization": "Api-To¤ken %s"'), "docker login -u jane -p %s r.example.org", "podman login r.example.org -p %s", "redis-cli -h db -a %s ping", "twine upload -u jane -p %s dist"):
        for size in (14, 24):
            v = m.word(size)
            add("a form of a program", form % v, v)
    # an address inside an address, encoded once or twice
    for form in ("https://example.org/login?next=https%%3A%%2F%%2Fjane%%3A%s%%40git.example.org%%2Fx", "https://example.org/r?u=postgres%%3a%%2f%%2fapp%%3a%s%%40db%%2forders&x=1", "next=https%%253A%%252F%%252Fjane%%253A%s%%2540git.example.org",
                 "https://example.org/r?u=https%%3A%%2F%%2Fapi.example.org%%2F%%3Faccess_token%%3D%s%%26x%%3D1", "repo%%3Dhttps%%3A%%2F%%2Foauth2%%3A%s%%40git.example.org"):
        for size in (10, 20):
            v = m.word(size)
            add("an address inside an address", form % v, v)
    # a value where a type can stand
    for form in (_n("pa¤ssword: %s: failed"), _n("pa¤ssword: %s = refused"), "api_key %s = used twice", _n("DB_PA¤SSWORD: %s := x"), _n("client_se¤cret: %s | None = None"), _n("se¤cret: %s: string"), "token %s: expired"):
        for size in (8, 10, 16):
            v = m.word(size)
            add("a value where a type can stand", form % v, v)
    # private keys
    for kind in ("RSA PRIVATE", "EC PRIVATE", "OPENSSH PRIVATE", "PRIVATE", "ENCRYPTED PRIVATE"):
        first, last = "-----BEGIN " + kind + " KEY-----", "-----END " + kind + " KEY-----"
        for prefix in ("", "> ", "+", "    ", "E   ", "// ", "* ", "[stderr] ", "| ", "NUM: ", "FILE:NUM:", "2026-12-25T10:11:12Z INFO ", "\t"):
            body = [m.base64(48)[:64] for _ in range(3)] + [m.base64(20)]
            head = ["Proc-Type: 4,ENCRYPTED", "DEK-Info: AES-128-CBC," + m.of(32, _UP[:6] + _DIG), ""] if kind == "RSA PRIVATE" and len(out) % 2 else []
            whole = len(out) % 3 != 0
            lines = [first, *head, *body] + ([last] if whole else [])
            text = "\n".join(prefix.replace("NUM", str(i)).replace("FILE", "server.pem") + x for i, x in enumerate(lines, 1))
            add("a private key, " + ("whole" if whole else "cut off"), "The step printed\n\n" + text + "\n\nand stopped.", *body[:3], *(body[3:] if whole else []), plain=True)
    for join in ("\\n", " ", "\\r\\n"):
        body = [m.base64(48)[:64] for _ in range(3)]
        first, last = "-----BEGIN " + "PRIVATE KEY-----", "-----END " + "PRIVATE KEY-----"
        add("a private key on one line", _n('"pr¤ivate_key": "') + join.join([first, *body, last]) + '"', *body)
        add("a private key on one line", _n("PR¤IVATE_KEY=") + join.join([first, *body]), *body)
    return out


def _must_stay(seed=7):
    """[(kind, text)], some 400 lines that look a little like a secret and hold none. A path, a piece of a program and a word stand in a
    sentence: alone on a line behind its name, as in a file of settings, secret-scan.py reports one, and so it goes."""
    m, out = _Made(seed), []
    h = lambda n: m.of(n, _HEX)

    def add(kind, *texts):
        out.extend((kind, "it reads " + t + " there" if kind in ("a path", "a name in a program", "a word behind a name") else t) for t in texts)
    add("a path", *["%s%s%s" % (n, s, p) for p in ("/run/secrets/db1", "./keys/a1.pem", "../conf/tls-2024.key", "~/.ssh/id_ed25519", "/etc/ssl/private/server1.key", "C:\\keys\\db1.pfx", "conf/prod2/secret.yaml",
                                                     "/var/lib/app1/token", "keys/2026/jane.p12", "${HOME}/.netrc", "/opt/app-1.2.3/secrets.json", "file:///etc/app1/key.pem") for n, s in (("password_file", "="), ("secret", ": "), ("private_key", "="), ("--token", " "))])
    add("a name in a program", *["%s%s%s" % (n, s, c) for c in ("config.db1.password", "os.environ[\"DB_PASSWORD\"]", "getPassword(user1)", "self.read_token(path)", "settings.API_KEY_V2", "module.db1.password", "aws_secretsmanager_secret.db1.id",
                                                                 "var.token_v2", "process.env.TOKEN2", "crypt(clear, salt1)", "user.password1", "req.body.password", "None", "str", "Optional[str]", "${{ secrets.NPM_TOKEN }}", "$(cat /run/secrets/db1)", "hash_v2(value)", "data[\"token\"]", "vault.read(\"kv/db1\")")
                                  for n, s in (("password", " = "), ("secret", "="), ("api_key", ": "), ("token", "="))])
    add("a stand-in", *["%s%s%s" % (a, b, "@h/x" if a[:5] == "https" else "") for b in (_n("<pa¤ssword>"), _n("<your-to¤ken-1>"), _n("$DB_PA¤SSWORD"), _n("${TO¤KEN1}"), _n("%PA¤SSWORD1%"), _n("{{ to¤ken1 }}"), "********", "xxxxxxxx", "changeme", "changeme123", _n("your-ap¤i-key-1"), _n("example-to¤ken-1"), "REDACTED", "...", "\u2026", _n("[left out: looks like a pa¤ssword]"), "my_sample_key1", "TODO", "null", "''", _n("dummy-se¤cret-2"))
                         for a in (_n("pa¤ssword="), _n("AP¤I_KEY: "), "https://jane:")])
    add("a commit, a digest, a version", *["%s" % x for x in ("reverts " + h(40), "since " + h(7) + ", " + h(9) + " too", "sha256:" + h(64), "nginx:1.25@sha256:" + h(64), "integrity=\"sha512-" + m.base64(64) + "\"", "h1:" + m.base64(32) + " go.sum", "token-kit 3.14.2-rc.1+build.77",
                                                          "key: ACME-7-01, workitem_key: SHOP-1234", "uuid " + "-".join(h(k) for k in (8, 4, 4, 4, 12)), "etag W/\"" + h(20) + "\"", "blob " + h(40) + " secret.md", "Change-Id: I" + h(40), "npm@10.8.2, node v22.1.0, secret-tool 0.20.5", "tag v1.2.3-7-g" + h(8),
                                                          "\"resolved\": \"https://registry.npmjs.org/token-stream/-/token-stream-1.0.0.tgz\"")])
    add("a small icon", *["%s" % x for x in ("![](data:image/png;base64," + m.base64(120) + ")", "background: url(data:image/gif;base64," + m.base64(60) + ")", "<img src=\"data:image/svg+xml;base64," + m.base64(90) + "\">", "icon = \"" + m.base64(80) + "\"", "logo: " + m.base64(99))])
    add("an address without a secret", "http://localhost:8080/@vite/client", "https://git.example.org:8443/users/jane@example.org", "ssh://git@git.example.org:7999/a/b.git", "git@github.com:acme/shop1.git", "https://medium.example/@name/post-1", "http://web:8080/@scope/pkg1", "https://example.org/a?page=2&sort=name&key=ACME-12#top1",
        "https://jane@git.example.org/x.git", "https://example.org/?q=password&lang=en1", "mailto:jane.doe1@example.org", "redis://cache1:6379/0", "2014-09-19:20140919102345.GA1234@mail.example.org: a patch", "postgres://localhost:5432/orders1", _n("https://example.org/reset?to¤ken=<to¤ken>"), "https://user:" + "password@host/x", "see https://a.example/x:y@z", "as its [authentication token](../API%20Context%20Information.md#tokens), it must")
    add("a program's own line", _n("se¤cret=se¤crets.to¤ken_hex(16)"), _n("pa¤ssword = settings.DB_PA¤SSWORD"), _n("pa¤ssword: process.env.DB_PA¤SSWORD"), _n("  se¤cret: config.auth.se¤cret1"), _n("to¤ken=self.read_to¤ken(path1)"), _n("ap¤i_key = os.environ[\"AP¤I_KEY_V2\"]"))
    add("an address without a secret", "postgres://postgres:" + "postgres@localhost:5432/app", "amqp://guest:" + "guest@127.0.0.1/x", "mysql://root:" + "root@[::1]:3306/x", "guest:" + "guest@localhost", _n("the to¤ken is read in lib/git.py#L10 and [here](docs/a-b/auth_v2.md#L7-L9)"), "see the token in [its file](../src/git.py#L10-L20)")
    add("a table's cell", *["| %s | %s |" % (n, w) for n in _n("Pa¤ssword|`to¤ken`|**AP¤I key**|DB_PA¤SSWORD").split("|") for w in (
        "required", "string", "8 to 64 characters", "expires after 90days", "hashed with sha-256, then base64", "at least 12 characters<br>one digit", "[see the vault](https://h.example.org/a/b2c3d4e5)", "RS256 or ES256, valid for 3600s", "header `X-Api-Key`", "RS256", "HS256/RS256", "`changeme`", _n("`<pa¤ssword>`"), _n("$DB_PA¤SSWORD"), "VARCHAR(255)", "string(64)", "see the vault", "", "none", "`null`", "3600", "yes", "db-credentials-v2", "X-Api-Key", "`Bearer`", "n/a")],
        _n("cat f | to¤ken | x1y2z3a4"), _n("| user | pa¤ssword |"), _n("| --- | --- |"), _n("**Pa¤ssword:** required, 8 to 64 characters"), _n("**To¤ken:** see `docs/auth2.md`"), _n("To¤ken: 90days at most"), _n("- **To¤ken:** SHA256, as before"))
    add("a sentence, German", _n("Pa¤sswort: siehe Tresor"), _n("Ke¤nnwort: Pflichtfeld"), _n("Das Pa¤sswort ist abgelaufen, das Ke¤nnwort war falsch"), _n("Pa¤sswort vergessen? Ke¤nnwort: mindestens 12 Zeichen"))
    add("a sentence", _n("The access to¤ken is read once; the se¤cret: rotate it yearly."), _n("AP¤I key required, pa¤ssword (hashed) and pa¤ss: 12 of 14."), "The password must have 12 characters, one of them a digit.", _n("to¤ken: 12 of 14 tests, 3 skipped"), _n("a key is (^|[^A-Za-z0-9_-])<to¤ken>($|[^A-Za-z0-9_-]), to¤ken=[A-Za-z0-9]{36}"), _n("max_to¤kens=4096, to¤ken_count: 1234567"), "Bearer authentication, Basic Authentication and Bearer tokens2",
        "fix(auth): the token expires after 3600s [ACME-7]", _n("se¤cret: db-cr¤edentials-v2 is mounted twice"), _n("se¤cretName: app-tls-2024"), _n("with existingSe¤cret=pg-auth-1"), _n("def f(pa¤ssword: Optional[str] = None, to¤ken: str = REQUIRED, se¤cret: list[Field] | None = None)"), _n("pa¤ssword: required, 8 to 64 characters"), "The key: value pairs of the header1", "passwords1.md and secrets2.md are gone", _n("the se¤cret is that nobody reads line2"),
        _n("pa¤ssword=True in the test, pa¤ssword=None in the other"), _n("au¤th: oauth2, to¤ken: opaque"), "--password-stdin and --token-file2 are new", _n("co¤okie: SameSite=Lax"), "a password in base64 is no secret kept", _n("here se¤cret=Se¤cretManagerServiceClient"), _n("to¤ken=AccessTo¤kenProvider"), _n("pa¤ssword: \"must be at least 12 characters\""), _n("pa¤ssphrase: \"Enter the pa¤ssphrase for key 2\""),
        "session=1 of 3, key=42, sig=ok", "OPENAI_API_KEY and DB_PASSWORD are read from the environment2", "the BEGIN PRIVATE KEY line is missing", "-----BEGIN CERTIFICATE-----", "a key block opens with -----BEGIN " + "PRIVATE KEY----- and has to be whole", "ssh-ed25519 " + "AAAAC3NzaC1lZDI1NTE5AAAAI" + m.of(43) + " jane@laptop")
    names = _n("pa¤ssword se¤cret to¤ken ap¤i_key client_se¤cret").split()
    add("a word behind a name", *["%s%s%s" % (n, s, w) for n in names for s in ("=", ": ") for w in ("required", "optional", "string", "postgres", _n("db-cr¤edentials"), _n("my-app-db-se¤cret-v2"), _n("Se¤cretName"), "True", "read-only", "hashed", "rotated", "42")])
    return out


def _of_any_kind(seed=7):
    """[(the value's kind, text, [value])]: values as a password manager and a server make them, behind a name, in forms of every day."""
    m, out = _Made(seed), []
    signs = "".join(c for c in map(chr, range(33, 127)) if not c.isalnum())
    values = (("every sign", lambda: m.word(4) + m.of(12, _LOW + _UP + _DIG + signs.translate({34: None, 39: None, 96: None, 92: None}))), ("every sign and quotes", lambda: m.word(4) + m.of(12, _LOW + _UP + _DIG + signs)),
              ("eight signs", lambda: m.word(4) + m.of(4, "!#$%*+?@^~" + _LOW)), ("small letters and digits", lambda: m.of(11, _LOW) + m.of(5, _DIG)), ("a digest's", lambda: m.of(31, _HEX) + "7a"), ("url-safe", lambda: m.of(43, _LOW + _UP + _DIG + "-_")),
              ("a uuid", lambda: "-".join(m.of(n, _HEX) for n in (8, 4, 4, 4, 11)) + "b"), ("words and a number", lambda: "-".join(m.one("coral", "maple", "otter", "violet", "stone") for _ in range(3)) + "-" + m.of(2, _DIG)), ("letters alone", lambda: m.of(16, _LOW + _UP)))
    forms = (_n("pa¤ssword=%s"), _n("DB_PA¤SSWORD: %s"), _n('ap¤i_key = "%s"'), _n('{"to¤ken": "%s"}'), _n("export SE¤CRET_KEY=%s"), _n("`client_se¤cret=%s`"), _n("refused (pa¤ssword=%s)"), "--token %s", "postgres://app:%s@db.example.org/x", _n("| x | API_TO¤KEN=%s |"), _n("pa¤ssword=%s, user=jane"), _n("TO¤KEN=%s npm publish"), "- name: DB_PASSWORD\n  value: \"%s\"")
    for kind, value in values:
        for form in forms * 2:
            v = value()
            if not ('"%s"' in form and '"' in v or "`" in form and "`" in v):
                out.append((kind, "fix: it stopped at\n" + form % v, [v]))
    return out


def _left(text, secrets, out):
    """Whether six characters of a secret, one after another, still stand in <out> that do not stand around it in <text> as well."""
    out, frame = re.sub(r"\[left out: looks like a [a-z ]+\]", "\0", out), text
    for s in secrets:
        frame = frame.replace(s, "\0")
    return any(s[i:i + 6] in out and s[i:i + 6] not in frame for s in secrets for i in range(max(1, len(s) - 5)))


def _bent(n, seed=7, broken=True):
    """<n> of (text, [secret]): a secret behind a name, bent as programs and people bend it: a type between the two, any sign, blanks,
    quotes, something harmless ahead of the value or right behind it, a prefix to the line; one line in five holds a token of a known
    form instead, with no name, glued between any two signs, and, where <broken>, now and then one more sign anywhere, in the name too."""
    m, out = _Made(seed), []
    signs = "".join(c for c in map(chr, range(33, 127)) if not c.isalnum() and c not in "\"'`\\")
    names = _FIELDS + tuple(_n("db.pa¤ssword app_se¤cret authTo¤ken si¤gning_key sharedSe¤cret hm¤ac_key X_AP¤I_KEY pr¤ivate-key "
                                      "npm_authTo¤ken Pa¤ssword MY_SE¤CRET").split())
    types = ("",) * 6 + (": str", ": String", " string", ": str | None", ": Optional[str]", ": &'static str", " : string", ": Final[str]", ": SecretStr", " varchar")
    ops = ("=", "=", ":", ": ", " = ", " := ", " => ", " : ", "  =  ", "=\t", "==")
    heads = ("",) * 6 + ("XXX,", "example,", "$TOKEN,", "/etc/app/x.pem;", "config.db.password,", "changeme|", "None&", "REDACTED;", "true,", "<token>,", "getSecret();", "a,", "user;", "${X}|")
    tails = ("",) * 6 + (",example", ";", ",", ")", "),", " # rotated", " // old", ".", ";sample", "&x=1", " \\", "|changeme", ", user=jane", "}")
    before = ("",) * 6 + ("+", "- ", "> ", "    ", "12: ", "| ", "export ", "const ", "val ", "  let ", "- Evidence: ", "E   ", "[ERROR] ", "x.", "self.", "{", "(", "private static final String ", "ENV ", "set ", "-e ", "fix: ran with ")
    values = (lambda: m.word(m.one(8, 10, 14, 20, 32)), lambda: m.word(5) + m.of(9, _LOW + _UP + _DIG + signs), lambda: m.of(32, _HEX[:15]) + "f7", lambda: m.base64(24), lambda: m.word(6) + "." + m.word(7), lambda: m.of(12, _LOW) + m.of(2, _DIG), lambda: m.one(*_tokens(m))[1])
    for _ in range(n):
        if not m.r.randrange(5):
            v = m.one(*(_tokens(m)[:15] * 2 + _tokens(m)))[1]
            glue = lambda: m.one("", "", *signs, "...", "..", "'", '"', "`", " ", "](", "x.", "is.", "\u2026", "\u00e9")
            out.append((m.one("got ", "", "see ", "- ", "| ", "a, ") + glue() + v + glue() + m.one("", " and so on", " |", "x"), [v]))
            continue
        v, q = m.one(*values)(), m.one("", "", '"', "'", '"', "`", '\\"')
        head = m.one(*heads)
        kq = m.one("", "", "", '"', "'")
        lead, tail = m.one(*before) + kq + m.one(*names) + kq + m.one(*types) + m.one(*ops) + q + head, q + m.one(*tails)
        if broken and not m.r.randrange(4):  # one sign more, somewhere around it
            i = m.r.randrange(len(lead) + 1)
            lead = lead[:i] + m.one(*(signs + "\"'` ")) + lead[i:]
        out.append((lead + v + tail, [v]))
    return out




# --- the self-test --------------------------------------------------------------------------

def selftest():
    """Every value here is made up at run time out of parts, so that no scanner of a host takes this file for one that holds
    a secret, and no row's name holds a value."""
    import random
    import shutil
    import stat
    import subprocess
    made = random.Random(7)
    cases, failed = [0], []

    def check(name, ok):
        cases[0] += 1
        if not ok:
            failed.append(name)
            print("FAIL " + name)

    low, up, dig = "abcdefghijkmnopqrstuvwxyz", "ABCDEFGHJKLMNPQRSTUVWXYZ", "23456789"

    def word(n, of=low + up + dig):
        w = [made.choice(of) for _ in range(n)]
        if n > 2 and of != dig:
            w[1], w[2] = made.choice(dig), made.choice([c for c in of if c.isalpha()])
        return "".join(w)

    hexa = "0123456789abcdef"
    at, pw, eq = "@", "pass" + "word", "="
    v = {n: word(n) for n in (6, 12, 14, 16, 28, 40)}
    small = "".join(made.choice(low) for _ in range(11))
    # what a tool can print: (its name, the text before the value, the value, the text after it, the kind)
    seen = [
        ("git's address, a password", "fatal: unable to access 'https://jane:", v[14], at + "git.example.org/x.git/': 403", "address-password"),
        ("a password of small letters alone", "clone of https://jane:", small, at + "git.example.org/x", "address-password"),
        ("a password that holds a raw /", "clone of https://jane:", word(5) + "/" + word(5), at + "git.example.org/x", "address-password"),
        ("a password that holds an @", "clone of https://jane:", word(5) + at + word(5), at + "git.example.org/x", "address-password"),
        ("an address with a token alone", "Authentication failed for 'https://", word(40, hexa), at + "git.example.org/x/y'", "address-token"),
        ("a token of a known shape in an address", "failed for 'https://", "gh" + "p_" + word(36), at + "github.com/x/y'", "address-token"),
        ("pip's index", "Could not find a version in https://build:", v[28], at + "pypi.example.org/simple/", "address-password"),
        ("a database's address", "could not connect: postgres://app:", v[12], at + "db/orders", "address-password"),
        ("npm's scoped key", "//npm.example.org/:_auth" + "Token" + eq, word(36), "", "named-value"),
        ("npm's own token", "npm ERR! 401 ", "np" + "m_" + word(36), " rejected", "token"),
        ("a connection string", "dsn: host=db user=app " + pw + eq, v[12], " dbname=orders", "named-value"),
        ("a parameter of an address", "jdbc:postgresql://db/orders?user=app&" + pw + eq, v[12], "", "address-token"),
        ("an environment line", "DB_" + pw.upper() + eq, v[16], "", "named-value"),
        ("a name with its word run together", "PG" + pw.upper() + eq, v[12], " psql -h db", "named-value"),
        ("a short name", "DB_PA" + "SS" + eq, v[12], "", "named-value"),
        ("a flag", "mysql --" + pw + eq, v[12], " -h db", "named-value"),
        ("a quoted value in JSON", '{"' + pw + '": "', word(9, low + "#!") + "x", '"}', "named-value"),
        ("a header", "Authoriza" + "tion: Bearer ", v[40], "", "token"),
        ("a basic header", "authoriza" + "tion: Basic ", word(26) + eq, "", "token"),
        ("a signed address", "GET https://files.example.org/a.zip?X-Amz-Signa" + "ture" + eq, word(64, hexa), "&x=1 403", "address-token"),
        ("a token in an address's query", "GET https://api.example.org/v1/x?access_" + "token" + eq, word(32), " 401", "address-token"),
        ("a token of three parts", "invalid token ", "ey" + "J" + word(20) + ".ey" + "J" + word(40) + "." + word(43), "", "token"),
        ("a cloud's key id", _n("InvalidClientTo¤kenId: "), "AK" + "IA" + word(16, up + dig), "", "token"),
        ("a cloud's secret, named", "aws_secret_access_" + "key = ", v[40], "", "named-value"),
    ]
    for sign in "?#<>/@:|(":
        seen.append(("a password in an address with %s in it" % sign, "clone of https://jane:", word(6) + sign + word(6), at + "git.example.org/x.git refused", "address-password"))
    for sign in "?#/":
        seen.append(("a password in an address that begins as a port, then %s" % sign, "clone of https://jane:", "2222" + sign + word(6), at + "git.example.org/x", "address-password"))
    for sign in "(;|<{[,&)$!%":
        seen.append(("a named value with %s in it" % sign, "DB_" + pw.upper() + eq, word(6) + sign + word(6), " was used", "named-value"))
    seen += [
        ("a named value of mixed case without a digit", pw + eq, "Hunter" + "TwoXq", " was used", "named-value"),
        ("a named value of letters and signs", pw + eq, "hunter#" + "two!x", " was used", "named-value"),
        ("a named value that ends a sentence", "it ran with " + pw + eq, word(9), ".", "named-value"),
        ("a named value in backticks", pw + ": `", word(12), "` was refused", "named-value"),
        ("a name in bold", "**" + pw + "**: ", word(12), "", "named-value"),
        ("a name of two words", "API " + "key: ", word(16), "", "named-value"),
        ("a name set by an arrow", "'" + pw + "' => '", word(12), "'", "named-value"),
        ("an element of XML", "<" + pw + ">", word(10), "</" + pw + ">", "named-value"),
        ("a flag with a blank after it", "mysql --" + pw + " ", word(12), " -h db", "named-value"),
        ("curl's user", "curl -u jane:", word(12), " https://git.example.org/x", "named-value"),
        ("a bearer without its header", "it sent Bearer ", word(32), " to the server", "token"),
        ("a cookie", "Set-" + _n("Co¤okie: session") + eq, word(32), "; Path=/", "token"),
        ("a parameter whose name is encoded", "https://example.org/x?pass%77ord" + eq, word(12), "", "address-token"),
        ("a parameter behind a #", "https://example.org/cb#access_" + "token" + eq, word(12), "&x=1", "address-token"),
        ("a login in JSON", '{"au' + 'th": "', word(40), '"}', "named-value"),
        ("a short parameter of an address inside another", "next=https%3A%2F%2Fapi.example.org%2F%3Faccess_" + "token%3D", word(7), "%26x%3D1", "address-token"),
        ("a parameter at the end of a link", _n("see [this](https://example.org/x?to¤ken="), word(12), ") again", "address-token"),
        ("a made value with a link's end in it", "the token for the build is now here " + "", word(9) + "#L" + "4" + word(6), " in use", "named-value"),
        ("a made value ahead of a link's end", "the token for it: see ", word(16) + ".py#L10", " in use", "named-value"),
        ("a cell in bold", "| **" + pw + "** | **", word(12), "** | the shop |", "named-value"),
        ("a name in bold, its sign inside", "**" + pw + ":** `", word(12), "` for the shop", "named-value"),
        # as a document gives one, short: a dash, an arrow, a hard blank; a break or a link's end behind it; a cell of several parts
        ("a dash for a sign", pw + " \u2014 ", word(7), " for the shop", "named-value"),
        ("an arrow for a sign", "**" + pw + "** -> `", word(7), "`", "named-value"),
        ("a break behind it", pw + ": ", word(7), "<br>for the shop", "named-value"),
        ("the text of a link", "[" + pw + ": ", word(7), "](https://h.example.org/x) there", "named-value"),
        ("a hard blank behind the colon", pw + ":\u00a0", word(7), " for the shop", "named-value"),
        ("hard blanks around the colon", pw + "\u202f:\u202f", word(7), "\u00a0for the shop", "named-value"),
        ("a cell with a break", "| " + pw + " | ", word(7), "<br>for the shop |", "named-value"),
        ("a cell with a link", "| " + pw + " | [", word(7), "](https://h.example.org/x) |", "named-value"),
        ("a cell with words around it", "| " + pw + " | now ", word(7), ", the old one is gone |", "named-value"),
        ("a sign at its end, alone in a cell", "| " + pw + " | ", "Prod-" + "2024!", " |", "named-value"),
        ("a sign at its end, in a list", "- " + pw + ": ", "Prod-" + "2024!", ", for the shop", "named-value"),
        ("a sign at its end, bold before it", "**" + pw + ":** ", "Pa" + "ss1!", " for the shop.", "named-value"),
        ("digits with a sign at their end", pw + " = ", "47110" + "81542!", " for the shop.", "named-value"),
        ("told in words", "the " + pw + " is ", word(8), " for now", "named-value"),
        ("a short element of XML", "<" + pw + ">", word(7), "</" + pw + ">", "named-value"),
        ("a value on the next line, behind its name's line", "- name: DB_" + pw.upper() + "\n  value: ", word(8), "\n", "named-value"),
        ("a value on the next line, as a block", "db_" + pw + ": |\n    ", word(8), "\n", "named-value"),
        ("small letters nobody can speak", pw + eq, "".join(made.choice("bcdfgkqxz") for _ in range(14)), " was used", "named-value"),
        ("digits alone", pw + eq, "37" + word(8, dig), " was used", "named-value"),
        ("a value that an open quote ends", 'msg="' + pw + eq, word(9), '"level' + eq + "info2", "named-value"),
        ("a token of a job", "", "gl" + "cbt-64_" + word(20), " expired", "token"),
    ]
    trailer = "Work-Item: ACME-7\nCo-Authored-By: Claude <noreply@anthropic.com>"
    for name, before, value, after, kind in seen:
        text = "fix: the build\n\n- " + before + value + after + "\n- a last line\n\n" + trailer + "\n"
        want = "fix: the build\n\n- " + before + MARK % KINDS[kind][2] + after + "\n- a last line\n\n" + trailer + "\n"
        got, found = take_out(text)
        check("%s: only the value goes, and the text around it stands" % name, got == want)
        check("%s: told by kind and count" % name, found == {kind: 1})
        check("%s: a second look changes nothing" % name, take_out(got) == (got, {}))
        got, found = take_out(before + value + after + " [ACME-7]\n\nx\n\n" + trailer)
        if "\n" not in before:
            check("%s: in a title, one line stays one line and the last lines stand" % name,
                  value not in got and got.split("\n")[1:] == ["", "x", "", *trailer.split("\n")] and got.split("\n")[0].endswith(" [ACME-7]"))
    # what stays
    block = "-----BEGIN " + "RSA PRIVATE" + " KEY-----"
    ending = "-----END " + "RSA PRIVATE" + " KEY-----"
    for name, text in (
            ("an ordinary message", "fix(cart): expected 2 items, got 0 [ACME-7-01]\n\n- src/cart.py:14, 3 failed of 41, exit 1\n\n" + trailer),
            ("stand-ins", _n("https://user:%s@host/x https://u:<%s>@h DB_PA¤SSWORD=$DB_PA¤SSWORD to¤ken=${TO¤KEN} %s=changeme-please https://u:****@h %s: \u2026")
             % (pw, pw, pw, pw)),
            ("addresses without a secret", "ssh://git@github.com/x/y git@github.com:x/y.git https://example.org:8443/a@b?page=2&sort=name#top "
             "https://medium.example/@name/post http://localhost:8080/x"),
            ("names without a value", _n("The pa¤ssword is asked for once; se¤cret: see the vault. ap¤i_key: str, access_to¤ken: string, pa¤ssword_hint = none")),
            ("a commit and a digest", "merge of 3f9ac1d2e4b5a6978877665544332211ffeeddcc, sha256:" + word(64, hexa)),
            ("the first line of a key alone", "the file has to open with " + block + ", as OpenSSH writes it"),
            ("a header without a value", _n("Au¤thorization: Be¤arer <to¤ken>, or Au¤thorization: Basic Authentication")),
            ("paths", _n('se¤cret: /run/se¤crets/db1, pr¤ivate_key=./keys/a1.pem')), ("nothing", ""),
            ("code", _n("pa¤ssword = getPa¤ssword(user1), se¤cret=os.environ[KEY1], to¤ken = self.read_to¤ken(path), pa¤ssword=config.db.pa¤ssword, epa¤sswd = crypt(clear, x)")),
            ("a port and an @ behind it", "http://localhost:8080/@vite/client http://git.example.org:8443/users/jane@example.org http://web:8080/@scope/pkg1"),
            ("a line of an AUTHORS file", "2014-09-19:20140919102345.GA1234@mail.example.org: a patch"),
            ("a digest behind a tag", "nginx:1.25@sha256:" + word(64, hexa)),
            ("words after a name", _n("The access to¤ken is read once; the se¤cret: rotate it yearly. AP¤I key required, pa¤ssword (hashed) and pa¤ss: 12 of 14")),
            ("a key's first and last line in a sentence", "a file opens with " + block + " and ends with " + ending + ", nothing else"), ("a mark", MARK % PASSWORD)):
        check("%s: stays as it is" % name, take_out(text) == (text, {}))
    # what names an item of a document, or an Epic: behind a secret's name it is no value, in a text that is published as in a commit's lines
    for name, text in (
            ("an id in brackets", "its %s: [DD#1], and a wrong %s is [AD#31]" % (pw, pw)), ("ids joined", "a refused %s \u2014 [U03]/[AC02]/[TC01]\u2013[TC05]" % pw),
            ("a link to an Epic", "the mail on a changed %s: [[SHOP-1-48]]" % pw), ("a link's genitive", "the page that takes a %s is [[ACME-7]]'s" % pw),
            ("an Epic's key in a sentence", "the rule for a short %s: SHOP-1-02" % pw), ("one that ends the sentence", _n("the reset to¤ken: SHOP-1-48.")), ("one behind a dash", _n("counting a made-up to¤ken \u2014 SHOP-1-46")),
            ("the Epics in a row of a requirement", "| [AC#12] | criterion | A forgotten %s | SHOP-1-02 (new); SHOP-1-13 (refined) |" % pw), ("an Epic with a long name there", "| [AC#12] | criterion | A forgotten %s | MARKETPLACE-1-02 (new) |" % pw),
            ("a link to an Epic there", "| [AC#12] | A forgotten %s | [[SHOP-1-02]] (new) |" % pw), ("a weakness and a standard", _n("a to¤ken: CWE-89, a pa¤ssword: RFC7519")),
            ("a standard with its year", "the policy for a %s: ISO-27001-2022, and the older %s: ISO27001-2013" % (pw, pw))):
        check("%s: names an item, and stays" % name, take_out(text) == (text, {}))
        check("%s: nor does the scan of a commit find one" % name, named_values(text) == [])
    for name, text, value in (
            ("a setting", "%s: %s", "SHOP-1-02"), ("one in a list", "- DB_%s: %s", "SHOP-1-02"), ("a label", "Admin %s: %s", "SHOP-1-02"), ("one in quotes", "the %s: \"%s\"", "SHOP-1-02"), ("one given by =", "the %s=%s", "SHOP-1-02"),
            ("an id given by =", "the %s=%s", "[DD#1]"), ("one that is told", "the %s is %s", "SHOP-1-02"), ("a year in it", "the admin %s: %s", "ADMIN-2024-12"), ("one number", "the admin %s: %s", "ADMIN-2024"),
            ("a word and digits", "the %s: %s", "hunter2" * 2), ("a cell of another table", "| a %s | %s |", "SHOP-1-02"),
            ("a code in long groups", "the %s: %s", "ABCD-1234567890-123456"), ("a code in groups of four", "the %s: %s", "ABCD-1234-5678-9012"), ("a code in many groups", "the %s: %s", "AB-12-34-56-78-90-12"),
            ("a code behind a long word", "the %s: %s", "ABCDEFGHJKLMNPQR-12-34"), ("a code in a row of a requirement", "| [AC#12] | c | The %s | %s |", "ABCD-1234567890-123456"),
            ("a code in two brackets", "the %s: %s", "[[ABCD-1234567890]]"), ("a code in one", "the %s: %s", "[ABCD123456]"),
            ("one that opens like a standard", "Admin %s: %s", "PS482913"), ("one like a standard, in quotes", "the %s: \"%s\"", "HS2024"), ("one like a standard, in groups", "the %s: %s", "RS-482913-482913482913"),
            ("a key with a loud end", "the root %s: %s", "ROOT-12-34!"),
            ("a code with a mixed name in a row of a table", "| DB1 | Admin %s | %s |", "QX7RT2M9KLP4W8-12-34"), ("a code in many groups there", "| [AC#12] | recovery %s | %s |", "AB-12-34-56-78-90-12"),
            ("a label behind a sentence", "The server is up. Admin %s: %s", "ROOT-12-34"), ("a setting behind one", "Rotated the key. DB_%s: %s", "ROOT-12-34")):
        text = text % (pw, value)
        check("%s: has the shape of a key or an id, and goes" % name, take_out(text) == (text.replace(value, MARK % PASSWORD), {"named-value": 1}))
        if name != "one that is told":  # that scan reads no sentence
            check("%s: the scan of a commit finds it" % name, [text[a:b] for a, b in named_values(text)] == [value])
    # a private key
    body = [word(64) for _ in range(3)]
    for name, text, left in (
            ("whole", "a\n" + "\n".join([block, *body, ending]) + "\nb\n", "a\n%s\nb\n"),
            ("cut off before its end", "a\n" + "\n".join([block, *body]) + "\nThe end is missing.\n\n" + trailer, "a\n%s\nThe end is missing.\n\n" + trailer),
            ("cut off, the last lines right after it", "a\n" + "\n".join([block, body[0]]) + "\n" + trailer.split("\n")[1], "a\n%s\n" + trailer.split("\n")[1]),
            ("with headers and quoted", "\n".join("> " + x for x in [block, "Proc-Type: 4,ENCRYPTED", "", *body, ending]) + "\nb", "> %s\nb"),
            ("each line numbered", "\n".join("%4d | %s" % x for x in enumerate([block, *body, ending], 1)) + "\nb", "   1 | %s\nb"),
            ("each line behind a file's name", "\n".join("server.pem:%d:%s" % x for x in enumerate([block, *body, ending], 1)) + "\nb", "server.pem:1:%s\nb"),
            ("each line quoted in a program", "\n".join("    '%s\\n' +" % x for x in [block, *body, ending]) + "\nb", "    '%s\\n' +\nb"),
            ("each line numbered, cut off", "\n".join("%4d | %s" % x for x in enumerate([block, *body], 1)) + "\nand so on\n" + trailer, "   1 | %s\nand so on\n" + trailer),
            ("on one line", "key: '" + "\\n".join([block, *body, ending]) + "' refused", "key: '%s' refused")):
        got, found = take_out(text)
        check("a private key, %s: goes whole, and nothing after it" % name, got == left % (MARK % KEY) and found == {"private-key": 1})
        check("a private key, %s: a second look changes nothing" % name, take_out(got) == (got, {}))
    # several, and one within another
    two = "a https://jane:%s@h/x and https://john:%s@h/y, %s=%s" % (v[12], v[14], "DB_" + pw.upper(), v[16])
    got, found = take_out(two)
    check("three in one line: each goes, and each is counted", found == {_n("address-pa¤ssword"): 2, "named-value": 1} and not any(v[n] in got for n in (12, 14, 16)))
    got, found = take_out("url=https://oauth2:%s@h/x" % ("gl" + "pat-" + word(20)))
    check("a token that is the password of an address goes once", sum(found.values()) == 1 and got.count("[left out") == 1 and got.endswith("@h/x"))
    glued = "gh" + "p_" + word(36) + "--" + pw + " " + v[12]
    got, found = take_out(glued)
    check("what a mark lays bare goes too, and is counted", v[12] not in got and sum(found.values()) == 2 and take_out(got) == (got, {}))
    # the two sets, by kind: a row's name says how many, and holds none of them
    rate = {}
    for kind, text, secrets in _must_go():
        got, found = take_out(text)
        n = rate.setdefault(kind, [0, 0])
        n[0] += not _left(text, secrets, got) and bool(found)
        n[1] += 1
    for kind, (n, of) in sorted(rate.items()):
        check("must go, %s: %d of %d" % (kind, n, of), n == of)
    rate = {}
    for kind, text in _must_stay():
        n = rate.setdefault(kind, [0, 0])
        n[0] += take_out(text) == (text, {})
        n[1] += 1
    for kind, (n, of) in sorted(rate.items()):
        check("must stay, %s: %d of %d" % (kind, n, of), n == of)
    rate = {}
    for kind, text, secrets in _of_any_kind():
        n = rate.setdefault(kind, [0, 0])
        n[0] += not _left(text, secrets, take_out(text)[0])
        n[1] += 1
    for kind, (n, of) in sorted(rate.items()):
        check("a made value of any kind behind a name, %s: %d of %d, 8 of 10 at least" % (kind, n, of), n >= 0.8 * of)
    bent = _bent(1500, broken=False)
    n = sum(not _left(text, secrets, take_out(text)[0]) for text, secrets in bent)
    check("bent lines, a type, a sign, something harmless beside the value: %d of %d, 97 of 100 at least" % (n, len(bent)), n >= 0.97 * len(bent))
    for text in ("DB_" + pw.upper() + eq + "[SECRET-1]", pw + ': "[SECRET-12]"', "https://jane:[SECRET-2]" + at + "[HOST-1]/x", "| " + pw + " | `[SECRET-1]` |", "--" + pw + " [SECRET-3]", "Bearer [SECRET-1]", pw + " [EMAIL-1], [SECRET-1]"):
        check("a mark of feedback-emission 1.1 stands for none", take_out(text) == (text, {}) and take_out("it said " + text + ", twice") == ("it said " + text + ", twice", {}))
    import json

    def read(text):
        try:
            return json.loads(text)
        except ValueError:
            return {}
    cut = [block, *body[:2], body[2][:30]]
    for name, joined, more in (("a file of JSON", "\n", '"n"'), ("a file of JSON, its last line short", "\n", '"n"')):
        lines_ = cut + (["Ab3+x9"] if "short" in name else [])
        held = json.dumps({"key": joined.join(lines_), "n": [1, "b"]}) + "\n" + json.dumps({"o": 2})
        got, found = take_out(held)
        rows = [read(x) for x in got.split("\n")]
        check("a private key cut off in %s leaves the file one" % name, found == {"private-key": 1} and not any(x[:20] in got for x in lines_[1:4]) and "Ab3+x9" not in got
              and rows == [{"key": MARK % KEY, "n": [1, "b"]}, {"o": 2}])
    twice = take_out(json.dumps({"t": json.dumps({"key": "\n".join(cut), "n": 1}), "m": 2}))[0]
    check("nor does one in a text within a file of JSON", read(twice).get("m") == 2 and read(read(twice)["t"]) == {"key": MARK % KEY, "n": 1})
    check("the quote behind a cut key's short last line stays", take_out('k = "' + "\n".join(cut + ["Ab3+x9"]) + '",\nb = 1') == ('k = "' + MARK % KEY + '",\nb = 1', {"private-key": 1}))
    short = json.dumps([block, body[0], "Zz8/", "Ab3+x9"])
    check("two short pieces behind the last long one go", take_out(short) == ('["%s"]' % (MARK % KEY), {"private-key": 1}))
    short = "k = '" + "\\n' + '".join([block, body[0], "Zz8/", "Ab3+x9"]) + "'"
    check("so do two with a written newline in each", take_out(short) == ("k = '%s'" % (MARK % KEY), {"private-key": 1}))
    note = json.dumps({"t": json.dumps({"note": "the " + pw + " beside " + v[28], "n": 1})})
    check("a value near a name, in a text within a file of JSON, leaves the file one", read(read(take_out(note)[0]).get("t", "")) == {"note": "the " + pw + " beside " + MARK % PASSWORD, "n": 1})
    # a value that holds a quote or a backslash itself: whole, and the text around it stays one, however deep it lies
    for at_, value in ((4, word(4) + '"' + word(9)), (8, word(8) + '"' + word(9)), ("two", word(5) + '"' + word(4) + "'" + word(5) + '"' + word(5)), ("a backslash and", word(5) + '\\"' + word(8)), ("no quote but a backslash at its end, and", word(9) + "\\")):
        for depth in (1, 2, 3):
            text = json.dumps({"DB_" + pw.upper(): value, "n": "b c"})
            for _ in range(depth - 1):
                text = json.dumps({"t": text, "z": 2})
            got, found = take_out(text)
            inner = read(got)
            for _ in range(depth - 1):
                inner = read(inner.get("t", "")) if inner.get("z") == 2 else {}
            check("a value with an escaped quote after %s signs, JSON within JSON %d deep: whole, and it parses" % (at_, depth), inner == {"DB_" + pw.upper(): MARK % PASSWORD, "n": "b c"} and found == {"named-value": 1})
        plain = pw + ' = "' + value.replace("\\", "\\\\").replace('"', '\\"') + '"; b = 1'
        check("a value with an escaped quote after %s signs, in a program: whole" % at_, take_out(plain)[0] == pw + ' = "' + MARK % PASSWORD + '"; b = 1')
    text = json.dumps({pw: 'violet-otter"coral', "n": "b c"})
    check("a value of words with an escaped quote, which the scan's rule finds the first half of: the text parses", read(take_out(text)[0]).get("n") == "b c")
    # a key given as pieces, each in quotes: every piece goes, the short last one too, and what is no piece stays
    tail_ = "Ab3+x9"
    for name, before, joined, after in (
            ("a list", '["', '", "', '"]'), ("a list with a word at its end", '["', '", "', '", "done"]'), ("a list in a list", '{"k": ["', '","', '"], "n1ab": ["Zz9+"]}'), ("texts joined by +", "k = '", "\\n' + '", "\\n'; b = 1"), ("texts one behind the other", 'k = "', '\\n" "', '\\n";'),
            ("a list, a line each", '["', '",\n  "', '"]\nb1cd'), ("texts joined by +, a line each", "k = '", "\\n' +\n    '", "\\n'\nb1cd"), ("lines joined by a backslash", 'k = "', "\\n\\\n", '"\nb1cd'),
            ("one text in a line, a next field with a digit in its name", '{"k": "', "\\n", '", "sha256": "ab12cd34"}'), ("one text in a line, a next field", '{"k": "', "\\n", '", "next": "Ab3+"}'), ("one text in a line, words behind it", 'it read "', "\\n", '" and "then 4 more"'),
            ("one text on lines, a field of the next line", '{\n  "k": "', "\\n", '",\n  "n1": "Ab3x9y8z"\n}')):
        for whole in (False, True):
            given = [block, *body[:2], tail_] + ([ending] if whole else [])
            got, found = take_out(before + joined.join(given) + after)
            check("a private key as %s, %s: every piece goes, and nothing else" % (name, "whole" if whole else "cut off"),
                  found == {"private-key": 1} and got in [before + MARK % KEY + x for x in ([after, after[2:]] if after.startswith("\\n") else [after])])
    drawn = "the " + pw + " beside " + "gh" + "p_" + word(90) + " and " + word(14)
    got, found = take_out(drawn)
    check("what a mark draws near a name goes in the same call", found != {} and take_out(got) == (got, {}))
    tame = "violet" + "otter" + "37"
    for name, text, gone_ in (("a stand-in before it", pw + eq + "${X}|" + tame, tame), ("a call before it", pw + eq + "get(a);" + tame, tame), ("signs no program has", pw + eq + "abc" + "(de}*x" + "3fg", "}*x")):
        check("a harmless beginning clears nothing, %s" % name, gone_ not in take_out("it ran with " + text + " there")[0])
    for host in ("git.example.org/x", "localhost.example.org", "127.0.0.10/x"):
        check("a user's name as the password goes on any host but this machine's own", take_out("https://jenkins:" + "jenkins" + at + host)
              == ("https://jenkins:" + MARK % PASSWORD + at + host, {_n("address-pa¤ssword"): 1}))
    for text in (_n('pa¤ssword = "settings.') + 'DB_PASSWORD"', _n("se¤cret: 'config.auth.") + "secret1'"):
        check("a program's line is one without quotes alone", take_out(text)[1] == {"named-value": 1})
    for name, text, gone_ in (("a path in quotes", "private_" + 'key="/etc/keys/client1.pem"', "client1"), ("a line of settings", "a\nprivate_" + "key: ./keys/client1.pem\nb", "client1"), ("a call in an address", "https://jane:$(" + "abcdef)" + at + "h.example.org", "abcdef")):
        check("what the scan of a commit's lines shows goes, whatever the rules here make of it: %s" % name, gone_ not in take_out(text)[0])
    behind = [word(90) for _ in range(14)]
    got, found = take_out("the " + pw + " beside " + " ".join(behind) + " and so on")
    check("however many a mark draws near one after another, a second look finds no more", behind[0] not in got and take_out(got) == (got, {}))
    rule = next(r for name, r, _ in CONTENT_RULES if name == "jwt")
    part = lambda: made.choice(("ey" + "J" + word(made.choice((8, 10, 11, 20))), word(made.choice((9, 10, 12))), "x-ey" + "J" + word(12), "ey" + "J-ey" + "J" + word(9), "ey" + "J_" + word(9), ""))
    texts = [t for t, _ in _bent(1500, seed=3)] + [t for _, t, _ in _must_go()] + [
        made.choice(("", "_", "-", ".", " ", "\u00e9", "a")) + ".".join(part() for _ in range(made.choice((2, 3, 4, 5, 7)))) + made.choice(("", ".", "-", "_", " ey" + "J")) for _ in range(4000)]
    held = [(three_parts(t), [m.span() for m in rule.finditer(t)]) for t in texts]
    check("a token of three parts by its parts is what the scan's rule matches, over %d texts, %d with one" % (len(held), sum(bool(b) for _, b in held)),
          all(a == b for a, b in held) and sum(bool(b) for _, b in held) > 500)
    beside = "%s>%s" % (MARK % TOKEN, word(24))
    check("a mark is no secret's name: what stands beside one stays", take_out(beside) == (beside, {}))
    everything = "\n".join(b + x + a for _, b, x, a, _ in seen) + "\n" + "\n".join([block, *body, ending])
    got, found = take_out(everything)
    check("all of them in one text: none is left", not any(x in got for _, _, x, _, _ in seen) and take_out(got) == (got, {}))
    # where it cannot look
    for name, text in (("no text", b"x"), ("a text beyond its limit", "x" * (LIMIT + 1))):
        try:
            take_out(text)
            check("%s: refused" % name, False)
        except CouldNotLook as e:
            check("%s: refused, with its reason" % name, len(str(e)) > 8)
    kept = globals()["_in_line"]

    def broken(line, spans):
        raise ValueError("near " + line)
    try:
        globals()["_in_line"] = broken
        take_out("x " + v[40])
        check("a fault of its own is told", False)
    except CouldNotLook as e:
        check("a fault of its own is told by its kind, and nothing of the text comes with it",
              "ValueError" in str(e) and v[40] not in str(e) and e.__cause__ is None and e.__context__ is None)
    finally:
        globals()["_in_line"] = kept
    # the person's line
    check("the line for one", said("message", {_n("address-pa¤ssword"): 1}) == "Left out of the commit message: what looks like a password in an address. "
          "If it is none, say so in the pull request, since a commit's message stays as it is.")
    check("the line for several, where the text was shown", said("pull-request", {_n("to¤ken"): 2, "named-value": 1, _n("private-ke¤y"): 1}, True)
          == "Left out of the pull request's text: what looks like 2 tokens, a password or a key and a private key. The text shown to you before "
          "still holds it; the one that goes out does not. If it is none, put it back on the pull request's page.")
    check("no line where nothing went", said("title", {}) is None)
    check("the line where it could not look", not_said("comment", "its file cannot be read")
          == "Not looked through for passwords (its file cannot be read): the comment on the pull request. Read it before you share it.")
    check("a mark is safe in a title and in a message", all("\n" not in MARK % k[2] and "`" not in MARK % k[2] for k in KINDS.values()))
    # what a service that looks for secrets would report in the files themselves: a name with a value beside it, or what these rules find
    name = _n("(?i)(?:passwor[dt]|passwd|kennwort|passphrase|pw¤d|se¤cret(?!-scan)|to¤ken|api[_ -]?key|access[_-]?key|credentials?|authoriza¤tion|bea¤rer)")
    name = re.compile(name + r"""[\w.-]{0,20}\\?["'`*]{0,3}(?::\s?[\w\[\]|&' ]{1,20})?\s{0,3}(?::=|=>|=(?!=)|:)\s*\S""")
    for file, begins in (("published_text.py", "# --- the two sets"), ("secret-scan.py", "def selftest_reads(")):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), file), encoding="utf-8") as fh:
            own = fh.read()
        lines = own[own.index("\n" + begins):].split("\n")
        held = [x for x in lines if name.search(x) or take_out(x)[1]]
        check("no line of %s's tests holds a name with a value beside it (%d of %d)" % (file, len(held), len(lines)), not held and len(lines) > 100)
    # a bound on its time: 60,000 characters, in the shapes that make a pattern go back over a text
    n = 60000
    for name, piece in (("one word", "a"), ("token starts", "ey" + "J-"), ("token starts and dots", "ey" + "Jaaaaaaaaaaaa."), ("addresses begun", "a://b:"),
                        ("addresses with no end", "https://a:b"), ("parameters", _n("?to¤ken=")), ("ampersands", "&a=bbbbbb"), ("names", pw), ("names and signs", pw + ":"),
                        ("names and blanks", pw + "      "), ("dotted names", "a.b-"), ("keys begun", block), ("keys on lines", block + "\nAAAAAAAAAAAA\n"),
                        ("headers", "authoriza" + "tion: bearer "), ("blanks", " "), ("line breaks", "\n"), ("at signs", at), ("colons", ":"), ("dashes", "-----BEGIN ")):
        began = time.monotonic()
        try:
            take_out((piece * (n // len(piece) + 1))[:n])
        except CouldNotLook:
            check("%s: looked through" % name, False)
        check("60,000 characters of %s take under 5 seconds" % name, time.monotonic() - began < 5)
    # one long line: its time grows with its length and not with the square of it, and the clock is looked at inside it
    for name, unit in (("values behind a name", _n("to¤ken=") + v[12] + " "), ("made values near a name", pw + " " + v[14] + " "), ("elements", "<token>" + v[12])):
        try:
            began = time.monotonic()
            got = take_out((unit * 200000)[:200000])[0]
            took = time.monotonic() - began
            check("200,000 characters of %s in one line are looked through in less than 10 seconds (%.1f)" % (name, took), took < 10 and v[12][:6] not in got[:-40] and v[14][:6] not in got[:-40])
        except CouldNotLook as e:
            check("200,000 characters of %s in one line are looked through (%s)" % (name, e), False)
    global SECONDS
    was, SECONDS = SECONDS, 0.4
    try:
        for name, unit in (("names", _n("to¤ken: ")), ("flags", "--token "), ("addresses", "https://a:" + v[12] + at + "h.example.org/ "), ("private keys", block + " "), ("encoded addresses", "x%3A%2F%2Fa%3A" + v[12] + "%40h.example.org ")):
            began, told = time.monotonic(), None
            try:
                take_out((unit * 200000)[:LIMIT])
            except CouldNotLook as e:
                told = str(e)
            took = time.monotonic() - began
            check("a line of %s that takes too long is given up inside it, and said (%.1f s, %s)" % (name, took, told), took < (1.5 if name == "names" else 4) and (told or "").startswith("it took longer than "))
    finally:
        SECONDS = was
    # the command line
    d = tempfile.mkdtemp()
    try:
        f = os.path.join(d, "it's a text.md")

        def put(data):
            with open(f, "wb") as fh:
                fh.write(data)
            os.chmod(f, 0o640)

        def call(*argv, given=b""):
            r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), *argv], input=given, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return r.returncode, r.stdout, r.stderr
        put(("t\n\nhttps://jane:%s@h/x\n" % v[14]).encode() + b"caf\xe9\r\n")
        code, out, err = call("--text", f, "--what", "pull-request")
        data = open(f, "rb").read()
        check("--text writes the file over, a byte that is no UTF-8 and a line's end kept", code == 0
              and data == ("t\n\nhttps://jane:%s@h/x\n" % (MARK % PASSWORD)).encode() + b"caf\xe9\r\n")
        check("--text says so in one line, and keeps the file's mode", out.decode().startswith("Left out of the pull request's text: ")
              and out.count(b"\n") == 1 and err == b"" and stat.S_IMODE(os.stat(f).st_mode) == 0o640 and os.listdir(d) == [os.path.basename(f)])
        was = os.stat(f)
        check("--text on what it gave says nothing and does not touch it", call("--text", f, "--what", "pull-request") == (0, b"", b"")
              and (os.stat(f).st_ino, os.stat(f).st_mtime_ns) == (was.st_ino, was.st_mtime_ns))
        os.symlink(f, os.path.join(d, "link"))
        for name, path in (("a file that is not there", os.path.join(d, "gone")), ("a symbolic link", os.path.join(d, "link")), ("a folder", d)):
            code, out, err = call("--text", path, "--what", "message")
            check("--text on %s: exit 3, and one line says it was not looked through" % name, code == 3 and err == b"" and out.count(b"\n") == 1
                  and out.startswith(b"Not looked through for passwords (its file cannot be read") and b"gone" not in out)
        code, out, err = call("--line", "--what", "title", "--shown", given=("fix: clone https://jane:%s@h/x" % v[14]).encode())
        check("--line gives the text back, and says so beside it", code == 0 and out.decode() == "fix: clone https://jane:%s@h/x" % (MARK % PASSWORD)
              and err.startswith(b"Left out of the pull request's title: ") and b"still holds it" in err and v[14].encode() not in err)
        check("--line gives an ordinary title back as it is", call("--line", "--what", "title", given=b"fix: 2 of 3 [A-1]\n") == (0, b"fix: 2 of 3 [A-1]\n", b""))
        code, out, err = call("--line", "--what", "title", given=b"x" * (LIMIT + 1))
        check("--line gives a text it could not look through back too, with exit 3", code == 3 and len(out) == LIMIT + 1 and err.startswith(b"Not looked through"))
        for argv in ((), ("--text", f), ("--text", f, "--line", "--what", "title"), ("--what", "title"), ("--text", f, "--what", "nothing")):
            check("a wrong call exits 2 and prints on stderr alone (%d words)" % len(argv), call(*argv)[:2] == (2, b""))
    finally:
        shutil.rmtree(d)
    print("published-text selftest: %s (%d checks%s)" % ("FAIL" if failed else "PASS", cases[0], ", %d failed" % len(failed) if failed else ""))
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="published_text.py", description="Takes what looks like a password or a token out of a text.")
    ap.add_argument("--text")
    ap.add_argument("--line", action="store_true")
    ap.add_argument("--what", choices=sorted(WHAT))
    ap.add_argument("--shown", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if bool(a.text) == a.line or not a.what:
        ap.print_usage(sys.stderr)
        return 2
    text, out = None, sys.stderr if a.line else sys.stdout
    try:
        if a.line:
            text = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
            new, found = take_out(text)
            line, text = said(a.what, found, a.shown), new
        else:
            line = look_through(a.text, a.what, a.shown)
        code = 0
    except CouldNotLook as e:
        line, code = not_said(a.what, e), 3
    except Exception as e:
        line, code = not_said(a.what, "it ended with %s" % type(e).__name__), 3
    if a.line and text is not None:
        sys.stdout.buffer.write(text.encode("utf-8", "surrogateescape"))
        sys.stdout.buffer.flush()
    if line:
        out.buffer.write((line + "\n").encode("utf-8"))
        out.buffer.flush()
    return code


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Automated UI guideline compliance checker.

Scans front-end source for violations of the guideline reference files that sit
beside this script (accessibility.md, appheader.md, datatable.md, filterfield.md,
settings.md, alerting-terminology.md) and reports findings.

The checks are deliberately design-system agnostic: they match the generic
component vocabulary used by the guidelines (app header / top app bar, data
table, filter field, ...) plus the common naming variants shipped by Material,
Fluent, and Apple-derived component libraries. Every match is a heuristic — the
output is a starting point for a human or agent review, not a verdict.

Usage:
    python3 check_guidelines.py /path/to/code/
    python3 check_guidelines.py /path/to/code/ --guideline appheader
    python3 check_guidelines.py /path/to/code/ --output json
    python3 check_guidelines.py --list
    python3 check_guidelines.py --selftest
"""

import os
import re
import sys
import tempfile
import time
import json
import argparse
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is


# --- Generic component vocabulary -------------------------------------------
# Guidelines name components generically; real codebases name them after
# whichever design system they use. These patterns bridge the two.

APP_HEADER_RE = re.compile(
    r'\b(AppHeader|AppBar|TopAppBar|TopBar|NavigationBar|NavBar|PageHeader|Masthead|HeaderBar)\w*\b'
)
HELP_ENTRY_RE = re.compile(r'\b(HelpMenu|HelpButton|HelpIcon|HelpEntry)\w*\b|["\']Help["\']')
HEADER_MENUS_RE = re.compile(r'\b(Menus|MenuBar|ActionItems|HeaderActions|Toolbar)\w*\b')
SETTINGS_ENTRY_RE = re.compile(r'\b(Setting|Settings|Preferences|Gear|Cog)(Icon|Menu|Button)\w*\b')

DATA_TABLE_RE = re.compile(
    r'\b(DataTable|DataGrid|TableView|VirtualTable|GridView)\w*\b|<Table\b|role=["\']grid["\']'
)
LOADING_RE = re.compile(r'\b(isLoading|loading|Skeleton|ProgressBar|ProgressCircle|Spinner|busy)\w*\b',
                        re.IGNORECASE)
EMPTY_STATE_RE = re.compile(r'\b(EmptyState|emptyState|noDataState|NoData|placeholderEmpty)\w*\b')
SORT_RE = re.compile(r'\b(sortable|onSort|sortBy|sortDirection|sortOrder)\w*\b')
ARIA_SORT_RE = re.compile(r'aria-sort')

ADVANCED_FILTER_RE = re.compile(r'\b(FilterField|FilterInput|QueryInput|QueryBar|AdvancedFilter)\w*\b')
SIMPLE_FILTER_RE = re.compile(r'\b(FilterBar|FacetFilter|FilterChips|SimpleFilter|FilterPanel)\w*\b')
DEBOUNCE_RE = re.compile(r'\b(debounce|useDebounce|debounced|setTimeout|throttle)\w*\b', re.IGNORECASE)
ABORT_RE = re.compile(r'\b(AbortController|abortSignal|CancelToken|cancelPrevious)\w*\b')

# What stands between a tag's name and the '>' that ends it: plain characters, quoted
# strings, and {...} with up to five levels of braces. A '>' inside a string or a
# brace (an arrow function, a nested element) does not end the tag. A tag that cannot
# be read to its end is not checked, and the report names it (unread_tags).
# The alternatives share no first character but the apostrophe, which is a string where
# it has a partner on its line: keep them so, or a long input takes minutes. The same
# holds for the escapes: a \" must never open a string.
IN_BRACES = (r'\\.|[^{}"\'`\\]|"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|\'(?![^\'\n]*\')'
             r'|`(?:[^`\\]|\\.)*`')
BRACES = r'\{(?:' + IN_BRACES + r')*\}'
for _ in range(4):
    BRACES = r'\{(?:' + IN_BRACES + '|' + BRACES + r')*\}'
ATTRS = r'(?:[^<>{}"\']|"[^"]*"|\'[^\']*\'|' + BRACES + ')*'

ICON_ONLY_BUTTON_RE = re.compile(
    r'<(Button|IconButton|ActionButton|ToolbarButton|button)\b' + ATTRS + r'>\s*'
    r'<[A-Za-z]*Icon\b' + ATTRS + r'/>\s*'
    r'</(?:Button|IconButton|ActionButton|ToolbarButton|button)>'
)
SELF_CLOSING_ICON_BUTTON_RE = re.compile(r'<(IconButton|ActionButton|ToolbarButton)\b' + ATTRS + '/>')
IMG_TAG_RE = re.compile(r'<img\b' + ATTRS + '>', re.IGNORECASE)
DIV_TAG_RE = re.compile(r'<(div|span)\b' + ATTRS + '>')
CHECKED_TAG_RE = re.compile(
    r'<(?:div|span|button|Button|IconButton|ActionButton|ToolbarButton|[iI][mM][gG]|[A-Za-z]*Icon)\b')
TAG_REST_RE = re.compile(ATTRS + '>')
ATTR_VALUE_RE = re.compile(BRACES + r'|"[^"]*"|\'[^\']*\'')
ONCLICK_RE = re.compile(r'\bonClick\b')
STRING_RE = re.compile(r'(?<!\\)(?:"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\')')
ARIA_LABEL_RE = re.compile(r'aria-label(?:ledby)?\s*=')
KEY_HANDLER_RE = re.compile(r'\bonKey(?:Down|Press|Up)\b')
IMPORT_LINE_RE = re.compile(r'^\s*(?:import\b.*|export\s+\*?\s*(?:\{[^}]*\})?\s*from\b.*|(?:const|let|var)\s+.*=\s*require\(.*)$', re.MULTILINE)


@dataclass
class Violation:
    guideline: str
    severity: str  # critical, warning, info
    rule: str
    message: str
    file: str
    line: Optional[int] = None
    suggestion: Optional[str] = None


def line_of(content: str, index: int) -> int:
    """1-based line number for a character offset."""
    return content.count('\n', 0, index) + 1


def has_attribute(tag: str, name: str) -> bool:
    """Whether a tag has the attribute itself, not a word like it inside a value."""
    return re.search(rf'(?<![\w=/.-]){name}(?![\w-])', ATTR_VALUE_RE.sub('', tag)) is not None


def unread_tags(content: str) -> list[int]:
    """The offset of each tag the accessibility checks look at and cannot read to its end."""
    return [tag.start() for tag in CHECKED_TAG_RE.finditer(content)
            if not TAG_REST_RE.match(content, tag.end())]


def without_imports(content: str) -> str:
    """Blank out import/require lines, preserving offsets so line numbers stay valid.

    Ordering checks must look at rendered markup, not at the order names happen to
    appear in an import statement.
    """
    return IMPORT_LINE_RE.sub(lambda m: ' ' * len(m.group(0)), content)


class GuidelineChecker:
    """Base class for guideline-specific checkers."""

    def __init__(self):
        self.violations = []

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        raise NotImplementedError


class AppHeaderChecker(GuidelineChecker):
    """Check app header / top app bar guideline compliance (appheader.md)."""

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        header_match = APP_HEADER_RE.search(content)
        if not header_match:
            return violations

        header_line = line_of(content, header_match.start())

        # A help entry point is mandatory by appheader.md. WCAG 2.2 SC 3.2.6 does not ask
        # for one: it asks that a help entry keep its place.
        if not HELP_ENTRY_RE.search(content):
            violations.append(Violation(
                guideline='appheader',
                severity='critical',
                rule='Help entry point is mandatory',
                message='App header found but no help entry point is present',
                file=filepath,
                line=header_line,
                suggestion='Add a help menu to the app header, in the same position on every page'
            ))

        # App-level menus should be grouped, not scattered across the bar.
        if not HEADER_MENUS_RE.search(content):
            violations.append(Violation(
                guideline='appheader',
                severity='warning',
                rule='App-level menus are grouped at the trailing edge',
                message='App header found but no grouped menu/action container is present',
                file=filepath,
                line=header_line,
                suggestion='Group settings and help in the header menu container at the trailing edge'
            ))

        # Order: settings inboard of help, i.e. settings appears before help.
        # Compare positions in the markup only — an import statement lists names
        # in an order that says nothing about render order.
        markup = without_imports(content)
        settings_match = SETTINGS_ENTRY_RE.search(markup)
        help_match = HELP_ENTRY_RE.search(markup)
        if settings_match and help_match and settings_match.start() > help_match.start():
            violations.append(Violation(
                guideline='appheader',
                severity='warning',
                rule='Menu order: settings inboard of help',
                message='Settings entry point appears after the help entry point',
                file=filepath,
                line=line_of(markup, settings_match.start()),
                suggestion='Order trailing-edge menus as: settings, then help (help outermost)'
            ))

        return violations


class DataTableChecker(GuidelineChecker):
    """Check data table guideline compliance (datatable.md)."""

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        table_match = DATA_TABLE_RE.search(content)
        if not table_match:
            return violations

        table_line = line_of(content, table_match.start())

        if not LOADING_RE.search(content):
            violations.append(Violation(
                guideline='datatable',
                severity='warning',
                rule='Explicit loading state required',
                message='Data table found with no visible loading state handling',
                file=filepath,
                line=table_line,
                suggestion='Render skeleton rows or a progress indicator while rows are loading'
            ))

        if not EMPTY_STATE_RE.search(content):
            violations.append(Violation(
                guideline='datatable',
                severity='warning',
                rule='Explicit empty state required',
                message='Data table found with no empty state handling',
                file=filepath,
                line=table_line,
                suggestion='Add an empty state, distinguishing "no results" from "no data yet"'
            ))

        if SORT_RE.search(content) and not ARIA_SORT_RE.search(content):
            violations.append(Violation(
                guideline='datatable',
                severity='warning',
                rule='Sort state must be exposed to assistive technology',
                message='Sorting is implemented but no aria-sort attribute was found',
                file=filepath,
                line=table_line,
                suggestion='Set aria-sort on the sorted column header (ascending/descending/none)'
            ))

        return violations


class FilterFieldChecker(GuidelineChecker):
    """Check filter field guideline compliance (filterfield.md)."""

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        advanced_match = ADVANCED_FILTER_RE.search(content)
        if not advanced_match:
            return violations

        filter_line = line_of(content, advanced_match.start())

        simple_match = SIMPLE_FILTER_RE.search(content)
        if simple_match:
            violations.append(Violation(
                guideline='filterfield',
                severity='critical',
                rule='One filtering control per dataset',
                message='An advanced filter field and a simple filter bar appear in the same file',
                file=filepath,
                line=filter_line,
                suggestion='Scope a dataset with either an expression filter field or a faceted '
                           'filter bar, never both'
            ))

        if not DEBOUNCE_RE.search(content):
            violations.append(Violation(
                guideline='filterfield',
                severity='warning',
                rule='Debounce suggestion requests (300 ms minimum)',
                message='Filter field found with no debounce or throttle on the suggestion callback',
                file=filepath,
                line=filter_line,
                suggestion='Wait at least 300 ms after the last keystroke before fetching suggestions'
            ))

        if not ABORT_RE.search(content):
            violations.append(Violation(
                guideline='filterfield',
                severity='info',
                rule='Cancel superseded suggestion requests',
                message='Filter field found with no request cancellation',
                file=filepath,
                line=filter_line,
                suggestion='Use AbortController so a slow early response cannot overwrite a later one'
            ))

        return violations


class AccessibilityChecker(GuidelineChecker):
    """Check WCAG 2.2 AA guideline compliance (accessibility.md)."""

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        # SC 1.1.1 Non-text Content: every <img> needs an alt attribute
        # (alt="" for decorative images).
        for match in IMG_TAG_RE.finditer(content):
            if not has_attribute(match.group(0), 'alt'):
                violations.append(Violation(
                    guideline='accessibility',
                    severity='critical',
                    rule='Images require an alt attribute (WCAG 2.2 SC 1.1.1)',
                    message='Found <img> with no alt attribute',
                    file=filepath,
                    line=line_of(content, match.start()),
                    suggestion='Add alt="..." for informative images, alt="" for decorative ones'
                ))
                break  # report once per file

        # SC 4.1.2 Name, Role, Value: icon-only controls need an accessible name.
        for pattern in (ICON_ONLY_BUTTON_RE, SELF_CLOSING_ICON_BUTTON_RE):
            for match in pattern.finditer(content):
                if not ARIA_LABEL_RE.search(match.group(0)):
                    violations.append(Violation(
                        guideline='accessibility',
                        severity='critical',
                        rule='Icon-only controls need an accessible name (WCAG 2.2 SC 4.1.2)',
                        message='Found an icon-only control with no aria-label or aria-labelledby',
                        file=filepath,
                        line=line_of(content, match.start()),
                        suggestion='Add aria-label matching the tooltip text, and mark the icon '
                                   'aria-hidden="true"'
                    ))
                    break

        # SC 2.1.1 Keyboard: a click handler on a non-interactive element needs
        # a role, a tab stop, and key handling.
        for match in DIV_TAG_RE.finditer(content):
            tag = match.group(0)
            if not has_attribute(tag, 'onClick'):
                continue
            if not has_attribute(tag, 'role') or not has_attribute(tag, 'tabIndex'):
                violations.append(Violation(
                    guideline='accessibility',
                    severity='critical',
                    rule='Click targets must be keyboard operable (WCAG 2.2 SC 2.1.1)',
                    message='Found onClick on a <div>/<span> without both role and tabIndex',
                    file=filepath,
                    line=line_of(content, match.start()),
                    suggestion='Use a <button>, or add role, tabIndex, and a key handler'
                ))
                break

        if ONCLICK_RE.search(content) and not KEY_HANDLER_RE.search(content):
            violations.append(Violation(
                guideline='accessibility',
                severity='info',
                rule='Keyboard handlers for custom interactive elements',
                message='Found onClick handlers but no keyboard event handlers in this file',
                file=filepath,
                suggestion='Native buttons and links need no key handler; custom widgets do'
            ))

        return violations


class TerminologyChecker(GuidelineChecker):
    """Check alert/notification terminology (alerting-terminology.md)."""

    # Each is searched for inside one string literal at a time. Text between JSX tags
    # and template literals are not read: they are left to the review.
    NOTIFICATION_WITH_ACTION = re.compile(
        r'(?:action required|requires action|must respond|respond immediately|'
        r'immediate|urgent|acknowledge).*notification|'
        r'notification.*(?:action required|requires action|must respond|acknowledge now)',
        re.IGNORECASE
    )
    ALERT_WITHOUT_ACTION = re.compile(
        r'(?:no action (?:is )?(?:required|needed)|informational only|'
        r'for your information).*alert',
        re.IGNORECASE
    )

    @staticmethod
    def first_string(content: str, pattern: re.Pattern) -> Optional[re.Match]:
        """The first string literal that holds the pattern."""
        for literal in STRING_RE.finditer(content):
            if pattern.search(literal.group(0)):
                return literal
        return None

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        match = self.first_string(content, self.NOTIFICATION_WITH_ACTION)
        if match:
            violations.append(Violation(
                guideline='alerting-terminology',
                severity='warning',
                rule='Use "alert" when timely action is required',
                message='Found "notification" in a string that also demands user action',
                file=filepath,
                line=line_of(content, match.start()),
                suggestion='If the user must act in time, the term is "alert", not "notification"'
            ))

        match = self.first_string(content, self.ALERT_WITHOUT_ACTION)
        if match:
            violations.append(Violation(
                guideline='alerting-terminology',
                severity='warning',
                rule='Use "notification" when no timely action is required',
                message='Found "alert" in a string that states no action is required',
                file=filepath,
                line=line_of(content, match.start()),
                suggestion='If no timely response is implied, the term is "notification", not "alert"'
            ))

        return violations


class SettingsChecker(GuidelineChecker):
    """Check settings guideline compliance (settings.md)."""

    def check_file(self, filepath: str, content: str) -> list[Violation]:
        violations = []

        name = filepath.lower()
        if 'schema' not in name and 'setting' not in name and 'preference' not in name:
            return violations

        if '"type"' in content or "'type'" in content:
            if '"description"' not in content and "'description'" not in content:
                violations.append(Violation(
                    guideline='settings',
                    severity='warning',
                    rule='Settings fields carry descriptions',
                    message='Settings schema appears to be missing description fields',
                    file=filepath,
                    suggestion='Describe what each setting controls and who it affects'
                ))

        return violations


CHECKERS = {
    'appheader': AppHeaderChecker,
    'datatable': DataTableChecker,
    'filterfield': FilterFieldChecker,
    'accessibility': AccessibilityChecker,
    'alerting-terminology': TerminologyChecker,
    'settings': SettingsChecker,
}


def get_checkers(guideline: Optional[str] = None) -> list[GuidelineChecker]:
    """Get checkers to run based on guideline filter."""
    if guideline:
        if guideline not in CHECKERS:
            print(f"Unknown guideline: {guideline}")
            print(f"Available: {', '.join(CHECKERS)}")
            sys.exit(1)
        return [CHECKERS[guideline]()]

    return [cls() for cls in CHECKERS.values()]


EXTENSIONS = {'.ts', '.tsx', '.js', '.jsx', '.json', '.vue', '.svelte', '.html'}
# Left out below the path that is scanned, never in it.
SKIP_DIRS = {'node_modules', 'dist', 'build', '.next', 'coverage', 'vendor', '__snapshots__'}
# How many of the tags that could not be read the report names by line.
UNREAD_NAMED = 20


def scan_directory(path: str, checkers: list[GuidelineChecker]) -> tuple[list[Violation], int, list[str]]:
    """The violations in a file, or in the files below a directory; how many files were
    read; and the place of each tag that could not be read."""
    violations = []
    unread = []
    scanned = 0
    path_obj = Path(path)

    if path_obj.is_file():
        files = [path_obj]
    else:
        files = [f for f in path_obj.rglob('*') if f.suffix in EXTENSIONS
                 and not SKIP_DIRS.intersection(f.relative_to(path_obj).parts[:-1])]

    for filepath in files:
        try:
            content = filepath.read_text(encoding='utf-8')
        except Exception as e:
            print(f"Warning: Could not read {filepath}: {e}", file=sys.stderr)
            continue

        scanned += 1
        for checker in checkers:
            violations.extend(checker.check_file(str(filepath), content))
        if any(isinstance(checker, AccessibilityChecker) for checker in checkers):
            for start in unread_tags(content):
                # A line number is counted from the top of the file: only for a tag that is named.
                named = len(unread) < UNREAD_NAMED
                unread.append(f"{filepath}:{line_of(content, start)}" if named else str(filepath))

    return violations, scanned, unread


def format_unread(unread: list[str]) -> str:
    """One line on the tags that were not checked, or nothing."""
    if not unread:
        return ''
    count, their = (f'{len(unread)} tags', 'their') if len(unread) > 1 else ('1 tag', 'its')
    more = f', and {len(unread) - UNREAD_NAMED} more' if len(unread) > UNREAD_NAMED else ''
    return (f"{count} could not be read to {their} end and {'were' if len(unread) > 1 else 'was'} "
            f"not checked: {', '.join(unread[:UNREAD_NAMED])}{more}")


def format_violations(violations: list[Violation], output_format: str, scanned: int, unread: list[str]) -> str:
    """Format violations for output."""
    if output_format == 'json':
        return json.dumps([asdict(v) for v in violations], indent=2)

    if not scanned:
        return (f"No file was scanned, so nothing was checked. The scan reads {', '.join(sorted(EXTENSIONS))} "
                f"files, and leaves out {', '.join(sorted(SKIP_DIRS))} below the path it is given.")

    files = f"{scanned} file{'' if scanned == 1 else 's'}"
    if not violations:
        return '\n'.join(filter(None, [f"No violations found in {files}.", format_unread(unread)]))

    lines = [f"Found {len(violations)} violation(s) in {files}:\n"]

    critical = [v for v in violations if v.severity == 'critical']
    warning = [v for v in violations if v.severity == 'warning']
    info = [v for v in violations if v.severity == 'info']

    for severity, group in [('CRITICAL', critical), ('WARNING', warning), ('INFO', info)]:
        if group:
            lines.append(f"\n## {severity} ({len(group)})\n")
            for v in group:
                lines.append(f"- [{v.guideline}] {v.message}")
                location = v.file if v.line is None else f"{v.file}:{v.line}"
                lines.append(f"  File: {location}")
                lines.append(f"  Rule: {v.rule}")
                if v.suggestion:
                    lines.append(f"  Fix: {v.suggestion}")
                lines.append("")

    lines.append(format_unread(unread))
    return '\n'.join(lines).rstrip('\n')


# --- Self-test ----------------------------------------------------------------

BUTTON_ATTRS = 'role="button" tabIndex={0} onKeyDown={key}'

# Handlers the end of a tag has to be found behind. Each is tried on a <div> with
# BUTTON_ATTRS after it, which is right, and on one without, which is not.
HANDLERS = {
    'an arrow function': '() => open()',
    'five levels of braces': '() => { if (a > b) { go({ c: { d: 1 } }); } }',
    'a brace and an escaped quote in a string': "() => log('}>', 'it\\'s')",
    'a template literal': "() => log(`} ${a} > 'b`)",
    'an apostrophe in a comment': "() => {\n  // don't bubble\n  stop(); }",
}

# (case, guideline, file name, source, the severity and line of each finding expected)
CASES = [
    ('div: the clickable one comes after a plain one', 'accessibility', 'a.tsx',
     '<div className="a">\n<div onKeyDown={key} onClick={() => open()}>x</div></div>', [('critical', 2)]),
    ('div: the word role in a nested element only', 'accessibility', 'a.tsx',
     '<div onKeyDown={key} onClick={() => open()} tabIndex={0} title={<b role="x" />}>x</div>', [('critical', 1)]),
    ('div: a clickable element in an attribute', 'accessibility', 'a.tsx',
     '<div onKeyDown={key} aside={<button onClick={() => open()}>x</button>}>x</div>', []),
    ('img: the word alt in a handler only', 'accessibility', 'a.tsx',
     '<img onError={(e) => { e.target.alt="x"; }} src={src} />', [('critical', 1)]),
    ('img: data-alt is not alt', 'accessibility', 'a.tsx',
     '<img data-alt="x" src={src} />', [('critical', 1)]),
    ('img: an unquoted value that starts with alt', 'accessibility', 'a.html',
     '<img src=alt.png>', [('critical', 1)]),
    ('icon button: the name is on the icon', 'accessibility', 'a.tsx',
     '<IconButton icon={<TrashIcon aria-label="Delete" />} />', []),
    ('div: a tag that never ends', 'accessibility', 'a.tsx',
     '<div onKeyDown={key} onClick={() => open(', []),
    ('img: an arrow handler, then alt', 'accessibility', 'a.tsx',
     '<img onError={() => hide()} src={src} alt="A chart" />', []),
    ('img: an arrow handler, no alt', 'accessibility', 'a.tsx',
     '<img onError={() => hide()} src={src} />', [('critical', 1)]),
    ('img: a > in a quoted attribute, then alt', 'accessibility', 'a.html',
     '<img title="a > b" alt="A chart">', []),
    ('icon button: an arrow handler, no name', 'accessibility', 'a.tsx',
     '<IconButton onKeyDown={key} onClick={() => del()} />', [('critical', 1)]),
    ('icon button: an arrow handler, then a name', 'accessibility', 'a.tsx',
     '<IconButton onKeyDown={key} onClick={() => del()} aria-label="Delete" />', []),
    ('icon button: an icon in an attribute, no name', 'accessibility', 'a.tsx',
     '<IconButton icon={<TrashIcon />} size="s" />', [('critical', 1)]),
    ('icon button: an icon in an attribute, then a name', 'accessibility', 'a.tsx',
     '<IconButton icon={<TrashIcon />} aria-label="Delete" />', []),
    ('button round an icon: an arrow handler, no name', 'accessibility', 'a.tsx',
     '<Button onKeyDown={key} onClick={() => del()}>\n  <TrashIcon size={a > b ? 1 : 2} />\n</Button>',
     [('critical', 1)]),
    ('button round an icon: an arrow handler, then a name', 'accessibility', 'a.tsx',
     '<Button onKeyDown={key} onClick={() => del()} aria-label="Delete"><TrashIcon /></Button>', []),
    ('terminology: code between two strings', 'alerting-terminology', 'a.ts',
     "import x from 'y'; // users acknowledge the notification\nconst z = 'q';", []),
    ('terminology: two strings', 'alerting-terminology', 'a.ts',
     "a('urgent', notification, 'x');", []),
    ('terminology: action, then notification', 'alerting-terminology', 'a.ts',
     "\nconst a = 'Action required: open the notification';", [('warning', 2)]),
    ('terminology: notification, then action', 'alerting-terminology', 'a.json',
     '{"text": "This \\"notification\\" requires action"}', [('warning', 1)]),
    ('terminology: an alert that needs no action', 'alerting-terminology', 'a.ts',
     'const a = "No action is required for this alert";', [('warning', 1)]),
    ('settings: titles are labels', 'settings', 'settings.js',
     "{'type': 'string', 'title': 'Name', 'description': 'd'}", []),
    ('settings: no description', 'settings', 'settings.json',
     '{"type": "string", "title": "Name"}', [('warning', None)]),
]

for _name, _handler in HANDLERS.items():
    CASES += [
        (f'div: {_name}, role and tabIndex', 'accessibility', 'a.tsx',
         f'<p>\n<div onClick={{{_handler}}} {BUTTON_ATTRS}>x</div>', []),
        (f'div: {_name}, no role', 'accessibility', 'a.tsx',
         f'<p>\n<div onKeyDown={{key}} onClick={{{_handler}}}>x</div>', [('critical', 2)]),
    ]

# Input on which a pattern that backtracks badly takes minutes.
HOSTILE = ['<div ' + 'a ' * 150_000, '<div onClick={' * 20_000, '<img "' * 50_000,
           '<div onClick={' + '{}' * 150_000, "<div a={'" * 30_000, '<IconButton {{{{{{' * 15_000,
           '<img ' + '"<img" ' * 40_000, "'" * 300_001, '"urgent ' * 40_000,
           '\\"' * 100_000, '<div {\\"' * 20_000, "<img {\\'" * 20_000, '<div ' * 50_000 + '{']

NO_ALT = '<img src={src} />'

# (case, the files of a tree, the path scanned below it, findings, files scanned, words in the report)
SCANS = [
    ('a tree under a folder named build', {'build/app/src/a.tsx': NO_ALT}, 'build/app', 1, 1, 'in 1 file'),
    ('a build folder below the path is left out',
     {'src/a.tsx': NO_ALT, 'src/dist/b.tsx': NO_ALT, 'node_modules/c/c.js': NO_ALT}, '.', 1, 1, 'in 1 file'),
    ('a file named directly in dist', {'dist/a.tsx': NO_ALT}, 'dist/a.tsx', 1, 1, 'in 1 file'),
    ('nothing to scan', {'dist/a.tsx': NO_ALT, 'readme.md': 'x'}, '.', 0, 0, 'No file was scanned'),
    ('nothing to report', {'a.tsx': '<p>x</p>', 'b.ts': 'x'}, '.', 0, 2, 'No violations found in 2 files.'),
    ('tags that cannot be read are named',
     {'a.tsx': '<p onKeyDown={key}>\n<div onClick={() => {\n  // a } here\n  go(); }}>x</div>\n<IconButton<string> onClick={go} />'},
     '.', 0, 1, 'a.tsx:2, a.tsx:5'),
    ('more of them than are named', {'a.tsx': '<div {\n' * 25}, '.', 0, 1, 'a.tsx:20, and 5 more'),
    ('one of them, beside a finding', {'a.tsx': NO_ALT + '<div {'}, '.', 1, 1, '1 tag could not be read'),
]


def selftest() -> int:
    """Run the cases above; 0 where every one holds."""
    failed = []

    for case, guideline, name, source, expected in CASES:
        found = [(v.severity, v.line) for v in CHECKERS[guideline]().check_file(name, source)]
        if found != expected:
            failed.append(f'{case}: expected {expected}, found {found}')

    started = time.monotonic()
    for source in HOSTILE:
        unread_tags(source)
        for cls in CHECKERS.values():
            cls().check_file('settings.tsx', source)
    if time.monotonic() - started > 20:
        failed.append(f'hostile input: took {time.monotonic() - started:.0f} s')

    for case, files, path, findings, count, words in SCANS:
        with tempfile.TemporaryDirectory() as folder:
            for name, source in files.items():
                file = Path(folder, name)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(source, encoding='utf-8')
            violations, scanned, unread = scan_directory(str(Path(folder, path)), get_checkers('accessibility'))
            report = format_violations(violations, 'text', scanned, unread).replace(folder + os.sep, '')
        if (len(violations), scanned) != (findings, count) or words not in report:
            failed.append(f'{case}: {len(violations)} finding(s), {scanned} file(s), {report.splitlines()[0]!r}')

    for line in failed:
        print(f'FAIL {line}')
    print(f'selftest: {len(CASES) + len(SCANS) + 1 - len(failed)} passed, {len(failed)} failed')
    return 1 if failed else 0



def main():
    parser = argparse.ArgumentParser(
        description='Check front-end code against the UI guideline reference files.'
    )
    parser.add_argument('path', nargs='?', help='File or directory to check')
    parser.add_argument('--guideline', '-g', choices=sorted(CHECKERS),
                        help='Check a single guideline only')
    parser.add_argument('--output', '-o', choices=['text', 'json'], default='text',
                        help='Output format (default: text)')
    parser.add_argument('--list', '-l', action='store_true',
                        help='List the available guideline checks and exit')
    parser.add_argument('--selftest', action='store_true',
                        help='Run the built-in test cases and exit')
    args = parser.parse_args()

    if args.selftest:
        sys.exit(selftest())

    if args.list:
        for name, cls in sorted(CHECKERS.items()):
            summary = (cls.__doc__ or '').strip().splitlines()[0]
            print(f"{name:22} {summary}")
        sys.exit(0)

    if not args.path:
        parser.error('the following arguments are required: path (or use --list)')

    if not os.path.exists(args.path):
        print(f"Error: Path not found: {args.path}")
        sys.exit(1)

    checkers = get_checkers(args.guideline)
    violations, scanned, unread = scan_directory(args.path, checkers)

    print(format_violations(violations, args.output, scanned, unread))
    if args.output == 'json':
        print('\n'.join(filter(None, [f"Files scanned: {scanned}", format_unread(unread)])), file=sys.stderr)

    # Exit with an error code if critical violations were found.
    critical_count = sum(1 for v in violations if v.severity == 'critical')
    sys.exit(1 if critical_count > 0 else 0)


if __name__ == '__main__':
    main()

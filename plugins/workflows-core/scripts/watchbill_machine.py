#!/usr/bin/env python3
"""watchbill_machine.py — what the Watchbill reporter tells of the machine: what it is, how loaded it is, and how much
memory the sessions take.

  watchbill_machine.py --selftest

The reporter's other scripts load it by path.

  machine()          the contract's Machine without load, or None: in a container only AI_MACHINE_NAME names the machine,
                     as for the status line, whose rules for name, os, arch and container these are
  Load               sample(now) each round; value() is {"cpu", "memory", "disk", "seenFrom"} in percent, averaged over the
                     last 60 seconds, or None until two readings are there. seenFrom is "vm" where the kernel names the
                     virtual machine of Docker Desktop or OrbStack, whose load is then all that can be seen
  sessions_memory    the resident memory of the processes and of all below them, each counted once; None where the
                     processes cannot be listed
  SessionsMemory     the same, read in the background every 15 seconds, so that no round waits for it
  run_out            a program run to its end or killed, with all it started
  end_running        ends what run_out has running, before the process itself ends

Linux reads /proc and /sys/fs/cgroup, macOS asks sysctl, vm_stat, ps and top; top takes more than a second, so on macOS
all of a load sample is taken in the background. The macOS side is tested against made-up output alone.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import errno
import importlib.util
import os
import platform
import re
import selectors
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/"  # where /proc, /etc and /sys are looked for; the self-test moves it
MACOS = sys.platform == "darwin"
AVERAGE_SECONDS = 60
MEMORY_SECONDS = 15   # how often the memory of the sessions is read
MACOS_SECONDS = 10    # how often a load sample is taken on macOS
MOST_OUTPUT = 4 * 1024 * 1024  # of a program
NO_LIMIT = 2 ** 60    # a cgroup v1 without a memory limit holds a number about this large
TOOLS = {"ps": "/bin/ps", "sysctl": "/usr/sbin/sysctl", "vm_stat": "/usr/bin/vm_stat", "top": "/usr/bin/top"}


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store = _load("watchbill_store")


# ==== running a program ====

def _end_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except OSError:
        pass


_running, _ending = set(), False  # what run_out has running; whether the process that holds this module ends


def end_running():
    """Ends what run_out has running, with all it started, and lets it start nothing more: for a process that ends itself.
    It takes no lock: a signal's handler calls it too."""
    global _ending
    _ending = True
    for process in list(_running):
        if process.returncode is None:
            _end_group(process)


class TooMuch(OSError):
    """A program printed more than is read."""


def _output(process, deadline):
    """All the program prints, or None where it has not closed its output by the deadline; TooMuch past MOST_OUTPUT."""
    chunks, size = [], 0
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not selector.select(left):
                return None
            chunk = os.read(process.stdout.fileno(), 1 << 16)
            if not chunk:
                return b"".join(chunks)
            size += len(chunk)
            if size > MOST_OUTPUT:
                raise TooMuch(errno.EFBIG, "more than %d bytes of output" % MOST_OUTPUT)
            chunks.append(chunk)


def run_out(argv, timeout, env=None, cwd=None):
    """(exit code, output) of the program; (None, "") where it did not end in `timeout` seconds and was killed with all
    it started. OSError where it cannot be started, TooMuch where it prints more than 4 MB."""
    if _ending:
        raise OSError(errno.ECANCELED, "the process ends")
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               env=env, cwd=cwd, start_new_session=True)
    deadline, ended = time.monotonic() + timeout, False
    _running.add(process)
    if _ending:  # end_running came before it was in there
        _end_group(process)
    try:
        out = _output(process, deadline)
        if out is not None:
            try:
                process.wait(timeout=max(0, deadline - time.monotonic()))
                ended = True
            except subprocess.TimeoutExpired:
                pass
    finally:
        _running.discard(process)
        if not ended:
            _end_group(process)
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:  # the kill does not reach it: it is left behind
                pass
        process.stdout.close()
    if not ended:
        return None, ""
    return process.returncode, out.decode("utf-8", "replace")


def tool(name, *args, timeout=5):
    """What a system tool prints, or "" where it cannot be run or fails."""
    env = {"PATH": os.environ.get("PATH", os.defpath), "LC_ALL": "C"}
    try:
        code, out = run_out([shutil.which(name) or TOOLS[name], *args], timeout, env=env)
    except OSError:
        return ""
    return out if code == 0 else ""


def read_below(path, most=1 << 20):
    """The start of a file below ROOT, or ""."""
    try:
        with open(os.path.join(ROOT, path), "rb") as fh:
            return fh.read(most).decode("utf-8", "replace")
    except OSError:
        return ""


# ==== what the machine is ====

def _clean(value):
    """As the status line cleans a name: no control character and no backslash."""
    return "".join(c for c in value if c.isprintable() and c != "\\").strip()[:300]


def machine_name():
    """The name the status line shows, or None: a container has its own host name, which says nothing of the machine."""
    name = _clean(os.environ.get("AI_MACHINE_NAME", "")).split(".")[0]
    if not name and not store.in_container():
        name = _clean(socket.gethostname()).split(".")[0] or _clean(os.uname().nodename).split(".")[0]
    return name or None


def os_name(macos=None):
    if MACOS if macos is None else macos:
        return ("macOS " + platform.mac_ver()[0]).strip()
    found = {}
    for line in read_below("etc/os-release").splitlines():
        key, _, value = line.partition("=")
        found[key] = _clean(value.strip().strip("\"'"))
    name = re.sub(r"( GNU/Linux| Linux)$", "", found.get("NAME", ""))
    return ("%s %s" % (name, found.get("VERSION_ID", ""))).strip()[:300] if name else os.uname().sysname


def arch_name(raw):
    return {"aarch64": "arm64", "arm64": "arm64", "amd64": "x86_64", "x86_64": "x86_64"}.get(raw, _clean(raw) or "unknown")


def _meminfo():
    found = {}
    for line in read_below("proc/meminfo").splitlines():
        words = line.split()
        if len(words) > 1 and words[1].isdigit():
            found[words[0].rstrip(":")] = int(words[1]) * 1024
    return found


def _number(text):
    return int(text) if re.fullmatch(r"[0-9]+", text) else None


def _cpu_limit():
    words = read_below("sys/fs/cgroup/cpu.max").split()
    if not words:
        words = [read_below("sys/fs/cgroup/cpu/cpu.cfs_quota_us").strip(), read_below("sys/fs/cgroup/cpu/cpu.cfs_period_us").strip()]
    quota, period = (_number(words[0]), _number(words[1])) if len(words) > 1 else (None, None)
    return round(quota / period, 2) if quota and period else None


def _memory_limit():
    limit = _number((read_below("sys/fs/cgroup/memory.max") or read_below("sys/fs/cgroup/memory/memory.limit_in_bytes")).strip())
    return limit if limit and limit < NO_LIMIT else None


def _container():
    name = _clean(store.container_name())
    found = {"name": name or "container"}
    version = _clean(os.environ.get("AI_CONTAINER_VERSION", ""))
    described = re.fullmatch(r"(v?[0-9]+(?:\.[0-9]+)*)-([0-9]+)-g[0-9a-f]+", version)
    if described:
        version = "%s+%s" % described.groups()
    extra = {"version": "" if version == "unknown" else version, "mode": _clean(os.environ.get("DEV_CONTAINER_MODE", "")),
             "cpus": _cpu_limit(), "memoryBytes": _memory_limit()}
    found.update({key: value for key, value in extra.items() if value})
    return found


_bytes = []


def _mac_bytes():
    """The memory of a Mac, asked until it answers and then kept: machine() must not hold a round up."""
    if not _bytes:
        found = _number(tool("sysctl", "-n", "hw.memsize", timeout=1).strip())
        if not found:
            return None
        _bytes.append(found)
    return _bytes[0]


def _usage():
    """Of the disk that holds the person's home; None where it cannot be read or has no size."""
    try:
        usage = shutil.disk_usage(os.path.expanduser("~"))
    except OSError:
        return None
    return usage if usage.total else None


def machine():
    name = machine_name()
    if name is None:
        return None
    memory = _mac_bytes() if MACOS else _meminfo().get("MemTotal")
    found = {"name": name, "os": os_name(), "arch": arch_name(platform.machine()), "cores": os.cpu_count() or 1,
             "memoryBytes": memory or 0}
    disk = _usage()
    if disk:
        found["diskBytes"] = disk.total
    if store.in_container():
        found["container"] = _container()
    return found


# ==== how loaded it is ====

def seen_from(release, macos=None):
    inside = not (MACOS if macos is None else macos) and re.search("linuxkit|orbstack", release, re.IGNORECASE)
    return "vm" if inside else "host"


def _percent(part, whole):
    return min(100.0, max(0.0, 100.0 * part / whole))


def cpu_times(stat):
    """(all, idle) of /proc/stat's first line, or None: user nice system idle iowait irq softirq steal."""
    words = stat.split("\n", 1)[0].split()[1:9]
    if len(words) < 5 or not all(word.isdigit() for word in words):
        return None
    values = [int(word) for word in words]
    return sum(values), values[3] + values[4]


def mac_cpu(top):
    """The load of top's last sample: its first is the average since the machine started."""
    idle = re.findall(r"CPU usage:.*?([0-9]+(?:\.[0-9]+)?)% idle", top)
    return _percent(100 - float(idle[-1]), 100) if len(idle) > 1 else None


def mac_memory(vm_stat, total):
    page = re.search(r"page size of ([0-9]+) bytes", vm_stat)
    pages = [re.search(r"%s:\s+([0-9]+)" % name, vm_stat)
             for name in ("Pages active", "Pages wired down", "Pages occupied by compressor")]
    if not page or not all(pages) or not total:
        return None
    return _percent(sum(int(found.group(1)) for found in pages) * int(page.group(1)), total)


def _disk():
    usage = _usage()
    return _percent(usage.used, usage.total) if usage else None


class Load:
    """A sample is (at, cpu, memory, disk): cpu is the pair of cpu_times on Linux and a percentage on macOS."""

    def __init__(self, macos=None):
        self.macos = MACOS if macos is None else macos
        self.samples, self.thread, self.asked = [], None, None
        self.lock = threading.Lock()  # the round drops old samples while the thread of macOS adds one
        self.seen_from = seen_from(os.uname().release, self.macos)

    def _add(self, sample):
        with self.lock:
            self.samples = self.samples + [sample]

    def sample(self, now):
        with self.lock:
            self.samples = [s for s in self.samples if now - AVERAGE_SECONDS <= s[0] <= now]
        if not self.macos:
            available, total = (_meminfo().get(key) for key in ("MemAvailable", "MemTotal"))
            memory = _percent(total - available, total) if total and available is not None else None
            self._add((now, cpu_times(read_below("proc/stat", 4096)), memory, _disk()))
            return
        if self.thread and self.thread.is_alive():
            return
        if self.asked is None or not 0 <= now - self.asked < MACOS_SECONDS:
            self.asked = now
            self.thread = threading.Thread(target=self._mac, args=(now,), daemon=True)
            self.thread.start()

    def _mac(self, now):
        cpu = mac_cpu(tool("top", "-l", "2", "-n", "0", "-s", "1", timeout=15))
        memory = mac_memory(tool("vm_stat"), _number(tool("sysctl", "-n", "hw.memsize").strip()))
        self._add((now, cpu, memory, _disk()))

    def value(self):
        samples = list(self.samples)
        if self.macos:
            cpus = [s[1] for s in samples if s[1] is not None]
            cpu = sum(cpus) / len(cpus) if cpus else None
        else:
            times = [s[1] for s in samples if s[1] is not None]
            total = times[-1][0] - times[0][0] if times else 0
            cpu = _percent(total - (times[-1][1] - times[0][1]), total) if total > 0 else None
        found = {"cpu": cpu}
        for key, column in (("memory", 2), ("disk", 3)):
            values = [s[column] for s in samples if s[column] is not None]
            found[key] = sum(values) / len(values) if values else None
        if None in found.values():
            return None
        return dict({key: round(value, 1) for key, value in found.items()}, seenFrom=self.seen_from)


# ==== the memory of the sessions ====

def process(pid):
    """(the program's name, the fields of /proc/<pid>/stat from the state on), or None."""
    before, _, after = read_below("proc/%d/stat" % pid, 4096).rpartition(")")
    fields = after.split()
    return (before.partition("(")[2], fields) if len(fields) > 21 else None


def stat_fields(pid):
    found = process(pid)
    return found and found[1]


def _processes():
    """{pid: (parent, resident bytes)} of all there is."""
    table = {}
    if MACOS:
        for line in tool("ps", "-A", "-o", "pid=", "-o", "ppid=", "-o", "rss=").splitlines():
            words = line.split()
            if len(words) == 3 and all(word.isdigit() for word in words):
                table[int(words[0])] = (int(words[1]), int(words[2]) * 1024)
        return table
    page = os.sysconf("SC_PAGE_SIZE")
    try:
        names = os.listdir(os.path.join(ROOT, "proc"))
    except OSError:
        return table
    for name in names:
        fields = stat_fields(int(name)) if name.isdigit() else None
        if fields:
            table[int(name)] = (int(fields[1]), int(fields[21]) * page)
    return table


def memory_of(table, pids):
    below = {}
    for pid, (parent, _) in table.items():
        below.setdefault(parent, []).append(pid)
    waiting, counted, total = [pid for pid in pids if pid in table], set(), 0
    while waiting:
        pid = waiting.pop()
        if pid not in counted:
            counted.add(pid)
            total += table[pid][1]
            waiting.extend(below.get(pid, ()))
    return total


def sessions_memory(pids):
    """In bytes; None where the processes cannot be listed."""
    if not pids:
        return 0
    table = _processes()
    return memory_of(table, pids) if table else None


class SessionsMemory:
    def __init__(self):
        self.found = self.asked = self.thread = None

    def value(self, now, pids):
        """What was read last, or None before the first reading is done."""
        due = self.asked is None or not 0 <= now - self.asked < MEMORY_SECONDS
        if due and not (self.thread and self.thread.is_alive()):
            self.asked = now
            self.thread = threading.Thread(target=self._read, args=(list(pids),), daemon=True)
            self.thread.start()
        return self.found

    def _read(self, pids):
        self.found = sessions_memory(pids)


# ==== selftest ====

def selftest():
    global ROOT
    failed, ran = [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    envs = ("AI_MACHINE_NAME", "AI_CONTAINER_NAME", "AI_CONTAINER_VERSION", "DEV_CONTAINER_MODE")
    before = {k: os.environ.pop(k, None) for k in envs}
    root, store_root, hostname = ROOT, store.ROOT, socket.gethostname
    children = []

    def put(path, text):
        os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
        with open(os.path.join(ROOT, path), "w", encoding="utf-8") as fh:
            fh.write(text)

    try:
        # names that other modules use
        os.environ["AI_CONTAINER_NAME"] = "lantern-ai-container"
        check("one cut of -ai-container", getattr(store, "container_name", lambda: None)() == "lantern"
              and hasattr(store, "in_container") and "read_below" in globals())
        del os.environ["AI_CONTAINER_NAME"]

        # this machine, for real
        load = Load()
        load.sample(time.time())
        check("one reading is no load, save on macOS", MACOS or load.value() is None, load.value())
        deadline = time.time() + 15
        got = None
        while got is None and time.time() < deadline:
            time.sleep(0.05)
            load.sample(time.time())
            got = load.value()
        check("the load of this machine", got is not None and all(0 <= got[k] <= 100 for k in ("cpu", "memory", "disk"))
              and got["seenFrom"] in ("host", "vm"), got)
        check("the memory of this process", sessions_memory([os.getpid()]) > 1 << 20)
        check("no process, no memory", sessions_memory([]) == 0 and sessions_memory([2 ** 30]) == 0)
        child = subprocess.Popen([sys.executable, "-I", "-c", "import sys; print(1, flush=True); sys.stdin.read()"],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        children.append(child)
        child.stdout.readline()
        table = _processes()
        check("a child is found below its parent", table.get(child.pid, (0, 0))[0] == os.getpid()
              and memory_of(table, [os.getpid()]) >= table[os.getpid()][1] + table[child.pid][1], table.get(child.pid))
        held, gate = SessionsMemory(), threading.Event()
        real_read, held._read = held._read, lambda pids: gate.wait(10) and real_read(pids)
        check("nothing before the first reading is done, and no waiting", held.value(100.0, [os.getpid()]) is None)
        gate.set()
        held.thread.join(10)
        first = held.thread
        check("then what was read", (held.value(101.0, [os.getpid()]) or 0) > 1 << 20 and held.thread is first, held.found)
        held.value(100.0 + MEMORY_SECONDS, [os.getpid()])
        check("and read again at its pace", held.thread is not first)
        held.thread.join(10)

        table = {1: (0, 1), 10: (1, 10), 11: (10, 100), 12: (11, 1000), 20: (1, 10000), 30: (31, 5), 31: (30, 7)}
        check("all below, each once", memory_of(table, [10, 11, 10]) == 1110, memory_of(table, [10, 11, 10]))
        check("two trees, and a pid that is not there", memory_of(table, [12, 20, 99]) == 11000)
        check("a circle ends", memory_of(table, [30]) == 12)

        # running a program
        check("a program's code and output", run_out(["sh", "-c", "echo a; exit 3"], 5) == (3, "a\n"))
        with tempfile.TemporaryDirectory(prefix="watchbill-machine-") as tmp:
            pidfile = os.path.join(tmp, "pid")
            started = time.time()
            got = run_out(["sh", "-c", 'sleep 30 & echo $! > "$1"; wait', "sh", pidfile], 0.5)
            check("one that hangs is killed", got == (None, "") and time.time() - started < 5, got)
            with open(pidfile) as fh:
                pid = int(fh.read())
            for _ in range(100):
                fields = stat_fields(pid) if not MACOS else None
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                if fields and fields[0] == "Z":
                    break
                time.sleep(0.02)
            else:
                check("with all it started", False, pid)

            # one that the kill does not end is left behind
            real_end, pidfile = _end_group, os.path.join(tmp, "survivor")
            globals()["_end_group"] = lambda process: None
            try:
                started = time.time()
                got = run_out(["sh", "-c", 'echo $$ > "$1"; exec sleep 8', "sh", pidfile], 0.3)
                check("the last wait has its limit", got == (None, "") and time.time() - started < 4, time.time() - started)
            finally:
                globals()["_end_group"] = real_end
                with open(pidfile) as fh:
                    try:
                        os.kill(int(fh.read()), signal.SIGKILL)
                    except OSError:
                        pass

            # more than is read
            started = time.time()
            try:
                got = run_out(["sh", "-c", "head -c 5000000 /dev/zero; sleep 30"], 10)
            except OSError as e:
                got = e
            check("more than 4 MB is a failure, and the program is stopped", isinstance(got, OSError) and time.time() - started < 5, type(got))
            check("4 MB are read", len(run_out(["sh", "-c", "head -c 4000000 /dev/zero"], 10)[1]) == 4000000)

            # a process that ends takes with it what it runs
            pidfile, ended = os.path.join(tmp, "ends"), []
            runs = threading.Thread(target=lambda: ended.append(run_out(["sh", "-c", 'sleep 30 & echo $! > "$1"; wait', "sh", pidfile], 20)), daemon=True)
            runs.start()
            deadline = time.time() + 5
            while not (os.path.exists(pidfile) and os.path.getsize(pidfile)) and time.time() < deadline:
                time.sleep(0.02)
            end_running()
            runs.join(5)
            with open(pidfile) as fh:
                pid = int(fh.read())
            try:
                while time.time() < deadline + 5:
                    os.kill(pid, 0)
                    time.sleep(0.02)
                gone = False
            except ProcessLookupError:
                gone = True
            check("end_running ends a program with all it started", ended and gone, ended)
            try:
                got = run_out(["sh", "-c", "sleep 30"], 5)
            except OSError as error:
                got = error.errno
            check("and nothing starts any more", got == errno.ECANCELED, got)
            globals()["_ending"] = False
            check("nothing is left in the list", not _running and run_out(["sh", "-c", "echo a"], 5) == (0, "a\n"), _running)
            check("and a tool gives nothing then", tool("head", "-c", "5000000", "/dev/zero") == "")

            # ps on macOS, and a table that cannot be read
            asked, real_tool = [], tool
            globals().update(MACOS=True, tool=lambda name, *args, **k: asked.append(args) or "")
            try:
                got = sessions_memory([os.getpid()])
            finally:
                globals().update(MACOS=sys.platform == "darwin", tool=real_tool)
            check("ps gets one -o for each column", asked == [("-A", "-o", "pid=", "-o", "ppid=", "-o", "rss=")], asked)
            check("no process table: no memory, not 0", got is None, got)

            # a sample from before that ends while the samples are pruned
            load, real_disk = Load(macos=True), _disk
            load.samples, load.asked = [(0.0, 1.0, 1.0, 1.0)], 1000.0
            globals().update(tool=lambda *a, **k: "", _disk=lambda: load.sample(1000.0) or 40.0)
            try:
                load._mac(1000.0)
            finally:
                globals().update(tool=real_tool, _disk=real_disk)
            check("the pruned sample does not come back", [s[0] for s in load.samples] == [1000.0], load.samples)

            # a made-up system
            ROOT = store.ROOT = tmp
            socket.gethostname = lambda: "workstation.example"
            put("etc/os-release", 'NAME="openSUSE Tumbleweed"\nVERSION_ID="20261229"\n')
            put("proc/meminfo", "MemTotal:  1000 kB\nMemAvailable:  250 kB\n")
            got = machine()
            check("the machine", got == {"name": "workstation", "os": "openSUSE Tumbleweed 20261229",
                  "arch": arch_name(platform.machine()), "cores": os.cpu_count(), "memoryBytes": 1024000,
                  "diskBytes": shutil.disk_usage(os.path.expanduser("~")).total} or MACOS, got)
            check("the size is that of the disk whose load is told", abs(shutil.disk_usage(os.path.expanduser("~")).used / got["diskBytes"] * 100 - _disk()) < 1, got)
            real, shutil.disk_usage = shutil.disk_usage, lambda path: (_ for _ in ()).throw(OSError(5, "x"))
            check("a disk that cannot be read", "diskBytes" not in machine() and _disk() is None)
            shutil.disk_usage = lambda path: type(real("/"))(0, 0, 0)
            check("and one with no size", "diskBytes" not in machine() and _disk() is None)
            shutil.disk_usage = real
            put("etc/os-release", "NAME='Ubuntu Linux'\n")
            check("a name without its Linux", os_name(macos=False) == "Ubuntu", os_name(macos=False))
            real, platform.mac_ver = platform.mac_ver, lambda: ("15.4.1", ("", "", ""), "arm64")
            check("macOS", os_name(macos=True) == "macOS 15.4.1", os_name(macos=True))
            platform.mac_ver = real
            check("arch", [arch_name(a) for a in ("aarch64", "arm64", "amd64", "riscv64", "")]
                  == ["arm64", "arm64", "x86_64", "riscv64", "unknown"])
            os.environ["AI_MACHINE_NAME"] = "macbook.local"
            check("AI_MACHINE_NAME goes first", machine_name() == "macbook", machine_name())
            del os.environ["AI_MACHINE_NAME"]

            os.environ["AI_CONTAINER_NAME"] = "lantern-ai-container"
            check("a container without AI_MACHINE_NAME is no machine", machine() is None, machine())
            os.environ.update(AI_MACHINE_NAME="homeserver", AI_CONTAINER_VERSION="v1.4-3-gabc123", DEV_CONTAINER_MODE="open")
            put("sys/fs/cgroup/cpu.max", "150000 100000\n")
            put("sys/fs/cgroup/memory.max", "8589934592\n")
            got = machine() or {}
            check("a container and its limits", got.get("name") == "homeserver" and got.get("container") ==
                  {"name": "lantern", "version": "v1.4+3", "mode": "open", "cpus": 1.5, "memoryBytes": 8589934592}, got)
            put("sys/fs/cgroup/cpu.max", "max 100000\n")
            put("sys/fs/cgroup/memory.max", "max\n")
            os.environ.update(AI_CONTAINER_VERSION="unknown", DEV_CONTAINER_MODE="")
            got = (machine() or {}).get("container")
            check("no limit, no version, no mode", got == {"name": "lantern"}, got)
            os.unlink(os.path.join(ROOT, "sys/fs/cgroup/cpu.max"))
            os.unlink(os.path.join(ROOT, "sys/fs/cgroup/memory.max"))
            put("sys/fs/cgroup/cpu/cpu.cfs_quota_us", "200000\n")
            put("sys/fs/cgroup/cpu/cpu.cfs_period_us", "100000\n")
            put("sys/fs/cgroup/memory/memory.limit_in_bytes", "9223372036854771712\n")
            got = (machine() or {}).get("container")
            check("cgroup v1", got == {"name": "lantern", "cpus": 2.0}, got)

            # the average
            load = Load(macos=False)
            for now, busy, available in ((0, 0, 500), (30, 100, 250), (60, 300, 750), (90, 300, 750)):
                put("proc/stat", "cpu  %d 0 0 %d 0 0 0 0\n" % (busy, now * 10 - busy))
                put("proc/meminfo", "MemTotal:  1000 kB\nMemAvailable:  %d kB\n" % available)
                load.sample(1000.0 + now)
                if now == 60:
                    got = load.value()
                    check("averaged over 60 seconds", got and got["cpu"] == 50.0 and got["memory"] == 50.0, got)
            got = load.value()
            check("what is older drops out", got and got["cpu"] == 33.3 and got["memory"] == 41.7, got)
            load.sample(5000.0)
            check("after a sleep it begins anew", load.value() is None, load.value())
            os.unlink(os.path.join(ROOT, "proc/stat"))
            load.sample(5005.0)
            check("what cannot be read is no load", load.value() is None)

        # where the load is seen from
        for release, macos, wanted in (("6.10.14-linuxkit", False, "vm"), ("6.14.0-orbstack-00001", False, "vm"),
                                       ("7.4.0-1-default", False, "host"), ("25.4.0", True, "host")):
            check("seenFrom %s" % release, seen_from(release, macos) == wanted, seen_from(release, macos))

        # macOS, from made-up output
        top = "CPU usage: 50.0% user, 30.0% sys, 20.0% idle\nx\nCPU usage: 5.0% user, 5.0% sys, 90.0% idle\n"
        check("top's second sample", mac_cpu(top) == 10.0, mac_cpu(top))
        check("one sample is the average since the start, and not taken", mac_cpu(top.split("x")[0]) is None and mac_cpu("") is None)
        vm = ("Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages active: 10.\nPages wired down: 10.\n"
              "Pages occupied by compressor: 5.\n")
        check("vm_stat", mac_memory(vm, 16384 * 100) == 25.0, mac_memory(vm, 16384 * 100))
        check("damaged vm_stat", mac_memory("", 1) is None and mac_memory(vm, None) is None)
        load = Load(macos=True)
        load._mac = lambda now: load.samples.append((now, 20.0, 30.0, 40.0))
        load.sample(100.0)
        load.thread.join(5)
        first = load.thread
        load.sample(101.0)
        check("macOS samples in the background at its pace", load.thread is first and load.value() ==
              {"cpu": 20.0, "memory": 30.0, "disk": 40.0, "seenFrom": "host"}, load.value())
    finally:
        ROOT, store.ROOT, socket.gethostname = root, store_root, hostname
        for child in children:
            child.kill()
            child.wait()
        for k, v in before.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    for line in failed:
        print("FAIL " + line)
    print("watchbill_machine selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_machine.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

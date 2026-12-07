"""Shared helpers. Standard library only, Python 3.8+."""
import datetime
import os
import platform
import shutil


def claude_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def app_dir():
    """Folder where the Claude desktop app keeps session metadata."""
    home = os.path.expanduser("~")
    system = platform.system()
    if system == "Darwin":
        return os.path.join(home, "Library", "Application Support", "Claude")
    if system == "Windows":
        return os.path.join(os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming"), "Claude")
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"), "Claude")


def to_local(ts):
    """ISO string, epoch seconds or epoch milliseconds -> local aware datetime. None if unreadable."""
    try:
        if isinstance(ts, str):
            if ts.strip().isdigit():
                ts = int(ts)
            else:
                return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()
        if isinstance(ts, (int, float)):
            if ts > 1e11:
                ts = ts / 1000.0
            return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).astimezone()
    except (ValueError, OSError, OverflowError):
        return None
    return None


def parse_day(s):
    return datetime.date.fromisoformat(s)


def default_since():
    return datetime.date(datetime.date.today().year, 1, 1).isoformat()


def default_until():
    return datetime.date.today().isoformat()


def in_period(day, since, until):
    return since <= day <= until


def streak(days):
    """days: iterable of ISO dates. Returns (length, start, end) of the longest run of consecutive days."""
    best = (0, None, None)
    run_start = prev = None
    run = 0
    for d in sorted(set(days)):
        dd = datetime.date.fromisoformat(d)
        if prev and (dd - prev).days == 1:
            run += 1
        else:
            run, run_start = 1, d
        if run > best[0]:
            best = (run, run_start, d)
        prev = dd
    return best


def find_chrome():
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Arc.app/Contents/MacOS/Arc",
    ]
    for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        if base:
            paths.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
            paths.append(os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"))
    for p in paths:
        if os.path.exists(p):
            return p
    return None

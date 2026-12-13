#!/usr/bin/env python3
"""Minimal ADB UI helper: dump labeled nodes and tap by text/content-desc."""
import re, subprocess, sys, time

SERIAL = "HA1NKLG3"


def adb(*args, timeout=60):
    return subprocess.run(["adb", "-s", SERIAL, *args], capture_output=True, text=True, timeout=timeout)


def dump_nodes():
    adb("shell", "uiautomator dump /sdcard/ui.xml >/dev/null 2>&1")
    xml = adb("shell", "cat /sdcard/ui.xml").stdout
    adb("shell", "rm -f /sdcard/ui.xml")
    nodes = []
    for m in re.finditer(r"<node[^>]*>", xml):
        s = m.group(0)
        t = re.search(r'text="([^"]*)"', s)
        cd = re.search(r'content-desc="([^"]*)"', s)
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        clk = re.search(r'clickable="(\w+)"', s)
        pkg = re.search(r'package="([^"]*)"', s)
        cls = re.search(r'class="([^"]*)"', s)
        lab = (t.group(1) if t else "") or (cd.group(1) if cd else "")
        if b and (lab or (clk and clk.group(1) == "true")):
            x1, y1, x2, y2 = map(int, b.groups())
            nodes.append(dict(label=lab, bounds=(x1, y1, x2, y2),
                              clickable=bool(clk and clk.group(1) == "true"),
                              pkg=pkg.group(1) if pkg else "", cls=cls.group(1) if cls else ""))
    return nodes


def show():
    act = adb("shell", "dumpsys activity activities | grep mResumedActivity | head -n 1").stdout.strip()
    print("[activity]", act)
    for n in dump_nodes():
        if n["label"]:
            print(repr(n["label"])[:70], n["bounds"], "click" if n["clickable"] else "")


def tap(label, exact=False, index=0):
    for _ in range(6):
        nodes = dump_nodes()
        hits = [n for n in nodes if (n["label"] == label if exact else label.lower() in n["label"].lower())]
        if hits:
            n = hits[min(index, len(hits) - 1)]
            x1, y1, x2, y2 = n["bounds"]
            adb("shell", f"input tap {(x1 + x2) // 2} {(y1 + y2) // 2}")
            print("tapped", repr(n["label"]), n["bounds"])
            return 0
        time.sleep(2)
    print("NOT FOUND:", label)
    show()
    return 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    if cmd == "show":
        show()
    elif cmd == "tap":
        sys.exit(tap(sys.argv[2], exact="--exact" in sys.argv))
    elif cmd == "type":
        adb("shell", "input text " + sys.argv[2].replace(" ", "%s"))
        print("typed")

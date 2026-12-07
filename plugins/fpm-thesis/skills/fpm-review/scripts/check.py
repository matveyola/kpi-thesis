"""Check a compiled FPM thesis using its TeX geometry report and diagnostics."""
import argparse
from pathlib import Path
import re
import sys


def check(log):
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    issues = []
    measured = set()
    margins = {"h": (25, 10), "v": (20, 20)}
    for number, line in enumerate(lines, 1):
        match = re.search(r"\* ([hv])-part:.*?=\(([-.\d]+)pt,\s*[-.\d]+pt,\s*([-.\d]+)pt\)", line)
        if match:
            axis, first, last = match.groups()
            measured.add(axis)
            actual = [float(value) * 25.4 / 72.27 for value in (first, last)]
            expected = margins[axis]
            if any(abs(a - b) > 0.1 for a, b in zip(actual, expected)):
                sides = "ліве/праве" if axis == "h" else "верхнє/нижнє"
                issues.append(f"{number}: {sides} поля {actual[0]:.1f}/{actual[1]:.1f} мм, потрібно {expected[0]}/{expected[1]} мм")
        if re.search(r"^!|undefined (references|citations)|(?:Reference|Citation).*undefined|Missing character:|Overfull \\[hv]box|Rerun to get cross-references right", line, re.I):
            issues.append(f"{number}: {line.strip()}")
    if measured != set(margins):
        issues.append("Немає повних вимірів geometry. Перевірте поля в PDF.")
    if not log.with_suffix(".pdf").is_file() or not any("Output written on" in line for line in lines):
        issues.append("Бракує PDF або підтвердження завершеної збірки в журналі.")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    log = parser.parse_args().log
    try:
        issues = check(log)
    except OSError as exc:
        parser.exit(2, f"{exc}\n")
    for item in issues:
        print(f"{log}: {item}")
    if not issues:
        print("Поля за журналом відповідають профілю ФПМ. Перевірені повідомлення збірки відсутні.")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())

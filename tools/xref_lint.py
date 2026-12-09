"""Cross-reference lint for the math-lessons site.

Every in-text reference of the form 第 N 課 followed by a lesson title
(〈title〉, 「title」, ：title, 　title, or <strong>title) is checked against
assets/units.json for the grade it points at. A grade prefix (國一..國三,
高一..高三) before 第 N 課 switches the target grade; otherwise the file's own
grade is used. A reference whose title matches a different lesson number in that
grade is reported as WRONG with the right number; a title matching nothing is
UNKNOWN (often a paraphrase: read it). Also reported: 第 N 課 where N exceeds
the grade's lesson count, and nav links whose target file does not exist.
Usage: python -I -X utf8 xref_lint.py <repo> [--grade junior_grade1]
Exit 1 when any WRONG or OUT_OF_RANGE is found.
"""
import html
import json
import pathlib
import re
import sys

GRADE_WORD = {"國一": "junior_grade1", "國二": "junior_grade2", "國三": "junior_grade3",
              "高一": "senior_grade1", "高二": "senior_grade2", "高三": "senior_grade3"}
GW_BEFORE = re.compile(r"(國[一二三]|高[一二三]|國中[一二三]年級|高中[一二三]年級)[^第。；，國高]{0,3}$")
for _k, _v in list(GRADE_WORD.items()):
    GRADE_WORD[("國中" if _k[0] == "國" else "高中") + _k[1] + "年級"] = _v
REF = re.compile(
    r"第\s*(?P<n>\d+)(?:\s*、\s*(?P<n2>\d+))?\s*課"
    r"(?P<tail>[^<\n]{0,3}(?:<strong>)?[^\n]{0,40})")
TITLE = re.compile(r"^\s*(?:<strong>)?\s*[〈「：:　（(]\s*(?:<strong>)?\s*([^〉」）)<，。,]{2,20})")
TAG = re.compile(r"<[^>]+>")
TITLE_BEFORE = re.compile(r"<strong>([^<]{2,20})</strong>\s*（[^）]{0,10}$")


def norm(s):
    return re.sub(r"[\s〈〉「」：:　，。、<>/strong]", "", s)


def title_matches(cand, unit):
    a, b = norm(cand), norm(unit)
    return bool(a) and (a in b or b in a)


def main():
    repo = pathlib.Path(sys.argv[1])
    only = sys.argv[sys.argv.index("--grade") + 1] if "--grade" in sys.argv else None
    units = json.loads((repo / "assets/units.json").read_text(encoding="utf-8"))
    bad = 0
    for g, v in units.items():
        if only and g != only:
            continue
        for path in sorted((repo / g).glob("lesson_*.html")):
            text = html.unescape(path.read_text(encoding="utf-8"))
            for ln, line in enumerate(text.splitlines(), 1):
                for m in REF.finditer(line):
                    gw = GW_BEFORE.search(TAG.sub("", line[max(0, m.start() - 12):m.start()]))
                    tg = GRADE_WORD[gw.group(1)] if gw else g
                    us = units[tg]["units"]
                    nums = [int(m.group("n"))] + ([int(m.group("n2"))] if m.group("n2") else [])
                    for n in nums:
                        if n > len(us):
                            print(f"OUT_OF_RANGE {path.name}:{ln} {tg} 第 {n} 課 (only {len(us)})")
                            bad += 1
                    tail = TAG.sub("", m.group("tail"))
                    tm = TITLE.match(tail)
                    # title may also come BEFORE: <strong>數列與級數</strong>（高一第 8 課）
                    bm = TITLE_BEFORE.search(line[max(0, m.start() - 80):m.start()])
                    if tm:
                        cand = tm.group(1)
                    elif bm:
                        cand = bm.group(1)
                    else:
                        continue
                    if any(title_matches(cand, us[n - 1]) for n in nums if n <= len(us)):
                        continue
                    right = [i + 1 for i, u in enumerate(us) if title_matches(cand, u)]
                    if right:
                        print(f"WRONG {path.name}:{ln} {tg} 第 {'、'.join(map(str, nums))} 課「{cand}」 -> 第 {right} 課")
                        bad += 1
                    else:
                        other = [f"{og}#{i + 1}" for og, ov in units.items() if og != tg
                                 for i, u in enumerate(ov["units"]) if title_matches(cand, u)]
                        if other:
                            ok = any(o.endswith(f"#{n}") for o in other for n in nums)
                            tag = "NO_GRADE_WORD" if ok else "WRONG_CROSS"
                            print(f"{tag} {path.name}:{ln} {tg} 第 {'、'.join(map(str, nums))} 課「{cand}」 is {other}")
                            bad += 0 if ok else 1
                            continue
                        print(f"UNKNOWN {path.name}:{ln} {tg} 第 {'、'.join(map(str, nums))} 課「{cand}」")
            for href in re.findall(r'href="([^"#]+\.html)"', text):
                if not (path.parent / href).exists():
                    print(f"BROKEN_LINK {path.name} -> {href}")
                    bad += 1
    print(f"problems={bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

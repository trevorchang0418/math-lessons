"""Layout sweep over every lesson of the math-lessons site.

Loads each lesson at a phone width (390 px) and a desktop width (1280 px)
and reports: horizontal page overflow and its culprits, KaTeX render errors,
unrendered $...$ left in the text, and console errors.
Usage: python -X utf8 layout_sweep.py <base_url> <units.json path> [out.tsv]
"""
import json
import sys

from playwright.sync_api import sync_playwright

PROBE = r"""() => {
  const w = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const culprits = [...document.querySelectorAll('.page table, .page svg, .katex-display, .page pre, .page img')]
    .filter(e => !e.closest('.katex') || e.classList.contains('katex-display'))
    .filter(e => e.getBoundingClientRect().right > w + 1)
    .map(e => e.tagName + ':' + Math.round(e.getBoundingClientRect().width));
  return {w, sw,
    // throwOnError:false renders a parse error as .katex-error, but an UNDEFINED
    // command as red text (errorColor #cc0000) with no error class: count both.
    errs: document.querySelectorAll('.katex-error').length +
      [...document.querySelectorAll('.katex-html [style*="color"]')]
        .filter(e => /#cc0000|rgb\(204, ?0, ?0\)/i.test(e.getAttribute('style'))).length,
    katex: document.querySelectorAll('.katex').length,
    raw: (document.body.innerText.match(/\$[^$\n]{1,60}\$/g) || []).slice(0, 3),
    culprits: [...new Set(culprits)].slice(0, 5)};
}"""


def main():
    base, units_path = sys.argv[1], sys.argv[2]
    out_path = sys.argv[3] if len(sys.argv) > 3 else None
    units = json.load(open(units_path, encoding="utf-8"))
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for width in (390, 1280):
            page = b.new_page(viewport={"width": width, "height": 900})
            console = []
            page.on("console", lambda m: m.type == "error" and console.append(m.text))
            for g, v in units.items():
                for i, name in enumerate(v["units"], 1):
                    console.clear()
                    url = f"{base}/{g}/lesson_{i}_{name}.html"
                    page.goto(url, wait_until="networkidle")
                    r = page.evaluate(PROBE)
                    rows.append([width, g, i, name, r["sw"] > r["w"] + 1, r["sw"], r["katex"], r["errs"],
                                 "; ".join(r["raw"]), ",".join(r["culprits"]), "; ".join(console[:2])])
            page.close()
        b.close()
    lines = ["width\tgrade\tn\tname\toverflow\tscrollW\tkatex\tkatexErr\trawDollar\tculprits\tconsole"]
    lines += ["\t".join(str(c) for c in r) for r in rows]
    text = "\n".join(lines)
    if out_path:
        open(out_path, "w", encoding="utf-8").write(text)
    flagged = [r for r in rows if r[4] or r[7] or r[8] or r[10]]
    print(f"pages={len(rows)} flagged={len(flagged)}")
    for r in flagged:
        print("\t".join(str(c) for c in r))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check a CV against a profile: anything the profile doesn't back up fails.

usage: check_cv.py profile.md cv.md [cv.pdf]
exit 0 = nothing unbacked found, 1 = problems found, 2 = a file couldn't be read

It checks skills, job and education headings, numbers, links and the "Never claim"
list. It can't judge a plain sentence such as "led the redesign": read those yourself.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

WORDS = {w: str(n) for n, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve".split(), 1)}
COUNTED = r"(?:years?|months?|people|engineers|developers|users|customers|clients|companies|countries)"
NUMBER = re.compile(r"[$€£₦]?\d[\d,]*(?:\.\d+)?(?:ms|bn|[kmbxs%])?\+?(?![a-z])", re.I)
LINK = re.compile(r"(?:https?://|www\.)[^\s)>\]|]+", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
HEADINGS = ("experience", "education")


def norm(text):
    text = text.replace("–", "-").replace("—", "-").replace("’", "'")
    return re.sub(r"\s+", " ", text).strip().lower()


def sections(text):
    """Split markdown into {section name: [lines]}, keyed by the ## heading."""
    out, name = {"": []}, ""
    for line in text.splitlines():
        if line.startswith("## "):
            name = norm(line[3:])
            out.setdefault(name, [])
        else:
            out[name].append(line)
    return out


def items(lines):
    text = "\n".join(re.sub(r"^\s*[-*]\s+", "", line) for line in lines)
    return {norm(x).rstrip(".") for x in re.split(r"[,;\n]", text) if x.strip()}


def link_key(link):
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", link.lower()).rstrip("/.,;:")


def numbers(text):
    text = EMAIL.sub(" ", LINK.sub(" ", text))
    text = re.sub(rf"\b({'|'.join(WORDS)})(\+?)(?=[\s-]+{COUNTED}\b)",
                  lambda m: WORDS[m[1].lower()] + m[2], text, flags=re.I)
    return {m.group().lower().replace(",", "") for m in NUMBER.finditer(text)}


def has_term(term, text):
    return re.search(rf"(?<![\w]){re.escape(term)}(?![\w+#])", text) is not None


def check(profile, cv):
    """Return a list of problems. Empty means nothing unbacked was found."""
    p, c = sections(profile), sections(cv)
    problems = []
    if not items(p.get("skills", [])):
        return ["the profile has no '## Skills' section, so nothing can be checked"]
    for needed in ("skills", "experience"):
        if not any(line.strip() for line in c.get(needed, [])):
            problems.append(f"the CV has no '## {needed.title()}' section to check")

    for skill in sorted(items(c.get("skills", [])) - items(p["skills"])):
        problems.append(f"skill not in the profile: {skill}")

    for name in HEADINGS:
        known = {norm(x[4:]) for x in p.get(name, []) if x.startswith("### ")}
        for line in c.get(name, []):
            if line.startswith("### ") and norm(line[4:]) not in known:
                problems.append(f"{name} heading differs from the profile: {line[4:].strip()}")

    # "Limits" and "Never claim" describe the person's rules, they back up no claim.
    facts = "\n".join("\n".join(v) for k, v in p.items() if k not in ("limits", "never claim"))
    for number in sorted(numbers(cv) - numbers(facts)):
        problems.append(f"number not in the profile: {number}")

    known_links = {link_key(x) for x in LINK.findall(profile)}
    for link in sorted({link_key(x) for x in LINK.findall(cv)} - known_links):
        problems.append(f"link not in the profile: {link}")
    for email in sorted({x.lower() for x in EMAIL.findall(cv)} - {x.lower() for x in EMAIL.findall(profile)}):
        problems.append(f"email not in the profile: {email}")

    flat = norm(cv)
    for term in sorted(items(p.get("never claim", []))):
        if has_term(term, flat):
            problems.append(f"on the 'Never claim' list: {term}")
    return problems


def check_pdf(path, cv):
    """The PDF must be at most 2 pages and carry the same text a parser would read."""
    if not shutil.which("pdftotext"):
        return ["pdftotext isn't installed (poppler), so the PDF was not checked"]
    run = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True)
    if run.returncode:
        return [f"the PDF couldn't be read: {run.stderr.strip()}"]
    problems, pages = [], run.stdout.count("\f")
    if pages > 2:
        problems.append(f"the PDF is {pages} pages, keep it to 2")
    squash = lambda t: re.sub(r"[^a-z0-9]", "", norm(t))
    text = squash(run.stdout)
    for line in cv.splitlines():
        if line.startswith("### "):
            for part in line[4:].split("|"):
                if squash(part) not in text:
                    problems.append(f"missing from the PDF text: {part.strip()}")
    for number in sorted(numbers(run.stdout) - numbers(cv)):
        problems.append(f"number in the PDF but not in the CV: {number}")
    return problems


def main(argv):
    if len(argv) not in (3, 4):
        print(__doc__)
        return 2
    try:
        profile, cv = (Path(x).read_text(encoding="utf-8") for x in argv[1:3])
    except (OSError, UnicodeDecodeError) as err:
        print(f"couldn't read a file: {err}")
        return 2
    problems = check(profile, cv)
    if len(argv) == 4:
        problems += check_pdf(Path(argv[3]), cv)
    for problem in problems:
        print(f"FAIL  {problem}")
    if not problems:
        print("OK  every skill, heading, number and link is in the profile. Now read the sentences yourself.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

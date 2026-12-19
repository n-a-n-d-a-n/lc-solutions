"""Check the README against tracked solution paths, without contacting LeetCode."""
from collections import Counter
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LANG = {".cpp": "cpp", ".py": "python", ".java": "java", ".js": "javascript", ".sql": "sql"}


def check():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").split("<!---LeetCode Topics Start-->")[0]
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    expected = {p for p in tracked if Path(p).suffix in LANG and re.match(r"\d+", Path(p).name)}
    indexed = set()
    languages, difficulties = Counter(), Counter()
    errors = []
    for line in readme.splitlines():
        if not re.match(r"^\|\s*\d+", line):
            continue
        num, _, level, _, lang, link = map(str.strip, line.strip("|").split("|"))
        match = re.fullmatch(r"\[(.+?)\]\((.+?)\)", link)
        if not match:
            errors.append(f"Invalid link for problem {num}")
            continue
        label, path = match.groups()
        file = Path(path)
        prefix = re.match(r"\d+", file.name)
        if not prefix or int(prefix[0]) != int(num) or file.name != label:
            errors.append(f"Problem {num} has an inconsistent filename or ID in {link}")
        if path in indexed:
            errors.append(f"Duplicate entry for {path}")
        if LANG.get(file.suffix) != lang.lower():
            errors.append(f"Check language for {path}")
        indexed.add(path)
        languages[lang.lower()] += 1
        difficulties[level] += 1

    errors.extend(f"Missing from index: {p}" for p in sorted(expected - indexed))
    errors.extend(f"Missing from Git: {p}" for p in sorted(indexed - expected))
    if not expected or f"**{len(expected)} solved problems**" not in readme:
        errors.append(f"Check total against {len(expected)} solution files")
    for key, counts in [("language", languages), ("difficulty", difficulties)]:
        line = next((s for s in readme.splitlines() if s.startswith(f"- **By {key}:**")), "")
        shown = {k.lower(): int(n) for k, n in re.findall(r"(\w+): (\d+)", line)}
        if shown != {k.lower(): n for k, n in counts.items()}:
            errors.append(f"Update {key} counts to {dict(counts)}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {len(indexed)} solution links and both summaries.")


if __name__ == "__main__":
    check()

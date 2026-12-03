"""Install local testing hooks while preserving existing Git hooks."""

from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]

hooks_path = subprocess.check_output(
    ["git", "rev-parse", "--git-path", "hooks"],
    cwd=root,
    text=True,
).strip()

hooks_dir = root / hooks_path
hooks_dir.mkdir(parents=True, exist_ok=True)

marker = "# COMP5700 AUTOMATIC TESTING"

test_block = r'''
# COMP5700 AUTOMATIC TESTING
previous_status=$?
[ "$previous_status" -eq 0 ] || exit "$previous_status"

cd "$(git rev-parse --show-toplevel)" || exit 1

echo "Running COMP 5700 automated tests..."

if [ -x comp5700-venv/bin/python ]; then
    comp5700-venv/bin/python -m pytest -q
elif [ -x .venv/bin/python ]; then
    .venv/bin/python -m pytest -q
else
    python3 -m pytest -q
fi
'''

for name in ("post-merge", "post-rewrite"):
    path = hooks_dir / name

    existing = (
        path.read_text(encoding="utf-8")
        if path.exists()
        else "#!/bin/sh\n"
    )

    if marker in existing:
        print(f"{name}: already installed")
        continue

    block = test_block

    if name == "post-rewrite":
        block = block.replace(
            'cd "$(git rev-parse',
            '[ "$1" = "rebase" ] || exit 0\n\n'
            'cd "$(git rev-parse',
            1,
        )

    path.write_text(
        existing.rstrip() + "\n\n" + block,
        encoding="utf-8",
    )

    path.chmod(path.stat().st_mode | 0o111)

    print(f"{name}: automatic testing installed")

print("Existing Git LFS hook content preserved.")

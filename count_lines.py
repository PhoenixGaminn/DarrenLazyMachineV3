from pathlib import Path

root = Path(".")

exclude = {
    ".venv",
    "__pycache__",
    ".git",
    ".pytest_cache",
}

total_lines = 0
total_files = 0

for file in root.rglob("*.py"):

    if any(part in exclude for part in file.parts):
        continue

    # Skip anything that isn't a normal file
    if not file.is_file():
        continue

    try:
        with file.open("r", encoding="utf-8", errors="ignore") as f:
            lines = sum(1 for _ in f)

        total_files += 1
        total_lines += lines

        print(f"{lines:6}  {file}")

    except Exception as e:
        print(f"Skipped {file}: {e}")

print("\n" + "=" * 60)
print(f"Python files : {total_files}")
print(f"Total lines  : {total_lines:,}")
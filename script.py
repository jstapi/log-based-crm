from pathlib import Path

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
}

CODE_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".html",
    ".css",
    ".scss",
    ".json",
    ".yaml",
    ".yml",
    ".sql",
    ".md",
    ".dockerfile",
    ".env",
}

output_file = "code.txt"

root = Path.cwd()

with open(output_file, "w", encoding="utf-8") as out:
    for file_path in root.rglob("*"):
        if file_path.is_dir():
            continue

        if file_path.name == output_file:
            continue

        if any(part in IGNORE_DIRS for part in file_path.parts):
            continue

        if (
            file_path.suffix.lower() not in CODE_EXTENSIONS
            and file_path.name != "Dockerfile"
        ):
            continue

        try:
            relative_path = file_path.relative_to(root)

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            out.write(f"#{relative_path}\n")
            out.write(content)
            out.write("\n\n")

        except Exception as e:
            print(f"Error {file_path}: {e}")

print(f"Done. Saved as {output_file}")
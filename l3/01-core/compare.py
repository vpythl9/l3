import argparse
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path


@dataclass(frozen=True)
class Change:
    sign: str
    number: int
    text: str

    def __str__(self) -> str:
        file_label = "A" if self.sign == "-" else "B"
        return f"{self.sign} {file_label}:{self.number}  {self.text}"


def read_lines(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(f"Сохраните файл «{path.name}» в кодировке UTF-8.") from error

    if "\0" in text:
        raise ValueError(f"Файл «{path.name}» содержит нулевые символы. Выберите текстовый файл.")

    return text.splitlines()


def compare_files(path_a: Path, path_b: Path) -> list[Change]:
    lines_a = read_lines(path_a)
    lines_b = read_lines(path_b)
    if lines_a == lines_b:
        return []

    matcher = SequenceMatcher(None, lines_a, lines_b, autojunk=False)
    changes = []
    for operation, start_a, end_a, start_b, end_b in matcher.get_opcodes():
        if operation in ("delete", "replace"):
            for index in range(start_a, end_a):
                changes.append(Change("-", index + 1, lines_a[index]))
        if operation in ("insert", "replace"):
            for index in range(start_b, end_b):
                changes.append(Change("+", index + 1, lines_b[index]))

    return changes


def main() -> None:
    parser = argparse.ArgumentParser(description="Построчное сравнение текстовых файлов.")
    parser.add_argument("file_a", type=Path, help="Исходный файл")
    parser.add_argument("file_b", type=Path, help="Изменённый файл")
    args = parser.parse_args()

    try:
        changes = compare_files(args.file_a, args.file_b)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    if not changes:
        print("Файлы совпадают.")
    for change in changes:
        print(change)


if __name__ == "__main__":
    main()

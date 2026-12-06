import argparse
from pathlib import Path
import sys

import yaml

from .stage1.assembler import Assembler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TETRA: ассемблер, этап 1")
    parser.add_argument("source", type=Path, help="исходная программа в YAML")
    parser.add_argument(
        "output", type=Path, help="путь к бинарному файлу (для этапа 2)"
    )
    parser.add_argument(
        "--test", action="store_true", help="показать поля A и B"
    )
    args = parser.parse_args(argv)
    try:
        instructions = Assembler().parse(args.source)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            print(instruction.format_fields())
    else:
        print(
            f"Разобрано команд: {len(instructions)}. "
            "Бинарный файл на этапе 1 не создаётся."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

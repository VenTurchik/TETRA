import argparse
from pathlib import Path
import sys

import yaml

from .stage1.assembler import Assembler
from .stage1.isa import Instruction
from .stage2.codec import Codec


STAGE_INTERMEDIATE = 1
STAGE_BINARY = 2
SAME_FILE_ERROR = "Исходный и выходной файлы должны различаться"


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TETRA: ассемблер для УВМ")
    parser.add_argument("source", type=Path, help="исходная программа в YAML")
    parser.add_argument(
        "output", type=Path, nargs="?", help="путь к бинарному файлу (этап 2)"
    )
    parser.add_argument(
        "--stage", type=int, choices=(STAGE_INTERMEDIATE, STAGE_BINARY),
        default=STAGE_BINARY, help="этап: 1 — разбор, 2 — сборка (по умолчанию)"
    )
    parser.add_argument(
        "--test", action="store_true", help="показать поля A и B или байты"
    )
    args = parser.parse_args(argv)
    if args.stage == STAGE_BINARY and args.output is None:
        parser.error("для этапа 2 укажи путь к бинарному файлу (output)")
    return args


def show_intermediate(instructions: list[Instruction], test: bool) -> None:
    if test:
        for instruction in instructions:
            print(instruction.format_fields())
    else:
        print(
            f"Разобрано команд: {len(instructions)}. "
            "Бинарный файл на этапе 1 не создаётся."
        )


def write_binary(
    source: Path, output: Path, instructions: list[Instruction], test: bool
) -> None:
    if source.resolve() == output.resolve() or (
        output.exists() and source.samefile(output)
    ):
        raise ValueError(SAME_FILE_ERROR)
    encoded = [Codec.encode(instruction) for instruction in instructions]
    size = output.write_bytes(b"".join(encoded))
    print(f"Размер двоичного файла: {size} байт")
    if test:
        for command in encoded:
            print(", ".join(f"0x{byte:02X}" for byte in command))


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        instructions = Assembler().parse(args.source)
        if args.stage == STAGE_INTERMEDIATE:
            show_intermediate(instructions, args.test)
        else:
            write_binary(args.source, args.output, instructions, args.test)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

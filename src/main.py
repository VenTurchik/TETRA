import argparse
import json
from pathlib import Path
import sys

import yaml

from .stage1.assembler import Assembler
from .stage1.isa import Instruction
from .stage2.codec import Codec
from .stage3.interpreter import Interpreter
from .stage3.memory import DataMemory
from .stage4.interpreter import ALUInterpreter
from .stage5.pipeline import assemble_and_run


STAGE_INTERMEDIATE = 1
STAGE_BINARY = 2
STAGE_EXECUTION = 3
STAGE_ALU = 4
STAGE_VECTOR = 5
INTERPRETERS = {STAGE_EXECUTION: Interpreter, STAGE_ALU: ALUInterpreter}
DUMP_STAGES = (*INTERPRETERS, STAGE_VECTOR)
DUMP_RANGE_FLAG = "--dump-range"
TEST_FLAG = "--test"
SAME_FILE_ERROR = "Исходный и выходной файлы должны различаться"


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TETRA: ассемблер для УВМ")
    parser.add_argument("source", type=Path, help="YAML или машинный код")
    parser.add_argument(
        "output", type=Path, nargs="?", help="путь к бинарнику или JSON-дампу"
    )
    parser.add_argument(
        "--stage", type=int, default=STAGE_BINARY,
        choices=(STAGE_INTERMEDIATE, STAGE_BINARY, *DUMP_STAGES),
        help="1: разбор, 2: сборка, 3: память, 4: АЛУ, 5: сборка и запуск",
    )
    parser.add_argument(
        TEST_FLAG, action="store_true", help="показать поля A и B или байты"
    )
    parser.add_argument(
        DUMP_RANGE_FLAG, type=int, nargs=2, metavar=("START", "END"),
        help="границы дампа включительно (этапы 3–5)",
    )
    args = parser.parse_args(argv)
    if args.stage == STAGE_BINARY and args.output is None:
        parser.error("для этапа 2 укажи путь к бинарному файлу (output)")
    if args.stage in DUMP_STAGES:
        if args.output is None or args.dump_range is None:
            parser.error(
                f"для этапа {args.stage} нужны output и {DUMP_RANGE_FLAG}"
            )
        if args.test:
            parser.error(f"{TEST_FLAG} используется только на этапах 1 и 2")
    elif args.dump_range is not None:
        parser.error(f"{DUMP_RANGE_FLAG} используется на этапах 3–5")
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


def ensure_distinct_files(source: Path, output: Path) -> None:
    if source.resolve() == output.resolve() or (
        output.exists() and source.samefile(output)
    ):
        raise ValueError(SAME_FILE_ERROR)


def write_binary(
    source: Path, output: Path, instructions: list[Instruction], test: bool
) -> None:
    ensure_distinct_files(source, output)
    encoded = [Codec.encode(instruction) for instruction in instructions]
    size = output.write_bytes(b"".join(encoded))
    print(f"Размер двоичного файла: {size} байт")
    if test:
        for command in encoded:
            print(", ".join(f"0x{byte:02X}" for byte in command))


def write_dump(memory: DataMemory, output: Path, start: int, end: int) -> None:
    dump = memory.dump(start, end)
    with output.open("w", encoding="utf-8") as target:
        json.dump(dump, target, indent=2)
        target.write("\n")
    print(f"Дамп памяти [{start}..{end}] сохранён: {output}")


def run_for_dump(args: argparse.Namespace) -> None:
    ensure_distinct_files(args.source, args.output)
    if args.stage == STAGE_VECTOR:
        memory = assemble_and_run(args.source)
    else:
        interpreter = INTERPRETERS[args.stage]()
        memory = interpreter.run(args.source.read_bytes())
    write_dump(memory, args.output, *args.dump_range)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.stage in DUMP_STAGES:
            run_for_dump(args)
        else:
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

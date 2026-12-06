from pathlib import Path

import yaml

from .isa import Instruction, OpCode


OPCODE_KEY = "opcode"
OPERAND_KEY = "operand"
REQUIRED_KEYS = frozenset({OPCODE_KEY, OPERAND_KEY})


class Assembler:
    def parse(self, path: str | Path) -> list[Instruction]:
        with Path(path).open(encoding="utf-8-sig") as source:
            data = yaml.safe_load(source)
        if not isinstance(data, list) or not data:
            raise ValueError("Ожидается непустой YAML-список команд")

        instructions = []
        for number, record in enumerate(data, start=1):
            if (
                not isinstance(record, dict)
                or set(record) != REQUIRED_KEYS
            ):
                raise ValueError(
                    f"Команда {number}: нужны поля {OPCODE_KEY} и {OPERAND_KEY}"
                )
            mnemonic = record[OPCODE_KEY]
            if (
                not isinstance(mnemonic, str)
                or mnemonic not in OpCode.__members__
            ):
                raise ValueError(
                    f"Команда {number}: неизвестная мнемоника {mnemonic!r}"
                )
            try:
                instructions.append(
                    Instruction(OpCode[mnemonic], record[OPERAND_KEY])
                )
            except ValueError as exc:
                raise ValueError(f"Команда {number}: {exc}") from exc
        return instructions

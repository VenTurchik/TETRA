from pathlib import Path

import yaml

from .isa import Instruction, OpCode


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
                or set(record) != {"opcode", "operand"}
            ):
                raise ValueError(
                    f"Команда {number}: нужны поля opcode и operand"
                )
            mnemonic = record["opcode"]
            if (
                not isinstance(mnemonic, str)
                or mnemonic not in OpCode.__members__
            ):
                raise ValueError(
                    f"Команда {number}: неизвестная мнемоника {mnemonic!r}"
                )
            try:
                instructions.append(
                    Instruction(OpCode[mnemonic], record["operand"])
                )
            except ValueError as exc:
                raise ValueError(f"Команда {number}: {exc}") from exc
        return instructions

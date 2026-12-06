from dataclasses import dataclass
from enum import IntEnum


class OpCode(IntEnum):
    LOAD_CONST = 7
    LOAD = 14
    STORE = 223
    OR = 39


@dataclass(frozen=True)
class Instruction:
    opcode: OpCode
    operand: int

    def __post_init__(self) -> None:
        if not isinstance(self.opcode, OpCode):
            raise ValueError("Недопустимый код операции")
        bits = 16 if self.opcode is OpCode.LOAD_CONST else 22
        if type(self.operand) is not int or not 0 <= self.operand < (1 << bits):
            raise ValueError(
                f"{self.opcode.name}: операнд должен быть целым числом "
                f"от 0 до {(1 << bits) - 1}"
            )

    def format_fields(self) -> str:
        return f"A={self.opcode.value}, B={self.operand}"

from dataclasses import dataclass
from enum import IntEnum


CONSTANT_BITS = 16
ADDRESS_BITS = 22
MIN_OPERAND = 0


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
        bits = (
            CONSTANT_BITS if self.opcode is OpCode.LOAD_CONST else ADDRESS_BITS
        )
        upper_bound = 1 << bits
        if (
            type(self.operand) is not int
            or not MIN_OPERAND <= self.operand < upper_bound
        ):
            raise ValueError(
                f"{self.opcode.name}: операнд должен быть целым числом "
                f"от {MIN_OPERAND} до {upper_bound - 1}"
            )

    def format_fields(self) -> str:
        return f"A={self.opcode.value}, B={self.operand}"

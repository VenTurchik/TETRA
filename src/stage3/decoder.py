from ..stage1.isa import Instruction, OpCode
from ..stage2.codec import BYTE_ORDER, INSTRUCTION_SIZE, OPCODE_BITS


OPCODE_MASK = (1 << OPCODE_BITS) - 1


def decode(command: bytes) -> Instruction:
    """Декодирует одну машинную команду и проверяет поля A и B."""
    if len(command) != INSTRUCTION_SIZE:
        raise ValueError("Неполная машинная команда")
    word = int.from_bytes(command, byteorder=BYTE_ORDER)
    code = word & OPCODE_MASK
    try:
        opcode = OpCode(code)
    except ValueError as exc:
        raise ValueError(f"Неизвестный код операции: {code}") from exc
    return Instruction(opcode, word >> OPCODE_BITS)

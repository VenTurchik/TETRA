from ..stage1.isa import Instruction


OPCODE_BITS = 8
INSTRUCTION_SIZE = 4
BYTE_ORDER = "little"


class Codec:
    @staticmethod
    def encode(instruction: Instruction) -> bytes:
        """Упаковывает поля A и B в четыре байта машинной команды."""
        word = (instruction.operand << OPCODE_BITS) | instruction.opcode.value
        return word.to_bytes(INSTRUCTION_SIZE, byteorder=BYTE_ORDER)

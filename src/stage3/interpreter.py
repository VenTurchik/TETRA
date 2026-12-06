from ..stage1.isa import Instruction, OpCode
from ..stage2.codec import INSTRUCTION_SIZE
from .decoder import decode
from .memory import DataMemory, EMPTY_CELL


class Interpreter:
    """Выполняет базовые команды из неизменяемой памяти программ."""

    def __init__(self) -> None:
        self._accumulator = EMPTY_CELL
        self._data = DataMemory()

    def run(self, program: bytes) -> DataMemory:
        """Выполняет программу с чистой памятью до конца машинного кода."""
        self._accumulator = EMPTY_CELL
        self._data = DataMemory()
        if not program:
            raise ValueError("Бинарная программа пуста")
        for offset in range(0, len(program), INSTRUCTION_SIZE):
            try:
                instruction = decode(program[offset:offset + INSTRUCTION_SIZE])
                self._execute(instruction)
            except ValueError as exc:
                raise ValueError(f"Смещение {offset}: {exc}") from exc
        return self._data

    def _execute(self, instruction: Instruction) -> None:
        opcode = instruction.opcode
        operand = instruction.operand
        if opcode is OpCode.LOAD_CONST:
            self._accumulator = operand
        elif opcode is OpCode.LOAD:
            self._accumulator = self._data.read(operand)
        elif opcode is OpCode.STORE:
            self._data.write(operand, self._accumulator)
        else:
            raise ValueError(
                f"{opcode.name}: команда не реализована на этапе 3"
            )

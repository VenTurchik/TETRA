from ..stage1.isa import Instruction, OpCode
from ..stage3.interpreter import Interpreter


class ALUInterpreter(Interpreter):
    """Добавляет побитовое ИЛИ к базовым командам интерпретатора."""

    def _execute(self, instruction: Instruction) -> None:
        if instruction.opcode is OpCode.OR:
            address = instruction.operand
            result = self._data.read(address) | self._accumulator
            self._data.write(address, result)
        else:
            super()._execute(instruction)

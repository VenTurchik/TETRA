from pathlib import Path

from ..stage1.assembler import Assembler
from ..stage2.codec import Codec
from ..stage3.memory import DataMemory
from ..stage4.interpreter import ALUInterpreter


def assemble_and_run(source: Path) -> DataMemory:
    """Ассемблирует YAML в байты и исполняет их интерпретатором с АЛУ."""
    instructions = Assembler().parse(source)
    binary = b"".join(map(Codec.encode, instructions))
    return ALUInterpreter().run(binary)

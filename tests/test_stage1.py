from pathlib import Path
import subprocess
import tempfile
import unittest

from src.stage1.assembler import Assembler
from src.stage1.isa import Instruction, OpCode


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "specification.yaml"
MAX_CONSTANT = 65_535
MAX_ADDRESS = 4_194_303
EXPECTED = [(7, 138), (14, 840), (223, 283), (39, 421)]


class StageOneTests(unittest.TestCase):
    def test_intermediate_representation(self):
        instructions = Assembler().parse(EXAMPLE)
        fields = [(i.opcode.value, i.operand) for i in instructions]
        self.assertEqual(fields, EXPECTED)

    def test_formats_intermediate_fields(self):
        instructions = Assembler().parse(EXAMPLE)
        self.assertEqual(
            [instruction.format_fields() for instruction in instructions],
            [f"A={a}, B={b}" for a, b in EXPECTED],
        )

    def test_operands_at_boundaries(self):
        for opcode in OpCode:
            maximum = (
                MAX_CONSTANT if opcode is OpCode.LOAD_CONST else MAX_ADDRESS
            )
            with self.subTest(opcode=opcode):
                self.assertEqual(Instruction(opcode, 0).operand, 0)
                self.assertEqual(Instruction(opcode, maximum).operand, maximum)
                for invalid in (-1, maximum + 1, True, "138"):
                    with self.assertRaises(ValueError):
                        Instruction(opcode, invalid)

    def test_cli_shows_intermediate_without_creating_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "unused.bin"
            command = [str(ROOT / "run.sh"), str(EXAMPLE), "--stage", "1"]
            fields = subprocess.run(
                [*command, "--test"], capture_output=True, text=True,
                check=True,
            )
            self.assertEqual(
                fields.stdout.splitlines(),
                [f"A={a}, B={b}" for a, b in EXPECTED],
            )
            summary = subprocess.run(
                [*command, str(output)], capture_output=True, text=True,
                check=True,
            )
            self.assertIn("Разобрано команд: 4.", summary.stdout)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()

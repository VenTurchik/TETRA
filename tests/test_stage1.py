from pathlib import Path
import subprocess
import tempfile
import unittest

from src.stage1.assembler import Assembler
from src.stage1.isa import Instruction, OpCode


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "specification.yaml"
EXPECTED = [(7, 138), (14, 840), (223, 283), (39, 421)]


class StageOneTests(unittest.TestCase):
    def invoke(self, source: Path, output: Path, *flags: str):
        return subprocess.run(
            [str(ROOT / "run.sh"), str(source), str(output), *flags],
            cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
        )

    def test_intermediate_representation(self):
        instructions = Assembler().parse(EXAMPLE)
        fields = [(i.opcode.value, i.operand) for i in instructions]
        self.assertEqual(fields, EXPECTED)

    def test_cli_prints_specification_fields_without_creating_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            result = self.invoke(EXAMPLE, output, "--test")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                result.stdout.splitlines(),
                [f"A={a}, B={b}" for a, b in EXPECTED],
            )
            self.assertFalse(output.exists())

    def test_normal_mode_does_not_replace_existing_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            output.write_bytes(b"keep")
            result = self.invoke(EXAMPLE, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("A=7", result.stdout)
            self.assertEqual(output.read_bytes(), b"keep")

    def test_operands_at_boundaries(self):
        for opcode in OpCode:
            maximum = (1 << (16 if opcode is OpCode.LOAD_CONST else 22)) - 1
            with self.subTest(opcode=opcode):
                self.assertEqual(Instruction(opcode, 0).operand, 0)
                self.assertEqual(Instruction(opcode, maximum).operand, maximum)
                for invalid in (-1, maximum + 1, True, "138"):
                    with self.assertRaises(ValueError):
                        Instruction(opcode, invalid)

    def test_invalid_source_reports_error(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.yaml"
            output = Path(directory) / "program.bin"
            source.write_text(
                "- opcode: UNKNOWN\n  operand: 1\n", encoding="utf-8"
            )
            result = self.invoke(source, output, "--test")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("неизвестная мнемоника", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()

from pathlib import Path
import subprocess
import tempfile
import unittest

from src.stage1.isa import Instruction, OpCode
from src.stage2.codec import Codec


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "specification.yaml"
OUTPUT_FILENAME = "program.bin"
TEST_FLAG = "--test"
SIZE_MESSAGE = "Размер двоичного файла: 16 байт"
MAX_CONSTANT = 65_535
MAX_ADDRESS = 4_194_303
EXPECTED = bytes.fromhex("07 8A 00 00 0E 48 03 00 DF 1B 01 00 27 A5 01 00")
EXPECTED_DUMP = [
    "0x07, 0x8A, 0x00, 0x00",
    "0x0E, 0x48, 0x03, 0x00",
    "0xDF, 0x1B, 0x01, 0x00",
    "0x27, 0xA5, 0x01, 0x00",
]


class StageTwoTests(unittest.TestCase):
    def invoke(self, source: Path, output: Path, *flags: str):
        return subprocess.run(
            [str(ROOT / "run.sh"), str(source), str(output), *flags],
            cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
        )

    def test_maximum_operands_and_unused_bits(self):
        cases = [
            (OpCode.LOAD_CONST, MAX_CONSTANT, "07 FF FF 00"),
            (OpCode.LOAD, MAX_ADDRESS, "0E FF FF 3F"),
            (OpCode.STORE, MAX_ADDRESS, "DF FF FF 3F"),
            (OpCode.OR, MAX_ADDRESS, "27 FF FF 3F"),
        ]
        for opcode, operand, expected in cases:
            with self.subTest(opcode=opcode):
                actual = Codec.encode(Instruction(opcode, operand))
                self.assertEqual(actual, bytes.fromhex(expected))

    def test_cli_writes_all_specification_bytes_and_prints_them(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / OUTPUT_FILENAME
            result = self.invoke(EXAMPLE, output, TEST_FLAG)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), EXPECTED)
            self.assertEqual(
                result.stdout.splitlines(),
                [SIZE_MESSAGE, *EXPECTED_DUMP],
            )

    def test_normal_mode_writes_binary_and_prints_only_size(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / OUTPUT_FILENAME
            result = self.invoke(EXAMPLE, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), EXPECTED)
            self.assertEqual(
                result.stdout.strip(), SIZE_MESSAGE
            )

    def test_invalid_source_leaves_existing_output_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.yaml"
            output = Path(directory) / OUTPUT_FILENAME
            source.write_text(
                "- opcode: UNKNOWN\n  operand: 1\n", encoding="utf-8"
            )
            output.write_bytes(b"keep")
            result = self.invoke(source, output, TEST_FLAG)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("неизвестная мнемоника", result.stderr)
            self.assertEqual(output.read_bytes(), b"keep")

    def test_input_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.yaml"
            payload = EXAMPLE.read_bytes()
            source.write_bytes(payload)
            result = self.invoke(source, source)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(source.read_bytes(), payload)

    def test_explicit_stage_two_requires_output(self):
        command = [str(ROOT / "run.sh"), str(EXAMPLE), "--stage", "2"]
        result = subprocess.run(
            command, capture_output=True, text=True, check=False,
        )
        self.assertIn("output", result.stderr)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()

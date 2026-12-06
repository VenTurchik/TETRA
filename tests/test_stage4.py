import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from src.stage1.isa import Instruction, OpCode
from src.stage2.codec import Codec
from src.stage4.interpreter import ALUInterpreter


ROOT = Path(__file__).resolve().parents[1]
OR_EXAMPLE = ROOT / "examples" / "bitwise_or.yaml"
STAGE = ("--stage", "4")
RANGE_FLAG = "--dump-range"
EXPECTED_DUMP = {"0": 14, "1": 7, "2": 12}
EXPECTED_OR_CASES = (
    (0, 0, 0),
    (0, 12, 12),
    (10, 0, 10),
    (8, 8, 8),
    (32_768, 32_767, 65_535),
)


def invoke(*args: str | Path, check: bool = True):
    return subprocess.run(
        [str(ROOT / "run.sh"), *map(str, args)], cwd=ROOT,
        capture_output=True, encoding="utf-8", check=check,
    )


class StageFourTests(unittest.TestCase):
    def test_or_updates_only_the_target_and_preserves_accumulator(self):
        for left, right, expected in EXPECTED_OR_CASES:
            with self.subTest(left=left, right=right):
                self.check_or_result(left, right, expected)

    def check_or_result(self, left, right, expected):
        target, untouched, saved_accumulator = 0, 1, 2
        marker = 7
        instructions = (
            Instruction(OpCode.LOAD_CONST, left),
            Instruction(OpCode.STORE, target),
            Instruction(OpCode.LOAD_CONST, marker),
            Instruction(OpCode.STORE, untouched),
            Instruction(OpCode.LOAD_CONST, right),
            Instruction(OpCode.OR, target),
            Instruction(OpCode.STORE, saved_accumulator),
        )
        program = b"".join(map(Codec.encode, instructions))
        dump = ALUInterpreter().run(program).dump(target, saved_accumulator)
        expected_dump = {target: expected, untouched: marker,
                         saved_accumulator: right}
        self.assertEqual(dump, expected_dump)

    def test_cli_executes_or_and_writes_json(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bitwise_or.bin"
            dump = Path(directory) / "bitwise_or.dump.json"
            invoke(OR_EXAMPLE, binary, "--stage", "2")
            invoke(binary, dump, *STAGE, RANGE_FLAG, "0", "2")
            self.assertEqual(
                json.loads(dump.read_text(encoding="utf-8")), EXPECTED_DUMP
            )
            rejected = invoke(
                binary, dump, "--stage", "3", RANGE_FLAG, "0", "2",
                check=False,
            )
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("OR", rejected.stderr)
            self.assertEqual(
                json.loads(dump.read_text(encoding="utf-8")), EXPECTED_DUMP
            )

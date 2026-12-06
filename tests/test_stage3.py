import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from src.stage1.isa import Instruction, OpCode
from src.stage2.codec import Codec
from src.stage3.decoder import decode
from src.stage3.interpreter import Interpreter
from src.stage3.memory import DataMemory, MAX_ADDRESS


ROOT = Path(__file__).resolve().parents[1]
COPY_EXAMPLE = ROOT / "examples" / "copy_array.yaml"
PROGRAM_NAME = "copy_array.bin"
DUMP_NAME = "copy_array.dump.json"
RANGE_FLAG = "--dump-range"
EXPECTED_COPY = {"0": 25, "1": 40, "2": 255, "3": 25, "4": 40, "5": 255}
GOOD_COMMAND = bytes.fromhex("07 FF FF 00")
BAD_COMMAND = bytes.fromhex("00 00 00 00")
RESERVED_BITS = bytes.fromhex("07 00 00 01")
SAVED_DUMP = b"existing output"


def invoke(*args: str | Path, check: bool = True):
    return subprocess.run(
        [str(ROOT / "run.sh"), *map(str, args)], cwd=ROOT,
        capture_output=True, encoding="utf-8", check=check,
    )


class StageThreeTests(unittest.TestCase):
    def test_decodes_instruction_and_rejects_bad_fields(self):
        expected = Instruction(OpCode.LOAD_CONST, 65_535)
        self.assertEqual(decode(GOOD_COMMAND), expected)
        short_command = GOOD_COMMAND[:-1]
        for command in (short_command, BAD_COMMAND, RESERVED_BITS):
            with self.subTest(command=command), self.assertRaises(ValueError):
                decode(command)

    def test_memory_dump_is_inclusive_and_unwritten_cells_are_zero(self):
        memory = DataMemory()
        memory.write(MAX_ADDRESS, 40)
        just_before = MAX_ADDRESS - 1
        self.assertEqual(
            memory.dump(just_before, MAX_ADDRESS),
            {just_before: 0, MAX_ADDRESS: 40},
        )
        for start, end in ((-1, 0), (1, 0), (0, MAX_ADDRESS + 1)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    memory.dump(start, end)

    def test_load_from_data_memory_cannot_read_instructions(self):
        instructions = (Instruction(OpCode.LOAD, 0),
                        Instruction(OpCode.STORE, 1))
        program = b"".join(map(Codec.encode, instructions))
        self.assertEqual(Interpreter().run(program).dump(0, 1), {0: 0, 1: 0})

    def test_cli_builds_and_copies_array(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / PROGRAM_NAME
            dump = Path(directory) / DUMP_NAME
            invoke(COPY_EXAMPLE, binary, "--stage", "2")
            invoke(binary, dump, "--stage", "3", RANGE_FLAG, "0", "5")
            self.assertEqual(
                json.loads(dump.read_text(encoding="utf-8")), EXPECTED_COPY
            )

    def test_bad_programs_leave_existing_dump_untouched(self):
        or_command = Codec.encode(Instruction(OpCode.OR, 0))
        cases = (b"", GOOD_COMMAND + BAD_COMMAND, or_command)
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / PROGRAM_NAME
            dump = Path(directory) / DUMP_NAME
            dump.write_bytes(SAVED_DUMP)
            for program in cases:
                with self.subTest(program=program):
                    binary.write_bytes(program)
                    result = invoke(
                        binary, dump, "--stage", "3", RANGE_FLAG, "0", "5",
                        check=False,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(dump.read_bytes(), SAVED_DUMP)

    def test_cli_cannot_overwrite_program_with_dump(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / PROGRAM_NAME
            binary.write_bytes(GOOD_COMMAND)
            result = invoke(
                binary, binary, "--stage", "3", RANGE_FLAG, "0", "0",
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(binary.read_bytes(), GOOD_COMMAND)

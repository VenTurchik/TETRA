import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "stage5"
DUMP_RANGE = ("--dump-range", "0", "20")
STAGE_ASSEMBLE = ("--stage", "2")
STAGE_ALU = ("--stage", "4")
STAGE_VECTOR = ("--stage", "5")
CASES = (
    (
        "basic",
        (1, 2, 4, 8, 16, 32, 64),
        (2, 4, 8, 16, 32, 64, 128),
        (3, 6, 12, 24, 48, 96, 192),
    ),
    (
        "overlap",
        (3, 5, 12, 15, 0, 42, 255),
        (1, 5, 10, 0, 9, 21, 128),
        (3, 5, 14, 15, 9, 63, 255),
    ),
    (
        "boundaries",
        (0, 65_535, 32_768, 32_767, 43_690, 1, 65_280),
        (0, 0, 32_767, 32_768, 21_845, 32_768, 255),
        (0, 65_535, 65_535, 65_535, 65_535, 32_769, 65_535),
    ),
)


def invoke(*args: str | Path, check: bool = True):
    return subprocess.run(
        [str(ROOT / "run.sh"), *map(str, args)], cwd=ROOT,
        capture_output=True, encoding="utf-8", check=check,
    )


class StageFiveTests(unittest.TestCase):
    def test_examples_keep_inputs_and_write_new_vector(self):
        for name, left, right, result in CASES:
            with self.subTest(example=name):
                self.check_both_routes(name, (*left, *right, *result))

    def check_both_routes(self, name, values):
        source = EXAMPLES / f"{name}.yaml"
        expect = {str(address): value for address, value in enumerate(values)}
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "vector.bin"
            dump = Path(directory) / "vector.dump.json"
            invoke(source, binary, *STAGE_ASSEMBLE)
            invoke(binary, dump, *STAGE_ALU, *DUMP_RANGE)
            self.assertEqual(json.loads(dump.read_text()), expect)
            dump.unlink()
            invoke(source, dump, *STAGE_VECTOR, *DUMP_RANGE)
            self.assertEqual(json.loads(dump.read_text()), expect)

    def test_stage_five_rejects_replacing_yaml_with_dump(self):
        example = EXAMPLES / "basic.yaml"
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / example.name
            payload = example.read_bytes()
            source.write_bytes(payload)
            result = invoke(
                source, source, *STAGE_VECTOR, *DUMP_RANGE, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(source.read_bytes(), payload)

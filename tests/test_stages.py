from pathlib import Path

import pytest

from uvm.assembler import parse_program, assemble_program

DATA = Path(__file__).parent / "data"


@pytest.mark.stage1
def test_stage1_spec_ir():
    ir = parse_program(DATA / "spec_commands.csv")
    assert [(i["A"], i["B"], i["C"]) for i in ir] == [
        (113, 197, 116),
        (18, 1, 920),
        (100, 988, 421),
        (0, 511, 495),
    ]


@pytest.mark.stage2
def test_stage2_spec_bytes():
    _, binary = assemble_program(DATA / "spec_commands.csv")
    expected = bytes.fromhex(
        "F1 62 00 3A 00 "
        "92 00 00 CC 01 "
        "64 EE 81 D2 00 "
        "80 FF 80 F7 00"
        .replace(" ", "")
    )
    assert binary == expected
    assert len(binary) == 20
from pathlib import Path

import pytest

from uvm.assembler import parse_program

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
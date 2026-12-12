from pathlib import Path

import pytest

from uvm.assembler import parse_program, assemble_program
from uvm.interpreter import UVM

DATA = Path(__file__).parent / "data"


def run_prog(name: str) -> UVM:
    _, binary = assemble_program(DATA / name)
    vm = UVM(binary)
    vm.run()
    return vm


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


@pytest.mark.stage3
def test_stage3_copy_array():
    vm = run_prog("copy_array.csv")
    assert [vm.get(a) for a in range(100, 105)] == [10, 20, 30, 40, 50]
    assert [vm.get(a) for a in range(200, 205)] == [10, 20, 30, 40, 50]


@pytest.mark.stage3
def test_stage3_read_indirect():
    vm = run_prog("read_indirect.csv")
    assert vm.get(300) == 77
    assert vm.get(400) == 300
    assert vm.get(500) == 77


@pytest.mark.stage3
def test_stage3_dump_json():
    vm = run_prog("copy_array.csv")
    dump = vm.dump(200, 204)
    assert dump == {
        "dump_range": [200, 204],
        "data_memory": {
            "200": 10,
            "201": 20,
            "202": 30,
            "203": 40,
            "204": 50,
        },
    }
@pytest.mark.stage4
def test_stage4_sqrt():
    vm = run_prog("sqrt.csv")
    assert vm.get(101) == 9
    assert vm.get(102) == 12
@pytest.mark.stage5
@pytest.mark.parametrize(
    "name,expected",
    [
        ("vector_sqrt_1.csv", [0, 1, 2, 3, 4, 5, 6]),
        ("vector_sqrt_2.csv", [7, 8, 9, 10, 11, 12, 13]),
        ("vector_sqrt_3.csv", [1, 1, 2, 2, 3, 4, 5]),
    ],
)
def test_stage5_vector_sqrt(name, expected):
    vm = run_prog(name)
    assert [vm.get(a) for a in range(1000, 1007)] == expected
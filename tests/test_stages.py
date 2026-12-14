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
    print("\n[stage1] IR:")
    for i, ins in enumerate(ir):
        print(f"  {i}: A={ins['A']}, B={ins['B']}, C={ins['C']}")
    assert [(i["A"], i["B"], i["C"]) for i in ir] == [
        (113, 197, 116),
        (18, 1, 920),
        (100, 988, 421),
        (0, 511, 495),
    ]


@pytest.mark.stage2
def test_stage2_spec_bytes():
    _, binary = assemble_program(DATA / "spec_commands.csv")
    print("\n[stage2] bytes:")
    for i in range(0, len(binary), 5):
        chunk = binary[i:i + 5]
        print("  " + ", ".join(f"0x{b:02X}" for b in chunk))
    print(f"  size={len(binary)} bytes")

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
    src = [vm.get(a) for a in range(100, 105)]
    dst = [vm.get(a) for a in range(200, 205)]
    print(f"\n[stage3] copy_array: src(100..104)={src}, dst(200..204)={dst}")
    assert src == [10, 20, 30, 40, 50]
    assert dst == [10, 20, 30, 40, 50]


@pytest.mark.stage3
def test_stage3_read_indirect():
    vm = run_prog("read_indirect.csv")
    v300, v400, v500 = vm.get(300), vm.get(400), vm.get(500)
    print(f"\n[stage3] read_indirect: mem[300]={v300}, mem[400]={v400}, mem[500]={v500}")
    assert v300 == 77
    assert v400 == 300
    assert v500 == 77


@pytest.mark.stage3
def test_stage3_dump_json():
    vm = run_prog("copy_array.csv")
    dump = vm.dump(200, 204)
    print(f"\n[stage3] dump_json: {dump}")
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
    v101, v102 = vm.get(101), vm.get(102)
    print(f"\n[stage4] sqrt: mem[101]={v101}, mem[102]={v102}")
    assert v101 == 9
    assert v102 == 12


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
    actual = [vm.get(a) for a in range(1000, 1007)]
    print(f"\n[stage5] {name}: actual={actual}, expected={expected}")
    assert actual == expected

import argparse
import csv
from pathlib import Path

from .isa import NAME_TO_OP, encode_instruction


def parse_program(path: str) -> list[dict]:
    ir: list[dict] = []
    with open(path, encoding="utf-8", newline="") as f:
        for line_no, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith(";"):
                continue

            row = next(csv.reader([raw]))
            row = [x.strip() for x in row]
            if not row or row[0] == "":
                continue

            op = row[0]
            if op not in NAME_TO_OP:
                raise ValueError(f"{path}:{line_no}: unknown op {op!r}")
            if len(row) != 3:
                raise ValueError(
                    f"{path}:{line_no}: expected op,B,C, got {row!r}"
                )

            B = int(row[1], 0)
            C = int(row[2], 0)
            A = NAME_TO_OP[op]

            if not (0 <= B <= 0xFFFF):
                raise ValueError(f"{path}:{line_no}: B out of range")
            if op == "load_const":
                if not (0 <= C <= 0x3FF):
                    raise ValueError(
                        f"{path}:{line_no}: constant out of range"
                    )
            else:
                if not (0 <= C <= 0xFFFF):
                    raise ValueError(f"{path}:{line_no}: C out of range")

            ir.append({"line": line_no, "op": op, "A": A, "B": B, "C": C})
    return ir


def assemble_ir(ir: list[dict]) -> bytes:
    return b"".join(encode_instruction(ins) for ins in ir)


def assemble_program(path: str) -> tuple[list[dict], bytes]:
    ir = parse_program(path)
    return ir, assemble_ir(ir)


def print_ir(ir: list[dict]) -> None:
    for i, ins in enumerate(ir):
        print(f"{i}: A={ins['A']}, B={ins['B']}, C={ins['C']}")


def print_bytes(data: bytes) -> None:
    for i in range(0, len(data), 5):
        chunk = data[i:i + 5]
        print(", ".join(f"0x{b:02X}" for b in chunk))


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(
        description="Ассемблер UVM"
    )
    parser.add_argument("input", help="CSV-файл ассемблера")
    parser.add_argument("output", help="выходной бинарный файл")
    parser.add_argument(
        "--test", action="store_true", help="режим тестирования"
    )
    args = parser.parse_args(argv)

    ir, binary = assemble_program(args.input)
    Path(args.output).write_bytes(binary)

    if args.test:
        print("IR:")
        print_ir(ir)
        print("BYTES:")
        print_bytes(binary)

    print(f"size={len(binary)} bytes")


if __name__ == "__main__":
    main()
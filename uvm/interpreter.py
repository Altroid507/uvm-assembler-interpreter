import argparse
import json
from pathlib import Path
import math

from .isa import decode_instruction

MEM_SIZE = 65536


class UVM:
    def __init__(self, code: bytes):
        if len(code) % 5 != 0:
            raise ValueError("binary size must be multiple of 5")

        self.instruction_memory = [
            code[i:i + 5] for i in range(0, len(code), 5)
        ]
        self.data_memory = [0] * MEM_SIZE

    def _check_addr(self, addr: int) -> int:
        if not (0 <= addr < MEM_SIZE):
            raise IndexError(f"address out of range: {addr}")
        return addr

    def get(self, addr: int) -> int:
        return self.data_memory[self._check_addr(addr)]

    def set(self, addr: int, value: int) -> None:
        self.data_memory[self._check_addr(addr)] = int(value)

    def step(self, ins: dict) -> None:
        op = ins["op"]
        B = ins["B"]
        C = ins["C"]

        if op == "load_const":
            self.set(B, C)

        elif op == "read":
            self.set(B, self.get(self.get(C)))

        elif op == "write":
            self.set(C, self.get(B))

        elif op == "sqrt":
            self.set(C, math.isqrt(max(0, self.get(B))))

        else:
            raise NotImplementedError(f"op {op} not implemented yet")

    def run(self) -> None:
        for chunk in self.instruction_memory:
            self.step(decode_instruction(chunk))

    def dump(self, start: int, end: int) -> dict:
        return {
            "dump_range": [start, end],
            "data_memory": {
                str(addr): self.get(addr)
                for addr in range(start, end + 1)
            },
        }


def parse_range(value: str) -> tuple[int, int]:
    start, end = value.split(":")
    return int(start, 0), int(end, 0)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Интерпретатор UVM")
    parser.add_argument("binary", help="бинарный файл программы")
    parser.add_argument("dump", help="JSON-файл дампа памяти")
    parser.add_argument(
        "--dump-range",
        required=True,
        help="диапазон адресов включительно, например 0:31",
    )
    args = parser.parse_args(argv)

    start, end = parse_range(args.dump_range)
    code = Path(args.binary).read_bytes()

    vm = UVM(code)
    vm.run()

    Path(args.dump).write_text(
        json.dumps(vm.dump(start, end), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
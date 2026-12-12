OP_LOAD_CONST = 113
OP_READ = 18
OP_WRITE = 100
OP_SQRT = 0

OP_NAMES = {
    OP_LOAD_CONST: "load_const",
    OP_READ: "read",
    OP_WRITE: "write",
    OP_SQRT: "sqrt",
}
NAME_TO_OP = {v: k for k, v in OP_NAMES.items()}


def encode_instruction(ins: dict) -> bytes:
    op = ins["op"]
    A = int(ins.get("A", NAME_TO_OP[op]))
    B = int(ins["B"])
    C = int(ins["C"])

    if op == "load_const":
        c = C & 0x3FF          # 10 бит
    else:
        c = C & 0xFFFF         # 16 бит

    value = (A & 0x7F) | ((B & 0xFFFF) << 7) | (c << 23)
    return value.to_bytes(5, "little")


def decode_instruction(chunk: bytes) -> dict:
    if len(chunk) != 5:
        raise ValueError("instruction must be 5 bytes")

    value = int.from_bytes(chunk, "little")
    A = value & 0x7F
    op = OP_NAMES.get(A)
    if op is None:
        raise ValueError(f"unknown opcode A={A}")

    B = (value >> 7) & 0xFFFF
    if op == "load_const":
        C = (value >> 23) & 0x3FF
    else:
        C = (value >> 23) & 0xFFFF

    return {"op": op, "A": A, "B": B, "C": C}
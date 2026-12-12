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
"""Интерпретатор УВМ вариант 6."""
import sys
import json
from constants import (
    OP_LOAD, OP_READ, OP_WRITE, OP_DIV,
    MASK_6BIT, MASK_8BIT, MASK_14BIT,
    MASK_24BIT, SHIFT_6,
    INSTRUCTION_MEMORY_SIZE, DATA_MEMORY_SIZE
)


class UVM:
    """Учебная виртуальная машина."""

    def __init__(self):
        self.instruction_memory = [0] * INSTRUCTION_MEMORY_SIZE
        self.data_memory = [0] * DATA_MEMORY_SIZE
        self.stack = []
        self.pc = 0
        self.program_size = 0

    def load(self, filepath):
        with open(filepath, "rb") as f:
            code = f.read()
        for i, byte in enumerate(code):
            self.instruction_memory[i] = byte
        self.program_size = len(code)
        print(f"Loaded {self.program_size} bytes.")

    def run(self):
        while self.pc < self.program_size:
            command = self._fetch()
            if command is None:
                break
            self._execute(command)

    def _fetch(self):
        opcode = self.instruction_memory[self.pc] & MASK_6BIT
        if opcode == OP_LOAD:
            return self._decode_load()
        if opcode == OP_READ:
            return self._decode_read_write("read")
        if opcode == OP_WRITE:
            return self._decode_read_write("write")
        if opcode == OP_DIV:
            return self._decode_div()
        return None

    def _decode_load(self):
        val = self._read_instruction_bytes(4)
        const = (val >> SHIFT_6) & MASK_24BIT
        return {"op": "load", "A": OP_LOAD, "B": const}

    def _decode_read_write(self, op_name):
        val = self._read_instruction_bytes(2)
        offset = (val >> SHIFT_6) & MASK_8BIT
        opcode = OP_READ if op_name == "read" else OP_WRITE
        return {"op": op_name, "A": opcode, "B": offset}

    def _decode_div(self):
        val = self._read_instruction_bytes(3)
        addr = (val >> SHIFT_6) & MASK_14BIT
        return {"op": "div", "A": OP_DIV, "B": addr}

    def _read_instruction_bytes(self, count):
        chunk = self.instruction_memory[self.pc:self.pc + count]
        self.pc += count
        return int.from_bytes(chunk, byteorder="little")

    def _execute(self, command):
        op = command["op"]
        if op == "load":
            self._do_load(command["B"])
        elif op == "read":
            self._do_read(command["B"])
        elif op == "write":
            self._do_write(command["B"])
        elif op == "div":
            self._do_div(command["B"])

    def _do_load(self, const):
        self.stack.append(const)

    def _do_read(self, offset):
        addr = self._pop() + offset
        value = self.data_memory[addr]
        self.stack.append(value)

    def _do_write(self, offset):
        # Стек: [..., значение, адрес]
        # pop() сначала вернёт адрес (последний добавленный), потом значение
        addr = self._pop() + offset
        value = self._pop()
        self.data_memory[addr] = value

    def _do_div(self, addr_res):
        addr1 = self._pop()
        op1 = self.data_memory[addr1]
        op2 = self._pop()
        result = op1 // op2 if op2 != 0 else 0
        self.data_memory[addr_res] = result

    def _pop(self):
        if not self.stack:
            raise RuntimeError("Stack underflow")
        return self.stack.pop()

    def dump_json(self, filepath, start, end):
        dump = {}
        for addr in range(start, end + 1):
            dump[str(addr)] = self.data_memory[addr]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dump, f, indent=2)
        print(f"Dump saved to {filepath}")


def main():
    if len(sys.argv) < 5:
        print("Использование: python interpreter.py <prog.bin> <dump.json> <start> <end>")
        sys.exit(1)

    uvm = UVM()
    uvm.load(sys.argv[1])

    try:
        uvm.run()
    except RuntimeError as e:
        print(f"Ошибка выполнения: {e}")

    dump_file = sys.argv[2]
    start_addr = int(sys.argv[3])
    end_addr = int(sys.argv[4])
    uvm.dump_json(dump_file, start_addr, end_addr)


if __name__ == "__main__":
    main()
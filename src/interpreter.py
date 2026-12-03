"""Интерпретатор УВМ (Вариант 6). Этап 3: стек, память, XML-дамп."""
import sys
import xml.etree.ElementTree as ET
from constants import (
    OP_LOAD, OP_READ, OP_WRITE, OP_DIV,
    MASK_6BIT, MASK_8BIT, MASK_14BIT, MASK_24BIT,
    SHIFT_6, MEMORY_SIZE
)


class UVM:
    """Учебная виртуальная машина (стековая архитектура)."""

    def __init__(self):
        """Инициализация памяти, стека и указателя команд."""
        self.memory = [0] * MEMORY_SIZE
        self.stack = []
        self.pc = 0
        self.program_size = 0  # размер загруженной программы в байтах

    def load(self, filepath: str):
        """Загружает бинарник в память и запоминает его размер."""
        with open(filepath, "rb") as f:
            code = f.read()
        for i, byte in enumerate(code):
            self.memory[i] = byte
        self.program_size = len(code)
        print(f"Loaded {self.program_size} bytes.")

    def run(self):
        """Основной цикл выполнения команд."""
        while self.pc < self.program_size:
            opcode = self.memory[self.pc] & MASK_6BIT
            if not self._execute(opcode):
                break

    def _execute(self, opcode: int) -> bool:
        """Выполняет одну команду по коду операции."""
        if opcode == OP_LOAD:
            self._do_load()
        elif opcode == OP_READ:
            self._do_read()
        elif opcode == OP_WRITE:
            self._do_write()
        elif opcode == OP_DIV:
            self._do_div()
        else:
            print(f"Unknown opcode {opcode} at PC={self.pc}.")
            return False
        return True

    def _pop(self) -> int:
        """Снимает значение со стека с проверкой на пустоту."""
        if not self.stack:
            raise RuntimeError("Stack underflow: pop из пустого стека")
        return self.stack.pop()

    def _read_bytes(self, count: int) -> int:
        """Читает count байт из памяти и сдвигает PC."""
        chunk = self.memory[self.pc:self.pc + count]
        self.pc += count
        return int.from_bytes(chunk, byteorder="little")

    def _do_load(self):
        """load: положить константу на стек (4 байта)."""
        val = self._read_bytes(4)
        self.stack.append((val >> SHIFT_6) & MASK_24BIT)

    def _do_read(self):
        """read: снять адрес, прибавить смещение, положить значение (2 байта)."""
        val = self._read_bytes(2)
        offset = (val >> SHIFT_6) & MASK_8BIT
        addr = self._pop() + offset
        self.stack.append(self.memory[addr])

    def _do_write(self):
        """write: снять значение и адрес, записать в память (2 байта)."""
        val = self._read_bytes(2)
        offset = (val >> SHIFT_6) & MASK_8BIT
        data = self._pop()
        addr = self._pop() + offset
        self.memory[addr] = data

    def _do_div(self):
        """div: деление двух операндов, результат в память (3 байта)."""
        val = self._read_bytes(3)
        addr_res = (val >> SHIFT_6) & MASK_14BIT
        addr1 = self._pop()
        op1 = self.memory[addr1]
        op2 = self._pop()
        self.memory[addr_res] = op1 // op2 if op2 != 0 else 0

    def dump_xml(self, filepath: str, start: int, end: int):
        """Сохраняет участок памяти в XML."""
        root = ET.Element("memory")
        for addr in range(start, end + 1):
            cell = ET.SubElement(root, "cell")
            cell.set("address", str(addr))
            cell.text = str(self.memory[addr])
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(filepath, encoding="utf-8", xml_declaration=True)
        print(f"Dump saved to {filepath}")


def main():
    """Точка входа интерпретатора."""
    if len(sys.argv) < 5:
        print("Использование: python interpreter.py <prog.bin> <dump.xml> <start> <end>")
        sys.exit(1)

    uvm = UVM()
    uvm.load(sys.argv[1])
    try:
        uvm.run()
    except RuntimeError as e:
        print(f"Ошибка выполнения: {e}")

    uvm.dump_xml(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))


if __name__ == "__main__":
    main()
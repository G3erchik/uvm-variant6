"""
Интерпретатор УВМ (Вариант 6).
Стековая машина с выводом памяти в XML.
"""
import sys
import xml.etree.ElementTree as ET

# Константы команд
OP_LOAD = 35
OP_READ = 24
OP_WRITE = 0
OP_DIV = 14

# Маски и сдвиги для распаковки байтов
MASK_6BIT = 0x3F
MASK_8BIT = 0xFF
MASK_24BIT = 0xFFFFFF
MASK_14BIT = 0x3FFF
SHIFT_6 = 6
MEMORY_SIZE = 65536


class UVM:
    """Учебная виртуальная машина."""

    def __init__(self):
        """Инициализация памяти, стека и указателя команд."""
        self.memory = [0] * MEMORY_SIZE
        self.stack = []
        self.pc = 0  # Program Counter
        self.program_size = 0  # Размер загруженной программы в байтах

    def load_program(self, filepath: str):
        """Загружает бинарник в память и запоминает его размер."""
        with open(filepath, "rb") as f:
            code = f.read()

        for i, byte in enumerate(code):
            self.memory[i] = byte

        self.program_size = len(code)
        print(f"Loaded {self.program_size} bytes.")

    def run(self):
        """Основной цикл выполнения."""
        # Цикл работает, пока указатель не выйдет за пределы программы
        while self.pc < self.program_size:
            opcode = self.memory[self.pc] & MASK_6BIT

            if opcode == OP_LOAD:
                # 4 байта
                val = self._read_bytes(4)
                const = (val >> SHIFT_6) & MASK_24BIT
                self.stack.append(const)

            elif opcode == OP_READ:
                # 2 байта
                val = self._read_bytes(2)
                offset = (val >> SHIFT_6) & MASK_8BIT
                addr = self.stack.pop() + offset
                self.stack.append(self.memory[addr])

            elif opcode == OP_WRITE:
                # 2 байта
                val = self._read_bytes(2)
                offset = (val >> SHIFT_6) & MASK_8BIT
                data = self.stack.pop()
                addr = self.stack.pop() + offset
                self.memory[addr] = data

            elif opcode == OP_DIV:
                # 3 байта
                val = self._read_bytes(3)
                addr = (val >> SHIFT_6) & MASK_14BIT

                # Первый операнд: значение в памяти по адресу (вершина стека)
                addr1 = self.stack.pop()
                op1 = self.memory[addr1]
                # Второй операнд: элемент, снятый с вершины стека
                op2 = self.stack.pop()
                # Результат в память по адресу (поле B)
                self.memory[addr] = op1 // op2 if op2 != 0 else 0

            else:
                # Если встретили неизвестную команду, останавливаемся
                print(f"Unknown opcode {opcode} at PC={self.pc}. Stopping.")
                break

    def _read_bytes(self, count: int) -> int:
        """Читает count байт из памяти и сдвигает PC."""
        chunk = self.memory[self.pc:self.pc + count]
        self.pc += count
        return int.from_bytes(chunk, byteorder="little")

    def dump_memory(self, filepath: str, start: int, end: int):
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
    """Точка входа."""
    if len(sys.argv) < 5:
        print("Usage: python interpreter.py <prog.bin> <dump.xml> <start> <end>")
        sys.exit(1)

    vvm = UVM()
    vvm.load_program(sys.argv[1])
    vvm.run()

    start_addr = int(sys.argv[3])
    end_addr = int(sys.argv[4])
    vvm.dump_memory(sys.argv[2], start_addr, end_addr)


if __name__ == "__main__":
    main()
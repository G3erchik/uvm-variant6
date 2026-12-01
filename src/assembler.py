"""Ассемблер УВМ (Вариант 6). Этапы 1-2: JSON -> промежуточное -> машинный код."""
import sys
import json
from constants import (
    OP_LOAD, OP_READ, OP_WRITE, OP_DIV,
    MASK_6BIT, MASK_8BIT, MASK_14BIT, MASK_24BIT, SHIFT_6
)

# Таблица соответствия: мнемоника -> код операции
OP_CODES = {
    "load": OP_LOAD,
    "read": OP_READ,
    "write": OP_WRITE,
    "div": OP_DIV,
}


def load_program(filepath: str) -> list:
    """Читает список команд из JSON-файла."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def to_intermediate(program: list) -> list:
    """Транслирует JSON в промежуточное представление (список полей A, B)."""
    intermediate = []
    for cmd in program:
        op = cmd["op"]
        if op not in OP_CODES:
            raise ValueError(f"Неизвестная команда: {op}")
        intermediate.append({
            "op": op,
            "A": OP_CODES[op],
            "B": cmd.get("arg", 0),
        })
    return intermediate


def encode_command(cmd: dict) -> bytes:
    """Упаковывает команду из промежуточного представления в байты."""
    a, b = cmd["A"], cmd["B"]
    if cmd["op"] == "load":
        packed = (a & MASK_6BIT) | ((b & MASK_24BIT) << SHIFT_6)
        return packed.to_bytes(4, byteorder="little")
    if cmd["op"] in ("read", "write"):
        packed = (a & MASK_6BIT) | ((b & MASK_8BIT) << SHIFT_6)
        return packed.to_bytes(2, byteorder="little")
    if cmd["op"] == "div":
        packed = (a & MASK_6BIT) | ((b & MASK_14BIT) << SHIFT_6)
        return packed.to_bytes(3, byteorder="little")
    raise ValueError(f"Неизвестная команда: {cmd['op']}")


def main():
    """Точка входа ассемблера."""
    if len(sys.argv) < 3:
        print("Использование: python assembler.py <input.json> <output.bin> [-t]")
        sys.exit(1)

    test_mode = "-t" in sys.argv

    # Шаг 1: читаем JSON
    program = load_program(sys.argv[1])

    # Шаг 2: транслируем в промежуточное представление (пункт 4 методички)
    intermediate = to_intermediate(program)

    # Шаг 3: упаковываем в машинный код
    machine_code = bytearray()
    for cmd in intermediate:
        machine_code.extend(encode_command(cmd))

    # Шаг 4: записываем бинарник
    with open(sys.argv[2], "wb") as f:
        f.write(machine_code)

    print(f"Assembled {len(intermediate)} commands.")

    # Шаг 5: в режиме -t выводим поля и байты
    if test_mode:
        print("--- Промежуточное представление (Этап 1) ---")
        for cmd in intermediate:
            print(f"{cmd['op']}: A={cmd['A']}, B={cmd['B']}")
        print("--- Машинный код (Этап 2) ---")
        print("Hex bytes:", [f"0x{b:02X}" for b in machine_code])


if __name__ == "__main__":
    main()
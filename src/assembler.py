"""Ассемблер УВМ вариант 6.

Этапы 1-2: трансляция JSON в промежуточное
представление и упаковка в машинный код.
"""
import sys
import json
import os
from constants import (
    OP_LOAD, OP_READ, OP_WRITE, OP_DIV,
    MASK_6BIT, MASK_8BIT, MASK_14BIT,
    MASK_24BIT, SHIFT_6
)

OP_CODES = {
    "load": OP_LOAD,
    "read": OP_READ,
    "write": OP_WRITE,
    "div": OP_DIV,
}

EXPECTED_SIZES = {
    "load": 4,
    "div": 3,
    "read": 2,
    "write": 2,
}


def load_program(filepath: str) -> list:
    """Читает список команд из JSON-файла.

    Args:
        filepath: путь к JSON-файлу с программой.

    Returns:
        Список словарей с командами.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def to_intermediate(program: list) -> list:
    """Транслирует JSON в промежуточное представление.

    Преобразует список команд в список словарей
    с полями op, A и B.

    Args:
        program: список команд из JSON.

    Returns:
        Список словарей промежуточного представления.
    """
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
    """Упаковывает команду в байты машинного кода.

    Args:
        cmd: словарь с полями op, A, B.

    Returns:
        Байты машинного кода команды.
    """
    a, b = cmd["A"], cmd["B"]
    op = cmd["op"]

    if op == "load":
        return _pack_load(a, b)
    if op in ("read", "write"):
        return _pack_read_write(a, b)
    if op == "div":
        return _pack_div(a, b)

    raise ValueError(f"Неизвестная команда: {op}")


def _pack_load(a: int, b: int) -> bytes:
    """Упаковывает команду load в 4 байта.

    Args:
        a: код операции.
        b: аргумент команды.

    Returns:
        4 байта машинного кода.
    """
    packed = (a & MASK_6BIT) | ((b & MASK_24BIT) << SHIFT_6)
    return packed.to_bytes(4, byteorder="little")


def _pack_read_write(a: int, b: int) -> bytes:
    """Упаковывает команды read/write в 2 байта.

    Args:
        a: код операции.
        b: аргумент команды.

    Returns:
        2 байта машинного кода.
    """
    packed = (a & MASK_6BIT) | ((b & MASK_8BIT) << SHIFT_6)
    return packed.to_bytes(2, byteorder="little")


def _pack_div(a: int, b: int) -> bytes:
    """Упаковывает команду div в 3 байта.

    Args:
        a: код операции.
        b: аргумент команды.

    Returns:
        3 байта машинного кода.
    """
    packed = (a & MASK_6BIT) | ((b & MASK_14BIT) << SHIFT_6)
    return packed.to_bytes(3, byteorder="little")


def get_expected_size(cmd: dict) -> int:
    """Возвращает ожидаемый размер команды в байтах.

    Args:
        cmd: словарь с полем op.

    Returns:
        Ожидаемый размер в байтах.
    """
    return EXPECTED_SIZES.get(cmd["op"], 2)


def print_intermediate(intermediate: list):
    """Выводит промежуточное представление на экран.

    Args:
        intermediate: список словарей IR.
    """
    print()
    print("=" * 50)
    print("ЭТАП 1: Промежуточное представление")
    print("=" * 50)
    for i, cmd in enumerate(intermediate):
        op = cmd["op"]
        a = cmd["A"]
        b = cmd["B"]
        print(f"Команда {i+1}: {op:6s} | A={a:2d} | B={b:4d}")


def print_machine_code(machine_code: bytearray):
    """Выводит машинный код в hex-формате.

    Args:
        machine_code: байты машинного кода.
    """
    print()
    print("=" * 50)
    print("ЭТАП 2: Машинный код")
    print("=" * 50)
    hex_str = " ".join(f"0x{b:02X}" for b in machine_code)
    print("Hex bytes:", hex_str)
    print(f"Размер: {len(machine_code)} байт")


def validate_file_size(filepath: str, expected: int):
    """Проверяет размер выходного файла.

    Args:
        filepath: путь к файлу.
        expected: ожидаемый размер в байтах.
    """
    file_size = os.path.getsize(filepath)
    print(f"Размер выходного файла: {file_size} байт")
    if file_size == expected:
        print("✓ Размер файла соответствует спецификации")
    else:
        print(f"✗ Ошибка: ожидалось {expected} байт")


def main():
    """Точка входа ассемблера."""
    if len(sys.argv) < 3:
        msg = "Использование: python assembler.py "
        msg += "<input.json> <output.bin> [-t]"
        print(msg)
        sys.exit(1)

    test_mode = "-t" in sys.argv
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    program = load_program(input_file)
    intermediate = to_intermediate(program)

    machine_code = bytearray()
    for cmd in intermediate:
        machine_code.extend(encode_command(cmd))

    with open(output_file, "wb") as f:
        f.write(machine_code)

    count = len(intermediate)
    print(f"Ассемблировано команд: {count}")

    if test_mode:
        print_intermediate(intermediate)
        print_machine_code(machine_code)
        expected = sum(get_expected_size(c) for c in intermediate)
        validate_file_size(output_file, expected)


if __name__ == "__main__":
    main()
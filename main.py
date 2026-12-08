"""Точка входа в проект УВМ вариант 6.

Этот файл запускает ассемблер или интерпретатор
в зависимости от переданных аргументов.
"""
import sys
from src.assembler import main as assembler_main
from src.interpreter import main as interpreter_main


def print_usage():
    """Выводит справку по использованию."""
    print("Использование:")
    print("  python main.py assemble <input.json> <output.bin> [-t]")
    print("  python main.py run <prog.bin> <dump.xml> <start> <end>")


def main():
    """Главная функция проекта."""
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    command = sys.argv[1]

    if command == "assemble":
        sys.argv = [sys.argv[0]] + sys.argv[2:]
        assembler_main()
    elif command == "run":
        sys.argv = [sys.argv[0]] + sys.argv[2:]
        interpreter_main()
    else:
        print_usage()
        sys.exit(1)


if __name__ == "__main__":
    main()
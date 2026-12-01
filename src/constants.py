"""Константы для УВМ (Вариант 6). Никаких магических чисел в коде!"""

# Коды операций (OPCODES)
OP_LOAD = 35
OP_READ = 24
OP_WRITE = 0
OP_DIV = 14

# Маски для побитовых операций
MASK_6BIT = 0x3F
MASK_8BIT = 0xFF
MASK_14BIT = 0x3FFF
MASK_24BIT = 0xFFFFFF

# Сдвиги
SHIFT_6 = 6

# Размер памяти
MEMORY_SIZE = 65536
"""Модуль констант для УВМ вариант 6.

Содержит коды операций, битовые маски, сдвиги
и размер памяти виртуальной машины.
"""

OP_LOAD = 35
OP_READ = 24
OP_WRITE = 0
OP_DIV = 14

MASK_6BIT = 0x3F
MASK_8BIT = 0xFF
MASK_14BIT = 0x3FFF
MASK_24BIT = 0xFFFFFF

SHIFT_6 = 6

MEMORY_SIZE = 65536
INSTRUCTION_MEMORY_SIZE = 4096
DATA_MEMORY_SIZE = 65536
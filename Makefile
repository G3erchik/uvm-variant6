run:
    python src/assembler.py tests/test1.json tests/prog.bin -t
	python src/assembler.py tests/test1.json tests/test1.bin -t
	python src/interpreter.py tests/test1.bin dump.xml 0 10
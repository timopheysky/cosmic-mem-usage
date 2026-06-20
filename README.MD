# COSMIC STM8 Memory Usage

Small helper script for reporting STM8 FLASH, RAM, and EEPROM usage from a
COSMIC CXSTM8 object file.

The script calls `cobj.exe`, parses memory sections, and compares the result
with STM8 memory specs from `stm8_memory_specs.pkl`.

## Requirements

- Python 3
- COSMIC CXSTM8 toolchain with `cobj.exe`
- `stm8_memory_specs.pkl` placed next to `cosmic_stm8_memory_usage.py`

## Usage

```bash
python cosmic_stm8_memory_usage.py -o path/to/file.o -m stm8s207k8
```

Use a custom COSMIC toolchain path:

```bash
python cosmic_stm8_memory_usage.py -o path/to/file.o -m stm8s207k8 -t "C:\Program Files (x86)\COSMIC\FSE_Compilers\CXSTM8"
```

Arguments:

- `-o`, `--object`: path to input object file
- `-m`, `--mcu`: STM8 MCU name, default is `stm8s207k8`
- `-t`, `--toolchain-path`: path to COSMIC CXSTM8 toolchain directory

## License

MIT. See [LICENSE](LICENSE).

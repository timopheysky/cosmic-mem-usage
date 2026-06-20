import argparse
import re
import subprocess
from pathlib import Path
from pickle import load


def main(object_path: str, mcu: str, toolchain_path: str):
    cobj_path = str(Path(toolchain_path) / 'cobj.exe')

    try:
        cobj_result = subprocess.run([cobj_path, '-n', object_path],
                                     capture_output=True, encoding='utf-8')
    except FileNotFoundError:
        print(f'cobj.exe not found: {cobj_path}')
        return -1

    if cobj_result.returncode != 0:
        print(f'cobj.exe failed with code {cobj_result.returncode}')
        if cobj_result.stderr:
            print(cobj_result.stderr)
        return cobj_result.returncode

    if not cobj_result.stdout:
        print('cobj.exe returned empty output')
        return -1

    cobj_output_lines = cobj_result.stdout.splitlines()
    if len(cobj_output_lines) < 3:
        print('cobj.exe output is too short')
        return -1

    for header_line_index in range(3):
        cobj_output_lines.pop(0)

    memory_sections = []
    section_name_pattern = r"(?<=[.])[a-z_]*"
    section_size_pattern = r"(?<=[(])[0][a-z0-9]*"
    section_address_pattern = r"(?<=address )[a-fx0-9]*"
    for section_line_index in range(0, (len(cobj_output_lines) - 1), 2):
        memory_sections.append({
            'name': re.search(section_name_pattern, cobj_output_lines[section_line_index]).group(),
            'size': int(re.search(section_size_pattern, cobj_output_lines[section_line_index + 1]).group(), 16),
            'start_address': int(re.search(section_address_pattern, cobj_output_lines[section_line_index]).group(), 16)
        })

    with open(Path(__file__).with_name('stm8_memory_specs.pkl'), 'rb') as f:
        memory_specs_by_mcu = dict(load(f))

    mcu_name = mcu.lower()
    if mcu_name not in memory_specs_by_mcu:
        print('Enter correct STM8 MCU')
        return -1

    mcu_memory_specs = memory_specs_by_mcu[mcu_name]
    ram_size = mcu_memory_specs['ram_size']
    flash_size = mcu_memory_specs['rom_size']
    eeprom_size = mcu_memory_specs['eprom_size']
    eeprom_start_address = mcu_memory_specs['eprom_address']
    has_eeprom = isinstance(eeprom_size, int) and isinstance(eeprom_start_address, int) and eeprom_size > 0

    # Group section information by memory type.
    ram_used = 0
    flash_used = 0
    eeprom_used = 0
    for section in memory_sections:
        if section['size'] != 0:
            if section['name'] != "info":
                if section['name'] != "debug":
                    if section['start_address'] >= int('0x8000', 16):
                        flash_used += section['size']
                        if section['name'] == 'data':
                            ram_used += section['size']
                    elif has_eeprom and section['start_address'] >= eeprom_start_address:
                        eeprom_used += section['size']
                    else:
                        ram_used += section['size']

    print(f'\nMemory of {mcu_name} usage')
    print(f'FLASH: \t[{float(flash_used * 100.0) / flash_size:.2f} %]\t{flash_used} bytes of {flash_size / 1024} kb')
    print(f'RAM:   \t[{float(ram_used * 100.0) / ram_size:.2f} %]\t{ram_used} bytes of {ram_size} bytes')
    if has_eeprom:
        print(f'EEPROM:\t[{float(eeprom_used * 100.0) / eeprom_size:.2f} %]\t{eeprom_used} bytes of {eeprom_size} bytes')
    else:
        print('EEPROM:\tnot available')
    print('End script\n')
    return 0


def args_init():
    args = argparse.ArgumentParser(description='Input args')
    args.add_argument('-o', '--object', required=False, default='', type=str, help='input dir to file')
    args.add_argument('-m', '--mcu', default='stm8s207k8', type=str, help='input mcu')
    args.add_argument('-t', '--toolchain-path',
                      default='C:\\Program Files (x86)\\COSMIC\\FSE_Compilers\\CXSTM8',
                      type=str, help='path to COSMIC CXSTM8 toolchain')
    args_out = args.parse_args()
    return args_out.object, args_out.mcu, args_out.toolchain_path


if __name__ == '__main__':
    object_file_path, mcu_name, cosmic_toolchain_path = args_init()
    main(object_file_path, mcu_name, cosmic_toolchain_path)

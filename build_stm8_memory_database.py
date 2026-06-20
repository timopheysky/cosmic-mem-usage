import re
import os
import pickle

path = 'C:\\Program Files (x86)\\COSMIC\\FSE_Compilers\\CXSTM8\\Devices_sm8'

re_mcu = r'stm8[\w\d]*'
re_rom_size = r'(?<=\.vector -b [x\d]{6} -m )[\dx]*|(?<=\.const -m )[A-Fa-fx\d]*'
re_ram_size = r'(?<=.data -a .bit -m )[A-Fa-fx0-9]*'
re_eprom_start_addr = r'(?<=.eeprom -b )[A-Fa-fx0-9]*'
re_eprom_size = r'(?<=.eeprom -b [x0-9A-Fa-f]{6} -m )[A-Fa-fx0-9]*'

alldict = {}

for rootPath, paths, files in os.walk(path):
    for file in files:
        file_stream = open(os.path.join(rootPath, file), 'r')
        file_string = file_stream.read()
        dict_mcu = {'mcu': re.findall(re_mcu, file_string).pop(),\
        'rom_size': int(re.findall(re_rom_size, file_string).pop(), 16),\
        'ram_size': int(re.findall(re_ram_size, file_string).pop(), 16)}
        if not (member1 := re.findall(re_eprom_start_addr, file_string)):
            dict_mcu['eprom_address'] = 'no eprom'
            dict_mcu['eprom_size'] = 'no eprom'
        else:
            dict_mcu['eprom_address'] = int(member1.pop(), 16)
            eepSize = re.findall(re_eprom_size, file_string).pop()
            if re.search(r'0x\d*', eepSize):
                dict_mcu['eprom_size'] = int(eepSize, 16)
            else: dict_mcu['eprom_size'] = int(eepSize, 10)
        file_stream.close()
        alldict[dict_mcu.pop('mcu')] = dict_mcu

    #print(f'{pth} containse {file_list}')
#open(path + '*.tgt', 'r')
for i in alldict:
    print(i, alldict[i])
with open('stm8_memory_specs.pkl', 'wb') as f:
    pickle.dump(alldict, f)
print('DONE\n')

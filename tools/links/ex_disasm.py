#!/usr/bin/env python3
"""Disassemble a range of a flat 32-bit x86 firmware image and annotate
Intel386 EX peripheral-register port numbers.

usage: ex_disasm.py <image.bin> <base_hex> <start_hex> <len_hex>
  base_hex  = map address of file offset 0 (0x20000 for the 6G image notes)
  start_hex = map address ("HEX") to start at
Run with `python3 -I` so that sibling files cannot shadow stdlib modules.
"""
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

REG = {
 0xF020:'ICW1m/OCW', 0xF021:'PICm mask', 0xF0A0:'ICW1s/OCW', 0xF0A1:'PICs mask',
 0xF040:'TMR0', 0xF041:'TMR1', 0xF042:'TMR2', 0xF043:'TMRCON',
 0xF400:'CS0ADL', 0xF402:'CS0ADH', 0xF404:'CS0MSKL', 0xF406:'CS0MSKH',
 0xF408:'CS1ADL', 0xF40A:'CS1ADH', 0xF40C:'CS1MSKL', 0xF40E:'CS1MSKH',
 0xF410:'CS2ADL', 0xF412:'CS2ADH', 0xF414:'CS2MSKL', 0xF416:'CS2MSKH',
 0xF418:'CS3ADL', 0xF41A:'CS3ADH', 0xF41C:'CS3MSKL', 0xF41E:'CS3MSKH',
 0xF420:'CS4ADL', 0xF422:'CS4ADH', 0xF424:'CS4MSKL', 0xF426:'CS4MSKH',
 0xF428:'CS5ADL', 0xF42A:'CS5ADH', 0xF42C:'CS5MSKL', 0xF42E:'CS5MSKH',
 0xF430:'CS6ADL', 0xF432:'CS6ADH', 0xF434:'CS6MSKL', 0xF436:'CS6MSKH',
 0xF438:'UCSADL', 0xF43A:'UCSADH', 0xF43C:'UCSMSKL', 0xF43E:'UCSMSKH',
 0xF480:'SSIOTBUF', 0xF482:'SSIORBUF', 0xF484:'SSIOBAUD', 0xF486:'SSIOCON1',
 0xF488:'SSIOCON2', 0xF48A:'SSIOCTR',
 0xF4A0:'RFSBAD', 0xF4A2:'RFSCIR', 0xF4A4:'RFSCON', 0xF4A6:'RFSADD',
 0xF4C0:'WDTRLDH', 0xF4C2:'WDTRLDL', 0xF4C4:'WDTCNTH', 0xF4C6:'WDTCNTL',
 0xF4C8:'WDTRLDx', 0xF4CA:'WDTSTATUS',
 0xF4F8:'SIO0 RBR/TBR/DLL', 0xF4F9:'SIO0 IER/DLH', 0xF4FA:'SIO0 IIR', 0xF4FB:'SIO0 LCR',
 0xF4FC:'SIO0 MCR', 0xF4FD:'SIO0 LSR', 0xF4FE:'SIO0 MSR', 0xF4FF:'SIO0 SCR',
 0xF8F8:'SIO1 RBR/TBR/DLL', 0xF8F9:'SIO1 IER/DLH', 0xF8FA:'SIO1 IIR', 0xF8FB:'SIO1 LCR',
 0xF8FC:'SIO1 MCR', 0xF8FD:'SIO1 LSR', 0xF8FE:'SIO1 MSR', 0xF8FF:'SIO1 SCR',
 0xF800:'PWRCON', 0xF804:'CLKPRS', 0xF820:'P1CFG', 0xF822:'P2CFG', 0xF824:'P3CFG',
 0xF826:'PINCFG', 0xF830:'DMACFG', 0xF832:'INTCFG', 0xF834:'TMRCFG', 0xF836:'SIOCFG',
 0xF860:'P1PIN', 0xF862:'P1LTC', 0xF864:'P1DIR', 0xF868:'P2PIN', 0xF86A:'P2LTC',
 0xF86C:'P2DIR', 0xF870:'P3PIN', 0xF872:'P3LTC', 0xF874:'P3DIR',
 0x0022:'REMAPCFG', 0x0092:'PORT92',
}

def main():
    path, base, start, ln = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4], 16)
    with open(path, 'rb') as f:
        f.seek(start - base)
        code = f.read(ln)
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.detail = False
    for i in md.disasm(code, start):
        note = ''
        if i.mnemonic == 'mov' and (i.op_str.startswith('dx, ') or i.op_str.startswith('edx, ')):
            try:
                v = int(i.op_str.split(', ')[1], 16)
                if v in REG:
                    note = '   ; ' + REG[v]
            except ValueError:
                pass
        print('%06X  %s %s%s' % (i.address, i.mnemonic, i.op_str, note))

if __name__ == '__main__':
    main()

# Gera o esquema da fonte psu-v2 (Contex GB67M / HP 815mfp) para KiCad 7.
# Todas as ligacoes sao feitas por rotulos (labels) nos pinos.
import uuid, sys
from libtools import flat_symbol, pins, bbox
import re
def default_fp(lib, sym):
    m = re.search(r'\(property "Footprint" "([^"]*)"', flat_symbol(lib, sym))
    return m.group(1) if m else ''

ROOT = str(uuid.uuid4())
U = lambda: str(uuid.uuid4())
FP = {
 'R0603': 'Resistor_SMD:R_0603_1608Metric', 'R2512': 'Resistor_SMD:R_2512_6332Metric',
 'R1206': 'Resistor_SMD:R_1206_3216Metric',
 'C0603': 'Capacitor_SMD:C_0603_1608Metric', 'C0805': 'Capacitor_SMD:C_0805_2012Metric',
 'C1210': 'Capacitor_SMD:C_1210_3225Metric', 'CPOL': 'Capacitor_SMD:CP_Elec_10x10.5',
 'CPOLY': 'Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D',
 'PPAK': 'Package_SO:PowerPAK_SO-8_Single', 'TDSON': 'Package_TO_SOT_SMD:TDSON-8-1',
 'SOT23': 'Package_TO_SOT_SMD:SOT-23', 'SOD123': 'Diode_SMD:D_SOD-123',
 'SMB': 'Diode_SMD:D_SMB', 'LED': 'LED_SMD:LED_0805_2012Metric',
 'L10': 'Inductor_SMD:L_Coilcraft_XAL1010-XXX', 'L7': 'Inductor_SMD:L_Coilcraft_XAL7070-XXX',
 'TO220': 'Package_TO_SOT_THT:TO-220-3_Vertical',
 'FUSE': 'Fuse:Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal',
 'MF4': 'Connector_Molex:Molex_Mini-Fit_Jr_5566-04A_2x02_P4.20mm_Vertical',
 'MF6': 'Connector_Molex:Molex_Mini-Fit_Jr_5566-06A_2x03_P4.20mm_Vertical',
 'MF8': 'Connector_Molex:Molex_Mini-Fit_Jr_5566-08A_2x04_P4.20mm_Vertical',
 'H2': 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
 'H6': 'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',
 'TP': 'TestPoint:TestPoint_Pad_D2.0mm', 'SW': 'Button_Switch_SMD:SW_SPST_TL3342',
 'MH': 'MountingHole:MountingHole_3.7mm_Pad', 'MHN': 'MountingHole:MountingHole_3.7mm',
}

parts = []   # dict(ref, lib, sym, value, fp, units:{unit:{pin:net}}, block, dnp)
def P(ref, lib, sym, value, fp, nets, block, dnp=False, unit=1, extra=None):
    """nets: dict pin_number -> net (None = no connect)"""
    parts.append(dict(ref=ref, lib=lib, sym=sym, value=value, fp=FP.get(fp, fp), nets=nets,
                      block=block, dnp=dnp, unit=unit, extra=extra or {}))
def R(ref, a, b, val, block, fp='R0603', dnp=False): P(ref, 'Device', 'R', val, fp, {'1': a, '2': b}, block, dnp)
def C(ref, a, b, val, block, fp='C0603', dnp=False): P(ref, 'Device', 'C', val, fp, {'1': a, '2': b}, block, dnp)
def CP(ref, pos, neg, val, block, fp='CPOL'): P(ref, 'Device', 'C_Polarized', val, fp, {'1': pos, '2': neg}, block)
def NM(ref, g, d, s, val, block, fp='', sym='CSD18563Q5A'): P(ref, 'Transistor_FET', sym, val, '', {'1': s, '2': s, '3': s, '4': g, '5': d}, block)
def AO(ref, g, d, s, block): P(ref, 'Transistor_FET', 'AO3400A', 'AO3400A', 'SOT23', {'1': g, '2': s, '3': d}, block)
def DS(ref, k, a, val, block, fp='SOT23'): P(ref, 'Diode', 'BAT54W', 'BAT54 (SOT-23: 1=A, 3=K)', 'SOT23', {'1': a, '2': None, '3': k}, block)
def LEDp(ref, k, a, val, block): P(ref, 'Device', 'LED', val, 'LED', {'1': k, '2': a}, block)
def TP(ref, net, block): P(ref, 'Connector', 'TestPoint', net, 'TP', {'1': net}, block)
def FLAG(ref, net, block): P(ref, 'power', 'PWR_FLAG', 'PWR_FLAG', '', {'1': net}, block)

# ---------------- A: entrada, desconexao, auxiliar ----------------
b = 'A  Entrada 24 V: fusivel, TVS, desconexao LTC4365 (UV 20,1 V / OV 28,1 V), auxiliar 5 V'
P('J1', 'Connector_Generic', 'Conn_02x02_Odd_Even', 'Entrada 24V (Mini-Fit 2x2)', 'MF4',
  {'1': 'VIN24', '2': 'VIN24', '3': 'GND', '4': 'GND'}, b)
P('F1', 'Device', 'Fuse', '10A rapido 5x20 (Littelfuse 0154010.DR ou equiv.)', 'FUSE', {'1': 'VIN24', '2': 'VIN_F'}, b)
P('D1', 'Device', 'D_TVS', 'SMBJ33CA', 'SMB', {'1': 'VIN_F', '2': 'GND'}, b)
C('C1', 'VIN_F', 'GND', '1uF 50V', b, 'C1210')
P('U1', 'Power_Management', 'LTC4365DDB', 'LTC4365DDB', '',
  {'1': 'GND', '2': 'OV_SNS', '3': 'UV_SNS', '4': 'VIN_F', '5': 'GATE_IN', '6': 'VBUS', '7': 'IN_FAULT_N',
   '8': 'SHDN_N', '9': 'GND'}, b)
R('R1', 'VIN_F', 'UV_SNS', '3.92M 1%', b)
R('R2', 'UV_SNS', 'OV_SNS', '28.7k 1%', b)
R('R3', 'OV_SNS', 'GND', '71.5k 1%', b)
NM('Q1', 'GATE_IN', 'VIN_F', 'SRC_IN', 'BSC014N06NS (60V, 1.4mR, TDSON-8)', b, sym='BSC028N06LS3')
NM('Q2', 'GATE_IN', 'VBUS', 'SRC_IN', 'BSC014N06NS (60V, 1.4mR, TDSON-8)', b, sym='BSC028N06LS3')
R('R4', 'IN_FAULT_N', 'AUX5', '100k', b)
R('R5', 'SHDN_N', 'AUX5', '100k', b)
CP('C2', 'VBUS', 'GND', '100uF 50V', b)
C('C3', 'VBUS', 'GND', '10uF 50V', b, 'C1210')
P('U2', 'Regulator_Linear', 'LM2936-5.0', 'LM2936MP-5.0', 'Package_TO_SOT_SMD:SOT-223-3_TabPin2', {'1': 'VIN_F', '2': 'GND', '3': 'AUX5'}, b)
C('C4', 'VIN_F', 'GND', '100nF 50V', b)
P('C5', 'Device', 'C_Polarized', '10uF 16V tantalo (ESR 0,3-8 ohm, exigido pelo LM2936)', 'Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B', {'1': 'AUX5', '2': 'GND'}, b)
FLAG('#FLG01', 'VIN24', b); FLAG('#FLG02', 'VIN_F', b); FLAG('#FLG03', 'VBUS', b); FLAG('#FLG04', 'GND', b)

# ---------------- B: 3,3 V / 10 A (LM3150, valores do EVM TI SNVA371, 250 kHz) ----------------
def lm3150(blk, u, n, suffix, out, ron, rfb2, rfb1, L, Lfp, cout, cff, refs):
    r = iter(refs)
    nx = lambda: next(r)
    sw, hg, lg, bst, vcc, fb, ss, rn, il, en = (f'{k}_{suffix}' for k in
                                                ('SW', 'HG', 'LG', 'BST', 'VCC', 'FB', 'SS', 'RON', 'ILIM', 'EN'))
    P(u, 'Regulator_Switching', 'LM3150MH', 'LM3150MH', '',
      {'1': vcc, '2': 'VBUS', '3': en, '4': fb, '5': 'GND', '6': ss, '7': rn, '8': il, '9': 'GND',
       '10': sw, '11': hg, '12': bst, '13': lg, '14': 'GND', '15': 'GND'}, blk)
    NM(nx(), hg, 'VBUS', sw, 'CSD18563Q5A (60V)', blk)
    NM(nx(), lg, sw, 'GND', 'CSD18563Q5A (60V)', blk)
    P(nx(), 'Device', 'L', L, Lfp, {'1': sw, '2': out}, blk)
    C(nx(), bst, sw, '470nF', blk)
    C(nx(), vcc, 'GND', '4.7uF 16V', blk, 'C0805')
    C(nx(), 'VBUS', 'GND', '100nF 50V', blk)
    C(nx(), 'VBUS', 'GND', '10uF 50V', blk, 'C1210')
    C(nx(), 'VBUS', 'GND', '10uF 50V', blk, 'C1210')
    C(nx(), en, 'GND', '1nF', blk)
    C(nx(), ss, 'GND', '150nF', blk)
    R(nx(), 'VBUS', rn, ron, blk)
    R(nx(), il, sw, '1.40k 1%', blk)
    R(nx(), fb, 'GND', rfb1, blk)
    R(nx(), f'FBT_{suffix}', fb, rfb2, blk)
    C(nx(), f'FBT_{suffix}', fb, cff, blk)
    P(nx(), 'Device', 'C_Polarized', cout, 'CPOLY', {'1': out, '2': 'GND'}, blk)
    P(nx(), 'Device', 'C_Polarized', cout, 'CPOLY', {'1': out, '2': 'GND'}, blk)
    return f'FBT_{suffix}'

b = 'B  3,3 V / 10 A  LM3150 (EVM TI SNVA371, 250 kHz): Vout = 0,6 x (1 + 22,6k/4,99k) = 3,317 V'
fbt = lm3150(b, 'U3', 3, 'A', 'V3V3', '115k 1%', '22.6k 1%', '4.99k 1%', '3.3uH Isat 27A (Coilcraft XAL1010-332MED)', 'L10',
             '220uF 6.3V polimero (Panasonic 6TPE220MI)', '150pF C0G', [f'{p}{i}' for p, i in zip(['Q', 'Q', 'L', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'R', 'R', 'R', 'R', 'C', 'C', 'C'],
                                                                     [10, 11, 1, 10, 11, 12, 13, 14, 15, 16, 10, 11, 12, 13, 17, 18, 19])])
R('R14', 'V3V3', fbt, '0R', b)
FLAG('#FLG05', 'V3V3', b)
P('C101', 'Device', 'C_Polarized', '220uF 6.3V polimero (Panasonic 6TPE220MI)', 'CPOLY', {'1': 'V3V3', '2': 'GND'}, b)
CP('C102', 'VBUS', 'GND', '100uF 50V (amortecimento)', b)

# ---------------- C: 5,3 V / 10 A ----------------
b = 'C  5,3 V / 10 A  LM3150 250 kHz: Vout = 0,6 x (1 + 33,2k/4,27k) = 5,265 V; sensor remoto opcional (J7)'
fbt = lm3150(b, 'U4', 4, 'B', 'V5V3', '191k 1%', '33.2k 0.1%', '4.27k 0.1%', '4.7uH (Coilcraft XAL1010-472)', 'L10',
             '220uF 10V tantalo polimero (KEMET T520D227M010ATE018)', '270pF C0G', [f'{p}{i}' for p, i in zip(['Q', 'Q', 'L', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'R', 'R', 'R', 'R', 'C', 'C', 'C'],
                                                                     [20, 21, 2, 20, 21, 22, 23, 24, 25, 26, 20, 21, 22, 23, 27, 28, 29])])
R('R24', 'V5V3', fbt, '0R (local)', b)
P('J7', 'Connector_Generic', 'Conn_01x02', 'Sensor remoto 5,3 V (opcional)', 'H2', {'1': 'SNS_P', '2': 'SNS_N'}, b)
R('R25', 'SNS_P', fbt, '0R DNP (remoto)', b, dnp=True)
R('R26', 'SNS_N', 'GND', '0R DNP', b, dnp=True)
FLAG('#FLG06', 'V5V3', b)
P('C103', 'Device', 'C_Polarized', '220uF 10V tantalo polimero (KEMET T520D227M010ATE018)', 'CPOLY', {'1': 'V5V3', '2': 'GND'}, b)
CP('C104', 'VBUS', 'GND', '100uF 50V (amortecimento)', b)

# ---------------- D: 12 V ----------------
b = 'D  12 V / 2 A  LMR33630ADDA (400 kHz): Vout = 1,0 x (1 + 102k/8,87k) = 12,50 V'
P('U5', 'Regulator_Switching', 'LMR33630ADDA', 'LMR33630ADDA', '',
  {'1': 'GND', '2': 'VBUS', '3': 'EN_12', '4': 'PG_12', '5': 'FB_12', '6': 'VCC_12', '7': 'BOOT_12', '8': 'SW_12', '9': 'GND'}, b)
P('L3', 'Device', 'L', '15uH 3A (XAL7070-153)', 'L7', {'1': 'SW_12', '2': 'V12'}, b)
C('C30', 'BOOT_12', 'SW_12', '100nF', b)
C('C31', 'VCC_12', 'GND', '1uF', b)
C('C32', 'VBUS', 'GND', '10uF 50V', b, 'C1210')
C('C33', 'VBUS', 'GND', '10uF 50V', b, 'C1210')
C('C34', 'VBUS', 'GND', '220nF 50V', b)
C('C35', 'V12', 'GND', '22uF 25V', b, 'C1210')
C('C36', 'V12', 'GND', '22uF 25V', b, 'C1210')
C('C37', 'V12', 'GND', '22uF 25V', b, 'C1210')
R('R30', 'V12', 'FB_12', '102k 1%', b)
R('R31', 'FB_12', 'GND', '8.87k 1%', b)
R('R32', 'VBUS', 'EN_12', '100k', b)
R('R33', 'EN_12', 'GND', '10k', b)
R('R34', 'PG_12', 'AUX5', '100k', b)
FLAG('#FLG07', 'V12', b)

# ---------------- E: 24 V protegido ----------------
b = 'E  24 V protegido  LM5060 + MOSFET: trava se VDS > 16uA x 3,09k = 49 mV (~5 A com 10 mR); so liga com PG_ALL'
P('U6', 'Power_Management', 'LM5060', 'LM5060MM', '',
  {'1': 'SNS_24', '2': 'VBUS', '3': 'OVP_24', '4': 'UVLO_24', '5': 'PG_ALL', '6': 'GND', '7': 'TMR_24',
   '8': 'PGD24_N', '9': 'V24', '10': 'GATE24R'}, b)
NM('Q30', 'GATE_24', 'VBUS', 'V24', 'BSC100N06LS3 G (60V, 10mR, TDSON-8)', b, sym='BSC028N06LS3')
R('R40', 'VBUS', 'SNS_24', '3.09k 1%', b)
R('R41', 'GATE24R', 'GATE_24', '100R', b)
C('C40', 'GATE24R', 'GND', '10nF 50V', b)
C('C41', 'TMR_24', 'GND', '100nF (ajustar)', b)
R('R42', 'VBUS', 'OVP_24', '130k 1%', b)
R('R43', 'OVP_24', 'GND', '10k 1%', b)
R('R44', 'VBUS', 'UVLO_24', '115k 1%', b)
R('R45', 'UVLO_24', 'GND', '10k 1%', b)
R('R46', 'PGD24_N', 'AUX5', '100k', b)
C('C42', 'V24', 'GND', '10uF 50V', b, 'C1210')
FLAG('#FLG08', 'V24', b)

# ---------------- F: referencia, power-good, sobretensao ----------------
b = 'F  Ref. 2,048 V + comparadores: PG 3,3/5,3 V; sobretensao 3,3 V (3,51 V lento / 3,62 V crowbar), 5,3 V (5,65 V), 12 V (13,3 V), 24 V (26,0 V)'
P('U10', 'Reference_Voltage', 'LM4040DBZ-2.0', 'LM4040AIM3-2.0 (0,1%)', '', {'1': 'VREF', '2': 'GND'}, b)
R('R50', 'AUX5', 'VREF', '4.7k', b)
C('C50', 'VREF', 'GND', '100nF', b)
def comp(ref, rin, net_pos, rtop, rbot, out, rdiv, blk, invert=False):
    # divisor: rail -> rtop -> node -> rbot -> GND; comparador push-pull, saida alta quando node > VREF
    node = f'DIV_{ref}'
    R(rdiv[0], rin, node, rtop, blk)
    R(rdiv[1], node, 'GND', rbot, blk)
    P(ref, 'Comparator', 'TLV7031DBV', 'TLV7031DBV', '',
      {'1': out, '2': 'GND', '3': node, '4': 'VREF', '5': 'AUX5'}, blk)
comp('U11', 'V3V3', None, '5.11k 0.1%', '10k 0.1%', 'PG_3V3', ('R51', 'R52'), b)
comp('U12', 'V5V3', None, '14.0k 0.1%', '10k 0.1%', 'PG_5V3', ('R53', 'R54'), b)
DS('D10', 'PG_3V3', 'PG_ALL', 'BAT54', b, 'SOT23')
DS('D11', 'PG_5V3', 'PG_ALL', 'BAT54', b, 'SOT23')
R('R55', 'PG_ALL', 'AUX5', '10k', b)
comp('U13', 'V3V3', None, '7.15k 0.1%', '10k 0.1%', 'OV_3V3', ('R56', 'R57'), b)
comp('U14', 'V3V3', None, '7.68k 0.1%', '10k 0.1%', 'CB_3V3', ('R58', 'R59'), b)
comp('U15', 'V5V3', None, '17.6k 0.1%', '10k 0.1%', 'CB_5V3', ('R60', 'R61'), b)
comp('U16', 'V12', None, '54.9k 0.1%', '10k 0.1%', 'OV_12', ('R62', 'R63'), b)
comp('U17', 'V24', None, '117k 0.1%', '10k 0.1%', 'OV_24', ('R64', 'R65'), b)
for i, n in enumerate(['OV_3V3', 'CB_3V3', 'CB_5V3', 'OV_12', 'OV_24']):
    DS(f'D{12+i}', 'FAULT', n, 'BAT54', b, 'SOT23')
for i in range(11, 18):
    C(f'C{40+i}', 'AUX5', 'GND', '100nF', b)

# ---------------- G: crowbars ----------------
b = 'G  Crowbars: SCR dispara a 3,62 V (3,3 V) e 5,65 V (5,3 V); a trava corta a entrada'
P('SCR1', 'Triac_Thyristor', 'TIC106', 'TIC106D', 'TO220', {'1': 'GND', '2': 'V3V3', '3': 'G_SCR1'}, b)
R('R70', 'CB_3V3', 'G_SCR1', '1k', b)
R('R71', 'G_SCR1', 'GND', '1k', b)
P('SCR2', 'Triac_Thyristor', 'TIC106', 'TIC106D', 'TO220', {'1': 'GND', '2': 'V5V3', '3': 'G_SCR2'}, b)
R('R72', 'CB_5V3', 'G_SCR2', '1k', b)
R('R73', 'G_SCR2', 'GND', '1k', b)

# ---------------- H: trava, reinicio, descarga ----------------
b = 'H  Trava de defeito (4013): liga so pelo RESTART ou desligando; atraso minimo ~1,9 s (TPS3808, CT 330 nF)'
P('U20', '4xxx', '4013', 'CD4013BM', 'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',
  {'1': 'LATCH_Q', '2': None, '3': 'GND', '4': 'RST_LATCH', '5': 'GND', '6': 'FAULT'}, b, unit=1)
P('U20', '4xxx', '4013', 'CD4013BM', 'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',
  {'8': 'GND', '9': 'GND', '10': 'GND', '11': 'GND', '12': None, '13': None}, b, unit=2)
P('U20', '4xxx', '4013', 'CD4013BM', 'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',
  {'14': 'AUX5', '7': 'GND'}, b, unit=3)
C('C60', 'AUX5', 'GND', '100nF', b)
R('R80', 'FAULT', 'GND', '100k', b)
C('C61', 'FAULT', 'GND', '1nF', b)
P('U21', 'Power_Supervisor', 'TPS3808DBV', 'TPS3808G01DBV (ajustavel)', '',
  {'1': 'POR_N', '2': 'GND', '3': 'RESTART_N', '4': 'CT', '5': 'POR_SNS', '6': 'AUX5'}, b)
R('R122', 'AUX5', 'POR_SNS', '100k 1%', b)
R('R123', 'POR_SNS', 'GND', '10k 1%', b)
C('C62', 'CT', 'GND', '330nF', b)
R('R81', 'POR_N', 'AUX5', '10k', b)
P('SW1', 'Switch', 'SW_Push', 'RESTART', 'SW', {'1': 'RESTART_N', '2': 'GND'}, b)
AO('Q40', 'POR_N', 'RST_LATCH', 'GND', b)
R('R82', 'RST_LATCH', 'AUX5', '10k', b)
AO('Q46', 'RST_LATCH', 'SHDN_N', 'GND', b)
DS('D22', 'OVF', 'LATCH_Q', 'BAT54', b)
R('R121', 'OVF', 'OV_SNS', '10k', b)
AO('Q47', 'LATCH_Q', 'EN_A', 'GND', b)
AO('Q48', 'LATCH_Q', 'EN_B', 'GND', b)
AO('Q49', 'LATCH_Q', 'EN_12', 'GND', b)
AO('Q41', 'LATCH_Q', 'SHDN_N', 'GND', b)
R('R83', 'LATCH_Q', 'LED_FLT', '2.2k', b)
LEDp('D21', 'GND', 'LED_FLT', 'Vermelho DEFEITO', b)
for i, (rail, rv) in enumerate([('V3V3', '4.7R 1W'), ('V5V3', '4.7R 1W'), ('V12', '33R 1W'), ('V24', '220R 1W')]):
    if rail == 'V24':
        P('Q45', 'Transistor_FET', '2N7002', '2N7002 (60V)', '', {'1': 'LATCH_Q', '2': 'GND', '3': 'DIS_V24'}, b)
    else:
        AO(f'Q{42+i}', 'LATCH_Q', f'DIS_{rail}', 'GND', b)
    R(f'R{84+i}', rail, f'DIS_{rail}', rv, b, 'R2512')

# ---------------- I: saidas, LEDs, monitoracao, mecanica ----------------
b = 'I  Saidas Mini-Fit (pinagem PROVISORIA ate medir o chicote), LEDs, monitoracao J6, pontos de teste, furos'
P('J2', 'Connector_Generic', 'Conn_02x04_Odd_Even', 'SUC / J18 (2x4) PROVISORIO', 'MF8',
  {'1': 'V3V3', '2': 'V3V3', '3': 'V5V3', '4': 'V5V3', '5': 'V12', '6': 'GND', '7': 'GND', '8': 'GND'}, b)
P('J3', 'Connector_Generic', 'Conn_02x03_Odd_Even', 'Lampada/motor LMx J10 (2x3) PROVISORIO', 'MF6',
  {'1': 'V5V3', '2': 'V12', '3': 'V24', '4': 'GND', '5': 'GND', '6': 'GND'}, b)
P('J4', 'Connector_Generic', 'Conn_02x02_Odd_Even', 'Interface FireWire (2x2) PROVISORIO', 'MF4',
  {'1': 'V3V3', '2': 'V5V3', '3': 'GND', '4': 'GND'}, b)
P('J5', 'Connector_Generic', 'Conn_02x02_Odd_Even', 'Reserva (2x2)', 'MF4',
  {'1': 'V12', '2': 'V5V3', '3': 'GND', '4': 'GND'}, b)
for i, (rail, rv) in enumerate([('V3V3', '1k'), ('V5V3', '2.2k'), ('V12', '6.8k'), ('V24', '15k')]):
    R(f'R{90+i}', rail, f'LED_{rail}', rv, b)
    LEDp(f'D{30+i}', 'GND', f'LED_{rail}', f'Verde {rail}', b)
mon = [('V3V3', '10k', '10k'), ('V5V3', '22k', '10k'), ('V12', '69.8k', '10k'), ('V24', '150k', '10k')]
for i, (rail, rt, rb) in enumerate(mon):
    R(f'R{100+3*i}', rail, f'MD_{rail}', rt + ' 0.1%', b)
    R(f'R{101+3*i}', f'MD_{rail}', 'GND', rb + ' 0.1%', b)
    R(f'R{102+3*i}', f'MD_{rail}', f'MON_{rail}', '1k', b)
    P(f'D{40+i}', 'Diode', 'BZX84Cxx', 'BZX84C2V4', '', {'1': 'GND', '2': None, '3': f'MON_{rail}'}, b)
P('J6', 'Connector_Generic', 'Conn_01x06', 'Monitoracao /2 /3,2 /8 /16', 'H6',
  {'1': 'MON_V3V3', '2': 'MON_V5V3', '3': 'MON_V12', '4': 'MON_V24', '5': 'GND', '6': 'GND'}, b)
for i, n in enumerate(['V3V3', 'V5V3', 'V12', 'V24', 'VBUS', 'AUX5', 'VREF', 'GND', 'GND', 'FAULT']):
    TP(f'TP{i+1}', n, b)
P('H1', 'Mechanical', 'MountingHole_Pad', 'Furo M1 3,96 mm (chassi)', 'MH', {'1': 'CHASSIS'}, b)
for i in range(2, 5):
    P(f'H{i}', 'Mechanical', 'MountingHole', 'Furo 3,96 mm', 'MHN', {}, b)
R('R120', 'CHASSIS', 'GND', '0R DNP', b, dnp=True)
C('C120', 'CHASSIS', 'GND', '10nF 1kV DNP', b, dnp=True)
FLAG('#FLG09', 'CHASSIS', b)


# ======================= escrita: folha raiz + uma folha A3 por bloco =======================
import os
blocks = []
for p in parts:
    if p['block'] not in blocks: blocks.append(p['block'])
PW, PH = 420, 297
sheet_uuid = {bl: U() for bl in blocks}
files = {bl: f'psu-v2-{bl[0]}.kicad_sch' for bl in blocks}

def default_fp2(p): return p['fp'] or default_fp(p['lib'], p['sym'])

def write_block(bl, page):
    bparts = [p for p in parts if p['block'] == bl]
    libs = {}
    out, labels, noconn = [], [], []
    cx, cy, rh = 0, 0, 0
    X0, Y0, XMAX = 20, 30, PW - 25
    for p in bparts:
        libs[f"{p['lib']}:{p['sym']}"] = (p['lib'], p['sym'])
        x0, x1, y0, y1 = bbox(p['lib'], p['sym'])
        w = max(22, (x1 - x0) + 40); h = max(22, (y1 - y0) + 16)
        if X0 + cx + w > XMAX:
            cx = 0; cy += rh; rh = 0
        sx = round((X0 + cx - x0 + 18) / 1.27) * 1.27
        sy = round((Y0 + cy + y1 + 8) / 1.27) * 1.27
        cx += w; rh = max(rh, h)
        allp = pins(p['lib'], p['sym'])
        upins = [q for q in allp if q['unit'] == p['unit'] or (q['unit'] == 0 and p['unit'] == 1)]
        is_power = p['lib'] == 'power'
        ref = p['ref']
        props = [('Reference', ref, sx + 2, sy - 4, False), ('Value', p['value'], sx + 2, sy + 4, False),
                 ('Footprint', default_fp2(p), sx, sy, True), ('Datasheet', '~', sx, sy, True)]
        pr = ''
        for k, v, x, y, hide in props:
            v = v.replace('"', "'")
            pr += f'    (property "{k}" "{v}" (at {x:.2f} {y:.2f} 0)\n      (effects (font (size 1.27 1.27)) (justify left){" hide" if hide else ""})\n    )\n'
        pinlines = ''.join(f'    (pin "{q["num"]}" (uuid {U()}))\n' for q in upins)
        out.append(f'  (symbol (lib_id "{p["lib"]}:{p["sym"]}") (at {sx:.2f} {sy:.2f} 0) (unit {p["unit"]})\n'
                   f'    (in_bom {"no" if is_power else "yes"}) (on_board {"no" if is_power else "yes"}) (dnp {"yes" if p["dnp"] else "no"})\n'
                   f'    (uuid {U()})\n{pr}{pinlines}'
                   f'    (instances\n      (project "psu-v2"\n        (path "/{ROOT}/{sheet_uuid[bl]}"\n          (reference "{ref}") (unit {p["unit"]})\n        )\n      )\n    )\n  )')
        seen = set()
        for q in upins:
            if q['num'] in seen: continue
            seen.add(q['num'])
            px, py = sx + q['x'], sy - q['y']
            if q['num'] not in p['nets']:
                print('AVISO pino sem rede:', ref, q['num'], q['name'], file=sys.stderr); net = None
            else:
                net = p['nets'][q['num']]
            if net is None:
                noconn.append(f'  (no_connect (at {px:.2f} {py:.2f}) (uuid {U()}))'); continue
            ang = {0: 180, 180: 0, 90: 270, 270: 90}.get(int(q['ang']), 0)
            just = 'right' if ang in (180, 270) else 'left'
            labels.append(f'  (global_label "{net}" (shape passive) (at {px:.2f} {py:.2f} {ang}) (fields_autoplaced)\n'
                          f'    (effects (font (size 1.0 1.0)) (justify {just}))\n    (uuid {U()})\n'
                          f'    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {px:.2f} {py:.2f} 0)\n      (effects (font (size 1.0 1.0)) hide)\n    )\n  )')
    libsyms = '\n'.join(flat_symbol(l, s) for l, s in libs.values())
    title = bl.split('  ', 1)
    doc = f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid {U()})
  (paper "A3")
  (title_block
    (title "psu-v2 - {title[0].strip()}: {title[1].strip() if len(title) > 1 else ''}")
    (date "2026-12-05") (rev "v1 rascunho") (company "CAMP - Casa da Arquitetura Moderna Paulista")
    (comment 1 "NAO FABRICAR: pinagem dos conectores provisoria; valores a conferir contra datasheets")
  )
  (lib_symbols
{libsyms}
  )
  (text "{bl}" (at 20 22 0)
    (effects (font (size 2.2 2.2) bold) (justify left bottom))
    (uuid {U()})
  )
{chr(10).join(out)}
{chr(10).join(labels)}
{chr(10).join(noconn)}
)
"""
    open(files[bl], 'w').write(doc)
    return len(bparts)

n = 0
for i, bl in enumerate(blocks):
    n += write_block(bl, i + 2)
sheets = []
for i, bl in enumerate(blocks):
    x = 25 + (i % 3) * 130; y = 40 + (i // 3) * 75
    name = bl.split('  ')[0].strip() + ' ' + bl.split('  ', 1)[1][:40].split(':')[0].strip() if '  ' in bl else bl
    sheets.append(f"""  (sheet (at {x} {y}) (size 110 50) (fields_autoplaced)
    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))
    (uuid {sheet_uuid[bl]})
    (property "Sheetname" "{name.replace('"', "'")}" (at {x} {y - 0.7} 0)
      (effects (font (size 1.6 1.6)) (justify left bottom))
    )
    (property "Sheetfile" "{files[bl]}" (at {x} {y + 50.6} 0)
      (effects (font (size 1.27 1.27)) (justify left top))
    )
    (instances
      (project "psu-v2"
        (path "/{ROOT}" (page "{i + 2}"))
      )
    )
  )""")
root = f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "A3")
  (title_block
    (title "Contex GB67M / HP Designjet 815mfp - Fonte psu-v2 (substituta da Mean Well PPQ-1003D)")
    (date "2026-12-05") (rev "v1 rascunho") (company "CAMP - Casa da Arquitetura Moderna Paulista")
    (comment 1 "Gerado por script (tools/kicad-psu-v2/gen.py) a partir do plano do Flux e de design/psu-v2/12-decisoes.md")
    (comment 2 "NAO FABRICAR: pinagem dos conectores provisoria; valores a conferir contra datasheets")
  )
  (lib_symbols
  )
  (text "Barramento 24 V (Mean Well HRP-150-24) -> fusivel + TVS -> desconexao LTC4365 -> VBUS -> 3,3 V (LM3150), 5,3 V (LM3150), 12 V (LMR33630), 24 V protegido (LM5060).\\nComparadores com referencia de 2,048 V travam a entrada (4013) em sobretensao; crowbars SCR no 3,3 V e 5,3 V; RESTART com atraso minimo ~1,9 s." (at 25 25 0)
    (effects (font (size 2 2)) (justify left bottom))
    (uuid {U()})
  )
{chr(10).join(sheets)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
"""
for f in os.listdir('.'):
    if f.startswith('psu-v2') and f.endswith('.kicad_sch') and f not in files.values() and f != 'psu-v2.kicad_sch':
        os.remove(f)
open('psu-v2.kicad_sch', 'w').write(root)
open('psu-v2.kicad_pro', 'w').write('{"meta": {"filename": "psu-v2.kicad_pro", "version": 1}}')
print('partes', len([p for p in parts if p['lib'] != 'power']), 'folhas', len(blocks))

# ---- lista de materiais (CSV) ----
import csv, collections
groups = collections.OrderedDict()
for p in parts:
    if p['lib'] == 'power' or p['unit'] != 1: continue
    fpv = default_fp2(p)
    key = (p['value'], p['sym'], fpv, p['dnp'])
    groups.setdefault(key, []).append(p['ref'])
with open('psu-v2-bom.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Qtd', 'Referencias', 'Valor', 'Simbolo', 'Footprint', 'DNP'])
    for (val, sym, fpv, dnp), refs in groups.items():
        w.writerow([len(refs), ' '.join(refs), val, sym, fpv, 'sim' if dnp else ''])
print('linhas BOM', len(groups))

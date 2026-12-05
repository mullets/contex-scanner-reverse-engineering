RANGES=[(0x20000,0x23000,'err (console/printf/erro/SIO)'),(0x23000,0x29600,'(kernel/OS e utilitarios)'),
(0x29600,0x2A000,'pkb (teclado)'),(0x2A000,0x2AC00,'OS API (mbox/task/delay)'),(0x2AC00,0x33400,'psp (SCSI/comandos do scanner)'),
(0x33400,0x34B00,'pss (supervisor de estado)'),(0x34B00,0x36300,'pio (E/S de original)'),(0x36300,0x37300,'(?)'),
(0x37300,0x3DD00,'mml (parametros/perfis/calibracao)'),(0x3DD00,0x3FC00,'drf (enlace serie LM via SIO0)'),
(0x3FC00,0x42300,'dfs (flash/PMB/perfis)'),(0x42300,0x43200,'ini (boot/reboot)'),(0x43200,0x44300,'dst (estatisticas/SafeRam)'),
(0x44300,0x45400,'hsu (hardware: portas/FPGA/LM init)'),(0x45400,0x46300,'pbl (mailbox central/excecoes) + SIO init'),
(0x46300,0x4F900,'console (handlers de comando)'),(0x50000,0x50E00,'ppw (power timer)'),(0x50E00,0x52C00,'(i2c/guia/ppw aux)'),
(0x52C00,0x53400,'psn (sensores papel)'),(0x53400,0x54800,'sns/pos/mrs (sensores, posicao, sense)'),
(0x54800,0x55200,'sci (placa IM/SCSI init)'),(0x55200,0x57800,'pts (motor/lampada/ACS)'),(0x57800,0x59300,'pop (movimento do papel)'),
(0x59300,0x5A400,'das (driver de motor de passo)'),(0x5A400,0x5B700,'pto/pad (ajuste/calibracao)'),
(0x5B700,0x5DC00,'smart card / scanner type'),(0x5DC00,0x5E000,'flash id/leitura'),(0x5E000,0x61200,'hts (testes de SU/FPGA)'),
(0x61200,0x68000,'hts (testes de RAM: AMP/LINE/CNTL/LIN/GAMMA/INDEX)'),(0x68000,0x6E000,'(imagem/pixel path)'),
(0x6E000,0x70000,'hts (test pattern)'),(0x70000,0x72000,'hpc (PIC/guia)'),(0x72000,0x76000,'pcd (captura/double buffer)'),
(0x76000,0x78100,'(osc/hq/SD RAM)'),(0x78100,0xA8000,'ccd/dcd (correcao de camera, AMP, light profile)'),
(0xA8000,0xAB000,'camera board (cam param/cam reset/stitch)'),(0xAB000,0xB4000,'IM: pus/psi/pfi/dus/dfi (USB/SCSI/1394)'),
(0xB4000,0xB7700,'IM: sci/isi/ifi/prg/hsp (chips)')]
def modname(a):
    for lo,hi,n in RANGES:
        if lo<=a<hi: return n
    return '?'

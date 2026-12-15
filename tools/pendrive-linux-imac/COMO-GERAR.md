# Como o BOOTIA32.EFI foi gerado (15/dez/2026)
Ubuntu 24.04, pacotes oficiais grub-efi-ia32-bin + grub-common:
```
grub-mkstandalone -O i386-efi --modules="part_gpt part_msdos fat search search_fs_file all_video efi_gop efi_uga video_fb gfxterm font linux normal configfile echo test" -o EFI/BOOT/BOOTIA32.EFI "boot/grub/grub.cfg=grub-embed.cfg" "boot/grub/fonts/unicode.pf2=/usr/share/grub/unicode.pf2"
```
Motivo: o iMac5,1 tem EFI de 32 bits e o Debian live 13.8 só traz bootx64.efi; o modo BIOS do Mac não dá boot por USB. O binário não fica no git (gera de novo com o comando acima).

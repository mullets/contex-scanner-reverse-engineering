# Backups (private) / Backups (privados)

**EN.** Put scanner parameter backups here (`backup.pmb`, SafeRam dumps, calibration files, console logs that show the serial number). Everything in this folder except this README is ignored by git on purpose: it identifies one machine and holds its factory calibration, which cannot be recreated if lost. Keep **two copies on two devices** and record their SHA-256 in `checksums/SHA256SUMS-backups.txt` (that list is safe to commit).

**PT.** Coloque aqui os backups de parâmetros (`backup.pmb`, dumps da SafeRam, arquivos de calibração, logs do console que mostrem o número de série). Tudo nesta pasta, exceto este README, é ignorado pelo git de propósito: identifica uma máquina e guarda a calibração de fábrica, que não se recria. Mantenha **duas cópias em dois dispositivos** e registre o SHA-256 em `checksums/SHA256SUMS-backups.txt` (essa lista pode ir para o git).

Status: no backup of the 815mfp's flash or parameters has been taken yet; take one **before** any write, erase or calibration command. / Nenhum backup da flash ou dos parâmetros do 815mfp foi feito ainda; faça um **antes** de qualquer comando de escrita, apagar ou calibrar.

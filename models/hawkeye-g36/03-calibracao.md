# 03 – Calibração do Hawk-Eye G36 (HC68A)

## Folha de calibração

**23/12/2026:** [Full Calibration 6799D171 R09 LAB](calibracao/Full-Calibration/R09/) — reconstrução geométrica integral experimental; identificação V3 e IT8 derivados de evidências do SM 3185, sem validação nativa nova, física ou metrológica. Não usar no assistente.

- **FATO**: a folha do G36 é a **6799D171**, "SM Calibration Sheet, 42", packed". Tem áreas branca, preta e cinza e um alvo **AGFA IT8**.
  - Hess lista para Hawkeye G36 / Nova 36 e para G600 e HD3630/3650/4230/4250.
  - O cadastro militar NSN 7050-01-558-4539 liga a 6799D171 ao Hawk-Eye G36.
  - A Contexparts põe a 6799D171 na lista de descontinuados.
  - Referência de preço nos EUA: US$ 298 (Hess), US$ 425 (Amazon).
- **FATO** (registro do 815mfp, 16/dez): **a CAMP tem uma "folha do Hawk"**. Ela foi usada por engano no 815mfp e deu 75-317 e 55-508 lá (é de outro modelo). No G36 ela é a folha certa.
- **FATO** (notas do Scanner Maintenance): o programa precisa do **arquivo de referência .it8** da folha. A folha traz impresso o nome do arquivo. Sem ele, o SM pede para procurar ("Browse").
- **A fazer**: ler o nome do arquivo .it8 impresso na nossa folha e procurar esse arquivo (CD/pasta que veio com o scanner, PC antigo do Hawk).
- **FATO**: a folha do HD Ultra é outra ("HD Ultra only"). A 6799D171 não resolve o i3650.

## Procedimento (AKAD, para Hawk-Eye G36 / Chameleon G600 / Cougar G600)

1. Instalar o Scanner Maintenance (a tela da AKAD mostra a versão **2.3.2**).
2. Deixar o scanner ligado **mais de 1 hora** antes.
3. Rodar o assistente: alinhamento/costura, calibração básica, cinza e cor (sRGB). O G36 tem 1 câmera, então não há costura de verdade.
4. Folha com a face impressa **para baixo**, seta central no **zero** da régua.
5. Esperar até 1 hora (só a calibração básica leva até 30 min). A folha vai e volta várias vezes.

Fonte: https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf

- **FATO** (guia técnico): limpar o vidro, o fundo branco e os espelhos antes.
- **FATO** (guia técnico): o ganho e o offset da CBM são ajustados pelo Scanner Maintenance. Não há ajuste manual.
- **FATO** (guia FSH/TSG §2.5.2): no G36 **não existe ajuste do driver da lâmpada**. A LMF trabalha com o cartucho LCAA, que vem calibrado. (No 815mfp existe o P2 da LME; aqui não.)
- **Evitar** "Erase Parameter Blocks" com o SM 2.1.

## Alvos mecânicos (só se alguém mexer na câmera)

- Optical Adjustment Pattern **6879A107** e Focus Pattern **6779D216**.
- Lição do 815mfp: a posição vertical e a inclinação da câmera definem o nível do sinal. Mexer só com o Test 9 (perfil de luz) aberto ao vivo.

# 01 – Hardware do Hawk-Eye G36 (HC68A)

Fonte principal: guia técnico Contex **FSH/TSG/001** rev. 1.0 (10/07/2006), que cobre HA68A, HB68A e HC68A, lido no Scribd (não copiar o PDF para o repositório). Rótulos como no README.

## 1. Placas

| Placa | Função | Marcação | Rótulo |
|---|---|---|---|
| SUF | Controladora; flash com todos os parâmetros | SUFBdd | FATO |
| LMF | Driver da lâmpada e do motor; **gera o 3,3 V** | LMFAdd | FATO |
| CBM | Placa da câmera (CCD) | CBMAdd | FATO |
| IMG | Interface IEEE 1394 + USB 2.0 | IMGAdd | FATO |
| SKD | Painel (tem microcontrolador e regulador de 3,3 V próprios) | — | FATO |
| CRB | Leitor de smart card + chave DIP | CRBCdd | FATO |
| SMPS tipo 2 | Fonte, só no HC68A | sem código no guia | FATO |

- **FATO** (Graham, 13/nov): a controladora, a placa da lâmpada e a fonte ficam dentro de uma **caixa de lata com muitos parafusos e bordas cortantes**.
- **FATO** (guia): o HA68A e o HB68A usam controladora **SUC** (SUCL/SUCN), da mesma família da SUCF01 do 815mfp. Só o HC68A usa a SUF. O texto da SUF no guia é cópia do texto da SUC.
- **DEDUÇÃO**: a SUF é derivada da SUC. O que se aprendeu do reset e da partida no 815mfp pode valer aqui, mas não está provado.

## 2. Árvore de energia

```
Rede ──► SMPS tipo 2 ──TB2──► 5,3 V ─┬─► SUF (gera +5 = 5,1 V e passa 5V_CAM)
                               12,5 V ─┼─► SUF (12V_CAM) ─► CBM
                               24 V ───┴─► LMF (motor)
Rede ──► LMF (estágio próprio) ──────► 3,3 V ─► SUF ("+3") ─► APEX 1,8 V
```

- **FATO** (guia): o 3,3 V vem da **LMF**, passando pela SUF. O 5,3 V e o 12 V vêm da SMPS, também pela SUF.
- **DEDUÇÃO fraca**: um anúncio do eBay chama a LMFA de "Power Supply Board ... Kohsel Transformer". A LMF teria estágio próprio ligado à rede.
- **DEDUÇÃO** (relatório 49): o 3,3 V e o 5,3 V chegam à SUF por **fontes físicas diferentes**, sem sequência garantida. A ordem de subida é mais aleatória que no 815mfp. Bom suspeito para "só liga reconectando".

### Borne TB2 da SMPS tipo 2 (FATO, guia)

| Pino | Tensão | Tolerância |
|---|---|---|
| 1, 2 | +5,3 V | +0 / −0,1 |
| 3 a 6 | GND | — |
| 7 | +12,5 V | ±0,5 |
| 8 | +24 V | ±1 |

- Trimpot **VR1** ajusta o 5,3 V. Regra: no máximo 5,3 V na fonte e no mínimo 5,1 V na placa da câmera.
- Sem fusível trocável. **CON1 está na tensão da rede.**
- Fabricante e modelo não aparecem no guia nem em lojas: **fotografar a etiqueta**.
- **FATO** (Graham, 13/nov): as fontes do G36 eram **mais confiáveis** que as do C36.

### Pontos de teste

| Placa | Ponto | Valor | Rótulo |
|---|---|---|---|
| LMF | TP8 | 3,3 V | FATO |
| LMF | TP9 | 5,3 V | FATO |
| LMF | TP10, TP15 | 12 V | FATO |
| LMF | TP16 | 5,0 V | FATO |
| LMF | TP18 | 24 V | FATO |
| LMF | TP4, TP12, TP13, TP17 | GND | FATO |
| LMF | **TP5–TP7** | **±200 V da lâmpada (PERIGO)** | FATO |
| SUF | 12V_CAM | 12 V (+1/−0) | FATO |
| SUF | 5V_CAM | 5,3 V (+0/−0,2) | FATO |
| SUF | "+3" | 3,3 V ±0,1 | FATO |
| SUF | "+5" | 5,1 V | FATO |
| SUF | APEX_SUP / APEX_PLL | 1,8 V | FATO |
| CBM | D3 baixo / cima | 5,3 V / 5,0 V | FATO |
| CBM | D4 baixo | 12 V | FATO |
| CBM | C301 / D308 | 3,3 V / 1,8 V | FATO |

- LMF: J1, J7 e a área hachurada estão na tensão da rede. Fusível F1 **T2,0 AH / 250 V**. Jumper **JP1** aberto (fechado = lâmpada sempre acesa).
- Os nomes dos pontos da SUF são **os mesmos** da SUCF01 do 815mfp.

## 3. O cabo 6833A106

- **FATO** (Graham Healing, Reprotec, e-mail 17/nov/2026): "os cabos que encomendávamos e mantínhamos em estoque para os Hawk-Eye que davam problema são a peça **6833A106**". Eles ligam a **placa LMF** à **placa de controle (SUF)** e à **placa de interface (IME/IMG)**. **A Reprotec tem um em estoque** e ofereceu.
- **FATO** (Graham, 13/nov, de memória): no G36 "havia um **chicote** que causava problema". Ele não lembrava se ia da fonte à placa principal ou à LMF. Lembrava que, quando dava o problema, **o ventilador não girava**.
- **FATO** (guia): o erro **20221** é falha de comunicação SUx–LMF; o guia manda "ver o cabo plano".
- **NÃO VERIFICADO**: o número 6833A106 não aparece em nenhuma loja, banco de peças ou página pública (busca de 17/dez). Número de vias, conectores e pinagem desconhecidos.
- **DEDUÇÃO**: como a LMF manda o 3,3 V para a SUF e conversa com ela, esse chicote deve levar **alimentação (3,3 V e talvez 12/24 V) e sinais de controle** (lâmpada, motor, ventilador). Um mau contato nele explicaria, ao mesmo tempo:
  - a partida que só funciona reconectando;
  - o ventilador parado;
  - talvez o erro de câmera, se o 3,3 V ou o 5,3 V chegam fracos na SUF/CBM.
- **Ação**: fotografar o chicote nas três pontas, ver o número impresso no cabo, medir a queda de tensão de cada pino de alimentação com o scanner ligado (ver plano de diagnóstico).

## 4. Painel, LEDs e partida

- **FATO** (manual do operador ago/2006): **hard power** é a chave atrás (roda o Init completo); **soft power** é a tecla Power do painel (pula o Init). Power: verde = ligado, **vermelho = desligado por software**, verde piscando = vai dormir. Wait amarelo = autoajuste/calibração; piscando = autoajuste bloqueado (tirar o papel). Diagnostics piscando = erro de autoteste (ver aba Status do WIDEsystem). Wait + Diagnostics piscando = limpeza e calibração necessárias.
- **FATO** (manual): o timer e o tempo ocioso ficam no WIDEsystem; dorme após **15 min** ocioso por padrão.
- **FATO** (guia), códigos com o Diagnostic piscando:

| LED que pisca | Erro |
|---|---|
| Wait 1× | Correção da câmera A falhou |
| Ready 1× | SUx |
| Ready 2× | CBx (câmera) |
| Ready 3× | Scanner ID inválido |
| Ready 4× | IMx |
| Ready 5× | Smart card inválido |
| Os três juntos | Modo boot |

- **FATO** (guia), autoteste: confere Scanner ID e smart card → testa LMx, SUx, CBx e IMx → posiciona o original → aquece ~3 min (Forward + Reverse pula) → corrige o perfil de luz.

## 5. Chave DIP (CRB) e Scanner ID

- **FATO**: padrão 1 ON, 2 OFF, 3 ON, 4 ON, 5 a 8 OFF. SW7 = forçar modo boot; SW8 = teste de fábrica. Lida só ao ligar.
- **FATO**: a chave "Scanner ID" do painel fica gravada na flash. Se mudar, o scanner **apaga stitching e calibração**. **Não mexer.**

## 6. Códigos de erro mais prováveis

| Código | Significado (guia) |
|---|---|
| 30-140 / 30-240 | Perfil de luz (cor / P&B): vidro ou fundo sujo, posição vertical, lâmpada apagada, calibração básica corrompida, CBx com defeito |
| 30-141 / 30-241 | Mesmo erro na **câmera B**, que o Hawk **não tem**: se aparecer, é artefato (dump velho), como visto no 815mfp |
| 40-xxx | Placa da câmera: lâmpada acende? cabos encaixados e não trocados? tensões |
| 40-174 | Câmera A, não calibrou o ganho analógico |
| 50-xxx | SUx |
| 60-xxx | IMx (60-82 = chip USB) |
| 20221 | Comunicação SUx–LMF: ver o cabo plano |

## 7. Peças (referência, todas descontinuadas)

| Peça | Código | Onde aparece |
|---|---|---|
| LMFA | 6834A001R01 | Hess; serve também nos G600, Chroma/Crystal XL 42, HD3630/3650/4230/4250/5450 |
| CBMA / CBMB | 6749D001R01 / 6749D002R01 | Contexparts (descontinuada) |
| SUFB | 6748D002RA1 | Contexparts |
| IMGA | 6841A001R01 | Contexparts |
| Cartucho da lâmpada LCAA | 6840A001R01 | Hess (só Hawk G36 / Nova 36) |
| Vidro | 6873A107R01 | Hess |
| Chicote LMF–SUF–IMG | **6833A106** | Reprotec (Graham tem 1) |
| Folha de calibração | 6799D171 | ver 03-calibracao.md |

- **FATO** (Graham, 13/nov): as **placas de câmera do G36 falhavam mais** que as do C36. Um erro de câmera "pode ser defeito real".
- **FATO** (Graham): a Reprotec guarda "peças usadas e testadas em abundância"; ofereceu ver o estoque.
- Regra da CAMP: compras só no Brasil. Peça do exterior só como doação ou via contato pessoal.

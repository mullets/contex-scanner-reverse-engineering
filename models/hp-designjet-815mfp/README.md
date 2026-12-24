# Scanner HP Designjet 815mfp

| Campo | Valor | Rótulo |
|---|---|---|
| Modelo | HP Designjet 815mfp (parte scanner), etiqueta **Contex GB67M, Made in Denmark**; mesmo motor do HP Designjet Scanner 4200 | FATO |
| Parentes | Família Contex Tx com FireWire (Chroma/Crystal Tx 40, Cougar/Chameleon Tx 36); o Cougar 36 (GB67D) **não** é equivalente; chave de ID `00011011`; veja [equivalentes e erros](../../docs/pt-BR/equivalentes-e-erros.md) | FATO |
| Família | Contex Cougar / Chameleon, 36", 2 câmeras | FATO |
| Placa principal | `SUCF01` | FATO |
| Firmware analisado | `6G_1094` (ID do scanner `1B`) | FATO |
| Placa de interface | IMDB01 (só FireWire), TSB43AA82 | FATO |
| Fonte | Mean Well PPQ-1003D | FATO |
| Ano de fabricação desta unidade | **preencher pela etiqueta: ____** | não registrado |
| Número de série | **privado, não publicar** | |
| Situação de suporte | Fabricante recusou suporte (RELATO do dono); veja [modelos e suporte](../../docs/pt-BR/modelos-e-suporte.md) | RELATO |
| Situação (23/dez/2026) | **Funciona**: FireWire a S100, fonte ATX, JETimage digitalizando. Pendente: qualidade de imagem (emenda e brilho entre câmeras), recalibração após o Erase Parameter Blocks, montagem definitiva da fonte. Veja o [estado atual](../../docs/pt-BR/estado-atual.md) | FATO / RELATO |
| Defeitos originais | Partida difícil com a fonte original; erro de câmera/perfil (30-141, câmera B); FireWire Código 10 no Windows | MEDIDO / RELATO |

Folhas de calibração e manual técnico (M03, R03, R01, R24): [kit HP-815mfp](../../HP-815mfp/). Fonte nova: [placa de reguladores v5](../../design/suporte-reguladores/LEIA-ME.md). Instalação no XP: [tools/pacote-815mfp](../../tools/pacote-815mfp/) e [correção do JETimage](../../tools/jetimage-patch/).

Documentos: [achados](../../docs/pt-BR/hp815mfp-achados.md) · [registro de testes](../../docs/pt-BR/hp815mfp-registro-de-testes.md) · [roteiro de bancada](../../docs/pt-BR/hp815mfp-roteiro-de-bancada.md) · [solução barata da fonte](../../docs/pt-BR/solucao-barata-fonte.md).

*English: [findings](../../docs/en/hp815mfp-findings.md) · [test log](../../docs/en/hp815mfp-test-log.md) · [bench plan](../../docs/en/hp815mfp-bench-checklist.md) · [low-cost PSU](../../docs/en/cheap-psu-solution.md).*

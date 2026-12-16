# Base para 4 reguladores (HP 815mfp, fonte nova 12 V)

16/dez/2026. Placa de 156 × 131 × 3 mm para 4 módulos LM2596 com display (ZX-052 V2.0), fixada na chapa preta com 4 furos que fica sobre o cabo flat e o ventilador.

**Medidas ESTIMADAS por foto** (IMG_6303–6311, esquadro em polegadas; sem paquímetro):
- chapa: furos esq./dir. ~112 mm, par vertical ~21 mm → viraram **rasgos de ±4 mm**;
- módulo: ~66 × 36 mm, furos ~60 × 30 mm → **rasgos curtos** (M3 com folga).

Arquivos: `base-4-reguladores.dxf` (corte a laser, acrílico 3 mm), `base-4-reguladores.stl` (impressão 3D), `base-4-reguladores.png` (conferência). Para refazer com medidas reais: editar os parâmetros no topo de `gerar.py` e rodar `python3 gerar.py`.

Montagem (dedução): espaçadores M3 de ~10–15 mm entre a base e a chapa, para a base passar por cima do cabo flat; módulos sobre espaçadores M3 de 5–8 mm; janelas sob cada módulo e o ventilador abaixo para o ar circular; não tapar a grade do ventilador; manter os reguladores longe dos cabos das câmeras e da placa FireWire (ruído de chaveamento). Antes de imprimir, conferir a base em papel 1:1 sobre a chapa.

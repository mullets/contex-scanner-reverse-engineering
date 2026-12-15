# Reforço do terra do HP 815mfp — plano (15/dez/2026)

Já feito (registro): IMDB presa e aterrada ao chassi (7/dez; GND_T1 × chassi caiu de 20–70 mV e as tensões estabilizaram, mas o login não apareceu); PC e scanner na mesma régua (14/dez); cabo FireWire novo de 1,5 m.

## 1. Medir antes de mexer (scanner ligado e em NOT_READY, multímetro em mV DC e depois mV AC)
| # | Entre | Esperado | Anotar |
|---|---|---|---|
| A | "G" do CN3 da fonte × chassi (perto da fonte) | < 10 mV | |
| B | Fio azul do J18 (lado da placa principal) × chassi (perto da placa) | < 10 mV | |
| C | GND_T1 da IMDB × chassi | < 10 mV (antes do parafuso: 20–70 mV) | |
| D | J701 pino 3/4 de cada câmera × fio azul do J18 | < 10 mV | |
| E | Carcaça do conector FireWire do scanner × carcaça do PC (cabo ligado) | < 10 mV; anotar também AC | |
| F | Terra da tomada × neutro (só se souber medir com segurança) | poucos V AC | |
Qualquer par com dezenas de mV aponta onde reforçar.

## 2. Reforço (reversível), com tudo fora da tomada e C5 descarregado
1. **Fonte → chassi:** conferir os parafusos de fixação da PPQ (o terra FG vai pela carcaça). Raspar tinta/óxido sob as cabeças, usar arruela dentada.
2. **Placa principal:** todos os parafusos e espaçadores no lugar, contato limpo.
3. **Comum da fonte → chassi:** um fio de 1,5–2,5 mm² do "G" do CN3 (ou do comum do J18) até um parafuso do chassi perto da placa principal, com terminal olhal e arruela dentada.
4. **J18:** medir em ohms cada fio azul (ponta a ponta). Se algum passar de ~0,1 Ω ou o crimp estiver frouxo, refazer ou pôr um fio em paralelo.
5. **Câmeras:** conferir os parafusos das placas CBI e o contato do terra dos flats.
6. **Tomada:** usar tomada de 3 pinos com terra de verdade; PC e scanner na mesma régua (já feito).

## 3. Depois do reforço
Repetir as medidas A–E. Depois: partida a frio (fonte PPQ) e teste do FireWire no XP com o console J12 gravando. Anotar se aparece alguma linha de login.

Segurança: nunca encostar no primário da fonte; DSO152 só na bateria (sem USB) quando a garra não estiver no comum.

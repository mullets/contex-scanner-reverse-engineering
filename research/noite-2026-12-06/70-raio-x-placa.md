# 70 — Raio-X e tomografia da SUCF01/IMDB01: onde fazer, quanto custa, vale a pena?

Data: 6/dez/2026. Só pesquisa. Ninguém foi contatado.

## Resumo

1. Existem em São Paulo empresas de raio-X industrial que inspecionam placas (Julio Verne, MiDS, Diagnostic) e um tomógrafo da USP aberto a empresas (Museu de Zoologia, até 50 × 50 cm). Nenhuma publica preço.
2. **Utilidade baixa para o nosso defeito.** A SUCF01 não tem BGA: CPU, FPGA e CPLDs são PQFP, com todos os pinos à vista. O que falta saber (caminho do J18, origem do RESET, elemento 5V_CAM) se resolve com multímetro em minutos (relatório 23, seção 3).
3. Raio-X 2D empilha todas as camadas numa imagem só. Para separar camadas internas é preciso tomografia (CT). Numa placa inteira, a resolução fica perto da largura das trilhas.
4. **Risco real:** a placa tem flash (IC5), EEPROM de parâmetros (SafeRam) e CPLDs programados pela Contex (IC4, IC36). A dose de raio-X pode corromper memórias não voláteis. **Ainda não há backup da flash nem dos parâmetros** (`backups/README.md`).
5. Recomendação: **não fazer raio-X agora.** Só reconsiderar se a continuidade falhar num ponto específico e, mesmo assim, com uma placa sem valor, nunca com as duas SUCF01 em uso.

## Achados

### Serviços em São Paulo

| Onde | O que oferece | Rótulo | Fonte |
|---|---|---|---|
| Julio Verne Raios X Industrial (zona oeste de SP; tel. público 11 3673-7056) | Inspeção não destrutiva de BGA, solda, SMT e placas; presta serviço a empresas | FATO | https://juliovernerx.com.br/ |
| MiDS Metrology (SP; tel. público 11 3593-9671) | Serviço, venda e locação de raio-X e tomografia industrial; inspeção de BGA | FATO | https://www.mids.com.br/inspecao-bga |
| Diagnostic Imaging Automação (ABC paulista, CEP 09195) | Inspeção por raio-X de placas, solda SMT e BGA | FATO | https://www.diagnostic.com.br/eletronicos |
| Laboratório de Microtomografia do MZ-USP | Tomógrafo GE Phoenix v\|tome\|x m, amostra até **50 × 50 cm e 50 kg**, até 300 kV. Aberto a outras instituições e à indústria. Formulário com 15 dias de antecedência, cobrança por hora cheia, o usuário traz HD externo (10–50 GB por amostra). O solicitante assume qualquer dano causado pela radiação. Amostra de instituição exige carta de permissão do responsável legal | FATO | https://mz.usp.br/pt/pesquisa/laboratorios-multiusuarios/microtomografia-ct-scan/ |
| Outros micro-CT acadêmicos (Unesp Araçatuba, UFF, PUCRS, UERJ) | Fora da capital ou fora de SP; em geral, amostras pequenas | FATO (existência) | links nas Fontes |
| Preço de qualquer um deles | Não publicado | NÃO VERIFICADO | — |
| Radiologia odontológica | Não achei nenhum relato confiável de uso para ver trilhas de placa | NÃO VERIFICADO | buscas sem resultado útil |

### Utilidade para a CAMP

- **FATO:** a SUCF01 usa a APEX EP20K200E e a CPU 386EX em encapsulamento PQFP. Não há BGA conhecido na placa (relatórios do repositório, `analysis/links/`; relatório 23). Inspeção de BGA, o uso principal desses serviços, não se aplica.
- **FATO:** o relatório 23 diz que o caminho do J18 até os trilhos fica em camadas internas e que "só continuidade resolve". Ele já traz o roteiro de medição (seção 3).
- **FATO:** a tomografia de placas existe e serve para engenharia reversa, mas sofre com artefatos de imagem perto de metal. Bons resultados exigem reconstrução avançada (LLNL, relatório técnico de 2018) ou separação de camadas assistida por software (artigos citados nas Fontes).
- **DEDUÇÃO:** o tamanho do voxel na tomografia é mais ou menos a largura da peça dividida pelos pixels do detector. Numa placa de 25–30 cm (medida NÃO VERIFICADA), isso dá algo como 0,1–0,15 mm. É parecido com a largura das trilhas de uma placa de 2005. Planos de cobre grandes (alimentação) apareceriam; trilhas finas, talvez não. Para ver melhor, seria preciso cortar a placa, o que deixa de ser não destrutivo.
- **DEDUÇÃO:** raio-X 2D (o serviço mais barato e comum) mostra todas as camadas sobrepostas. Serve para ver vias e pinos escondidos, não para seguir uma trilha interna.
- **IDEIA:** o único uso que faria sentido é a IMDB01, se um dia for preciso entender o que ligar nas posições vazias IC3 e J5 sem desmontar nada. Mesmo assim, a continuidade com a placa fora do scanner é mais barata.

### Riscos

- **FATO:** a SUCF01 tem flash IC5 (AM29LV160 ou similar), EEPROM I2C 24C16 com a "SafeRam" e CPLDs Altera com adesivo `SUC.001-1` e `SUC.006-1` (`analysis/links/05-boot-flash-reset-serial.md`; `02-fpga-registers-peripherals.md`).
- **FATO:** a dose de raio-X é cumulativa, e memórias e semicondutores ativos merecem cuidado (Seamark, blog técnico). Existe pesquisa que usa raio-X para provocar erros em memórias não voláteis com o aparelho desligado (ResearchGate, 2023). No EEVblog, há quem diga que NOR flash e EPROM são pouco sensíveis, mas a discussão começou justamente por medo de CPLD apagado.
- **NÃO VERIFICADO:** se os CPLDs IC4/IC36 são da família MAX 7000 (EEPROM) ou outra. Se forem EEPROM, são o ponto mais sensível. A lógica deles é da Contex e **não se recria**.
- **FATO:** `backups/README.md` registra que nenhum backup da flash nem dos parâmetros do 815mfp foi feito.

## O que isso muda para a CAMP

1. **Não gastar com raio-X agora.** Fazer primeiro as medições de continuidade do relatório 23 (seção 3): J18 → laços de teste, pino 110 da CPU → IC57/IC4/passivos, 5V_CAM → +5. Custo zero.
2. **Fazer o backup da flash e da SafeRam pelo console antes de qualquer coisa** que possa mexer na memória (raio-X, retrabalho, testes de bancada).
3. Se a continuidade não fechar algum ponto: pedir orçamento de **raio-X 2D** à Julio Verne ou à MiDS para uma região pequena (ex.: em volta do J18). Perguntar a dose e pedir a menor possível. Levar a placa reserva só depois do backup.
4. Tomografia no MZ-USP só como último recurso e de preferência com uma placa doadora sem valor. A CAMP mesma assina a carta de permissão.
5. Nada de raio-X odontológico: sem relato que mostre utilidade, e a área pequena do sensor não cobre a placa.

## Fontes

- Julio Verne Raios X Industrial: https://juliovernerx.com.br/
- MiDS Metrology: https://www.mids.com.br/inspecao-bga
- Diagnostic: https://www.diagnostic.com.br/eletronicos
- MZ-USP, Microtomografia: https://mz.usp.br/pt/pesquisa/laboratorios-multiusuarios/microtomografia-ct-scan/
- Outros micro-CT: https://www.foa.unesp.br/ (MicroCT SkyScan 1272); http://microct.sites.uff.br/ ; https://www.pucrs.br/ipr/servicos/microtomografia-computadorizada-mct/ ; https://lieta-uerj.com/tecnicas/microct/
- LLNL, "X-ray Computed Tomography Imaging of Printed Circuit Boards" (2018): https://www.osti.gov/biblio/1544975
- Identificação automática de camadas em tomografia de placas: https://www.researchgate.net/publication/349011808_Semi-Supervised_Automated_Layer_Identification_of_X-ray_Tomography_Imaged_PCBs
- Dose cumulativa: https://wwwi.seamarkzm.com/blog/x-ray-inspection-for-electronic-components-managing-cumulative-exposure-during-repeated-scans.html
- Raio-X em memórias não voláteis: https://www.researchgate.net/publication/375787569_X-Ray_Fault_Injection_in_Non-Volatile_Memories_on_Power_OFF_Devices
- EEVblog, CPLD e raio-X: https://www.eevblog.com/forum/projects/cpld-erase-from-airport-x-ray-scanners/25/
- Repositório: `agents/noite/23-sucf01-partida.md`; `repo/analysis/links/02-…`, `05-…`; `repo/backups/README.md`

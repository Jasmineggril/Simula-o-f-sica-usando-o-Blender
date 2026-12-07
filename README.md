# Simulação física usando o Blender

**Universidade do Distrito Federal (UnDF)** · Bases da Engenharia de Software V — Física · Turma 2026.2 (5º semestre)

**Professor:** Gustavo Garcia de Melo · Primeira apresentação: **07/12/2026, às 9h** · Duração: 60 minutos

**Integrantes:** Estevão Souza Araújo, Francisco Daniel Bento dos Santos e Jasmine de Sá Araujo

O seminário mostra como os conceitos da mecânica clássica (leis de Newton, queda livre, lançamento oblíquo, colisões, energia, movimento circular, pêndulo e plano inclinado) aparecem nas simulações do Blender, e compara essas simulações com as equações e com programas próprios em Python e JavaScript.

## Organização da entrega

```text
.
├── README.md                       este arquivo (guia da entrega)
├── index.html                      atalho: abre os slides
├── LINK_REPOSITORIO.txt            link do repositório e integrantes
│
├── 01_PARTE_ESCRITA/               parte escrita
│   ├── APOSTILA.pdf                teoria, exemplos resolvidos, resultados e perguntas (6 páginas)
│   ├── RELATORIO_ACADEMICO.pdf     relatório: objetivos, métodos, resultados e discussão
│   ├── ROTEIRO_APRESENTACAO.pdf    roteiro de 60 minutos dividido entre os integrantes
│   └── *.md                        textos-fonte dos PDFs
│
├── 02_APRESENTACAO/                slides e simuladores (abrir no navegador)
│   ├── index.html                  ← SLIDES (19)
│   ├── simulador.html              simulador de lançamento oblíquo
│   ├── parque.html                 simulador do carrossel (movimento circular)
│   ├── css/, js/, assets/          estilos, código JavaScript, imagens e GIF
│   └── ARQUITETURA.md              documentação técnica dos slides
│
├── 03_CODIGO/                      aplicação com código
│   ├── python/simulacao_numerica.py   Euler × solução exata, arrasto do ar, colisões, carrossel
│   ├── blender/blender_parque.py      parque de diversões com gira-gira, balanço e escorregador
│   ├── blender/blender_carrossel.py   gira-gira com passageiros (atrito × força centrípeta)
│   ├── blender/blender_boliche.py     rampa, bola e 10 pinos (energia e colisões)
│   ├── blender/cenas_francisco.py     monta e testa as 3 cenas do Francisco (boliche e tanque de água)
│   └── resultados/                    tabelas CSV e gráfico gerados pela simulação numérica
│
└── 04_CENAS_BLENDER/               cenas prontas, geradas pelos scripts (Blender 5.3)
    ├── parque.blend
    ├── carrossel.blend
    ├── boliche.blend
    └── francisco/                  cenas de Francisco (Blender 3.0, testadas no 5.3)
        ├── boliche_rampa_francisco.blend
        ├── boliche_lancamento_script_francisco.blend
        ├── tanque_agua_fluido_francisco.blend   simulação de líquido (Mantaflow)
        └── LEIA-ME.md               resultados dos testes e como abrir o tanque de água
```

## Atendimento às instruções do seminário

| Instrução | Como foi atendida |
|---|---|
| Apresentação instrutiva, com bom nível de detalhamento | 19 slides com teoria, exemplos numéricos e demonstrações ao vivo; apostila com deduções, exemplos resolvidos, tabelas de resultados e perguntas para discussão |
| Trabalhar os conceitos | Leis de Newton, queda livre, lançamento oblíquo, momento linear, impulso, restituição, energia, movimento circular, pêndulo, plano inclinado e integração numérica (slides 5–13; apostila §2–4; relatório §3) |
| Trabalhar as aplicações | 2 simuladores web, 1 simulação numérica em Python e 6 cenas físicas no Blender (corpos rígidos e fluido), todas com resultados comparados à teoria (slides 14–17; apostila §5–6; relatório §4–6) |
| Disponibilizar o código em repositório | Todo o código está neste repositório, em `02_APRESENTACAO/js/` e `03_CODIGO/` |
| Duração de 1 hora (±10 min) | Roteiro cronometrado de 60 minutos (`01_PARTE_ESCRITA/ROTEIRO_APRESENTACAO.pdf`) |
| Início às 9h | Primeira apresentação do dia, às 9h00 |
| Entregar parte escrita e código antes da aula de 07/12/2026 | Slides, apostila, relatório, roteiro, código e cenas completos neste repositório |
| Não se limitar aos materiais sugeridos | Documentação oficial do Blender, Halliday, OpenStax, especificações da USBC, reportagens sobre produções feitas no Blender e pesquisa complementar do grupo sobre motores de física e *bake* (ArtisticRender, iRender, Tekriss, Marvelous Designer, Skills.rest, LearnBlender) |

## Como executar

**Slides e simuladores:** abra `02_APRESENTACAO/index.html` em um navegador. Não é preciso instalar nada. Os simuladores abrem pelos links nos slides 14 e 17, ou diretamente em `simulador.html` e `parque.html`.

**Simulação numérica** (Python 3.8+; o matplotlib é opcional e serve só para o gráfico):

```bash
python 03_CODIGO/python/simulacao_numerica.py
```

**Blender** (3.x, 4.x ou 5.x):

- **cenas prontas:** abra um arquivo de `04_CENAS_BLENDER/` e aperte a barra de espaço (Play) com o mouse sobre a janela 3D. A física já vem gravada (*bake*) dentro dos arquivos, então toca na hora. Para mudar algum valor e simular de novo, use *Propriedades da Cena › Ambiente para corpos rígidos › Cache › Excluir todos os Bakes*. O tanque de água (`04_CENAS_BLENDER/francisco/`) calcula a água enquanto toca: a primeira vez é mais lenta;
- **gerar pelo código:** aba *Scripting* › *Abrir* › um arquivo de `03_CODIGO/blender/` › *Executar script*. Cada script cria uma cena nova, sem apagar a que estava aberta;
- **pelo terminal**, simulando e imprimindo os resultados:

```bash
blender --background --python 03_CODIGO/blender/blender_boliche.py -- --simular
blender --background --python 03_CODIGO/blender/blender_carrossel.py -- --simular
```

## Principais resultados

| Aplicação | Previsão teórica | Resultado da simulação |
|---|---|---|
| Lançamento (v₀ = 20 m/s, 45°) | R = 40,775 m | Euler: erro de 3,49 % com Δt = 0,1 s e 0,03 % com Δt = 0,001 s |
| Lançamento com arrasto do ar | — | alcance 23 % menor (31,3 m) |
| Colisão bola × pino | momento total constante | 50,8 kg·m/s em todos os casos; 0 % a 19,1 % de energia perdida |
| Gira-gira (ω = 2,6 rad/s, μ = 0,4) | só fica quem está a r ≤ 0,58 m | passageiro a 0,5 m fica; a 1,3 m escorrega |
| Balanço (L = 1,8 m) | T = 2,69 s | 2,70 s (15°) e 2,76 s (35°): quase isócrono |
| Escorregador (26,6°, μ = 0,3) | a = 1,76 m/s², desce em 1,6 s | a caixa desce sozinha (tg θ = 0,5 > μ) |
| Boliche (rampa de 1,65 m) | v ≈ 4,8 m/s no pé da rampa | a bola rola pela pista e derruba vários pinos |
| Boliche com rampa (Francisco) | queda livre + rampa de 2,5 m: energia potencial → cinética; bola de 0,5 kg | chega à pista a 5,6 m/s e aos pinos a 3,6 m/s; 3 de 10 pinos |
| Boliche com script (Francisco) | bola de 0,5 kg empurrada 1,4 m em 4 quadros, depois livre (1ª lei) | sai a 8,4 m/s e chega aos pinos a 6,0 m/s; 4 de 10 pinos |
| Tanque de água (Francisco) | fluido Mantaflow, resolução 56, 150 quadros, cache *Replay* | a água aparece desde o quadro 15 e enche o tanque, sem precisar de Bake |

## Créditos e participação dos integrantes

| Integrante | Contribuições registradas | Parte na apresentação |
|---|---|---|
| Estevão Souza Araújo | apresentação | abertura, o Blender, Física no Blender e parque de diversões (≈ 20 min) |
| Francisco Daniel Bento dos Santos | estrutura e design originais dos slides, primeiros slides sobre o Blender e os filmes, imagem de capa do parque, GIF do boliche e as ideias e cenas originais `boliche_rampa`, `boliche_lancamento_script` (com script em Python) e `tanque_agua_fluido` | leis de Newton, queda livre e lançamento oblíquo com o simulador (≈ 17 min) |
| Jasmine de Sá Araujo | pesquisa complementar de fontes, organização da entrega, testes e correção das cenas e repositório no GitHub | colisões, boliche no Blender, métodos numéricos, código e resultados (≈ 17 min) |

Limites, síntese e perguntas ficam com os três (≈ 6 min).

## Referências principais

A bibliografia completa, no formato ABNT, está no fim da apostila e do relatório (`01_PARTE_ESCRITA/`) e nos slides 18 e 19.

- Blender Foundation. *Blender Manual*: [Physics](https://docs.blender.org/manual/en/3.0/physics/index.html), [Rigid Body](https://docs.blender.org/manual/en/3.0/physics/rigid_body/index.html), [Baking Physics Simulations](https://docs.blender.org/manual/en/5.0/physics/baking.html) e [Python API](https://docs.blender.org/api/3.0/info_overview.html).
- Halliday, Resnick e Walker. *Fundamentos de Física*, v. 1: Mecânica. 10. ed. LTC, 2016.
- OpenStax. [*University Physics*, v. 1](https://openstax.org/details/books/university-physics-volume-1).
- USBC. *Equipment Specifications and Certifications Manual* (medidas de bola e pinos).
- ArtisticRender. [*Blender rigid body simulation guide*](https://artisticrender.com/blender-rigid-body-simulation-guide/).
- Vu, V. [*How to bake simulations in Blender before a render farm*](https://irendering.net/bake-simulations-blender-render-farm/). iRender, 2026.
- Pesquisa complementar do grupo: [Tekriss](https://blender.tekriss.com/blender-4-physics-simulation-deep-dive-mastering-rigid-body-soft-body-cloth-fluid-dynamics/), [Marvelous Designer](https://www.marvelousdesigner.com/explore/guide/3d-cloth-simulation-physics-engines-2026), [Skills.rest](https://skills.rest/skill/blender-simulation-el4cteo), [LearnBlender](https://learn-blender.org/manual).

A imagem de capa (cena de parque modelada no Blender) e o GIF do boliche fazem parte do material original do grupo, produzido por Francisco Daniel Bento dos Santos. Os pôsteres de filmes são usados apenas para fins acadêmicos de ilustração.

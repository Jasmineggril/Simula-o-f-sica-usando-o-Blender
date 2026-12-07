<div class="capa">
<div>
<p class="inst">UNIVERSIDADE DO DISTRITO FEDERAL — UnDF</p>
<p class="curso">Bases da Engenharia de Software V — Física<br>Turma 2026.2 · 5º semestre</p>
</div>
<div>
<p class="titulo">Simulação física usando o Blender</p>
<p class="sub">Relatório acadêmico — aplicações em lançamento, colisões e parque de diversões</p>
</div>
<div>
<p class="autores">Estevão Souza Araújo<br>Francisco Daniel Bento dos Santos<br>Jasmine de Sá Araujo</p>
<p class="prof">Professor: Gustavo Garcia de Melo</p>
<p class="repo">Repositório: github.com/Jasmineggril/Simula-o-f-sica-usando-o-Blender</p>
</div>
<p class="local">Brasília — DF<br>Dezembro de 2026</p>
</div>

## Resumo

Este trabalho relaciona conceitos de mecânica clássica (leis de Newton, queda livre, lançamento oblíquo, colisões, energia e movimento circular) às ferramentas de simulação do Blender e a programas próprios. Foram desenvolvidos quatro artefatos de código: um simulador web de lançamento oblíquo, um simulador web de carrossel, um script Python que compara integração numérica e solução analítica, e um script que monta no Blender uma cena de boliche com dimensões e massas oficiais. A integração por Euler semi-implícito reproduziu o alcance analítico de 40,775 m com erro de 3,49 % para Δt = 0,1 s e de 0,03 % para Δt = 0,001 s, com erro proporcional a Δt. A inclusão de arrasto quadrático (k = 0,01 m⁻¹) reduziu o alcance em 23 %. No modelo de colisão bola–pino, o momento linear (50,8 kg·m/s) se conservou para todos os coeficientes de restituição, com perda de energia cinética de 0 % (e = 1) a 19,1 % (e = 0).

**Palavras-chave:** mecânica clássica; simulação computacional; Blender; método de Euler; colisões.

## 1. Introdução

A Física descreve sistemas por meio de modelos matemáticos; a computação permite resolvê-los passo a passo e visualizar o resultado. O Blender, software livre de criação 3D usado em produções como *Flow* (2024), possui um motor de corpos rígidos que aplica gravidade, colisões, atrito e restituição. Uma cena visualmente convincente, porém, não é uma prova científica: é preciso saber quais hipóteses o modelo assume e comparar seus resultados com soluções conhecidas. Este relatório faz essa comparação para casos clássicos e usa como estudo de caso o parque de diversões retratado na cena 3D da capa da apresentação.

## 2. Objetivos

**Geral:** mostrar como conceitos de Física podem ser estudados com modelagem 3D e programas computacionais reproduzíveis.

**Específicos:** (a) revisar leis de Newton, cinemática, colisões e movimento circular; (b) implementar simuladores interativos; (c) comparar integração numérica com solução analítica; (d) montar uma cena física no Blender a partir de parâmetros reais; (e) discutir os limites dos modelos idealizados.

## 3. Fundamentação teórica

**Leis de Newton.** ΣF = m·a; o peso próximo à superfície é P = m·g, com g ≈ 9,81 m/s².

**Lançamento oblíquo.** Sem arrasto: x(t) = v₀·cos θ·t e y(t) = v₀·sen θ·t − g·t²/2. Com saída e chegada na mesma altura: T = 2·v₀·sen θ/g, R = v₀²·sen(2θ)/g e H = v₀²·sen²θ/(2g).

**Colisões.** Num sistema isolado, Σmᵢvᵢ antes = Σmᵢvᵢ depois. O coeficiente de restituição e = −(v₂′ − v₁′)/(v₂ − v₁) determina quanto da velocidade relativa é recuperada; para e < 1 há dissipação de energia cinética.

**Energia.** E_c = m·v²/2 e E_p = m·g·h. Com forças dissipativas, a energia mecânica diminui, embora a energia total se conserve.

**Movimento circular uniforme.** v = ω·r, a_c = ω²·r, F_c = m·ω²·r e T = 2π/ω. A força resultante aponta para o centro e muda apenas a direção da velocidade.

**Integração numérica.** O método de Euler semi-implícito atualiza primeiro a velocidade (v ← v + a·Δt) e depois a posição (x ← x + v·Δt). É um método de primeira ordem: o erro global é proporcional a Δt.

## 4. Materiais e métodos

| Artefato | Tecnologia | Método |
|---|---|---|
| `02_APRESENTACAO/simulador.html` | HTML, CSS, JavaScript (Canvas) | equações analíticas do lançamento; animação em tempo real |
| `02_APRESENTACAO/parque.html` | HTML, CSS, JavaScript (Canvas) | equações do MCU; vetores de velocidade e força |
| `03_CODIGO/python/simulacao_numerica.py` | Python 3 (+ matplotlib, opcional) | Euler semi-implícito com Δt de 0,1 s a 0,001 s; arrasto a = −k·\|v\|·v; colisão 1D |
| `03_CODIGO/blender/blender_boliche.py` | Blender 3.x/4.x, API `bpy` | corpos rígidos (Bullet): pista passiva, bola e 10 pinos ativos |

Na cena do Blender foram usados valores próximos das especificações da USBC: bola com raio de 0,109 m e massa de 6,35 kg; pinos com 0,381 m de altura, 0,121 m de diâmetro e 1,5 kg, dispostos em triângulo com 0,305 m entre centros; bola solta em repouso no alto de uma rampa de 30° (h ≈ 1,65 m); 60 quadros/s, 20 subpassos e 20 iterações do solucionador. A velocidade da bola vem só da descida da rampa, pela conversão de energia potencial em cinética.

Os corpos rígidos do Blender são resolvidos pelo motor Bullet, com objetos ativos (movidos pela física) e passivos (obstáculos) (ARTISTIC RENDER). Como cada quadro depende do anterior, a simulação precisa ser reproduzida em sequência ou gravada (*bake*) antes da renderização, conforme recomenda o manual do Blender (BLENDER FOUNDATION, *Baking Physics Simulations*; VU, 2026).

Para reproduzir: abrir as páginas HTML em um navegador; executar `python 03_CODIGO/python/simulacao_numerica.py`; e, no Blender, executar o script pela aba *Scripting* ou com `blender --background --python 03_CODIGO/blender/blender_boliche.py -- --simular`.

## 5. Resultados

### 5.1 Integração numérica do lançamento (v₀ = 20 m/s, θ = 45°)

Solução analítica: R = 40,775 m, H = 10,194 m, T = 2,883 s.

| Δt (s) | R numérico (m) | Erro absoluto (m) | Erro relativo |
|---|---|---|---|
| 0,100 | 39,353 | 1,422 | 3,49 % |
| 0,050 | 40,065 | 0,710 | 1,74 % |
| 0,020 | 40,492 | 0,283 | 0,69 % |
| 0,010 | 40,633 | 0,142 | 0,35 % |
| 0,005 | 40,704 | 0,071 | 0,17 % |
| 0,001 | 40,761 | 0,014 | 0,03 % |

![Trajetórias analítica, por Euler (Δt = 0,1 s) e com arrasto; à direita, erro no alcance em função de Δt (escala log-log)](../03_CODIGO/resultados/lancamento.png)

Com arrasto quadrático k = 0,01 m⁻¹ (Δt = 0,001 s), o alcance foi de 31,31 m, 23,2 % menor que o ideal.

### 5.2 Colisão frontal bola (6,35 kg, 8 m/s) × pino (1,5 kg, em repouso)

| e | v bola depois (m/s) | v pino depois (m/s) | p antes = p depois (kg·m/s) | E_c perdida |
|---|---|---|---|---|
| 1,0 | 4,94 | 12,94 | 50,80 | 0,0 % |
| 0,7 | 5,40 | 11,00 | 50,80 | 9,7 % |
| 0,5 | 5,71 | 9,71 | 50,80 | 14,3 % |
| 0,0 | 6,47 | 6,47 | 50,80 | 19,1 % |

### 5.3 Carrossel (m = 60 kg)

| r (m) | ω (rad/s) | v (m/s) | a_c (m/s²) | F_c (N) | T (s) |
|---|---|---|---|---|---|
| 4 | 0,5 | 2,00 | 1,00 (0,10 g) | 60 | 12,57 |
| 4 | 1,0 | 4,00 | 4,00 (0,41 g) | 240 | 6,28 |
| 8 | 1,0 | 8,00 | 8,00 (0,82 g) | 480 | 6,28 |
| 4 | 2,0 | 8,00 | 16,00 (1,63 g) | 960 | 3,14 |

Os simuladores web exibem exatamente esses valores para os mesmos parâmetros (por exemplo, R = 40,77 m e T = 2,88 s no lançamento; 240 N e 6,28 s no carrossel).

### 5.4 Cena de boliche no Blender

Pela conservação da energia, a bola solta a h ≈ 1,65 m chegaria à pista com 4,8 m/s se rolasse sem deslizar (v = √(10gh/7)) ou 5,7 m/s se apenas deslizasse (v = √(2gh)). Na execução no Blender 5.3, a bola desceu a rampa em cerca de 1,3 s, atingiu os pinos perto do quadro 175 (≈ 2,9 s) e derrubou vários deles, enquanto seguia em frente, coerente com a análise de momento da seção 5.2. A demora em relação à previsão ideal se explica pelas perdas de energia na quina entre rampa e pista e pelo atrito. Os pinos foram aproximados por cilindros, então o número exato de pinos derrubados é um resultado do modelo, não uma previsão de um arremesso real.

Na cena do carrossel (`03_CODIGO/blender/blender_carrossel.py`), com ω = 2 rad/s e μ = 0,4, o passageiro a 1,8 m do centro escorregou para fora da plataforma, enquanto o passageiro a 0,6 m permaneceu no lugar, como prevê a condição ω²r ≤ μg (raio máximo de 0,98 m).

### 5.5 Cenas de Francisco (boliche e fluido)

As ideias de Francisco foram refeitas em escala real pelo script `03_CODIGO/blender/cenas_francisco.py`: bola de 21,7 cm e 0,5 kg (massa pedida pelo professor; o Francisco usava 7 kg), 10 pinos de 1,5 kg e pino 1 a 18,29 m da linha de falta. O script testou cada cena no Blender 5.3 e contou como caído todo pino inclinado mais de 45°.
- **Boliche com rampa.** A bola é solta a 2,9 m, cai sobre uma rampa curva, chega à pista a 5,6 m/s e aos pinos a 3,6 m/s. Derruba 3 de 10.
- **Boliche com script.** A bola é empurrada por animação 1,4 m em 4 quadros (8,4 m/s) e fica livre no quadro 6. Ela mantém a velocidade, como diz a 1ª lei de Newton, perdendo só o que o atrito tira, e chega aos pinos a 6,0 m/s. Derruba 4 de 10.
- **Tanque de água (Mantaflow, resolução 56, cache *Replay*).** A água aparece desde o quadro 15 e enche o tanque, sem precisar de *bake*.

A troca da massa (7 kg → 0,5 kg) não mudou as velocidades antes do choque, como prevê a 2ª lei (a aceleração causada pelo atrito e pela gravidade não depende da massa). Mudou o resultado do choque: com 7 kg a bola do script fazia strike e a da rampa derrubava 5 pinos; com 0,5 kg, o momento linear cai 14 vezes (de 42 para 3,0 kg·m/s), e elas derrubam 4 e 3 pinos.

## 6. Discussão

A redução do erro na mesma proporção de Δt (Tabela 5.1, gráfico log-log com inclinação 1) confirma que o método de Euler é de primeira ordem. Isso explica por que o Blender divide cada quadro em subpassos: com 60 quadros/s e 20 subpassos, o passo interno é de 1/1200 s, comparável ao melhor caso testado. A diferença de 23 % causada pelo arrasto mostra que as fórmulas ideais servem bem para entender o fenômeno, mas não para prever com precisão o movimento de objetos leves ou rápidos no ar.

Na colisão, a conservação do momento independe de e, enquanto a energia dissipada cresce à medida que e diminui. Como a bola tem cerca de 4,2 vezes a massa do pino, ela mantém de 62 % a 81 % da velocidade após o choque, o que permite derrubar vários pinos em sequência, como se observa no boliche.

No carrossel, a força radial cresce linearmente com r e com o quadrado de ω: dobrar a rotação quadruplica a força. Isso explica por que, em brinquedos reais, pequenas mudanças de velocidade angular têm grande efeito sobre o passageiro.

**Limitações:** o lançamento ignora rotação e vento; a colisão 1D ignora atrito e rotação dos corpos; o motor do Blender usa contatos aproximados e foi projetado para animação; o carrossel não considera efeitos estruturais, transientes ou normas de segurança.

## 7. Conclusão

Os quatro artefatos desenvolvidos mostram o caminho completo de um estudo computacional em Física: modelo teórico, implementação, comparação com a solução analítica e discussão dos limites. As simulações reproduziram as previsões teóricas com o erro esperado para o método numérico, e a cena do Blender aplica as mesmas leis a um sistema com muitos corpos, em que não existe solução analítica simples. Todo o código está disponível no repositório do grupo e pode ser executado e modificado.

## Participação dos integrantes

| Integrante | Contribuições registradas | Parte na apresentação |
|---|---|---|
| Estevão Souza Araújo | apresentação | abertura, o Blender, Física no Blender e parque de diversões (≈ 20 min) |
| Francisco Daniel Bento dos Santos | estrutura e design originais dos slides, primeiros slides sobre o Blender e os filmes, imagem de capa do parque, GIF do boliche e as ideias e cenas originais do Blender: `boliche_rampa`, `boliche_lancamento_script` (com script em Python) e `tanque_agua_fluido` | leis de Newton, queda livre e lançamento oblíquo com o simulador (≈ 17 min) |
| Jasmine de Sá Araujo | pesquisa complementar de fontes, organização da entrega, testes e correção das cenas e repositório no GitHub | colisões, boliche no Blender, métodos numéricos, código e resultados (≈ 17 min) |

Limites, síntese e perguntas ficam com os três (≈ 6 min).

## Referências

### Documentação oficial e livros

ARTISTIC RENDER. *Blender rigid body simulation guide*. Disponível em: <https://artisticrender.com/blender-rigid-body-simulation-guide/>. Acesso em: 6 dez. 2026.

BLENDER FOUNDATION. *Blender 3.0 Reference Manual: Physics*. Disponível em: <https://docs.blender.org/manual/en/3.0/physics/index.html>. Acesso em: 6 dez. 2026.

BLENDER FOUNDATION. *Blender 3.0 Reference Manual: Rigid Body*. Disponível em: <https://docs.blender.org/manual/en/3.0/physics/rigid_body/index.html>. Acesso em: 6 dez. 2026.

BLENDER FOUNDATION. *Blender 5.0 Reference Manual: Baking Physics Simulations*. Disponível em: <https://docs.blender.org/manual/en/5.0/physics/baking.html>. Acesso em: 6 dez. 2026.

BLENDER FOUNDATION. *Blender 3.0 Python API Documentation*. Disponível em: <https://docs.blender.org/api/3.0/info_overview.html>. Acesso em: 6 dez. 2026.

FAILES, I. How the "I Lost My Body" filmmakers used Blender to create their startling animated feature. *befores & afters*, 30 nov. 2019.

FOLEY, J. How Blender helped Gints Zilbalodis make Oscar-nominated Flow. *Creative Bloq*, 29 jan. 2025.

HALLIDAY, D.; RESNICK, R.; WALKER, J. *Fundamentos de Física*, v. 1: Mecânica. 10. ed. Rio de Janeiro: LTC, 2016.

LING, S. J.; SANNY, J.; MOEBS, W. *University Physics*, v. 1. Houston: OpenStax, 2016. Disponível em: <https://openstax.org/details/books/university-physics-volume-1>. Acesso em: 6 dez. 2026.

UNITED STATES BOWLING CONGRESS. *Equipment Specifications and Certifications Manual*. Arlington: USBC.

VU, V. How to bake simulations in Blender before a render farm (2026): Geometry Nodes, physics and fluid caches. *iRender*, 25 nov. 2026. Disponível em: <https://irendering.net/bake-simulations-blender-render-farm/>. Acesso em: 6 dez. 2026.

### Pesquisa complementar do grupo

Fontes levantadas pelo grupo na pesquisa "Simulação física no Blender", usadas como leitura de apoio sobre motores de física, tecidos e *bake* de simulações.

LEARNBLENDER. *Blender manual: simple guide to the official docs*. 2026. Disponível em: <https://learn-blender.org/manual>. Acesso em: 6 dez. 2026.

MARVELOUS DESIGNER. *Top 6 3D cloth simulation tools and physics engines (2026)*. 2026. Disponível em: <https://www.marvelousdesigner.com/explore/guide/3d-cloth-simulation-physics-engines-2026>. Acesso em: 6 dez. 2026.

SKILLS.REST. *Bake rigid bodies, cloth, and fluid simulations in Blender*. 2026. Disponível em: <https://skills.rest/skill/blender-simulation-el4cteo>. Acesso em: 6 dez. 2026.

TEKRISS. *Blender physics deep dive: mastering rigid body, soft body, cloth & fluid dynamics*. 2024. Disponível em: <https://blender.tekriss.com/blender-4-physics-simulation-deep-dive-mastering-rigid-body-soft-body-cloth-fluid-dynamics/>. Acesso em: 6 dez. 2026.

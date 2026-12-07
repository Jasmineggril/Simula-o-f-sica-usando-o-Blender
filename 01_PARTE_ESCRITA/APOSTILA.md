<div class="capa">
<div>
<p class="inst">UNIVERSIDADE DO DISTRITO FEDERAL — UnDF</p>
<p class="curso">Bases da Engenharia de Software V — Física<br>Turma 2026.2 · 5º semestre</p>
</div>
<div>
<p class="titulo">Simulação física usando o Blender</p>
<p class="sub">Apostila do seminário — primeira apresentação, 07/12/2026, 9h</p>
</div>
<div>
<p class="autores">Estevão Souza Araújo<br>Francisco Daniel Bento dos Santos<br>Jasmine de Sá Araujo</p>
<p class="prof">Professor: Gustavo Garcia de Melo</p>
<p class="repo">Repositório: github.com/Jasmineggril/Simula-o-f-sica-usando-o-Blender</p>
</div>
<p class="local">Brasília — DF<br>Dezembro de 2026</p>
</div>

## 1. Objetivo

Mostrar como os conceitos fundamentais da mecânica clássica (leis de Newton, queda livre, lançamento oblíquo, colisões, energia e movimento circular) aparecem nas simulações computacionais, usando o Blender e programas próprios em Python e JavaScript. Ao final, o leitor deve saber **calcular** os casos ideais, **simular** os mesmos casos no computador e **comparar** as duas respostas, entendendo de onde vêm as diferenças.

## 2. O Blender como laboratório virtual

O Blender é um software livre (licença GPL) de criação 3D que reúne modelagem, animação, simulação e renderização. Ele já foi usado em longas-metragens como *Flow* (2024), vencedor do Oscar de animação, e *Perdi Meu Corpo* (2019). Para a Física, interessam seus sistemas de simulação:

| Sistema | O que simula | Conceitos envolvidos |
|---|---|---|
| Rigid Body (corpos rígidos) | objetos que não se deformam e colidem | 2ª lei de Newton, gravidade, atrito, restituição, momento linear |
| Cloth (tecido) | malhas que se dobram | molas, rigidez, amortecimento |
| Fluid (fluidos) | líquidos e fumaça em um domínio | conservação de massa, viscosidade |
| Force Fields (campos de força) | vento, vórtice, força central | campos vetoriais, superposição de forças |

Em uma cena de corpos rígidos, cada objeto é **ativo** (movido pela física) ou **passivo** (fixo ou guiado por animação, servindo como obstáculo). A gravidade é global e, como o eixo vertical do Blender é Z, vale (0, 0, −9,81) m/s². Toda a cena pode ser montada por código, pela API Python (`bpy`). Por baixo, os corpos rígidos usam o motor de física **Bullet**; os parâmetros do mundo de corpos rígidos (subpassos por quadro e iterações do solucionador) controlam quantas vezes o movimento é recalculado (ARTISTIC RENDER).

## 3. Fundamentos físicos

### 3.1 Leis de Newton

1. **Inércia:** se a força resultante é nula, a velocidade permanece constante (num referencial inercial).
2. **Dinâmica:** ΣF = m·a. Ex.: 30 N sobre uma bola de 6,35 kg produzem a ≈ 4,7 m/s².
3. **Ação e reação:** na interação entre dois corpos, as forças têm mesmo módulo e sentidos opostos, e atuam em corpos diferentes.

### 3.2 Queda livre

Com o eixo y para cima e sem resistência do ar: a = −g, v(t) = v₀ − g·t e y(t) = y₀ + v₀·t − g·t²/2.
Ex.: partindo do repouso, após 2 s o corpo caiu ½·9,81·2² ≈ **19,6 m** e tem velocidade de **19,6 m/s** (≈ 71 km/h).

### 3.3 Lançamento oblíquo

Decompondo a velocidade inicial: v₀ₓ = v₀·cos θ e v₀ᵧ = v₀·sen θ. Na horizontal o movimento é uniforme (x = v₀ₓ·t); na vertical, é uma queda livre com velocidade inicial. Saindo e chegando na mesma altura:

- tempo de voo: T = 2·v₀·sen θ / g
- alcance: R = v₀²·sen(2θ) / g (máximo em θ = 45°)
- altura máxima: H = v₀²·sen²θ / (2g)

**Exemplo:** v₀ = 20 m/s, θ = 45°, g = 9,81 m/s² → **R ≈ 40,8 m, H ≈ 10,2 m, T ≈ 2,88 s.** Como R ∝ v₀², dobrar a velocidade quadruplica o alcance (10 m/s → 10,2 m; 20 m/s → 40,8 m).

### 3.4 Colisões, momento linear e impulso

O momento linear é **p = m·v**. Num sistema isolado, o momento total antes e depois da colisão é o mesmo. O impulso **J = Δp = F_média·Δt** explica por que uma colisão muito rápida envolve forças grandes.

O **coeficiente de restituição** e = −(v₂′ − v₁′)/(v₂ − v₁) mede quanto da velocidade relativa é recuperada: e = 1 é colisão elástica (sem perda de energia cinética) e e = 0 é perfeitamente inelástica (os corpos saem juntos). Para uma colisão frontal em uma dimensão:

v₁′ = [m₁v₁ + m₂v₂ − m₂·e·(v₁ − v₂)] / (m₁ + m₂)  e  v₂′ = [m₁v₁ + m₂v₂ + m₁·e·(v₁ − v₂)] / (m₁ + m₂)

No Blender, cada corpo rígido tem os parâmetros *Friction* (atrito) e *Bounciness* (restituição).

### 3.5 Energia

Energia cinética E_c = m·v²/2 (mais a parcela de rotação, se o corpo gira); energia potencial gravitacional E_p = m·g·h. Sem atrito, E_c + E_p se conserva; com atrito e colisões inelásticas, parte da energia mecânica vira calor, som e deformação. A energia total continua conservada.

### 3.6 Movimento circular uniforme (carrossel)

Um passageiro a uma distância r do centro de um carrossel que gira com velocidade angular ω tem:

- velocidade tangencial v = ω·r, perpendicular ao raio;
- aceleração centrípeta a_c = ω²·r = v²/r, apontando para o centro;
- força resultante radial F_c = m·ω²·r (é a resultante das forças do assento, e não uma força nova);
- período T = 2π/ω.

**Exemplo:** r = 4 m, ω = 1 rad/s, m = 60 kg → v = 4 m/s, a_c = 4 m/s² (0,41 g), F_c = 240 N, T ≈ 6,28 s. Dobrar r dobra a força (480 N); dobrar ω **quadruplica** a força (960 N, ou 1,6 g).

## 4. Como o computador calcula o movimento

O computador não resolve as equações de forma contínua: ele avança em passos de tempo Δt. O método de **Euler semi-implícito**, base de muitos motores de física, faz em cada passo:

v[n+1] = v[n] + a[n]·Δt  e depois  x[n+1] = x[n] + v[n+1]·Δt

Quanto menor o Δt, menor o erro, porém mais cálculos são necessários. No Blender isso aparece como **subpassos por quadro** (*Substeps per Frame*) e **iterações do solucionador** (*Solver Iterations*) do mundo de corpos rígidos. Com poucos subpassos, objetos rápidos podem atravessar outros ou colisões podem ficar instáveis.

### 4.1 Cache e *bake*

Cada quadro de uma simulação é calculado a partir do quadro anterior. Ao apertar Play, o Blender guarda o resultado num **cache** em memória; por isso, na primeira reprodução a cena pode "travar" e, ao saltar direto para o meio da linha do tempo, o resultado ainda não existe. O manual do Blender recomenda fazer o ***bake*** (gravar a simulação) antes de renderizar, para que o resultado seja sempre o mesmo (BLENDER FOUNDATION, *Baking Physics Simulations*). Isso é ainda mais importante quando a renderização é dividida entre vários computadores, que não compartilham o cache em memória (VU, 2026).

## 5. Aplicações com código

Todo o código está no repositório e roda sem instalação, exceto o script do Blender.

| Arquivo | O que faz | Como executar |
|---|---|---|
| `02_APRESENTACAO/simulador.html` + `02_APRESENTACAO/js/simulador.js` | lançamento oblíquo interativo (v₀, θ, g) com trajetória animada e R, H, T calculados | abrir no navegador |
| `02_APRESENTACAO/parque.html` + `02_APRESENTACAO/js/parque.js` | carrossel em vista superior com vetores de velocidade e força; r, ω e m ajustáveis | abrir no navegador |
| `03_CODIGO/python/simulacao_numerica.py` | Euler × solução exata, arrasto do ar, colisão bola-pino e tabela do carrossel; gera CSV e gráfico em `resultados/` | `python 03_CODIGO/python/simulacao_numerica.py` |
| `03_CODIGO/blender/blender_parque.py` | monta um parque de diversões com três brinquedos físicos: gira-gira (ω = 2,6 rad/s, passageiro da borda escorrega), balanço (pêndulo θ″ = −(g/L)·sen θ integrado por Euler; amplitudes de 15° e 35° dão T = 2,70 s e 2,76 s, contra 2,69 s da fórmula) e escorregador (26,6°, μ = 0,3: a = 1,76 m/s², desce em 1,6 s) | Blender › Scripting › Executar script; pronto em `04_CENAS_BLENDER/parque.blend` |
| `03_CODIGO/blender/blender_carrossel.py` | gira o carrossel do parque modelado ou cria uma demonstração: dois passageiros (r = 0,6 m e 1,8 m) sobre uma plataforma a 2 rad/s; só o da borda escorrega, porque ω²r > μg | Blender › Scripting › Run Script (com o carrossel selecionado ou sem nada selecionado) |
| `03_CODIGO/blender/blender_boliche.py` | cena de boliche com medidas oficiais: pista, bola e 10 pinos como corpos rígidos; conta os pinos derrubados | Blender › Scripting › Run Script, ou `blender --background --python 03_CODIGO/blender/blender_boliche.py -- --simular` |
| `03_CODIGO/blender/cenas_francisco.py` (ideias de Francisco) | monta, testa e salva as três cenas do Francisco: boliche com rampa, boliche lançado por script (com o trecho de código original dele) e tanque de água | Blender › Arquivo › Novo › Geral › Scripting › Alt+P; prontas em `04_CENAS_BLENDER/francisco/` |

### 5.1 Cena de boliche no Blender

O script cria uma cena nova chamada *Boliche_Fisica*, sem apagar o que estava aberto, com os valores abaixo:

| Grandeza | Valor usado | Referência |
|---|---|---|
| bola | raio 0,109 m; massa 6,35 kg (14 lb) | bola de até 16 lb e diâmetro ≈ 21,8 cm (USBC) |
| pino | altura 0,381 m; diâmetro 0,121 m; massa 1,5 kg | 15 pol. de altura, ≈ 1,5–1,6 kg (USBC) |
| distância entre pinos | 0,305 m (triângulo equilátero) | 12 pol. (USBC) |
| rampa de lançamento | 30°, bola solta a h ≈ 1,65 m | velocidade prevista ≈ 4,8 m/s (ver abaixo) |
| simulação | 60 quadros/s, 20 subpassos, 20 iterações | — |

A bola é solta em repouso no alto de uma rampa de 30°, a h ≈ 1,65 m de altura, e ganha velocidade só pela gravidade: a energia potencial m·g·h vira energia cinética. Se rolasse sem deslizar (esfera maciça), chegaria à pista com v = √(10gh/7) ≈ 4,8 m/s; se só deslizasse, com √(2gh) ≈ 5,7 m/s. No teste no Blender 5.3, a bola desceu a rampa em cerca de 1,3 s, rolou pela pista e derrubou vários pinos. Parte da energia se perde na quina entre a rampa e a pista e no atrito, por isso o impacto acontece um pouco depois do previsto. O que observar: quantos pinos caem e como o resultado muda ao alterar a altura da rampa, a massa da bola, o atrito ou a restituição (uma variável por vez). O pino é aproximado por um cilindro, então o número de pinos derrubados é um resultado da simulação, não uma previsão exata de um jogo real.

### 5.2 Cenas de Francisco: boliche e tanque de água

As ideias destas cenas são de Francisco. As versões originais dele (Blender 3.0) funcionavam, mas tinham escala irreal: a bola tinha 2 m de diâmetro e eram só 6 pinos. Além disso, a bola caía no vazio no fim da pista e o tanque dependia de 560 MB de cache. Por isso, as cenas foram refeitas pelo script `03_CODIGO/blender/cenas_francisco.py`, com medidas oficiais, 10 pinos, canaletas e fosso no fim da pista. A bola tem atrito 0,15 e restituição 0,05, como no script do Francisco, e massa de 0,5 kg, pedida pelo professor (o Francisco usava 7 kg, como uma bola de boliche real). A massa é a constante `BOLA_MASSA` no início do script. O script testa cada cena quadro a quadro, conta como caído todo pino inclinado mais de 45° e grava os números em `03_CODIGO/resultados/`.

| Cena (`04_CENAS_BLENDER/francisco/`) | Física envolvida | Resultado medido (Blender 5.3) |
|---|---|---|
| `boliche_rampa_francisco.blend` | queda livre de ≈ 0,5 m sobre uma rampa curva de 2,5 m; energia potencial → cinética; atrito na pista | chega à pista a 5,6 m/s e aos pinos a 3,6 m/s (quadro 137); 3 de 10 pinos |
| `boliche_lancamento_script_francisco.blend` | a bola é animada e empurrada 1,4 m entre os quadros 1 e 5 (v = 1,4 m ÷ 4/24 s = 8,4 m/s); no quadro 6 a física assume e ela mantém a velocidade (1ª lei de Newton) | sai a 8,4 m/s e chega aos pinos a 6,0 m/s (quadro 72); 4 de 10 pinos |
| `tanque_agua_fluido_francisco.blend` | fluido Mantaflow: uma entrada de líquido (*Flow*/Inflow) e cinco obstáculos (*Effectors*) num domínio de 2,4 × 1,2 × 1,5 m, resolução 56 | a água aparece desde o quadro 15 e enche o tanque |

A técnica do script do Francisco (liga e desliga o modo *Animado*, `rigid_body.kinematic`, com quadros-chave) é a forma mais simples de dar velocidade inicial a um corpo rígido no Blender, que não tem um campo de "velocidade inicial". A massa da bola mostra duas ideias de Newton. Primeiro, ela **não muda o movimento antes do choque**: com 7 kg ou com 0,5 kg, a bola sai a 8,4 m/s e chega aos pinos com a mesma velocidade, porque o atrito e a gravidade são proporcionais à massa, e a aceleração (F/m) não depende dela. Segundo, ela **muda muito o choque**: o momento linear p = m·v da bola de 0,5 kg a 6,0 m/s é 3,0 kg·m/s, contra 42 kg·m/s da bola de 7 kg. Como cada pino tem 1,5 kg, a bola leve perde quase toda a velocidade nos primeiros pinos. Medido no Blender: com 7 kg a bola do script fazia strike (10 de 10) e a da rampa derrubava 5; com 0,5 kg, derrubam 4 e 3. O atrito com a pista freia a bola cerca de 0,9 m/s a cada segundo na cena do script e 0,4 m/s por segundo na da rampa.

O tanque usa o cache *Replay*: a água é calculada enquanto a cena toca, então funciona sem *bake* e sem guardar centenas de megabytes (compare com a §4.1). Em troca, a primeira reprodução é mais lenta.

## 6. Resultados obtidos com `simulacao_numerica.py`

**Lançamento (v₀ = 20 m/s, θ = 45°).** Solução exata: R = 40,775 m.

| Δt (s) | R por Euler (m) | Erro |
|---|---|---|
| 0,1 | 39,353 | 3,49 % |
| 0,05 | 40,065 | 1,74 % |
| 0,01 | 40,633 | 0,35 % |
| 0,001 | 40,761 | 0,03 % |

O erro cai proporcionalmente a Δt: dividir o passo por 10 divide o erro por 10, o comportamento esperado de um método de primeira ordem. Com arrasto do ar quadrático (k = 0,01 m⁻¹), o alcance cai para **31,3 m (−23 %)**, por isso as fórmulas ideais são apenas uma aproximação.

![Trajetórias analítica, numérica e com arrasto; erro no alcance em função de Δt](../03_CODIGO/resultados/lancamento.png)

**Colisão frontal bola (6,35 kg, 8 m/s) × pino (1,5 kg, parado).**

| e | Bola depois | Pino depois | Momento total | E_c perdida |
|---|---|---|---|---|
| 1,0 | 4,94 m/s | 12,94 m/s | 50,8 kg·m/s | 0 % |
| 0,7 | 5,40 m/s | 11,00 m/s | 50,8 kg·m/s | 9,7 % |
| 0,5 | 5,71 m/s | 9,71 m/s | 50,8 kg·m/s | 14,3 % |
| 0,0 | 6,47 m/s | 6,47 m/s | 50,8 kg·m/s | 19,1 % |

O momento se conserva em todos os casos. O coeficiente de restituição só muda a divisão da velocidade e a quantidade de energia dissipada. Como a bola é cerca de 4 vezes mais pesada que o pino, ela segue em frente e consegue derrubar vários pinos em sequência.

## 7. Limites dos modelos

- As fórmulas ideais desprezam o ar, a rotação e as deformações.
- O motor do Blender foi feito para parecer realista em animações, não para medições: atrito, restituição e forma de colisão são aproximações, e os resultados dependem do passo de tempo e da versão.
- O carrossel é um modelo de movimento circular uniforme; não avalia estrutura, fixação nem segurança de brinquedos reais.
- Validar uma simulação é compará-la com uma solução conhecida (como na seção 6), testar casos-limite (ω = 0, e = 0, e = 1) e variar um parâmetro de cada vez.

## 8. Perguntas para discussão

1. Se v₀ dobrar, o que acontece com o alcance ideal? E com a altura máxima?
2. Por que a bola de boliche continua andando depois de bater no primeiro pino?
3. Em uma colisão com e = 0, o momento total se conserva? E a energia cinética?
4. Por que dobrar ω tem um efeito maior na força do carrossel do que dobrar r?
5. O que muda no resultado do Blender se reduzirmos os subpassos de 20 para 2? Por quê?

## 9. Créditos

| Integrante | Contribuições registradas | Parte na apresentação |
|---|---|---|
| Estevão Souza Araújo | apresentação | abertura, o Blender, Física no Blender e parque de diversões (≈ 20 min) |
| Francisco Daniel Bento dos Santos | estrutura e design originais dos slides, primeiros slides sobre o Blender e os filmes, imagem de capa do parque, GIF do boliche e as ideias e cenas originais do Blender: `boliche_rampa`, `boliche_lancamento_script` (com script em Python) e `tanque_agua_fluido` | leis de Newton, queda livre e lançamento oblíquo com o simulador (≈ 17 min) |
| Jasmine de Sá Araujo | pesquisa complementar de fontes, organização da entrega, testes e correção das cenas e repositório no GitHub | colisões, boliche no Blender, métodos numéricos, código e resultados (≈ 17 min) |

Limites, síntese e perguntas ficam com os três (≈ 6 min).

## 10. Referências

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

---
title: "Roteiro da apresentação — 60 minutos"
subtitle: "Simulação física usando o Blender — UnDF · Bases da Engenharia de Software V — Física · Turma 2026.2"
---

**Integrantes:** Estevão Souza Araújo, Francisco Daniel Bento dos Santos e Jasmine de Sá Araujo

**Professor:** Gustavo Garcia de Melo · **Disciplina:** Bases da Engenharia de Software V — Física · **Turma:** 2026.2 (5º semestre)

**Primeira apresentação** · **Início:** 9h00 · **Tempo:** 60 min (tolerância de 50 a 70 min) · **Slides:** 19

| Bloco | Tempo | Slides / demo | Apresentador(a) |
|---|---|---|---|
| 1. Abertura e Blender | 0–8 min | 1–4 | Estevão |
| 2. Física no Blender | 8–14 min | 5–7 | Estevão |
| 3. Newton e queda livre | 14–22 min | 8–9 | Francisco |
| 4. Lançamento oblíquo + simulador | 22–31 min | 10 + `02_APRESENTACAO/simulador.html` | Francisco |
| 5. Colisões, energia e boliche | 31–40 min | 11–12 + GIF + Blender | Jasmine |
| 6. Métodos numéricos, código e resultados | 40–48 min | 13–15 + `simulacao_numerica.py` | Jasmine |
| 7. Parque de diversões | 48–54 min | 17 + `02_APRESENTACAO/parque.html` | Estevão |
| 8. Limites, síntese e perguntas | 54–60 min | 16, 18–19 | Todos |

## 1. Abertura e Blender (8 min · slides 1–4) — Estevão
Apresentar o grupo e o objetivo: usar simulação para estudar Física. Diferenciar **modelagem** (forma), **animação** (movimento desenhado quadro a quadro) e **simulação** (movimento calculado por leis físicas). Citar os filmes como exemplos de uso profissional do Blender (*Flow* ganhou o Oscar de animação de 2025).
**Pergunta à turma:** qual a diferença entre uma bola animada à mão e uma bola cujo movimento é calculado pela gravidade?

## 2. Física no Blender (6 min · slides 5–7) — Estevão
Corpos ativos × passivos; gravidade (0, 0, −9,81) por ser Z o eixo vertical; tecido, fluidos e campos de força. Mencionar que tudo pode ser montado por Python. **Demo (fluido):** abrir `04_CENAS_BLENDER/francisco/tanque_agua_fluido_francisco.blend` e dar Play. A água é calculada enquanto toca (cache *Replay*), então vale abrir e dar Play uma vez antes da aula, para a reprodução ficar rápida.

## 3. Newton e queda livre (8 min · slides 8–9) — Francisco
Três leis com os exemplos do boliche. Escrever no quadro: y = y₀ + v₀t − gt²/2. Exemplo: em 2 s, a queda é de 19,6 m.

**Demo (1ª lei, cena do Francisco):** abrir `04_CENAS_BLENDER/francisco/boliche_lancamento_script_francisco.blend` e dar Play: a bola é empurrada até o quadro 5 (8,4 m/s) e depois segue sozinha, só freada pelo atrito. Com a bola de 0,5 kg pedida pelo professor, ela derruba 4 pinos. Comentar: com 7 kg (valor do Francisco) a velocidade seria a mesma, mas o momento p = m·v seria 14 vezes maior, e ela fazia strike.

## 4. Lançamento oblíquo (9 min · slide 10 + simulador) — Francisco
Decompor v₀ e deduzir R = v₀²·sen(2θ)/g. **Demo:** abrir `02_APRESENTACAO/simulador.html` (link no slide 14); com 20 m/s e 45°, mostrar R = 40,77 m. Mudar para 10 m/s (R cai para 10,19 m: um quarto). Variar θ para mostrar que 30° e 60° têm o mesmo alcance.

## 5. Colisões, energia e boliche (9 min · slides 11–12) — Jasmine
p = mv, impulso e restituição. Energia cinética e dissipação. **Demo:** mostrar o GIF e, no Blender, rodar `03_CODIGO/blender/blender_boliche.py` (ou exibir o vídeo gravado no ensaio). Ler no console o quadro de impacto e o número de pinos derrubados.

## 6. Métodos numéricos, código e resultados (8 min · slides 13–15) — Jasmine
Explicar Euler semi-implícito e o papel do Δt. Rodar `python 03_CODIGO/python/simulacao_numerica.py` ao vivo e mostrar a tabela de convergência (erro de 3,49 % com Δt = 0,1 s; 0,03 % com Δt = 0,001 s) e o efeito do arrasto (−23 %). No slide 15, comentar a colisão: o momento se conserva e a energia perdida depende de *e*.

## 7. Parque de diversões (6 min · slide 17 + parque.html) — Estevão
v = ωr, a = ω²r, F = mω²r. **Demo:** r = 4 m, ω = 1 rad/s, m = 60 kg → 240 N. Dobrar r → 480 N; voltar e dobrar ω → 960 N. Destacar que a força aponta para o centro. No Blender, rodar `03_CODIGO/blender/blender_carrossel.py`: o passageiro da borda (a = 7,2 m/s² > μg = 3,9 m/s²) escorrega e o do centro (2,4 m/s²) fica, mostrando que a força necessária cresce com r. Fechar abrindo `04_CENAS_BLENDER/parque.blend` e dando Play: gira-gira, balanço (pêndulo) e escorregador (plano inclinado) funcionando juntos.

## 8. Limites, síntese e perguntas (6 min · slides 16 e 18) — todos
O que a simulação prova e o que não prova; como validar (comparar com fórmula, testar casos-limite, mudar uma variável por vez). Mostrar as fontes e o repositório. Abrir para perguntas.

## Checklist antes das 9h
- [ ] Computador da sala: abrir `02_APRESENTACAO/index.html`, `02_APRESENTACAO/simulador.html` e `02_APRESENTACAO/parque.html` (com internet para as fontes e o logotipo).
- [ ] Python 3 instalado para `simulacao_numerica.py`.
- [ ] Blender aberto com o script já testado e um vídeo da simulação como plano B.
- [ ] Ensaiar com cronômetro: Estevão ≈ 20 min, Francisco ≈ 17 min, Jasmine ≈ 17 min, perguntas ≈ 6 min.

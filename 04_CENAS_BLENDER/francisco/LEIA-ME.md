# Cenas de Francisco Daniel Bento dos Santos

As ideias são do Francisco: boliche com rampa, boliche lançado por script e tanque de água. As cenas originais dele (Blender 3.0) funcionavam, mas tinham alguns problemas:
- a bola tinha 2 m de diâmetro;
- eram só 6 pinos;
- a bola caía no vazio no fim da pista;
- o tanque dependia de 560 MB de cache.

Por isso as três cenas foram **refeitas pelo script `03_CODIGO/blender/cenas_francisco.py`**, mantendo as ideias e os valores dele para a bola (atrito 0,15 e restituição 0,05). A massa da bola agora é **0,5 kg**, pedida pelo professor; o Francisco usava 7 kg. Para mudar, edite `BOLA_MASSA` no início do script. O trecho de código original do Francisco também foi mantido.

| Arquivo | O que mostra | Resultado medido no Blender 5.3 |
|---|---|---|
| `boliche_rampa_francisco.blend` | A bola é solta a 2,9 m de altura, cai sobre uma rampa curva de 2,5 m (queda livre), desce (plano inclinado) e rola pela pista. A energia potencial vira cinética. | Chega à pista a ≈ 5,6 m/s. O atrito a freia até ≈ 3,6 m/s, ela atinge o pino 1 no quadro 137 (5,7 s) e derruba 3 dos 10 pinos. |
| `boliche_lancamento_script_francisco.blend` | Ideia e código do Francisco: a bola é empurrada por animação (modo *Animado*) nos quadros 1 a 5 e, no quadro 6, a física assume. Ela continua com a velocidade que tinha (1ª lei de Newton). | Sai a 8,4 m/s (1,4 m em 4 quadros), chega ao pino 1 no quadro 72 (3,0 s) a ≈ 6,0 m/s e derruba 4 dos 10 pinos. |
| `tanque_agua_fluido_francisco.blend` | Mantaflow: uma torneira (*Flow*, Inflow) enche um tanque de vidro com 5 obstáculos (*Effectors*). Domínio com resolução 56 e 150 quadros. | A água aparece desde o quadro 15 e enche o tanque. Usa o cache *Replay*, que calcula enquanto a cena toca, então **não precisa de Bake**. |

Os números completos estão em `03_CODIGO/resultados/francisco_*.txt`.

Medidas oficiais (USBC):
- bola de 21,7 cm;
- pinos de 38,1 cm e 1,5 kg, em triângulo com 30,5 cm entre centros;
- 18,29 m da linha de falta ao pino 1.

A cena tem canaletas, fosso e paredes no fim da pista.

## Como abrir

1. Abra o `.blend` e aperte a barra de espaço (Play) com o mouse sobre a janela 3D. As cenas abrem na aba *Layout*, pela câmera, e nos boliches a câmera segue a bola.
   - Nos boliches, a física já vem gravada (*bake*) no arquivo e toca na hora. Para mudar algum valor e simular de novo: *Propriedades da Cena › Ambiente para corpos rígidos › Cache › Excluir todos os Bakes*.
   - Todas as cenas estão em *Reproduzir › Sincronizar › Reproduzir todos os quadros*. Se o Blender pular quadros, a física para.
2. **Tanque de água:** na primeira vez que der Play, a água é calculada enquanto toca, por isso fica mais lenta. Da segunda vez em diante, fica fluida. Os arquivos calculados ficam em `cache_tanque_agua/`, ao lado do `.blend`. Essa pasta não vai para o GitHub e é recriada sozinha.
3. A imagem `HdrOutdoorFieldBaseballDayClear001_JPG_4K.JPG` é o céu do tanque (aparece no modo de render).

## Atenção

O arquivo `tanque_agua.blend` que está em `extras_francisco_originais` é o ORIGINAL do Francisco. Ele só mostra a água com as pastas de cache do `meu blender.rar` ao lado. Para apresentar, use as cenas desta pasta.

## Recriar as cenas

O script refaz só as duas cenas de boliche (`CENAS = ["rampa", "lancamento"]`) e termina mostrando o boliche com script. O tanque de água não usa a bola; para refazê-lo também, use `CENAS = ["tanque", "rampa", "lancamento"]`.

No Blender, clique em *Arquivo › Novo › Geral*. Depois vá à aba *Scripting*, abra `03_CODIGO/blender/cenas_francisco.py` e aperte Alt+P. O script monta, testa e salva as cenas escolhidas nesta pasta.

# Cenas de Francisco Daniel Bento dos Santos

Cenas feitas no Blender 3.0 e testadas também no Blender 5.3.

| Arquivo | O que mostra | Resultado do teste |
|---|---|---|
| `boliche_rampa_francisco.blend` | A bola cai de 15 m sobre uma rampa, desce e entra na pista. É a energia potencial virando energia cinética e depois colisões. | Funciona. A bola chega à pista por volta do quadro 60 e derruba os 6 pinos (strike). |
| `boliche_lancamento_script_francisco.blend` | A bola é empurrada por animação nos quadros 1 a 5 e, no quadro 6, a física assume (1ª lei de Newton). O script está em `03_CODIGO/blender/boliche_lancamento_francisco.py`. | Funciona. A bola sai a cerca de 11 m/s e derruba 5 dos 6 pinos. Um pino escorrega para fora da pista sem tombar. |
| `tanque_agua_fluido_francisco.blend` | Simulação de líquido com o Mantaflow: uma torneira (Inflow) enche um tanque com obstáculos (Effectors). Domínio com resolução 100, quadros 1 a 250. | Funciona **desde que** as pastas `config/`, `data/` e `mesh/` (a simulação já calculada, cerca de 560 MB) estejam nesta mesma pasta. |

Configuração comum às duas cenas de boliche:
- 24 quadros por segundo e 250 quadros;
- 10 subpassos e 10 iterações do Bullet;
- bola de 7 kg com colisão de esfera;
- 6 pinos de 1,5 kg com colisão *Convex Hull*.

## Como abrir

1. Abra o `.blend` no Blender e aperte a barra de espaço (Play).
2. **Tanque de água:** a simulação de 560 MB não vai para o GitHub, porque passa do limite de tamanho. Há duas formas de ver a água:
   - copiar as pastas `config/`, `data/` e `mesh/` do arquivo original do Francisco (`meu_blender.rar`) para esta pasta;
   - ou recalcular: selecione o domínio (`Cubo.003`) e vá em *Propriedades de Física › Cache › Bake All*. Pode levar vários minutos.
3. A imagem `HdrOutdoorFieldBaseballDayClear001_JPG_4K.JPG` é o céu (HDRI) do tanque e precisa ficar ao lado do `.blend`.

## Observações

- A escala não é a real: a bola tem 2 m de diâmetro e os pinos 1,5 m de altura. A física funciona igual, mas os números de velocidade não podem ser comparados com um boliche de verdade.
- O boliche real tem 10 pinos. Estas cenas usam 6.
- Na cena do script, a bola chega ao fim da pista por volta do quadro 90 e cai da borda.

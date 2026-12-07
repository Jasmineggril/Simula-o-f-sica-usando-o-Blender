# -*- coding: utf-8 -*-
"""
Lançamento da bola de boliche (script de Francisco Daniel Bento dos Santos)
==========================================================================

Cena: 04_CENAS_BLENDER/francisco/boliche_lancamento_script_francisco.blend
(o script já vem dentro dela, no editor de texto, com o nome "Text").

Ideia física
------------
A bola começa "cinemática" (animada à mão, sem física) e é empurrada 3 m
entre os quadros 1 e 5. No quadro 6 ela passa a ser um corpo rígido ATIVO:
o Bullet assume e mantém a velocidade que ela tinha (1ª lei de Newton).
Com 3 m em 4 quadros a 24 fps, a bola sai com v ≈ 3 / (4/24) = 18 m/s
de velocidade média de empurrão; medida no teste, ela rola a cerca de
11 m/s depois do atrito e dos primeiros contatos e derruba 5 dos 6 pinos.

  massa 7,0 kg (bola de boliche real: 4,5 a 7,3 kg)
  atrito 0,15 (pista encerada)    restituição 0,05 (quase não quica)

Como usar
---------
Abra a cena, vá na aba Scripting, selecione o texto "Text" (ou abra este
arquivo) e clique em Executar script (Alt+P). Depois volte ao quadro 1 e
aperte a barra de espaço.

Testado no Blender 3.0 (versão em que a cena foi feita) e no Blender 5.3.
"""
import bpy

# A bola precisa se chamar "Esfera UV" (nome que o Blender dá em português).
obj = bpy.data.objects["Esfera UV"]
rb = obj.rigid_body

# Propriedades físicas da bola
rb.mass = 7.0                 # kg
rb.collision_shape = 'SPHERE' # colisão como esfera perfeita
rb.friction = 0.15            # coeficiente de atrito
rb.restitution = 0.05         # coeficiente de restituição (bounciness)

# Quadro 1: bola animada (cinemática), na posição inicial
inicio = 1
bpy.context.scene.frame_set(inicio)
rb.kinematic = True
obj.keyframe_insert(data_path="rigid_body.kinematic", frame=inicio)
obj.keyframe_insert(data_path="location", frame=inicio)

# Quadro 5: bola empurrada 3 m no eixo X
pos_inicial = obj.location.copy()
obj.location.x = pos_inicial.x + 3
obj.keyframe_insert(data_path="location", frame=5)

# Quadro 6: a física assume (corpo rígido ativo)
bpy.context.scene.frame_set(6)
rb.kinematic = False
obj.keyframe_insert(data_path="rigid_body.kinematic", frame=6)

bpy.context.scene.frame_set(1)

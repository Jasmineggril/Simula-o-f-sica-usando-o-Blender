"""Cena de boliche com corpos rígidos — Blender 3.x / 4.x.

Como executar
  • Interface: aba Scripting > Open > este arquivo > Run Script; depois aperte Play (barra de espaço).
  • Terminal (sem interface, imprime quantos pinos caíram):
        blender --background --python 03_CODIGO/blender/blender_boliche.py -- --simular

O script cria uma CENA NOVA chamada "Boliche_Fisica"; a cena que estava aberta não é apagada.

Grandezas físicas (aproximadas das medidas oficiais de boliche de 10 pinos):
  • bola: raio 0,109 m, massa 6,35 kg (14 lb);
  • pino: altura 0,381 m, diâmetro máximo 0,121 m, massa 1,5 kg;
  • pinos em triângulo equilátero com 0,305 m entre centros;
  • a bola é solta a h ≈ 1,65 m de altura numa rampa de 30°: pela conservação da energia, chega à pista com
    v = √(10gh/7) ≈ 4,8 m/s se rolar sem deslizar (esfera maciça), ou √(2gh) ≈ 5,7 m/s se só deslizar.
O pino é aproximado por um cilindro e os coeficientes de atrito/restituição são estimativas,
por isso o resultado é uma simulação didática, não uma medição.
"""
import math
import sys

import bpy
from mathutils import Vector

# ----------------------------- parâmetros ----------------------------------
FPS = 60
QUADROS = 240                  # 4 s de simulação
G = 9.81                       # m/s²

BOLA_RAIO, BOLA_MASSA = 0.109, 6.35
RAMPA_ANGULO = 30.0            # graus
RAMPA_COMPRIMENTO = 3.6        # m  → altura h = 3,6·sen 30° = 1,8 m
RAMPA_PE_Y = -4.0              # posição (eixo Y) do pé da rampa sobre a pista

PINO_ALTURA, PINO_RAIO, PINO_MASSA = 0.381, 0.0605, 1.5
PINO_ESPACAMENTO = 0.305       # m entre centros
PISTA_LARGURA, PISTA_COMPRIMENTO = 1.054, 10.0

PINO_FRENTE_Y = 2.0            # posição do pino 1 no eixo Y


# ----------------------------- utilidades ----------------------------------
def nova_cena(nome="Boliche_Fisica"):
    """Cria uma cena vazia e a torna ativa (não apaga a cena anterior)."""
    if bpy.context.window is None:
        # Modo --background: não há janela para trocar de cena; usa a cena do arquivo
        # inicial (que não é salvo) e remove apenas os objetos dela.
        cena = bpy.context.scene
        for obj in list(cena.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        cena.name = nome
        return cena
    if nome in bpy.data.scenes:
        bpy.data.scenes.remove(bpy.data.scenes[nome])
    cena = bpy.data.scenes.new(nome)
    bpy.context.window.scene = cena
    return cena


def material(nome, cor):
    mat = bpy.data.materials.get(nome) or bpy.data.materials.new(name=nome)
    mat.diffuse_color = (*cor, 1.0)
    return mat


def corpo_rigido(obj, tipo, massa=1.0, atrito=0.5, restituicao=0.2, forma="CONVEX_HULL"):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.rigidbody.object_add()
    rb = obj.rigid_body
    rb.type = tipo
    rb.collision_shape = forma
    rb.mass = massa
    rb.friction = atrito
    rb.restitution = restituicao
    rb.use_margin = True
    rb.collision_margin = 0.002
    obj.select_set(False)
    return rb


# ----------------------------- montagem ------------------------------------
def montar_cena():
    cena = nova_cena()
    cena.render.fps = FPS
    cena.sync_mode = "NONE"          # tocar todos os quadros: a física não pode pular quadro
    cena.frame_start, cena.frame_end = 1, QUADROS
    cena.use_gravity = True
    cena.gravity = (0.0, 0.0, -G)

    madeira = material("Pista madeira", (0.55, 0.36, 0.18))
    branco = material("Pinos", (0.92, 0.92, 0.92))
    azul = material("Bola", (0.07, 0.30, 0.85))

    # Pista: corpo PASSIVO; topo em z = 0.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.05))
    pista = bpy.context.object
    pista.name = "Pista"
    pista.scale = (PISTA_LARGURA, PISTA_COMPRIMENTO, 0.10)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    pista.data.materials.append(madeira)
    corpo_rigido(pista, "PASSIVE", atrito=0.2, restituicao=0.1, forma="BOX")

    # Pinos: triângulo de 4 fileiras (1+2+3+4 = 10), ponta voltada para a bola.
    passo_y = PINO_ESPACAMENTO * math.sin(math.radians(60))
    pinos = []
    for fileira in range(4):
        for j in range(fileira + 1):
            x = (j - fileira / 2) * PINO_ESPACAMENTO
            y = PINO_FRENTE_Y + fileira * passo_y
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=PINO_RAIO, depth=PINO_ALTURA,
                                                location=(x, y, PINO_ALTURA / 2))
            pino = bpy.context.object
            pino.name = f"Pino_{len(pinos) + 1:02d}"
            pino.data.materials.append(branco)
            corpo_rigido(pino, "ACTIVE", massa=PINO_MASSA, atrito=0.4, restituicao=0.5)
            pinos.append(pino)

    # Rampa: corpo PASSIVO inclinado; o pé fica sobre a pista em y = RAMPA_PE_Y.
    th = math.radians(RAMPA_ANGULO)
    normal = Vector((0, math.sin(th), math.cos(th)))
    def ponto(s_):  # ponto da superfície a s_ metros do pé da rampa
        return Vector((0, RAMPA_PE_Y - s_ * math.cos(th), s_ * math.sin(th)))
    centro = ponto(RAMPA_COMPRIMENTO / 2) - 0.05 * normal
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro, rotation=(-th, 0, 0))
    rampa = bpy.context.object
    rampa.name = "Rampa"
    rampa.scale = (PISTA_LARGURA, RAMPA_COMPRIMENTO, 0.10)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    rampa.data.materials.append(madeira)
    corpo_rigido(rampa, "PASSIVE", atrito=0.5, restituicao=0.1, forma="BOX")

    # Bola: solta em repouso no alto da rampa; a gravidade faz o resto.
    inicio = ponto(RAMPA_COMPRIMENTO - 0.3) + (BOLA_RAIO + 0.002) * normal
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=BOLA_RAIO, location=inicio)
    bola = bpy.context.object
    bola.name = "Bola"
    bola.data.materials.append(azul)
    bpy.ops.object.shade_smooth()
    corpo_rigido(bola, "ACTIVE", massa=BOLA_MASSA, atrito=0.5, restituicao=0.3, forma="SPHERE")
    y0 = RAMPA_PE_Y

    mundo = cena.rigidbody_world
    mundo.substeps_per_frame = 20
    mundo.solver_iterations = 20
    mundo.point_cache.frame_start = 1
    mundo.point_cache.frame_end = QUADROS

    # Câmera e luz.
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 6))
    bpy.context.object.data.energy = 3.0
    bpy.ops.object.camera_add(location=(6.0, -2.0, 2.6))  # vista lateral: rampa, pista e pinos
    cam = bpy.context.object
    alvo = Vector((0, -2.0, 0.4))
    cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
    cena.camera = cam

    cena.frame_set(1)
    return cena, bola, pinos


# ----------------------------- análise -------------------------------------
def simular_e_contar(cena, bola, pinos):
    """Avança a simulação quadro a quadro e conta pinos com inclinação > 45°."""
    eixo_z = Vector((0, 0, 1))
    impacto = None
    for f in range(1, QUADROS + 1):
        cena.frame_set(f)
        if impacto is None:
            dg = bpy.context.evaluated_depsgraph_get()
            yb = bola.evaluated_get(dg).matrix_world.translation.y
            if yb + BOLA_RAIO >= PINO_FRENTE_Y - PINO_RAIO:
                impacto = f
    dg = bpy.context.evaluated_depsgraph_get()
    caidos = 0
    for p in pinos:
        up = p.evaluated_get(dg).matrix_world.to_3x3() @ eixo_z
        if math.degrees(up.angle(eixo_z)) > 45:
            caidos += 1
    h = (RAMPA_COMPRIMENTO - 0.3) * math.sin(math.radians(RAMPA_ANGULO))
    v_rola, v_desliza = math.sqrt(10 * G * h / 7), math.sqrt(2 * G * h)
    print("-" * 60)
    print(f"Altura de queda na rampa: h = {h:.2f} m (energia potencial m·g·h = {BOLA_MASSA * G * h:.0f} J)")
    print(f"Velocidade prevista no pé da rampa: {v_rola:.2f} m/s (rolando) a {v_desliza:.2f} m/s (deslizando)")
    if impacto:
        print(f"Impacto com o primeiro pino no quadro {impacto} (t ≈ {(impacto - 1) / FPS:.2f} s)")
    print(f"Pinos derrubados: {caidos} de {len(pinos)}")
    print("-" * 60)
    cena.frame_set(1)
    return caidos


if __name__ == "__main__":
    cena, bola, pinos = montar_cena()
    argumentos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--simular" in argumentos or bpy.app.background:
        simular_e_contar(cena, bola, pinos)
    else:
        print("Cena 'Boliche_Fisica' criada. Aperte Play na linha do tempo para ver a simulação.")

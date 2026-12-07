"""Parque de diversões com física — Blender 3.x / 4.x / 5.x.

Monta, numa cena nova chamada "Parque_Fisica", um parque em estilo low-poly com três brinquedos
que funcionam por leis físicas:

  • GIRA-GIRA  (movimento circular): plataforma gira a ω = 2,6 rad/s com dois "passageiros".
      O atrito só segura quem está a r ≤ μg/ω² ≈ 0,58 m do centro:
      r = 0,5 m → fica;  r = 1,3 m → escorrega para fora.
  • BALANÇO    (pêndulo simples): ângulo θ(t) calculado por este script com o método de Euler
      semi-implícito para θ'' = −(g/L)·sen θ. Dois balanços com amplitudes de 15° e 35° oscilam
      quase juntos: T ≈ 2π√(L/g) quase não depende da amplitude (isocronismo).
  • ESCORREGADOR (plano inclinado com atrito): uma caixa desce sozinha quando tg θ > μ;
      a = g(sen θ − μ cos θ).

Como executar: aba Scripting › Abrir › este arquivo › Executar script; depois Play (barra de espaço).
Os valores previstos aparecem em Janela › Alternar console do sistema.
"""
import math

import bpy
from mathutils import Vector

G = 9.81
FPS = 30
QUADROS = 300  # 10 s

# --------------------------------------------------------------------------- utilidades
_mats = {}


def mat(nome, cor):
    if nome in _mats:
        return _mats[nome]
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.diffuse_color = (*cor, 1.0)
    try:
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*cor, 1.0)
    except Exception:
        pass
    _mats[nome] = m
    return m


AREIA = (0.85, 0.6, 0.25)
GRAMA = (0.36, 0.55, 0.22)
CALCADA = (0.82, 0.8, 0.72)
AZUL = (0.12, 0.55, 0.72)
VERMELHO = (0.72, 0.18, 0.25)
AMARELO = (0.95, 0.78, 0.2)
MADEIRA = (0.55, 0.36, 0.2)
FOLHA = (0.42, 0.6, 0.25)
METAL = (0.75, 0.78, 0.8)

COLECOES = {}


def colecao(nome):
    if nome not in COLECOES:
        c = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(c)
        COLECOES[nome] = c
    return COLECOES[nome]


def guardar(obj, grupo):
    c = colecao(grupo)
    for antiga in list(obj.users_collection):
        antiga.objects.unlink(obj)
    c.objects.link(obj)
    return obj


def caixa(nome, loc, tam, cor, rot=(0, 0, 0), grupo="Parque"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = nome
    o.scale = tam
    o.data.materials.append(mat(str(cor), cor))
    return guardar(o, grupo)


def cilindro(nome, loc, raio, altura, cor, rot=(0, 0, 0), vertices=12, grupo="Parque"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=raio, depth=altura, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = nome
    o.data.materials.append(mat(str(cor), cor))
    return guardar(o, grupo)


def barra(nome, a, b, raio, cor, grupo="Parque"):
    """Cilindro ligando os pontos a e b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cilindro(nome, (a + b) / 2, raio, d.length, cor, grupo=grupo)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def aplicar_escala(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.select_set(False)


def corpo(o, tipo, massa=1.0, atrito=0.5, forma="BOX"):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.rigidbody.object_add()
    rb = o.rigid_body
    rb.type, rb.collision_shape, rb.mass = tipo, forma, massa
    rb.friction, rb.restitution = atrito, 0.0
    o.select_set(False)
    return rb


def filho(o, pai):
    bpy.context.view_layer.update()
    o.parent = pai
    o.matrix_parent_inverse = pai.matrix_world.inverted()


def keyframes(obj, indice, valores):
    """Grava rotation_euler[indice] quadro a quadro, com interpolação linear."""
    prefs = bpy.context.preferences.edit
    antes = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        for f, v in enumerate(valores, start=1):
            obj.rotation_euler[indice] = v
            obj.keyframe_insert(data_path="rotation_euler", index=indice, frame=f)
    finally:
        prefs.keyframe_new_interpolation_type = antes


# --------------------------------------------------------------------------- cenário
def cenario():
    caixa("Grama", (0, 0, -0.05), (46, 34, 0.1), GRAMA)
    chao = bpy.context.object
    aplicar_escala(chao)
    corpo(chao, "PASSIVE", atrito=0.6)
    caixa("Calcada_frente", (0, -11.5, 0.01), (44, 3, 0.02), CALCADA)
    caixa("Calcada_fundo", (0, 9.5, 0.01), (44, 3, 0.02), CALCADA)
    caixa("Calcada_lateral", (17, -1, 0.01), (3, 18, 0.02), CALCADA)

    for nome, cx in (("A", -7.0), ("B", 7.0)):
        caixa(f"Areia_{nome}", (cx, 0, 0.01), (11, 8, 0.02), AREIA)
        x0, x1, y0, y1, h = cx - 5.5, cx + 5.5, -4.0, 4.0, 0.3
        caixa(f"Cerca_{nome}_fundo", (cx, y1, h), (11.2, 0.15, 0.6), AZUL)
        caixa(f"Cerca_{nome}_esq", (x0, 0, h), (0.15, 8, 0.6), AZUL)
        caixa(f"Cerca_{nome}_dir", (x1, 0, h), (0.15, 8, 0.6), AZUL)
        caixa(f"Cerca_{nome}_frente1", (cx - 3.1, y0, h), (5, 0.15, 0.6), AZUL)  # vão de entrada
        caixa(f"Cerca_{nome}_frente2", (cx + 3.1, y0, h), (5, 0.15, 0.6), AZUL)

    # Árvores em volta.
    pos = [(x, -14.5) for x in range(-21, 22, 2)] + [(x, 13.5) for x in range(-21, 22, 2)]
    pos += [(-21.5, y) for y in range(-12, 13, 2)] + [(21.5, y) for y in range(-12, 13, 2)]
    pos += [(x, -6.5) for x in range(-12, 13, 2) if abs(abs(x) - 7) > 1]
    for i, (x, y) in enumerate(pos):
        cilindro(f"Tronco_{i:03d}", (x, y, 0.5), 0.12, 1.0, MADEIRA, vertices=8, grupo="Arvores")
        caixa(f"Copa_{i:03d}", (x, y, 1.45), (1.0, 1.0, 1.1), FOLHA, grupo="Arvores")

    # Bancos.
    for i, x in enumerate((-12, -4, 4, 12)):
        caixa(f"Banco_{i}_assento", (x, -9.6, 0.45), (1.6, 0.45, 0.08), AMARELO)
        caixa(f"Banco_{i}_encosto", (x, -9.4, 0.75), (1.6, 0.08, 0.4), VERMELHO)
        for dx in (-0.65, 0.65):
            caixa(f"Banco_{i}_pe{dx:+.0f}", (x + dx, -9.6, 0.22), (0.08, 0.4, 0.44), MADEIRA)

    # Barracas no fundo.
    cores = (AZUL, VERMELHO, AMARELO, (0.3, 0.65, 0.45))
    for i, x in enumerate(range(-14, 15, 4)):
        caixa(f"Barraca_{i}_balcao", (x, 11.2, 0.45), (1.8, 0.8, 0.9), MADEIRA, grupo="Barracas")
        for dx in (-0.85, 0.85):
            cilindro(f"Barraca_{i}_poste{dx:+.0f}", (x + dx, 11.5, 1.2), 0.05, 2.4, METAL, grupo="Barracas")
        caixa(f"Barraca_{i}_telhado", (x, 11.3, 2.45), (2.1, 1.3, 0.1), cores[i % 4],
              rot=(math.radians(-12), 0, 0), grupo="Barracas")


def torre(nome, cx, cy):
    for dx in (-0.7, 0.7):
        for dy in (-0.7, 0.7):
            cilindro(f"{nome}_poste", (cx + dx, cy + dy, 1.2), 0.07, 2.4, AZUL, vertices=8)
    caixa(f"{nome}_piso", (cx, cy, 1.2), (1.5, 1.5, 0.1), MADEIRA)
    for dy in (-0.7, 0.7):
        caixa(f"{nome}_grade", (cx, cy + dy, 1.5), (1.4, 0.05, 0.5), AZUL)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.25, depth=0.8, location=(cx, cy, 2.8),
                                    rotation=(0, 0, math.radians(45)))
    telhado = bpy.context.object
    telhado.name = f"{nome}_telhado"
    telhado.data.materials.append(mat(str(VERMELHO), VERMELHO))
    guardar(telhado, "Parque")


# --------------------------------------------------------------------------- brinquedos com física
def escorregador(x0, y, z0, comprimento=2.5, angulo=26.6, mu=0.3):
    th = math.radians(angulo)
    d = Vector((math.cos(th), 0, -math.sin(th)))
    n = Vector((math.sin(th), 0, math.cos(th)))
    topo = Vector((x0, y, z0))
    centro = topo + d * (comprimento / 2) - n * 0.03
    rampa = caixa("Escorregador", centro, (comprimento, 0.6, 0.06), AMARELO, rot=(0, th, 0), grupo="Fisica")
    aplicar_escala(rampa)
    corpo(rampa, "PASSIVE", atrito=1.0)
    for s in (-0.32, 0.32):
        caixa("Escorregador_borda", centro + Vector((0, s, 0.12)), (comprimento, 0.05, 0.22), AZUL, rot=(0, th, 0))
    lado = 0.3
    ini = topo + d * 0.25 + n * (lado / 2 + 0.01)
    crianca = caixa("Crianca_escorregador", ini, (lado, lado, lado), VERMELHO, rot=(0, th, 0), grupo="Fisica")
    aplicar_escala(crianca)
    corpo(crianca, "ACTIVE", massa=25, atrito=mu)
    a = G * (math.sin(th) - mu * math.cos(th))
    L = comprimento - 0.25
    t = math.sqrt(2 * L / a) if a > 0 else float("inf")
    return {"angulo": angulo, "mu": mu, "tg": math.tan(th), "a": a, "t": t, "v": a * t}


def balanco(cx, cy, L=1.8, amplitudes=(15, 35)):
    topo = 2.3
    barra("Balanco_trave", (cx - 2.2, cy, topo), (cx + 2.2, cy, topo), 0.07, AMARELO)
    for sx in (-2.2, 2.2):
        for sy in (-0.9, 0.9):
            barra("Balanco_perna", (cx + sx, cy, topo), (cx + sx * 1.1, cy + sy, 0), 0.07, AMARELO)
    resultados = []
    dt = 1.0 / (FPS * 20)
    for k, amp in enumerate(amplitudes):
        px = cx - 1.0 + 2.0 * k
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(px, cy, topo))
        piv = guardar(bpy.context.object, "Fisica")
        piv.name = f"Balanco_pivo_{amp}graus"
        for sx in (-0.25, 0.25):
            filho(barra("Corrente", (px + sx, cy, topo), (px + sx, cy, topo - L), 0.015, METAL), piv)
        filho(caixa(f"Balanco_assento_{amp}graus", (px, cy, topo - L), (0.6, 0.3, 0.05), VERMELHO), piv)
        # θ'' = −(g/L)·sen θ  integrado com Euler semi-implícito (20 subpassos por quadro).
        th, w, valores, cruzamentos, t = math.radians(amp), 0.0, [], [], 0.0
        for f in range(QUADROS):
            valores.append(th)
            for _ in range(20):
                w_ant = w
                w += -(G / L) * math.sin(th) * dt
                th += w * dt
                t += dt
                if w_ant > 0 >= w:  # extremo do mesmo lado → um período completo
                    cruzamentos.append(t)
        keyframes(piv, 0, valores)
        T_num = (cruzamentos[-1] - cruzamentos[0]) / (len(cruzamentos) - 1) if len(cruzamentos) > 1 else float("nan")
        resultados.append((amp, T_num))
    T0 = 2 * math.pi * math.sqrt(L / G)
    return L, T0, resultados


def gira_gira(nome, cx, cy, omega, raio=1.5, passageiros=(), mu=0.4, rampa=2.0):
    def ang(t):
        return 0.5 * omega / rampa * t * t if t <= rampa else 0.5 * omega * rampa + omega * (t - rampa)

    plat = cilindro(nome, (cx, cy, 0.3), raio, 0.2, VERMELHO, vertices=40, grupo="Fisica")
    if passageiros:
        corpo(plat, "PASSIVE", atrito=1.0, forma="CYLINDER").kinematic = True
    cil = filho
    cil(cilindro(f"{nome}_eixo", (cx, cy, 0.95), 0.07, 1.1, METAL), plat)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.035, location=(cx, cy, 1.5))
    volante = bpy.context.object
    volante.data.materials.append(mat(str(METAL), METAL))
    guardar(volante, "Parque")
    cil(volante, plat)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        px, py = cx + 0.85 * raio * math.cos(a), cy + 0.85 * raio * math.sin(a)
        cil(barra(f"{nome}_barra", (px, py, 0.4), (px, py, 1.15), 0.035, METAL), plat)
        cil(barra(f"{nome}_braco", (px, py, 1.15), (cx, cy, 1.15), 0.03, METAL), plat)
        cil(caixa(f"{nome}_banco", (cx + 0.55 * raio * math.cos(a), cy + 0.55 * raio * math.sin(a), 0.5),
                  (0.5, 0.25, 0.08), AMARELO, rot=(0, 0, a + math.pi / 2)), plat)
    keyframes(plat, 2, [ang(f / FPS) for f in range(QUADROS)])
    info = []
    for r, cor in passageiros:
        p = caixa(f"{nome}_passageiro_r{r}", (cx + r, cy - 0.0, 0.55 + 0.002), (0.25, 0.25, 0.3), cor, grupo="Fisica")
        aplicar_escala(p)
        corpo(p, "ACTIVE", massa=30, atrito=mu)
        a_c = omega ** 2 * r
        info.append((r, a_c, a_c <= mu * G))
    return info


# --------------------------------------------------------------------------- montagem
def montar():
    if bpy.context.window is not None:
        if "Parque_Fisica" in bpy.data.scenes:
            bpy.data.scenes.remove(bpy.data.scenes["Parque_Fisica"])
        cena = bpy.data.scenes.new("Parque_Fisica")
        bpy.context.window.scene = cena
    else:
        cena = bpy.context.scene
        for o in list(cena.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    cena.render.fps = FPS
    cena.sync_mode = "NONE"          # tocar todos os quadros: a física não pode pular quadro
    cena.frame_start, cena.frame_end = 1, QUADROS
    cena.gravity = (0, 0, -G)

    cenario()

    # Área A: duas torres com ponte, escorregador (física) e balanço (pêndulo).
    torre("Torre1", -10.0, 1.8)
    torre("Torre2", -6.5, 1.8)
    caixa("Ponte", (-8.25, 1.8, 1.2), (2.0, 0.8, 0.08), MADEIRA)
    for dy in (-0.4, 0.4):
        caixa("Ponte_corrimao", (-8.25, 1.8 + dy, 1.55), (2.0, 0.05, 0.05), AZUL)
    for i in range(6):  # escada da torre 1
        caixa("Escada_degrau", (-11.0 - i * 0.18, 1.8, 1.1 - i * 0.2), (0.15, 0.7, 0.05), MADEIRA)
    esc = escorregador(-5.75, 1.8, 1.25)
    L, T0, pend = balanco(-7.0, -2.2)

    # Área B: gira-gira com passageiros (física), outro gira-gira e uma torre com escorregador.
    giro = gira_gira("GiraGira1", 4.5, 0.0, omega=2.6, passageiros=((0.5, AZUL), (1.3, AMARELO)))
    gira_gira("GiraGira2", 9.0, -1.5, omega=1.2, raio=1.3)
    torre("Torre3", 9.5, 2.3)
    caixa("Escorregador2", (8.3, 2.3, 0.7), (2.3, 0.6, 0.06), AMARELO, rot=(0, math.radians(-30), 0))

    mundo = cena.rigidbody_world
    mundo.substeps_per_frame = 20
    mundo.solver_iterations = 20
    mundo.point_cache.frame_start, mundo.point_cache.frame_end = 1, QUADROS

    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20), rotation=(math.radians(40), 0, math.radians(30)))
    guardar(bpy.context.object, "Parque").data.energy = 3.5
    bpy.ops.object.camera_add(location=(0, -19.5, 12.5))
    cam = guardar(bpy.context.object, "Parque")
    cam.data.lens = 27  # enquadra as duas áreas do parque
    cam.rotation_euler = (Vector((0, 1, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cena.camera = cam
    try:
        cena.world = cena.world or bpy.data.worlds.new("Ceu")
        cena.world.color = (0.55, 0.7, 0.9)
    except Exception:
        pass
    cena.frame_set(1)

    print("=" * 66)
    print("PARQUE DE DIVERSÕES — previsões físicas")
    print(f"Escorregador: θ = {esc['angulo']}°, μ = {esc['mu']} → tg θ = {esc['tg']:.2f} > μ, então desliza.")
    print(f"  a = g(sen θ − μ cos θ) = {esc['a']:.2f} m/s²; chega embaixo em {esc['t']:.2f} s a {esc['v']:.2f} m/s")
    print(f"Balanço: L = {L} m → período ideal T = 2π√(L/g) = {T0:.2f} s")
    for amp, T in pend:
        print(f"  amplitude {amp:>2}° → período calculado {T:.3f} s ({100 * (T / T0 - 1):+.1f} %)")
    print("Gira-gira 1: ω = 2,6 rad/s, μ = 0,4 → raio máximo sem escorregar = μg/ω² = "
          f"{0.4 * G / 2.6 ** 2:.2f} m")
    for r, a_c, segura in giro:
        print(f"  passageiro em r = {r} m: a = ω²r = {a_c:.2f} m/s² → {'fica' if segura else 'ESCORREGA'}")
    print("=" * 66)


if __name__ == "__main__":
    montar()
    print("Cena 'Parque_Fisica' criada. Aperte Play (barra de espaço).")

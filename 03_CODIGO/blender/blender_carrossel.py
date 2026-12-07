"""Carrossel (gira-gira) no Blender — movimento circular uniforme — Blender 3.x / 4.x.

DOIS MODOS (aba Scripting > Open > este arquivo > Run Script):

1) GIRAR O CARROSSEL DO SEU PARQUE
   • Selecione todas as peças do gira-gira (base, barras, bancos) e junte com Ctrl+J
     (ou faça todas filhas de um Empty no centro).
   • Objeto > Definir origem > Origem para geometria (o pivô precisa ficar no eixo do brinquedo).
   • Deixe o carrossel SELECIONADO e rode o script: ele gira a ω constante e imprime v, a e F.

2) DEMONSTRAÇÃO FÍSICA (nada selecionado)
   • Cria a cena "Carrossel_Fisica": plataforma girando e dois "passageiros" (caixas de 60 kg),
     um perto do centro (r = 0,6 m) e outro na borda (r = 1,8 m).
   • O atrito só segura o passageiro enquanto ω²·r ≤ μ·g. Com ω = 2 rad/s e μ = 0,4:
       borda : a = 2²·1,8 = 7,2 m/s²  > μg = 3,9 m/s²  → ESCORREGA para fora
       centro: a = 2²·0,6 = 2,4 m/s²  < μg = 3,9 m/s²  → FICA no lugar
   • Terminal (simula e mostra a distância final de cada passageiro ao centro):
       blender --background --python 03_CODIGO/blender/blender_carrossel.py -- --simular
"""
import math
import sys

import bpy

# ----------------------------- parâmetros ----------------------------------
OMEGA = 2.0        # rad/s, velocidade angular final
RAMPA = 2.0        # s para sair do repouso até OMEGA (aceleração angular constante)
MU = 0.4           # coeficiente de atrito passageiro-plataforma
MASSA = 60.0       # kg
RAIOS = (0.6, 1.8) # m, posição dos dois passageiros
G = 9.81
FPS = 30
QUADROS = 180      # 6 s


def angulo(t):
    """Ângulo θ(t): aceleração angular constante na rampa, depois ω constante."""
    if t <= RAMPA:
        return 0.5 * (OMEGA / RAMPA) * t * t
    return 0.5 * OMEGA * RAMPA + OMEGA * (t - RAMPA)


def girar(obj, cena):
    """Grava um keyframe de rotação em Z por quadro (movimento circular, pivô na origem)."""
    obj.rotation_mode = "XYZ"
    z0 = obj.rotation_euler[2]
    # Interpolação linear entre os keyframes (funciona no Blender 3.x, 4.x e 5.x).
    prefs = bpy.context.preferences.edit
    antes = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        for f in range(cena.frame_start, cena.frame_end + 1):
            t = (f - cena.frame_start) / cena.render.fps
            obj.rotation_euler[2] = z0 + angulo(t)
            obj.keyframe_insert(data_path="rotation_euler", index=2, frame=f)
    finally:
        prefs.keyframe_new_interpolation_type = antes


def tabela(raios):
    print("-" * 64)
    print(f"ω = {OMEGA} rad/s  (período T = {2 * math.pi / OMEGA:.2f} s)   m = {MASSA:.0f} kg   μ = {MU}")
    print(f"{'r (m)':>6} {'v (m/s)':>9} {'a (m/s²)':>10} {'F (N)':>8}  atrito segura? (a ≤ μg = {MU * G:.2f})")
    for r in raios:
        v, a = OMEGA * r, OMEGA ** 2 * r
        print(f"{r:6.2f} {v:9.2f} {a:10.2f} {MASSA * a:8.0f}  {'sim' if a <= MU * G else 'NÃO → escorrega'}")
    print(f"Raio máximo sem escorregar: r = μg/ω² = {MU * G / OMEGA ** 2:.2f} m")
    print("-" * 64)


# ----------------------------- modo 1 --------------------------------------
def girar_modelo_selecionado(obj):
    cena = bpy.context.scene
    cena.frame_start, cena.frame_end = 1, max(cena.frame_end, QUADROS)
    girar(obj, cena)
    raio = max(obj.dimensions.x, obj.dimensions.y) / 2
    print(f"'{obj.name}' girando em torno da própria origem (raio aproximado {raio:.2f} m).")
    tabela((raio / 2, raio))


# ----------------------------- modo 2 --------------------------------------
def corpo(obj, tipo, massa=1.0, atrito=0.5, forma="CONVEX_HULL"):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.rigidbody.object_add()
    rb = obj.rigid_body
    rb.type, rb.collision_shape, rb.mass = tipo, forma, massa
    rb.friction, rb.restitution = atrito, 0.0
    obj.select_set(False)
    return rb


def criar_demo():
    if bpy.context.window is not None:
        if "Carrossel_Fisica" in bpy.data.scenes:
            bpy.data.scenes.remove(bpy.data.scenes["Carrossel_Fisica"])
        cena = bpy.data.scenes.new("Carrossel_Fisica")
        bpy.context.window.scene = cena
    else:  # modo --background
        cena = bpy.context.scene
        for o in list(cena.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    cena.render.fps = FPS
    cena.sync_mode = "NONE"          # tocar todos os quadros: a física não pode pular quadro
    cena.frame_start, cena.frame_end = 1, QUADROS
    cena.gravity = (0, 0, -G)

    def mat(nome, cor):
        m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
        m.diffuse_color = (*cor, 1)
        return m

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    chao = bpy.context.object
    chao.name = "Chao"
    chao.data.materials.append(mat("Grama", (0.3, 0.5, 0.25)))
    corpo(chao, "PASSIVE", atrito=0.6, forma="BOX")

    # Plataforma: corpo PASSIVO animado (kinematic) girando com θ(t).
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2, depth=0.2, location=(0, 0, 0.3))
    plat = bpy.context.object
    plat.name = "Plataforma"
    plat.data.materials.append(mat("Plataforma", (0.85, 0.3, 0.3)))
    rb = corpo(plat, "PASSIVE", atrito=1.0, forma="CYLINDER")
    rb.kinematic = True
    girar(plat, cena)

    # Peças só visuais (sem física), filhas da plataforma: giram junto com ela.
    metal = mat("Metal", (0.75, 0.78, 0.8))
    def enfeite(obj, nome, material):
        obj.name = nome
        obj.data.materials.append(material)
        obj.parent = plat
        obj.matrix_parent_inverse = plat.matrix_world.inverted()

    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=1.2, location=(0, 0, 1.0))
    enfeite(bpy.context.object, "Eixo", metal)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.04, location=(0, 0, 1.55))
    enfeite(bpy.context.object, "Volante", metal)
    for k in range(4):  # 4 barras de apoio entre os bancos
        a = math.radians(45 + 90 * k)
        x, y = 1.25 * math.cos(a), 1.25 * math.sin(a)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.8, location=(x, y, 0.8))
        enfeite(bpy.context.object, f"Barra_{k + 1}", metal)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=1.3,
                                            location=(x / 2, y / 2, 1.2),
                                            rotation=(0, math.radians(90), a))
        enfeite(bpy.context.object, f"Braco_{k + 1}", metal)

    # Passageiros: atrito efetivo do Bullet = produto (1,0 × MU = MU).
    passageiros = []
    for r, cor in zip(RAIOS, ((0.2, 0.5, 0.95), (0.95, 0.75, 0.2))):
        bpy.ops.mesh.primitive_cube_add(size=0.3, location=(r, 0, 0.4 + 0.15 + 0.002))
        p = bpy.context.object
        p.name = f"Passageiro_r{r:.1f}m"
        p.data.materials.append(mat(p.name, cor))
        corpo(p, "ACTIVE", massa=MASSA, atrito=MU, forma="BOX")
        passageiros.append((r, p))

    mundo = cena.rigidbody_world
    mundo.substeps_per_frame = 20
    mundo.solver_iterations = 20
    mundo.point_cache.frame_start, mundo.point_cache.frame_end = 1, QUADROS

    bpy.ops.object.camera_add(location=(0, -7.5, 5.5), rotation=(math.radians(55), 0, 0))
    cena.camera = bpy.context.object
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 8))
    cena.frame_set(1)
    return cena, passageiros


def simular(cena, passageiros):
    for f in range(1, QUADROS + 1):
        cena.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    print("Resultado da simulação (distância ao centro no fim):")
    for r, p in passageiros:
        pos = p.evaluated_get(dg).matrix_world.translation
        d = math.hypot(pos.x, pos.y)
        print(f"  passageiro em r = {r} m → terminou a {d:.2f} m do centro "
              f"({'escorregou' if d > r + 0.3 or pos.z < 0.3 else 'ficou no lugar'})")
    cena.frame_set(1)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ativo = bpy.context.active_object if bpy.context.window is not None else None
    if ativo is not None and ativo.select_get() and "--demo" not in args:
        girar_modelo_selecionado(ativo)
    else:
        cena, passageiros = criar_demo()
        tabela(RAIOS)
        if "--simular" in args or bpy.app.background:
            simular(cena, passageiros)
        else:
            print("Cena 'Carrossel_Fisica' criada. Aperte Play e observe o passageiro amarelo (borda).")

# -*- coding: utf-8 -*-
"""
Cenas do Francisco, refeitas para funcionar direto (Blender 3.x, 4.x e 5.x)
===========================================================================

Ideias originais de Francisco Daniel Bento dos Santos:
  1. boliche com rampa: a bola cai do alto numa rampa e desce até a pista;
  2. boliche com script: a bola é empurrada por animação e, depois, a física
     assume (trecho de código original do Francisco, preservado abaixo);
  3. tanque de água: uma torneira enche um tanque com obstáculos (Mantaflow).

O que foi corrigido em relação às cenas originais
  • escala real: bola de 21,7 cm (massa em BOLA_MASSA: 0,5 kg, pedida pelo professor), pinos de 38,1 cm e 1,5 kg, pista de 18,29 m
    até o pino da frente (medidas da USBC);
  • 10 pinos em triângulo, como no boliche de verdade;
  • fosso e paredes no fim da pista, para a bola e os pinos não caírem no vazio;
  • o tanque usa o cache "Replay": a água é calculada enquanto a cena toca,
    então NÃO é preciso fazer Bake nem guardar 560 MB de arquivos de cache.

Como usar
  1. Blender › Arquivo › Novo › Geral.
  2. Aba Scripting › Abrir › este arquivo › Executar script (Alt+P).
  3. O script monta as cenas da lista CENAS (abaixo), testa cada uma (resultados em
     03_CODIGO/resultados/) e salva os .blend em 04_CENAS_BLENDER/francisco/.
  Se o arquivo aberto já tiver sido salvo antes, o script só cria as cenas
  como cenas novas, sem salvar nada e sem apagar o que estava aberto.

Pelo terminal:
    blender --background --python 03_CODIGO/blender/cenas_francisco.py
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

G = 9.81
FPS = 24

# Medidas de boliche (USBC)
# Bola: raio 10,85 cm. Massa pedida pelo professor: 0,5 kg (o Francisco usava 7,0 kg,
# como uma bola de boliche de verdade). Mude AQUI: o valor vale para as duas cenas de boliche.
BOLA_RAIO, BOLA_MASSA = 0.1085, 0.5
PINO_ALTURA, PINO_MASSA = 0.381, 1.5
PINO_ESPACO = 0.305                    # 12 polegadas entre centros
PINO_1_X = 18.29                       # 60 pés da linha de falta (x = 0)
PISTA_LARGURA = 1.054
PISTA_FIM_X = 19.20
BOLSO_Y = 0.065                        # mira entre os pinos 1 e 3

# Quais cenas o script refaz. O tanque de água não usa a bola, então fica de fora;
# para refazê-lo também, use CENAS = ["tanque", "rampa", "lancamento"].
# O script sempre termina mostrando o boliche com script (o último da lista).
CENAS = ["rampa", "lancamento"]


# ============================ utilidades =====================================
def pasta_projeto():
    """Raiz do projeto (pasta com 03_CODIGO e 04_CENAS_BLENDER), ou None."""
    caminhos = []
    try:
        caminhos.append(bpy.context.space_data.text.filepath)
    except AttributeError:
        pass
    caminhos.append(globals().get("__file__", ""))
    for c in caminhos:
        c = bpy.path.abspath(c) if c else ""
        if c and os.path.isfile(c):
            raiz = os.path.normpath(os.path.join(os.path.dirname(c), "..", ".."))
            if os.path.isdir(os.path.join(raiz, "04_CENAS_BLENDER")):
                return raiz
    return None


def cena_nova(nome, limpar):
    """Cria uma cena vazia. Com limpar=True apaga as outras cenas e dados soltos."""
    antiga = bpy.data.scenes.get(nome)
    if antiga:
        antiga.name = nome + "_antiga"
    cena = bpy.data.scenes.new(nome)
    if bpy.context.window:
        bpy.context.window.scene = cena
    if limpar:
        for s in list(bpy.data.scenes):
            if s != cena:
                bpy.data.scenes.remove(s)
        # apaga tudo o que sobrou das cenas anteriores (assim os nomes não ganham ".001")
        for col in (bpy.data.objects, bpy.data.collections, bpy.data.meshes, bpy.data.materials,
                    bpy.data.lights, bpy.data.cameras, bpy.data.worlds, bpy.data.actions,
                    bpy.data.images):
            for item in list(col):
                col.remove(item)
    elif antiga:
        bpy.data.scenes.remove(antiga)
    cena.render.fps = FPS
    cena.sync_mode = "NONE"   # Play toca TODOS os quadros (se pular quadro, a física para)
    cena.use_gravity = True
    cena.gravity = (0, 0, -G)
    return cena


def material(nome, cor, transmissao=0.0, rugosidade=0.5, ior=1.45, alfa=1.0):
    mat = bpy.data.materials.new(nome)
    mat.diffuse_color = (*cor, alfa)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*cor, 1.0)
        bsdf.inputs["Roughness"].default_value = rugosidade
        for nome_in in ("Transmission Weight", "Transmission"):
            if nome_in in bsdf.inputs:
                bsdf.inputs[nome_in].default_value = transmissao
                break
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = ior
    return mat


def objeto(nome, malha, cena, loc=(0, 0, 0), mat=None):
    obj = bpy.data.objects.new(nome, malha)
    obj.location = loc
    cena.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def caixa(nome, cena, centro, tamanho, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * tamanho[0], v.co.y * tamanho[1], v.co.z * tamanho[2]))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    return objeto(nome, me, cena, centro, mat)


def esfera(nome, cena, centro, raio, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=raio)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return objeto(nome, me, cena, centro, mat)


def cilindro(nome, cena, centro, raio, altura, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=raio, radius2=raio, depth=altura)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    return objeto(nome, me, cena, centro, mat)


def malha_pino():
    """Pino de boliche por revolução de um perfil (r, z), com a origem no centro de massa."""
    perfil = [(0.0254, 0.000), (0.0400, 0.030), (0.0560, 0.080), (0.0605, 0.114),
              (0.0560, 0.170), (0.0400, 0.230), (0.0320, 0.270), (0.0330, 0.310),
              (0.0360, 0.340), (0.0300, 0.368), (0.0150, 0.381)]
    # centro de massa (sólido de revolução homogêneo)
    vol = mz = 0.0
    for (r1, z1), (r2, z2) in zip(perfil, perfil[1:]):
        dv = math.pi * ((r1 + r2) / 2) ** 2 * (z2 - z1)
        vol += dv
        mz += dv * (z1 + z2) / 2
    z_cm = mz / vol
    n = 20
    bm = bmesh.new()
    aneis = []
    for r, z in perfil:
        aneis.append([bm.verts.new((r * math.cos(2 * math.pi * k / n),
                                    r * math.sin(2 * math.pi * k / n), z - z_cm)) for k in range(n)])
    for a, b in zip(aneis, aneis[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(aneis[0])))
    bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Pino")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me, z_cm


def corpo_rigido(cena, obj, tipo, massa=1.0, atrito=0.5, restituicao=0.2, forma="CONVEX_HULL"):
    if cena.rigidbody_world is None:
        with bpy.context.temp_override(scene=cena):
            bpy.ops.rigidbody.world_add()
    with bpy.context.temp_override(scene=cena, object=obj, active_object=obj,
                                   selected_objects=[obj], selected_editable_objects=[obj]):
        bpy.ops.rigidbody.object_add(type=tipo)
    rb = obj.rigid_body
    rb.collision_shape = forma
    rb.mass = massa
    rb.friction = atrito
    rb.restitution = restituicao
    rb.use_margin = True
    rb.collision_margin = 0.001
    if forma == "MESH":
        rb.mesh_source = "BASE"
    return rb


def fcurves_de(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    acao = ad.action
    if hasattr(acao, "fcurves"):                       # Blender até 4.x
        return list(acao.fcurves)
    from bpy_extras import anim_utils                   # Blender 4.4+ / 5.x
    cb = anim_utils.action_get_channelbag_for_slot(acao, ad.action_slot)
    return list(cb.fcurves) if cb else []


def camera(cena, local, alvo, lente=35):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    cam.data.lens = lente
    cam.location = local
    cam.rotation_euler = (Vector(alvo) - Vector(local)).to_track_quat("-Z", "Y").to_euler()
    cena.collection.objects.link(cam)
    cena.camera = cam
    return cam


def sol(cena, energia=3.0):
    luz = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    luz.data.energy = energia
    luz.location = (0, 0, 8)
    luz.rotation_euler = (math.radians(35), math.radians(15), 0)
    cena.collection.objects.link(luz)


def mundo(cena, imagem=None, cor=(0.55, 0.65, 0.8)):
    w = bpy.data.worlds.new("Mundo")
    cena.world = w
    w.color = cor
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    if not nt:
        return
    fundo = nt.nodes.get("Background")
    if fundo:
        fundo.inputs["Color"].default_value = (*cor, 1)
    if imagem and os.path.isfile(imagem) and fundo:
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(imagem, check_existing=True)
        nt.links.new(env.outputs["Color"], fundo.inputs["Color"])


def vista_da_camera():
    """Abre o arquivo na aba Layout, com a janela 3D olhando pela câmera."""
    janela = bpy.context.window
    ws = bpy.data.workspaces.get("Layout")
    if janela and ws:
        janela.workspace = ws
    telas = [ws.screens[0]] if ws and ws.screens else []
    if bpy.context.screen:
        telas.append(bpy.context.screen)
    for tela in telas:
        for area in tela.areas:
            if area.type != "VIEW_3D":
                continue
            area.spaces[0].region_3d.view_perspective = "CAMERA"
            area.spaces[0].shading.type = "SOLID"
            area.spaces[0].shading.color_type = "MATERIAL"



# ============================ boliche ========================================
def montar_pista(cena, inicio_x):
    madeira = material("Pista", (0.62, 0.42, 0.22), rugosidade=0.25)
    escuro = material("Fosso", (0.08, 0.08, 0.09))
    comp = PISTA_FIM_X - inicio_x
    pista = caixa("Pista", cena, ((inicio_x + PISTA_FIM_X) / 2, 0, -0.05), (comp, PISTA_LARGURA, 0.10), madeira)
    corpo_rigido(cena, pista, "PASSIVE", atrito=0.4, restituicao=0.1, forma="BOX")
    # canaletas (laterais rebaixadas) para a bola não sair da cena
    for lado in (-1, 1):
        c = caixa(f"Canaleta_{'E' if lado < 0 else 'D'}", cena,
                  ((inicio_x + PISTA_FIM_X) / 2, lado * (PISTA_LARGURA / 2 + 0.12), -0.12),
                  (comp, 0.24, 0.04), escuro)
        corpo_rigido(cena, c, "PASSIVE", atrito=0.4, restituicao=0.1, forma="BOX")
        b = caixa(f"Borda_{'E' if lado < 0 else 'D'}", cena,
                  ((inicio_x + PISTA_FIM_X) / 2, lado * (PISTA_LARGURA / 2 + 0.26), 0.05),
                  (comp, 0.04, 0.38), escuro)
        corpo_rigido(cena, b, "PASSIVE", atrito=0.4, restituicao=0.2, forma="BOX")
    # fosso e paredes do fundo (onde a bola e os pinos caem)
    fosso = caixa("Fosso", cena, (PISTA_FIM_X + 0.75, 0, -0.30), (1.5, 1.8, 0.10), escuro)
    corpo_rigido(cena, fosso, "PASSIVE", atrito=0.8, restituicao=0.1, forma="BOX")
    fundo = caixa("Parede_fundo", cena, (PISTA_FIM_X + 1.55, 0, 0.35), (0.10, 1.8, 1.4), escuro)
    corpo_rigido(cena, fundo, "PASSIVE", atrito=0.6, restituicao=0.2, forma="BOX")
    for lado in (-1, 1):
        p = caixa(f"Parede_lateral_{'E' if lado < 0 else 'D'}", cena,
                  (PISTA_FIM_X - 0.25, lado * 0.90, 0.125), (3.6, 0.10, 0.95), escuro)
        corpo_rigido(cena, p, "PASSIVE", atrito=0.4, restituicao=0.4, forma="BOX")


def montar_pinos(cena):
    me, z_cm = malha_pino()
    branco = material("Pinos", (0.93, 0.93, 0.93), rugosidade=0.3)
    me.materials.append(branco)
    passo_x = PINO_ESPACO * math.sin(math.radians(60))
    pinos = []
    for fileira in range(4):
        for j in range(fileira + 1):
            y = (j - fileira / 2) * PINO_ESPACO
            x = PINO_1_X + fileira * passo_x
            p = objeto(f"Pino_{len(pinos) + 1:02d}", me, cena, (x, y, z_cm + 0.0005))
            corpo_rigido(cena, p, "ACTIVE", massa=PINO_MASSA, atrito=0.4, restituicao=0.5)
            pinos.append(p)
    return pinos


def nova_bola(cena, centro):
    azul = material("Bola", (0.05, 0.22, 0.75), rugosidade=0.15)
    bola = esfera("Bola", cena, centro, BOLA_RAIO, azul)
    # valores do script do Francisco
    corpo_rigido(cena, bola, "ACTIVE", massa=BOLA_MASSA, atrito=0.15, restituicao=0.05, forma="SPHERE")
    return bola


def configurar_mundo_rigido(cena, quadros):
    rbw = cena.rigidbody_world
    rbw.substeps_per_frame = 20
    rbw.solver_iterations = 20
    rbw.point_cache.frame_start = 1
    rbw.point_cache.frame_end = quadros
    cena.frame_start, cena.frame_end = 1, quadros


def camera_que_segue(cena, bola, pos=(-2.6, -0.55, 1.25), alvo=(3.0, 0, 0.15), x_max=PINO_1_X - 2.6, lente=32):
    # posição RELATIVA à bola (a restrição soma a posição x da bola)
    cam = camera(cena, pos, alvo, lente=lente)
    c = cam.constraints.new("COPY_LOCATION")
    c.target = bola
    c.use_y = c.use_z = False
    c.use_offset = True
    c.target_space = c.owner_space = "WORLD"
    # quando a bola passa do pino 1, a câmera para (limite em x)
    lim = cam.constraints.new("LIMIT_LOCATION")
    lim.use_max_x = True
    lim.max_x = x_max
    return cam


def lancamento_francisco(cena, obj, empurrao=1.4):
    """Trecho ORIGINAL do Francisco (só o empurrão de 3 m virou `empurrao`, em escala real)."""
    rb = obj.rigid_body
    rb.mass = BOLA_MASSA          # no original: 7.0
    rb.collision_shape = 'SPHERE'
    rb.friction = 0.15
    rb.restitution = 0.05
    inicio = 1
    cena.frame_set(inicio)
    rb.kinematic = True
    obj.keyframe_insert(data_path="rigid_body.kinematic", frame=inicio)
    obj.keyframe_insert(data_path="location", frame=inicio)
    pos_inicial = obj.location.copy()
    obj.location.x = pos_inicial.x + empurrao
    obj.keyframe_insert(data_path="location", frame=5)
    cena.frame_set(6)
    rb.kinematic = False
    obj.keyframe_insert(data_path="rigid_body.kinematic", frame=6)
    cena.frame_set(1)
    # Acréscimo: empurrão com velocidade constante (interpolação linear),
    # para a bola sair com v = empurrao / (4 quadros / 24 fps) = 6·empurrao m/s.
    for fc in fcurves_de(obj):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if "kinematic" in fc.data_path else "LINEAR"
        fc.extrapolation = "CONSTANT"
        fc.update()


def cena_rampa(limpar):
    cena = cena_nova("Boliche_Rampa", limpar)
    quadros = 220
    montar_pista(cena, 0.0)
    pinos = montar_pinos(cena)
    # Rampa curva: z = H·(x/L)², de x = −L até 0; termina na horizontal, emendada na pista.
    L, H, N, meia = 4.0, 2.5, 50, 0.5
    me = bpy.data.meshes.new("Rampa")
    verts, faces = [], []
    for i in range(N + 1):
        x = -L + L * i / N
        z = H * (x / L) ** 2
        verts += [(x, -meia, z), (x, meia, z)]
    verts += [(0.3, -meia, 0.0), (0.3, meia, 0.0)]
    for i in range(N + 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    me.from_pydata(verts, [], faces)
    rampa = objeto("Rampa", me, cena, (0, 0, 0.0005), material("Rampa", (0.75, 0.2, 0.15)))
    sol_ = rampa.modifiers.new("Espessura", "SOLIDIFY")
    sol_.thickness = 0.06
    corpo_rigido(cena, rampa, "PASSIVE", atrito=0.5, restituicao=0.05, forma="MESH")
    # Bola solta em repouso a 2,9 m de altura sobre a rampa: queda livre → rampa → pista.
    # y = 6,5 cm: a bola mira o "bolso" entre os pinos 1 e 3, como um jogador de verdade.
    bola = nova_bola(cena, (-3.8, BOLSO_Y, 2.9))
    configurar_mundo_rigido(cena, quadros)
    # câmera de lado e mais alta, para mostrar a queda e a rampa
    camera_que_segue(cena, bola, pos=(-1.5, -3.2, 2.6), alvo=(3.0, 0.2, 0.9), x_max=13.0, lente=24)
    sol(cena)
    mundo(cena)
    return cena, bola, pinos, quadros


def cena_lancamento(limpar):
    cena = cena_nova("Boliche_Lancamento", limpar)
    quadros = 150
    montar_pista(cena, -3.5)
    pinos = montar_pinos(cena)
    bola = nova_bola(cena, (-3.0, BOLSO_Y, BOLA_RAIO + 0.001))
    configurar_mundo_rigido(cena, quadros)
    lancamento_francisco(cena, bola)
    camera_que_segue(cena, bola)
    sol(cena)
    mundo(cena)
    return cena, bola, pinos, quadros


def testar_boliche(cena, bola, pinos, quadros, arquivo):
    eixo = Vector((0, 0, 1))
    linhas = [f"Cena {cena.name} (Blender {bpy.app.version_string}), {FPS} fps, {quadros} quadros",
              f"Bola: raio {BOLA_RAIO} m, massa {bola.rigid_body.mass} kg; pinos: {len(pinos)} de {PINO_MASSA} kg",
              "quadro  x_bola(m)  z_bola(m)  v_bola(m/s)"]
    anterior = None
    impacto = None
    vmax = 0.0
    v_impacto = None
    for f in range(1, quadros + 1):
        cena.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        pos = bola.evaluated_get(dg).matrix_world.translation.copy()
        v = (pos - anterior).length * FPS if anterior is not None else 0.0
        anterior = pos
        if pos.z > -0.1 and pos.x < PINO_1_X:
            vmax = max(vmax, v) if f > 6 else vmax
        if impacto is None and pos.x + BOLA_RAIO >= PINO_1_X - 0.06:
            impacto, v_impacto = f, v
        if f % 10 == 0 or f in (1, 5, 6, 8):
            linhas.append(f"{f:6d}  {pos.x:9.2f}  {pos.z:9.3f}  {v:10.2f}")
    dg = bpy.context.evaluated_depsgraph_get()
    caidos = 0
    for p in pinos:
        m = p.evaluated_get(dg).matrix_world
        if math.degrees((m.to_3x3() @ eixo).angle(eixo)) > 45 or m.translation.z < -0.05:
            caidos += 1
    linhas.append("")
    if impacto:
        linhas.append(f"Impacto no pino 1: quadro {impacto} (t = {(impacto - 1) / FPS:.2f} s), "
                      f"bola a {v_impacto:.2f} m/s")
    else:
        linhas.append("A bola NÃO chegou aos pinos.")
    linhas.append(f"Pinos derrubados: {caidos} de {len(pinos)}")
    cena.frame_set(1)
    texto = "\n".join(linhas)
    print(texto)
    if arquivo:
        with open(arquivo, "w", encoding="utf-8") as fh:
            fh.write(texto + "\n")
    return impacto, caidos


# ============================ tanque de água =================================
def cena_tanque(limpar, pasta_saida):
    cena = cena_nova("Tanque_Agua", limpar)
    quadros = 150
    cena.frame_start, cena.frame_end = 1, quadros
    agua = material("Agua", (0.35, 0.65, 0.95), transmissao=1.0, rugosidade=0.03, ior=1.33)
    vidro = material("Vidro", (0.9, 0.95, 1.0), transmissao=1.0, rugosidade=0.0, ior=1.5, alfa=0.15)
    cinza = material("Obstaculos", (0.85, 0.45, 0.12))
    metal = material("Torneira", (0.6, 0.6, 0.65), rugosidade=0.2)

    # Domínio = interior do tanque (2,4 m × 1,2 m × 1,5 m). As bordas do domínio são as paredes.
    W, D, A = 2.4, 1.2, 1.5
    dom = caixa("Agua_Dominio", cena, (0, 0, A / 2), (W, D, A), agua)
    m = dom.modifiers.new("Fluido", "FLUID")
    m.fluid_type = "DOMAIN"
    ds = m.domain_settings
    ds.domain_type = "LIQUID"
    ds.resolution_max = 56
    ds.use_mesh = True
    ds.cache_type = "REPLAY"
    ds.cache_frame_start = 1
    ds.cache_frame_end = quadros
    ds.cache_directory = "//cache_tanque_agua"

    # Vidro do tanque (só visual: aparece como arame na janela 3D e como vidro no render).
    e = 0.02
    for nome, c, t in (("Vidro_fundo", (0, 0, -e / 2), (W + 2 * e, D + 2 * e, e)),
                       ("Vidro_frente", (0, -(D / 2 + e / 2), A / 2), (W + 2 * e, e, A)),
                       ("Vidro_tras", (0, D / 2 + e / 2, A / 2), (W + 2 * e, e, A)),
                       ("Vidro_esq", (-(W / 2 + e / 2), 0, A / 2), (e, D, A)),
                       ("Vidro_dir", (W / 2 + e / 2, 0, A / 2), (e, D, A))):
        v = caixa(nome, cena, c, t, vidro)
        v.display_type = "WIRE"

    # Torneira (Flow / Inflow): jorra água para a direita, com velocidade inicial.
    tor = cilindro("Torneira", cena, (-0.95, 0, 1.25), 0.10, 0.20, metal)
    tor.rotation_euler = (0, math.radians(90), 0)
    fm = tor.modifiers.new("Fluido", "FLUID")
    fm.fluid_type = "FLOW"
    fs = fm.flow_settings
    fs.flow_type = "LIQUID"
    fs.flow_behavior = "INFLOW"
    fs.use_initial_velocity = True
    fs.velocity_coord = (2.0, 0.0, -0.5)

    # Cinco obstáculos (Effectors), como na cena original.
    obst = [
        caixa("Rampa_obstaculo", cena, (-0.45, 0, 0.85), (0.9, 0.9, 0.06), cinza),
        esfera("Bola_obstaculo", cena, (0.45, 0.1, 0.30), 0.22, cinza),
        caixa("Cubo_obstaculo", cena, (-0.65, -0.2, 0.20), (0.35, 0.35, 0.40), cinza),
        cilindro("Coluna_obstaculo", cena, (0.85, -0.25, 0.35), 0.10, 0.70, cinza),
        caixa("Muro_obstaculo", cena, (0.10, 0, 0.12), (0.06, 1.0, 0.24), cinza),
    ]
    obst[0].rotation_euler = (0, math.radians(-15), 0)
    for o in obst:
        mo = o.modifiers.new("Fluido", "FLUID")
        mo.fluid_type = "EFFECTOR"
        mo.effector_settings.effector_type = "COLLISION"

    camera(cena, (0, -4.6, 1.3), (0, 0, 0.6), lente=32)
    sol(cena, 2.5)
    hdr = os.path.join(pasta_saida, "HdrOutdoorFieldBaseballDayClear001_JPG_4K.JPG") if pasta_saida else None
    mundo(cena, hdr)
    return cena, dom, quadros


def testar_tanque(cena, dom, ate, arquivo):
    linhas = [f"Cena {cena.name} (Blender {bpy.app.version_string}), Mantaflow, "
              f"resolução {dom.modifiers['Fluido'].domain_settings.resolution_max}, cache {dom.modifiers['Fluido'].domain_settings.cache_type}",
              "quadro  vértices_da_água  altura_máx_da_água(m)"]
    resultado = 0
    for f in range(1, ate + 1):
        cena.frame_set(f)
        if f % 15 == 0:
            dg = bpy.context.evaluated_depsgraph_get()
            ev = dom.evaluated_get(dg)
            me = ev.to_mesh()
            n = len(me.vertices)
            zmax = max((ev.matrix_world @ v.co).z for v in me.vertices) if n else 0.0
            ev.to_mesh_clear()
            linhas.append(f"{f:6d}  {n:16d}  {zmax:10.2f}")
            resultado = n
    linhas.append("")
    linhas.append("A água APARECE e o tanque enche." if resultado > 100 else "ATENÇÃO: a água não apareceu.")
    cena.frame_set(1)
    texto = "\n".join(linhas)
    print(texto)
    if arquivo:
        with open(arquivo, "w", encoding="utf-8") as fh:
            fh.write(texto + "\n")
    return resultado


# ============================ principal ======================================
def gravar_fisica(cena):
    """Grava (bake) a simulação de corpos rígidos dentro do .blend: o Play só lê, não calcula."""
    with bpy.context.temp_override(scene=cena):
        bpy.ops.ptcache.free_bake_all()
        bpy.ops.ptcache.bake_all(bake=True)
    cena.frame_set(1)


def salvar(caminho):
    vista_da_camera()
    bpy.ops.wm.save_as_mainfile(filepath=caminho, relative_remap=True)
    print("Salvo:", caminho)


def principal():
    raiz = pasta_projeto()
    salvar_arquivos = raiz is not None and (bpy.data.filepath == "" or bpy.app.background
                                            or "04_CENAS_BLENDER" in bpy.data.filepath)
    saida = os.path.join(raiz, "04_CENAS_BLENDER", "francisco") if raiz else None
    resultados = os.path.join(raiz, "03_CODIGO", "resultados") if raiz else None
    if saida:
        os.makedirs(saida, exist_ok=True)

    def res(nome):
        return os.path.join(resultados, nome) if resultados else None

    def arq(nome):
        return os.path.join(saida, nome) if saida else None

    # Cada tarefa monta, testa e grava uma cena; devolve o arquivo a salvar.
    def fazer_tanque():
        cena, dom, q = cena_tanque(salvar_arquivos, saida)
        if not salvar_arquivos:
            return None
        salvar(arq("tanque_agua_fluido_francisco.blend"))   # o cache do tanque precisa do arquivo salvo
        testar_tanque(cena, dom, 90, res("francisco_tanque_agua.txt"))
        return arq("tanque_agua_fluido_francisco.blend")

    def fazer_boliche(montar, nome_blend, nome_txt):
        cena, bola, pinos, q = montar(salvar_arquivos)
        testar_boliche(cena, bola, pinos, q, res(nome_txt))
        if not salvar_arquivos:
            return None
        gravar_fisica(cena)
        return arq(nome_blend)

    tarefas = []
    if "tanque" in CENAS:
        tarefas.append(fazer_tanque)
    if "rampa" in CENAS:
        tarefas.append(lambda: fazer_boliche(cena_rampa, "boliche_rampa_francisco.blend",
                                             "francisco_boliche_rampa.txt"))
    if "lancamento" in CENAS:
        tarefas.append(lambda: fazer_boliche(cena_lancamento, "boliche_lancamento_script_francisco.blend",
                                             "francisco_boliche_lancamento.txt"))

    janela = bpy.context.window
    if bpy.app.background or janela is None:
        for t in tarefas:
            caminho = t()
            if caminho:
                salvar(caminho)
        print("Pronto.")
        return

    # Na interface, cada cena é feita num "passo" separado: assim o Blender tem tempo de
    # trocar para a aba Layout antes de salvar, e o arquivo abre na aba certa.
    pendente = []

    def passo():
        with bpy.context.temp_override(window=janela, screen=janela.screen):
            if pendente:
                salvar(pendente.pop())
            if not tarefas:
                print("Pronto.")
                return None
            caminho = tarefas.pop(0)()
            vista_da_camera()
            if caminho:
                pendente.append(caminho)
        return 0.5

    bpy.app.timers.register(passo, first_interval=0.1)


principal()

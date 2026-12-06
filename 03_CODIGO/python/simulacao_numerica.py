"""Simulação numérica do seminário — reproduz, em Python puro, as ideias usadas pelo Blender.

Executar:  python 03_CODIGO/python/simulacao_numerica.py
Requisitos: Python 3.8+. O matplotlib é opcional (só para gerar os gráficos).

Gera em 03_CODIGO/resultados/:
  - lancamento_euler.csv      trajetória analítica x numérica (Euler semi-implícito)
  - convergencia_dt.csv       erro do alcance para vários passos de tempo Δt
  - lancamento.png            gráfico da trajetória e do erro (se houver matplotlib)
  - colisao_boliche.csv       colisão 1D bola-pino para vários coeficientes de restituição
  - carrossel.csv             grandezas do movimento circular uniforme
"""
import csv
import math
import os

G = 9.81  # m/s²
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")


# ---------------------------------------------------------------------------
# 1) Lançamento oblíquo: solução analítica x integração numérica
# ---------------------------------------------------------------------------
def lancamento_analitico(v0, theta_graus, g=G):
    th = math.radians(theta_graus)
    vx, vy = v0 * math.cos(th), v0 * math.sin(th)
    T = 2 * vy / g
    return {"T": T, "R": vx * T, "H": vy ** 2 / (2 * g), "vx": vx, "vy": vy}


def lancamento_euler(v0, theta_graus, dt, g=G, arrasto_k=0.0):
    """Euler semi-implícito: v[n+1] = v[n] + a[n]Δt ; x[n+1] = x[n] + v[n+1]Δt.

    arrasto_k (1/m): arrasto quadrático opcional, a = -k|v|v (k = 0 → sem ar).
    O instante de toque no solo é obtido por interpolação linear do último passo.
    """
    th = math.radians(theta_graus)
    x, y = 0.0, 0.0
    vx, vy = v0 * math.cos(th), v0 * math.sin(th)
    t, pontos = 0.0, [(0.0, 0.0, 0.0)]
    while True:
        vel = math.hypot(vx, vy)
        ax, ay = -arrasto_k * vel * vx, -g - arrasto_k * vel * vy
        vx, vy = vx + ax * dt, vy + ay * dt
        xn, yn = x + vx * dt, y + vy * dt
        if yn < 0:  # cruzou o solo neste passo → interpola
            f = y / (y - yn)
            t += f * dt
            x = x + f * (xn - x)
            pontos.append((t, x, 0.0))
            return {"T": t, "R": x, "H": max(p[2] for p in pontos), "pontos": pontos}
        x, y, t = xn, yn, t + dt
        pontos.append((t, x, y))


# ---------------------------------------------------------------------------
# 2) Colisão frontal bola-pino (1D) com coeficiente de restituição e
# ---------------------------------------------------------------------------
def colisao_1d(m1, v1, m2, v2, e):
    """Conservação do momento + definição de e = -(v2' - v1')/(v2 - v1)."""
    p = m1 * v1 + m2 * v2
    v1f = (p - m2 * e * (v1 - v2)) / (m1 + m2)
    v2f = (p + m1 * e * (v1 - v2)) / (m1 + m2)
    ec_antes = 0.5 * m1 * v1 ** 2 + 0.5 * m2 * v2 ** 2
    ec_depois = 0.5 * m1 * v1f ** 2 + 0.5 * m2 * v2f ** 2
    return v1f, v2f, p, m1 * v1f + m2 * v2f, ec_antes, ec_depois


# ---------------------------------------------------------------------------
# 3) Carrossel: movimento circular uniforme
# ---------------------------------------------------------------------------
def carrossel(r, w, m):
    v = w * r
    a = w * w * r
    return v, a, m * a, (2 * math.pi / w) if w > 0 else math.inf


def salvar_csv(nome, cabecalho, linhas):
    with open(os.path.join(PASTA, nome), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cabecalho)
        w.writerows(linhas)


def main():
    os.makedirs(PASTA, exist_ok=True)
    v0, th = 20.0, 45.0

    # --- Lançamento ---------------------------------------------------------
    ana = lancamento_analitico(v0, th)
    print("=" * 66)
    print("1) LANÇAMENTO OBLÍQUO  v0 = 20 m/s, θ = 45°, g = 9,81 m/s²")
    print(f"   Analítico : R = {ana['R']:.3f} m   H = {ana['H']:.3f} m   T = {ana['T']:.3f} s")
    linhas_conv = []
    for dt in (0.1, 0.05, 0.02, 0.01, 0.005, 0.001):
        num = lancamento_euler(v0, th, dt)
        erro = abs(num["R"] - ana["R"])
        linhas_conv.append([dt, f"{num['R']:.4f}", f"{erro:.4f}", f"{100 * erro / ana['R']:.3f}"])
        print(f"   Euler Δt={dt:<6}: R = {num['R']:.3f} m   erro = {erro:.4f} m ({100 * erro / ana['R']:.2f} %)")
    salvar_csv("convergencia_dt.csv", ["dt_s", "alcance_numerico_m", "erro_abs_m", "erro_percentual"], linhas_conv)

    num = lancamento_euler(v0, th, 0.01)
    linhas = []
    for t, x, y in num["pontos"]:
        ya = ana["vy"] * t - G * t * t / 2
        linhas.append([f"{t:.3f}", f"{x:.4f}", f"{y:.4f}", f"{ana['vx'] * t:.4f}", f"{max(ya, 0):.4f}"])
    salvar_csv("lancamento_euler.csv", ["t_s", "x_euler_m", "y_euler_m", "x_analitico_m", "y_analitico_m"], linhas)

    ar = lancamento_euler(v0, th, 0.001, arrasto_k=0.01)
    print(f"   Com arrasto quadrático k = 0,01 1/m: R = {ar['R']:.2f} m "
          f"({100 * (ar['R'] - ana['R']) / ana['R']:+.1f} % em relação ao ideal)")

    # --- Colisão ------------------------------------------------------------
    print("\n2) COLISÃO FRONTAL BOLA (6,35 kg, 8 m/s) x PINO (1,5 kg, parado)")
    linhas_col = []
    for e in (1.0, 0.7, 0.5, 0.0):
        v1f, v2f, pa, pd, ka, kd = colisao_1d(6.35, 8.0, 1.5, 0.0, e)
        perda = 100 * (ka - kd) / ka
        linhas_col.append([e, f"{v1f:.3f}", f"{v2f:.3f}", f"{pa:.3f}", f"{pd:.3f}", f"{ka:.2f}", f"{kd:.2f}", f"{perda:.1f}"])
        print(f"   e = {e:.1f}: bola → {v1f:5.2f} m/s, pino → {v2f:5.2f} m/s | "
              f"p: {pa:.2f} → {pd:.2f} kg·m/s | Ec perdida: {perda:4.1f} %")
    salvar_csv("colisao_boliche.csv",
               ["e", "v_bola_depois", "v_pino_depois", "p_antes", "p_depois", "Ec_antes_J", "Ec_depois_J", "Ec_perdida_pct"],
               linhas_col)

    # --- Carrossel ----------------------------------------------------------
    print("\n3) CARROSSEL  (m = 60 kg)")
    linhas_car = []
    for r, w in ((4, 0.5), (4, 1.0), (8, 1.0), (4, 2.0)):
        v, a, F, T = carrossel(r, w, 60)
        linhas_car.append([r, w, 60, f"{v:.2f}", f"{a:.2f}", f"{F:.1f}", f"{T:.2f}", f"{a / G:.2f}"])
        print(f"   r = {r} m, ω = {w} rad/s → v = {v:.2f} m/s, a = {a:.2f} m/s² ({a / G:.2f} g), "
              f"F = {F:.0f} N, T = {T:.2f} s")
    salvar_csv("carrossel.csv", ["r_m", "omega_rad_s", "m_kg", "v_m_s", "a_m_s2", "F_N", "T_s", "a_em_g"], linhas_car)

    # --- Gráficos (opcional) ------------------------------------------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib não instalado: gráficos não gerados; os CSV estão em 03_CODIGO/resultados/)")
        return

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
    ts = [p[0] for p in num["pontos"]]
    a1.plot([ana["vx"] * t for t in ts], [max(ana["vy"] * t - G * t * t / 2, 0) for t in ts],
            color="#2a78d6", lw=3, label="Analítica")
    grosso = lancamento_euler(v0, th, 0.1)
    a1.plot([p[1] for p in grosso["pontos"]], [p[2] for p in grosso["pontos"]], "o--",
            color="#e8833a", ms=4, lw=1.5, label="Euler, Δt = 0,1 s")
    a1.plot([p[1] for p in ar["pontos"]], [p[2] for p in ar["pontos"]],
            color="#5b6b7c", lw=2, label="Com arrasto (k = 0,01 1/m)")
    a1.set(xlabel="x (m)", ylabel="y (m)", title="Trajetória: v₀ = 20 m/s, θ = 45°")
    a1.legend(frameon=False)
    dts = [float(l[0]) for l in linhas_conv]
    a2.loglog(dts, [float(l[2]) for l in linhas_conv], "o-", color="#2a78d6", lw=2)
    a2.set(xlabel="Passo de tempo Δt (s)", ylabel="Erro no alcance (m)",
           title="Erro diminui com Δt menor (≈ proporcional a Δt)")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "lancamento.png"), facecolor="white")
    print("\nGráfico salvo em 03_CODIGO/resultados/lancamento.png")


if __name__ == "__main__":
    main()

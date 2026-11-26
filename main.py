"""Teste do ambiente: oscilador harmônico amortecido.

Resolve x'' + 2*gamma*x' + omega0^2 * x = 0 numericamente (SciPy),
compara com a solução analítica (SymPy) e salva um gráfico (Matplotlib).
"""

import matplotlib

matplotlib.use("Agg")  # salva em arquivo, sem abrir janela

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

OMEGA0 = 2.0  # frequência natural (rad/s)
GAMMA = 0.2  # coeficiente de amortecimento (1/s)


def derivadas(t, estado):
    x, v = estado
    return [v, -2 * GAMMA * v - OMEGA0**2 * x]


def solucao_analitica():
    t = sp.symbols("t", positive=True)
    x = sp.Function("x")
    eq = sp.Eq(x(t).diff(t, 2) + 2 * GAMMA * x(t).diff(t) + OMEGA0**2 * x(t), 0)
    sol = sp.dsolve(eq, x(t), ics={x(0): 1, x(t).diff(t).subs(t, 0): 0})
    return sp.lambdify(t, sol.rhs, "numpy")


def main():
    t = np.linspace(0, 20, 1000)
    num = solve_ivp(derivadas, (0, 20), [1.0, 0.0], t_eval=t, rtol=1e-9, atol=1e-9)
    exata = np.real(solucao_analitica()(t))

    erro = np.max(np.abs(num.y[0] - exata))
    print(f"Erro máximo numérico vs analítico: {erro:.2e}")

    plt.plot(t, exata, label="Analítica (SymPy)", lw=3, alpha=0.5)
    plt.plot(t, num.y[0], "--", label="Numérica (SciPy)")
    plt.xlabel("t (s)")
    plt.ylabel("x(t)")
    plt.title("Oscilador harmônico amortecido")
    plt.legend()
    plt.savefig("oscilador.png", dpi=120)
    print("Gráfico salvo em oscilador.png")


if __name__ == "__main__":
    main()

"""Física do oscilador harmônico amortecido (sem nada de pygame).

Equação:  x'' + 2*gamma*x' + omega0^2 * x = 0

    gamma  : coeficiente de amortecimento (1/s)
    omega0 : frequência natural, sem atrito (rad/s)

Regimes:
    gamma < omega0  -> subamortecido   (oscila e vai diminuindo)
    gamma = omega0  -> crítico         (volta ao repouso o mais rápido possível, sem oscilar)
    gamma > omega0  -> superamortecido (volta devagar, sem oscilar)
"""

from __future__ import annotations

import math
from dataclasses import dataclass

TOLERANCIA_CRITICO = 0.01  # |gamma - omega0| abaixo disso conta como "crítico"


@dataclass
class Estado:
    x: float  # posição (m)
    v: float  # velocidade (m/s)


def aceleracao(x: float, v: float, gamma: float, omega0: float) -> float:
    """x'' isolado da equação do movimento."""
    return -2.0 * gamma * v - omega0**2 * x


def passo_rk4(estado: Estado, dt: float, gamma: float, omega0: float) -> Estado:
    """Avança dt segundos com Runge-Kutta de 4ª ordem.

    O RK4 avalia a derivada em 4 pontos do intervalo e faz uma média ponderada
    (pesos 1, 2, 2, 1). O erro por passo é da ordem de dt^5.
    """
    x, v = estado.x, estado.v

    k1x, k1v = v, aceleracao(x, v, gamma, omega0)
    k2x = v + 0.5 * dt * k1v
    k2v = aceleracao(x + 0.5 * dt * k1x, v + 0.5 * dt * k1v, gamma, omega0)
    k3x = v + 0.5 * dt * k2v
    k3v = aceleracao(x + 0.5 * dt * k2x, v + 0.5 * dt * k2v, gamma, omega0)
    k4x = v + dt * k3v
    k4v = aceleracao(x + dt * k3x, v + dt * k3v, gamma, omega0)

    return Estado(
        x + dt / 6.0 * (k1x + 2 * k2x + 2 * k3x + k4x),
        v + dt / 6.0 * (k1v + 2 * k2v + 2 * k3v + k4v),
    )


def energia(estado: Estado, omega0: float) -> float:
    """Energia mecânica por unidade de massa: cinética + potencial da mola."""
    return 0.5 * estado.v**2 + 0.5 * omega0**2 * estado.x**2


def regime(gamma: float, omega0: float) -> str:
    if abs(gamma - omega0) < TOLERANCIA_CRITICO:
        return "crítico"
    return "subamortecido" if gamma < omega0 else "superamortecido"


def solucao_analitica(t: float, x0: float, v0: float, gamma: float, omega0: float) -> float:
    """x(t) exato a partir de x(0)=x0 e x'(0)=v0, para os três regimes."""
    r = regime(gamma, omega0)
    if r == "subamortecido":
        wd = math.sqrt(omega0**2 - gamma**2)  # frequência amortecida
        return math.exp(-gamma * t) * (
            x0 * math.cos(wd * t) + (v0 + gamma * x0) / wd * math.sin(wd * t)
        )
    if r == "crítico":
        return math.exp(-gamma * t) * (x0 + (v0 + gamma * x0) * t)
    # superamortecido: soma de duas exponenciais decrescentes
    s = math.sqrt(gamma**2 - omega0**2)
    r1, r2 = -gamma + s, -gamma - s
    a = (v0 - r2 * x0) / (r1 - r2)
    b = x0 - a
    return a * math.exp(r1 * t) + b * math.exp(r2 * t)

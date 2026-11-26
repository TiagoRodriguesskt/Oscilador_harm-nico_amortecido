# Oscilador Harmônico Amortecido

Simulação de x'' + 2γx' + ω₀²x = 0, comparando a solução numérica
(SciPy) com a solução analítica (SymPy).

## Física
Explique em 2–3 frases: o que é γ, o que é ω₀, os três regimes
(subamortecido, crítico, superamortecido).

## Como rodar
    uv sync
    uv run main.py

## Resultado
![Gráfico](oscilador.png)
Erro máximo entre numérico e analítico: ~2×10⁻⁹.

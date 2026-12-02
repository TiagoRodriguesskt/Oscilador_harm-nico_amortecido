# Oscilador Harmônico Amortecido

Simulação de x'' + 2γx' + ω₀²x = 0, comparando a solução numérica
(SciPy) com a solução analítica (SymPy).

## Física
Explique em 2–3 frases: o que é γ, o que é ω₀, os três regimes
(subamortecido, crítico, superamortecido).

## Como rodar
    uv sync
    uv run main.py        # gráfico estático (oscilador.png)
    uv run simulacao      # simulação ao vivo (pygame)

## Simulação ao vivo
Mola + amortecedor animados e o gráfico x(t) desenhado em tempo real:
a solução numérica (Runge-Kutta 4, `src/fisicacomputacional/fisica.py`)
sobre a solução analítica dos três regimes.

| Tecla | Ação |
| --- | --- |
| ↑ / ↓ | aumenta / diminui γ |
| → / ← | aumenta / diminui ω₀ |
| 1 / 2 / 3 | subamortecido / crítico / superamortecido |
| mouse | arrasta o bloco para outra posição inicial |
| Espaço / R / Esc | pausa / reinicia / sai |

## Resultado
<img width="768" height="576" alt="oscilador" src="https://github.com/user-attachments/assets/f2e4b933-bc22-40e3-b585-1df56aa90e51" />
Erro máximo entre numérico e analítico: ~2×10⁻⁹.

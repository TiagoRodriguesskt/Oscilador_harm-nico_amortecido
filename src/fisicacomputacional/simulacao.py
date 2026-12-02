"""Simulação ao vivo do oscilador harmônico amortecido (pygame-ce).

Rodar:  uv run simulacao

Controles:
    ↑ / ↓     aumenta / diminui o amortecimento gamma
    → / ←     aumenta / diminui a frequência natural omega0
    1 2 3     subamortecido / crítico / superamortecido
    mouse     clique e arraste o bloco para escolher a posição inicial
    Espaço    pausa      R  reinicia      Esc ou Q  sai
"""

from __future__ import annotations

import math

import pygame

from fisicacomputacional.fisica import (
    Estado,
    energia,
    passo_rk4,
    regime,
    solucao_analitica,
)

# --- Janela e cores (paleta AdaOS) -----------------------------------------
LARGURA, ALTURA = 1200, 660
FPS = 60
FUNDO = (15, 21, 18)
PAINEL = (24, 33, 29)
GRADE = (44, 58, 52)
MARFIM = (244, 237, 225)
CINZA = (140, 154, 148)
ESMERALDA = (63, 167, 127)
BRONZE = (205, 168, 105)
VINHO = (208, 86, 107)

COR_REGIME = {"subamortecido": ESMERALDA, "crítico": BRONZE, "superamortecido": VINHO}

# --- Física ----------------------------------------------------------------
DT_FISICA = 1 / 600  # passo do RK4 (10 passos por quadro a 60 FPS)
JANELA_GRAFICO = 20.0  # segundos visíveis no gráfico
X_MAX = 1.6  # posição máxima desenhada (m)

# --- Geometria do desenho --------------------------------------------------
PAREDE_X = 40
EQUILIBRIO_X = 270  # pixel onde x = 0
ESCALA = 120  # pixels por metro
BLOCO = 56  # lado do bloco (px)
CHAO_Y = 330
GRAF = pygame.Rect(470, 40, 700, 420)  # área do gráfico


class Simulacao:
    def __init__(self) -> None:
        self.gamma = 0.2
        self.omega0 = 2.0
        self.pausado = False
        self.arrastando = False
        self.reiniciar(1.0, 0.0)

    # --- estado ----------------------------------------------------------
    def reiniciar(self, x0: float, v0: float) -> None:
        self.estado = Estado(x0, v0)
        self.t = 0.0
        self.historico: list[tuple[float, float, float]] = []  # (t, numérica, analítica)
        self.ancorar()
        self.energia0 = max(energia(self.estado, self.omega0), 1e-12)

    def ancorar(self) -> None:
        """A solução analítica recomeça do estado atual (usado ao mudar gamma/omega0)."""
        self.t_ancora = self.t
        self.x_ancora = self.estado.x
        self.v_ancora = self.estado.v

    def mudar_parametros(self, gamma: float, omega0: float) -> None:
        self.gamma = min(max(gamma, 0.0), 8.0)
        self.omega0 = min(max(omega0, 0.2), 6.0)
        self.ancorar()

    def atualizar(self, dt_real: float) -> None:
        if self.pausado or self.arrastando:
            return
        passos = max(1, round(dt_real / DT_FISICA))
        for _ in range(passos):
            self.estado = passo_rk4(self.estado, DT_FISICA, self.gamma, self.omega0)
            self.t += DT_FISICA
        exata = solucao_analitica(
            self.t - self.t_ancora, self.x_ancora, self.v_ancora, self.gamma, self.omega0
        )
        self.historico.append((self.t, self.estado.x, exata))
        while self.historico and self.historico[0][0] < self.t - JANELA_GRAFICO:
            self.historico.pop(0)

    # --- conversões ------------------------------------------------------
    @staticmethod
    def x_para_px(x: float) -> int:
        return int(EQUILIBRIO_X + x * ESCALA)

    def rect_bloco(self) -> pygame.Rect:
        cx = self.x_para_px(self.estado.x)
        return pygame.Rect(cx - BLOCO // 2, CHAO_Y - BLOCO, BLOCO, BLOCO)

    # --- eventos ---------------------------------------------------------
    def evento(self, ev: pygame.event.Event) -> bool:
        """Trata um evento. Devolve False para sair."""
        if ev.type == pygame.QUIT:
            return False
        if ev.type == pygame.KEYDOWN:
            g, w = self.gamma, self.omega0
            if ev.key in (pygame.K_ESCAPE, pygame.K_q):
                return False
            elif ev.key == pygame.K_SPACE:
                self.pausado = not self.pausado
            elif ev.key == pygame.K_r:
                self.reiniciar(1.0, 0.0)
            elif ev.key == pygame.K_UP:
                self.mudar_parametros(g + 0.05, w)
            elif ev.key == pygame.K_DOWN:
                self.mudar_parametros(g - 0.05, w)
            elif ev.key == pygame.K_RIGHT:
                self.mudar_parametros(g, w + 0.1)
            elif ev.key == pygame.K_LEFT:
                self.mudar_parametros(g, w - 0.1)
            elif ev.key == pygame.K_1:
                self.mudar_parametros(0.1 * w, w)
            elif ev.key == pygame.K_2:
                self.mudar_parametros(w, w)
            elif ev.key == pygame.K_3:
                self.mudar_parametros(2.5 * w, w)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.rect_bloco().inflate(20, 20).collidepoint(ev.pos):
                self.arrastando = True
        elif ev.type == pygame.MOUSEMOTION and self.arrastando:
            x = (ev.pos[0] - EQUILIBRIO_X) / ESCALA
            self.estado = Estado(min(max(x, -X_MAX), X_MAX), 0.0)
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.arrastando:
            self.arrastando = False
            self.reiniciar(self.estado.x, 0.0)
        return True

    # --- desenho ---------------------------------------------------------
    def desenhar(self, tela: pygame.Surface, fonte, fonte_g) -> None:
        tela.fill(FUNDO)
        self.desenhar_sistema(tela, fonte)
        self.desenhar_grafico(tela, fonte)
        self.desenhar_painel(tela, fonte, fonte_g)

    def desenhar_sistema(self, tela, fonte) -> None:
        pygame.draw.rect(tela, PAINEL, (20, 40, 430, 420), border_radius=10)
        # parede e chão
        pygame.draw.rect(tela, CINZA, (PAREDE_X - 10, CHAO_Y - 130, 10, 130))
        pygame.draw.line(tela, CINZA, (PAREDE_X - 10, CHAO_Y), (440, CHAO_Y), 2)
        for i in range(PAREDE_X - 10, 440, 14):
            pygame.draw.line(tela, GRADE, (i, CHAO_Y + 2), (i - 8, CHAO_Y + 10), 1)
        # marca do equilíbrio
        pygame.draw.line(tela, GRADE, (EQUILIBRIO_X, CHAO_Y - 120), (EQUILIBRIO_X, CHAO_Y + 18), 1)
        rot = fonte.render("x = 0", True, CINZA)
        tela.blit(rot, (EQUILIBRIO_X - rot.get_width() // 2, CHAO_Y + 20))

        bloco = self.rect_bloco()
        # mola (zigue-zague) na parte de cima do bloco
        y_mola = bloco.top + 16
        self.desenhar_mola(tela, PAREDE_X, bloco.left, y_mola)
        # amortecedor (pistão) na parte de baixo
        y_amort = bloco.bottom - 16
        meio = (PAREDE_X + bloco.left) // 2
        pygame.draw.line(tela, CINZA, (PAREDE_X, y_amort), (meio, y_amort), 3)
        pygame.draw.rect(tela, CINZA, (meio - 34, y_amort - 9, 46, 18), 2)
        pygame.draw.line(tela, CINZA, (meio - 4, y_amort - 7), (meio - 4, y_amort + 7), 4)
        pygame.draw.line(tela, CINZA, (meio - 4, y_amort), (bloco.left, y_amort), 3)
        # bloco
        cor = BRONZE if self.arrastando else COR_REGIME[regime(self.gamma, self.omega0)]
        pygame.draw.rect(tela, cor, bloco, border_radius=6)
        pygame.draw.rect(tela, MARFIM, bloco, 2, border_radius=6)
        m = fonte.render("m", True, FUNDO)
        tela.blit(m, m.get_rect(center=bloco.center))

        dica = "arraste o bloco com o mouse"
        tela.blit(fonte.render(dica, True, CINZA), (40, 420))

    @staticmethod
    def desenhar_mola(tela, x_ini: int, x_fim: int, y: int, voltas: int = 12) -> None:
        pontas = 14  # trechos retos nas pontas
        comp = max(x_fim - x_ini - 2 * pontas, 10)
        pts = [(x_ini, y), (x_ini + pontas, y)]
        for i in range(1, 2 * voltas):
            px = x_ini + pontas + comp * i / (2 * voltas)
            py = y + (10 if i % 2 else -10)
            pts.append((px, py))
        pts += [(x_fim - pontas, y), (x_fim, y)]
        pygame.draw.lines(tela, MARFIM, False, pts, 2)

    def desenhar_grafico(self, tela, fonte) -> None:
        pygame.draw.rect(tela, PAINEL, GRAF.inflate(20, 20), border_radius=10)
        t_fim = max(self.t, JANELA_GRAFICO)
        t_ini = t_fim - JANELA_GRAFICO

        def ponto(t: float, x: float) -> tuple[int, int]:
            px = GRAF.left + (t - t_ini) / JANELA_GRAFICO * GRAF.width
            py = GRAF.centery - x / X_MAX * (GRAF.height / 2)
            return int(px), int(max(GRAF.top, min(GRAF.bottom, py)))

        # grade
        for xv in (-1.5, -1.0, -0.5, 0.5, 1.0, 1.5):
            y = ponto(t_ini, xv)[1]
            pygame.draw.line(tela, GRADE, (GRAF.left, y), (GRAF.right, y), 1)
            tela.blit(fonte.render(f"{xv:+.1f}", True, CINZA), (GRAF.left + 4, y - 18))
        for s in range(math.ceil(t_ini), int(t_fim) + 1, 2):
            x = ponto(s, 0)[0]
            pygame.draw.line(tela, GRADE, (x, GRAF.top), (x, GRAF.bottom), 1)
            tela.blit(fonte.render(f"{s}s", True, CINZA), (x + 3, GRAF.bottom - 18))
        pygame.draw.line(tela, CINZA, (GRAF.left, GRAF.centery), (GRAF.right, GRAF.centery), 1)

        if len(self.historico) > 1:
            exata = [ponto(t, xa) for t, _, xa in self.historico]
            numer = [ponto(t, xn) for t, xn, _ in self.historico]
            pygame.draw.lines(tela, (70, 95, 85), False, exata, 6)  # analítica (fundo)
            pygame.draw.lines(tela, ESMERALDA, False, numer, 2)  # numérica (RK4)

        tela.blit(fonte.render("x(t)  —  RK4 (linha fina) sobre a solução analítica (faixa)",
                               True, MARFIM), (GRAF.left, GRAF.top - 30))

    def desenhar_painel(self, tela, fonte, fonte_g) -> None:
        r = regime(self.gamma, self.omega0)
        y = 490
        tela.blit(fonte_g.render(r.upper(), True, COR_REGIME[r]), (40, y))
        if self.pausado:
            tela.blit(fonte_g.render("PAUSADO", True, BRONZE), (330, y))

        e = energia(self.estado, self.omega0)
        erro = abs(self.historico[-1][1] - self.historico[-1][2]) if self.historico else 0.0
        info = [
            f"γ  = {self.gamma:5.2f} 1/s      ω₀ = {self.omega0:4.2f} rad/s      "
            f"γ/ω₀ = {self.gamma / self.omega0:4.2f}",
            f"t  = {self.t:6.2f} s      x = {self.estado.x:+.3f} m      "
            f"v = {self.estado.v:+.3f} m/s      erro RK4 vs analítica = {erro:.1e}",
        ]
        for i, linha in enumerate(info):
            tela.blit(fonte.render(linha, True, MARFIM), (40, y + 40 + i * 24))

        # barra de energia (fração da energia inicial que ainda resta)
        frac = min(e / self.energia0, 1.0)
        barra = pygame.Rect(40, y + 96, 400, 14)
        pygame.draw.rect(tela, GRADE, barra, border_radius=7)
        pygame.draw.rect(tela, BRONZE, (barra.x, barra.y, int(barra.w * frac), barra.h),
                         border_radius=7)
        tela.blit(fonte.render(f"energia: {frac:5.1%} da inicial", True, MARFIM),
                  (barra.right + 14, barra.y - 3))

        ajuda = "↑↓ γ    ←→ ω₀    1 2 3 regimes    Espaço pausa    R reinicia    Esc sai"
        tela.blit(fonte.render(ajuda, True, CINZA), (40, ALTURA - 32))


def main() -> None:
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Oscilador harmônico amortecido — x'' + 2γx' + ω₀²x = 0")
    fonte = pygame.font.SysFont("jetbrainsmono,dejavusansmono,monospace", 16)
    fonte_g = pygame.font.SysFont("jetbrainsmono,dejavusansmono,monospace", 26, bold=True)
    relogio = pygame.time.Clock()
    sim = Simulacao()

    rodando = True
    while rodando:
        dt = relogio.tick(FPS) / 1000
        for ev in pygame.event.get():
            rodando = sim.evento(ev) and rodando
        sim.atualizar(min(dt, 0.05))  # limita o passo se a janela travar
        sim.desenhar(tela, fonte, fonte_g)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

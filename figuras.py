import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from labagenda import LabAgenda, ReservaInvalida

plt.rcParams["font.family"] = "DejaVu Sans"
AZUL = "#1F4E79"
CINZA = "#D9D9D9"


def caixa(ax, x, y, w, h, texto, cor="#FFFFFF"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       fc=cor, ec=AZUL, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=9)


def seta(ax, x1, y1, x2, y2, texto=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=1.2))
    if texto:
        ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2, texto, fontsize=8, color=AZUL)


# Figura 1 - fluxo de uma reserva
fig, ax = plt.subplots(figsize=(7, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.axis("off")
caixa(ax, 3.2, 8.0, 3.6, 0.7, "Usuário informa laboratório,\nhorários e disciplina", "#DDEBF7")
caixa(ax, 3.2, 6.6, 3.6, 0.8, "Sistema valida datas\n(formato e fim > início)")
caixa(ax, 3.2, 5.0, 3.6, 0.9, "Há conflito com\nreserva ativa?")
caixa(ax, 0.2, 2.9, 3.4, 0.9, "Mostra mensagem de erro\ne solicita novo horário", "#FBE5D6")
caixa(ax, 6.4, 2.9, 3.4, 0.9, "Grava reserva no banco\nSQLite", "#E2F0D9")
caixa(ax, 3.2, 1.0, 3.6, 0.7, "Fim do processo", "#E2F0D9")
seta(ax, 5, 8.0, 5, 7.4)
seta(ax, 5, 6.6, 5, 5.9)
seta(ax, 3.2, 5.45, 3.6, 3.8, "sim")
seta(ax, 6.8, 5.45, 7.9, 3.8, "não")
seta(ax, 1.9, 2.9, 4.2, 1.7)
seta(ax, 7.9, 2.9, 6.8, 1.7)
plt.tight_layout()
plt.savefig("fig1_fluxo.png", dpi=200)
plt.close()

# Figura 2 - arquitetura em camadas
fig, ax = plt.subplots(figsize=(7, 4.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
caixa(ax, 1.0, 6.2, 8.0, 1.2, "Interface de linha de comando (menu)", "#DDEBF7")
caixa(ax, 1.0, 4.1, 8.0, 1.5, "Camada de regras de negócio\nclasse LabAgenda: reservar, cancelar,\nexiste_conflito, horas_por_laboratorio", "#FFF2CC")
caixa(ax, 1.0, 1.9, 8.0, 1.5, "Camada de dados\nbiblioteca sqlite3 (tabelas laboratório e reserva)", "#E2F0D9")
seta(ax, 5, 6.2, 5, 5.6)
seta(ax, 5, 4.1, 5, 3.4)
plt.tight_layout()
plt.savefig("fig2_arquitetura.png", dpi=200)
plt.close()

# Figura 3 - cenario de uso executado no proprio programa
agenda = LabAgenda()
for nome, cap in [("Lab 1", 30), ("Lab 2", 20), ("Lab 3", 25)]:
    agenda.cadastrar_laboratorio(nome, cap)
pedidos = [
    ("Lab 1", "Ana", "Prog I", "2026-03-02 08:00", "2026-03-02 10:00"),
    ("Lab 1", "Bruno", "Prog II", "2026-03-02 09:00", "2026-03-02 11:00"),  # conflito
    ("Lab 1", "Carla", "Dados", "2026-03-03 14:00", "2026-03-03 16:00"),
    ("Lab 2", "Diego", "Redes", "2026-03-02 08:00", "2026-03-02 12:00"),
    ("Lab 2", "Elisa", "Prog I", "2026-03-04 10:00", "2026-03-04 11:30"),
    ("Lab 3", "Fabio", "Web", "2026-03-05 19:00", "2026-03-05 22:00"),
    ("Lab 3", "Gisele", "Dados", "2026-03-05 13:00", "2026-03-05 15:00"),
    ("Lab 1", "Hugo", "Redes", "2026-03-06 08:00", "2026-03-06 09:00"),
]
resultados = []
for p in pedidos:
    try:
        agenda.reservar(*p)
        resultados.append((p[0], p[1], "aceita"))
    except ReservaInvalida as erro:
        resultados.append((p[0], p[1], f"recusada ({erro})"))
totais = agenda.horas_por_laboratorio()
labs = sorted(totais)
valores = [totais[l] for l in labs]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
barras = ax.bar(labs, valores, color=[AZUL, CINZA, CINZA][:len(labs)], width=0.5)
for b, v in zip(barras, valores):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.1, f"{v:.1f} h", ha="center", fontsize=9)
ax.set_ylabel("Horas reservadas")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("fig3_horas.png", dpi=200)
plt.close()

for r in resultados:
    print(r)
print(totais)

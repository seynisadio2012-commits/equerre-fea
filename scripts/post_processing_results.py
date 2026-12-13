import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(BASE, "..", "results")
OUT_DIR = os.path.join(RESULTS_DIR, "post_processing")
os.makedirs(OUT_DIR, exist_ok=True)

# Limite de contrainte admissible (MPa).
# (ex. : limite d'élasticité du matériau divisée par un coefficient de sécurité).
LIMIT = 180

data = np.genfromtxt(os.path.join(RESULTS_DIR, "export_full.txt"), delimiter=",")
data = np.atleast_2d(data)
t, leg, w = data[:, 0], data[:, 1], data[:, 2]
stress = data[:, 3]
vol_mm3 = data[:, 4]
vol = vol_mm3 / 1000.0            # cm^3
has_disp = data.shape[1] > 5
disp = data[:, 5] if has_disp else None

ok = stress < LIMIT
if not ok.any():
    raise SystemExit("Aucune combinaison sous la limite de %s MPa : augmente LIMIT ou change le cas." % LIMIT)
idx_ok = np.where(ok)[0]

i_highest = idx_ok[np.argmax(stress[idx_ok])]
i_lowest = idx_ok[np.argmin(stress[idx_ok])]
i_lowvol = idx_ok[np.argmin(vol[idx_ok])]

# --- Front de Pareto : parmi les combinaisons sous la limite, on garde celles qui
#     améliorent la contrainte quand le volume augmente ---
order = idx_ok[np.argsort(vol[idx_ok])]
pareto_idx, best = [], np.inf
for i in order:
    if stress[i] < best:
        pareto_idx.append(i)
        best = stress[i]
pareto_idx = np.array(pareto_idx)

np.savetxt(os.path.join(OUT_DIR, "pareto_export.txt"),
           np.column_stack((t[pareto_idx], leg[pareto_idx], w[pareto_idx], stress[pareto_idx], vol_mm3[pareto_idx])),
           header="Thickness_mm, Leg_Length_mm, Width_mm, Stress_MPa, Volume_mm3", delimiter=",")


def label_of(i):
    return "t:%g mm\nL:%g mm\nw:%g mm" % (t[i], leg[i], w[i])


def scatter_figure(filename, show_limit=False, highlight=None, color=None, name="", pareto=False):
    fig, ax = plt.subplots(dpi=200)
    ax.grid(True, alpha=0.5)
    if show_limit or highlight is not None or pareto:
        ax.scatter(vol[ok], stress[ok], s=80, facecolor="#0094D9", edgecolor="k")
        ax.scatter(vol[~ok], stress[~ok], s=80, facecolor="gray", edgecolor="k")
        ax.axhline(LIMIT, color="k", linestyle="--")
    else:
        # figure de base : TOUTES les combinaisons (l'ancienne version n'affichait que celles sous la limite)
        ax.scatter(vol, stress, s=80, facecolor="#0094D9", edgecolor="k")
    if highlight is not None:
        ax.scatter(vol[highlight], stress[highlight], s=80, facecolor=color, edgecolor="k",
                   label=name + ",\n" + label_of(highlight))
        ax.legend()
    if pareto:
        ax.plot(vol[pareto_idx], stress[pareto_idx], color="red", linewidth=2)
        ax.scatter(vol[pareto_idx], stress[pareto_idx], s=80, facecolor="red", edgecolor="k", label="front de Pareto")
        ax.legend()
    ax.set_xlabel("Volume [cm³]")
    ax.set_ylabel("Contrainte de von Mises max [MPa]")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, filename))
    plt.close(fig)


scatter_figure("stress_vs_volume.png")
scatter_figure("stress_vs_volume_M_limit.png", show_limit=True)
scatter_figure("stress_vs_volume_highest_stress.png", highlight=i_highest, color="blue", name="contrainte la plus haute (sous la limite)")
scatter_figure("stress_vs_volume_lowest_stress.png", highlight=i_lowest, color="#FFD700", name="contrainte la plus basse")
scatter_figure("stress_vs_volume_lowest_volume.png", highlight=i_lowvol, color="magenta", name="volume minimal (sous la limite)")
scatter_figure("stress_vs_volumes_with_pareto.png", pareto=True)


def variation_figure(xcol, xlabel, group_cols, group_names, filename):
    """Une courbe par combinaison des deux autres paramètres."""
    fig, ax = plt.subplots(dpi=200)
    ax.grid(True, alpha=0.5)
    combos = sorted({tuple(r) for r in data[:, group_cols]})
    for combo in combos:
        m = np.all(data[:, group_cols] == combo, axis=1)
        o = np.argsort(data[m, xcol])
        lab = " ".join("%s:%g" % (n, v) for n, v in zip(group_names, combo))
        ax.plot(data[m, xcol][o], stress[m][o], marker="o", linestyle="-", label=lab)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Contrainte de von Mises max [MPa]")
    ax.legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, filename))
    plt.close(fig)


variation_figure(0, "Épaisseur [mm]", [1, 2], ["L", "w"], "Variation_thickness.png")
variation_figure(2, "Largeur [mm]", [0, 1], ["t", "L"], "Variation_width.png")
variation_figure(1, "Longueur de branche [mm]", [0, 2], ["t", "w"], "Variation_leg_length.png")

if has_disp and not np.isnan(disp).all():
    fig, ax = plt.subplots(dpi=200)
    ax.grid(True, alpha=0.5)
    ax.scatter(vol[ok], disp[ok], s=80, facecolor="#0094D9", edgecolor="k", label="sous la limite de contrainte")
    ax.scatter(vol[~ok], disp[~ok], s=80, facecolor="gray", edgecolor="k", label="au-dessus de la limite")
    ax.set_xlabel("Volume [cm³]")
    ax.set_ylabel("Flèche maximale [mm]")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "displacement_vs_volume.png"))
    plt.close(fig)

print("Combinaison la plus légère sous %s MPa : t=%g, L=%g, w=%g -> %.1f MPa, %.1f cm³" %
      (LIMIT, t[i_lowvol], leg[i_lowvol], w[i_lowvol], stress[i_lowvol], vol[i_lowvol]))
print("Post-traitement terminé. Figures dans :", OUT_DIR)

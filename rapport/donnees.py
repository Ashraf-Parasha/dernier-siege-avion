"""Données des figures du rapport (pgfplots). Reprend les hypothèses de dernier_siege.py sans le modifier."""
from math import exp, lgamma, log
import numpy as np

C, P_BAS, P_PLEIN, LAM = 180, 80, 250, 45
pmf = lambda k: exp(-LAM + k * log(LAM) - lgamma(k + 1))
p_au_moins = lambda x: 1 - sum(pmf(k) for k in range(x))          # P(D >= x)

# Loi de Poisson de la demande plein tarif
with open("poisson.dat", "w") as f:
    f.write("k p\n" + "".join(f"{k} {pmf(k):.6f}\n" for k in range(15, 81)))

# Prix seuil : valeur de la x-ième place restante = 250 * P(D >= x), tracée selon les places déjà vendues
with open("prix_seuil.dat", "w") as f:
    f.write("vendues restantes prix\n")
    for x in range(1, C + 1):
        f.write(f"{C - x} {x} {P_PLEIN * p_au_moins(x):.3f}\n")

# Revenu moyen selon le nombre de places protégées (mêmes 1 000 vols que dernier_siege.py)
rng = np.random.default_rng(0)
d_bas, d_plein = rng.poisson(200, 1000), rng.poisson(LAM, 1000)
def revenu(y):
    vb = np.minimum(d_bas, C - y)
    return P_BAS * vb + P_PLEIN * np.minimum(d_plein, C - vb)
courbe = np.array([revenu(y).mean() for y in range(C + 1)])
with open("revenu.dat", "w") as f:
    f.write("y r\n" + "".join(f"{y} {r:.1f}\n" for y, r in enumerate(courbe)))

# Chiffres cités dans le texte
for x in (1, 10, 20, 30, 40, 45, 47, 48, 49, 50, 55, 60, 70):
    print(f"x={x:3d}  P(D>={x})={p_au_moins(x):.4f}  prix seuil={P_PLEIN * p_au_moins(x):7.2f}")
r0, r48 = revenu(0), revenu(48)
print("best", courbe.argmax(), "fcfs", r0.mean(), r0.std(), "prot", r48.mean(), r48.std(),
      "P(prot<fcfs)", (r48 < r0).mean(), "min prot", r48.min(), "E[min(D,48)]", np.minimum(d_plein, 48).mean())
print("E[D]", LAM, "P(D<=35)", 1 - p_au_moins(36), "P(D>=55)", p_au_moins(55), "P(D>48)", p_au_moins(49))

"""Combien de places garder pour le plein tarif ? Règle de Littlewood vs simulation."""
import json
from math import exp, factorial
import numpy as np
import matplotlib.pyplot as plt

C, P_BAS, P_PLEIN = 180, 80, 250   # A320, tarifs en euros
LAM_PLEIN, LAM_BAS = 45, 200       # demandes moyennes (Poisson)
N_VOLS, SEED = 1000, 0

def proba_au_moins(y, lam):
    """P(D >= y) pour D ~ Poisson(lam)."""
    return 1 - sum(exp(-lam) * lam**k / factorial(k) for k in range(y))

# 1. Littlewood : on protège la y-ième place tant que P_PLEIN * P(D >= y) > P_BAS
y_theo = 0
while P_PLEIN * proba_au_moins(y_theo + 1, LAM_PLEIN) > P_BAS:
    y_theo += 1

# 2. Simulation : les clients bas prix réservent d'abord, le plein tarif ensuite
def revenu(y, n_vols, lam_bas=LAM_BAS, seed=SEED):
    rng = np.random.default_rng(seed)               # mêmes vols pour chaque seuil
    d_bas, d_plein = rng.poisson(lam_bas, n_vols), rng.poisson(LAM_PLEIN, n_vols)
    vendus_bas = np.minimum(d_bas, C - y)            # on refuse le bas prix au-delà de C - y
    vendus_plein = np.minimum(d_plein, C - vendus_bas)
    return P_BAS * vendus_bas + P_PLEIN * vendus_plein

seuils = np.arange(C + 1)
courbe = np.array([revenu(y, N_VOLS).mean() for y in seuils])
courbe_big = np.array([revenu(y, 100_000, seed=1).mean() for y in seuils])
y_sim, y_big = int(seuils[courbe.argmax()]), int(seuils[courbe_big.argmax()])

# 3. Comparaison avec le premier arrivé, premier servi (y = 0)
fcfs, prot = revenu(0, N_VOLS), revenu(y_theo, N_VOLS)
gain = 100 * (prot.mean() / fcfs.mean() - 1)
gain_150 = 100 * (revenu(y_theo, N_VOLS, 150).mean() / revenu(0, N_VOLS, 150).mean() - 1)

res = dict(y_littlewood=y_theo, y_simule_1000=y_sim, y_simule_100000=y_big,
           revenu_fcfs=round(fcfs.mean()), revenu_protege=round(prot.mean()),
           gain_pct=round(gain, 1), gain_pct_si_demande_bas_150=round(gain_150, 1),
           ecart_revenu_seuil_simule_vs_theo=round(courbe[y_sim] - courbe[y_theo]))
print(json.dumps(res, indent=2, ensure_ascii=False))
json.dump(res, open("results.json", "w"), indent=2, ensure_ascii=False)

plt.figure(figsize=(7, 3.6))
plt.plot(seuils, courbe / 1e3, color="#0aa", label="1 000 vols simulés")
plt.plot(seuils, courbe_big / 1e3, color="#555", lw=0.8, ls="--", label="100 000 vols")
plt.axvline(y_theo, color="#c0c", label=f"Littlewood : {y_theo} places")
plt.xlabel("Places protégées pour le plein tarif"); plt.ylabel("Revenu moyen par vol (k€)")
plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
plt.savefig("figures/revenu_seuil.pdf"); plt.savefig("figures/revenu_seuil.png", dpi=200)

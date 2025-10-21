
from __future__ import annotations
import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from src.wake_formulas import (
    gaussian_U_over_Uinf_centerline, jensen_centerline_U_over_Uinf, k_star_from_TI, epsilon_from_ct
)

def validate_and_plot(outdir="outputs"):
    D = 120.0          # m
    ct = 0.8           # illustrative; within 0..1
    I_vals = [0.06, 0.12]  # 6% and 12% TI
    x_over_D = np.linspace(1, 20, 200)
    # Gaussian centerline: U/Uinf vs x/D
    fig, ax = plt.subplots()
    for I in I_vals:
        uu = [gaussian_U_over_Uinf_centerline(xd*D, D, ct, I) for xd in x_over_D]
        ax.plot(x_over_D, uu, label=f"Gaussian TI={int(I*100)}%")
    # Jensen with k_w onshore=0.075 as a reference
    uu_j = [jensen_centerline_U_over_Uinf(xd*D, D, ct, 0.075) for xd in x_over_D]
    ax.plot(x_over_D, uu_j, linestyle="--", label="Jensen k_w=0.075")
    ax.set_xlabel("x/D")
    ax.set_ylabel("Centerline U/U∞")
    ax.set_title("Centerline recovery vs. downstream distance")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{outdir}/validation_centerline_U_over_Uinf.png")
    plt.close(fig)

    # Show how k* and epsilon vary with inputs
    ks = [k_star_from_TI(I) for I in np.linspace(0.02, 0.20, 50)]
    fig2, ax2 = plt.subplots()
    ax2.plot(np.linspace(2, 20, 50), ks)
    ax2.set_xlabel("Turbulence intensity [%]")
    xt = ax2.get_xticks()
    ax2.set_xticklabels([f"{t:.0f}%" for t in xt])
    ax2.set_ylabel("k* (wake expansion coefficient)")
    ax2.set_title("Niayifar & Porté-Agel linear k*–TI relation")
    fig2.tight_layout()
    fig2.savefig(f"{outdir}/validation_kstar_TI.png")
    plt.close(fig2)

    eps = epsilon_from_ct(ct)
    with open(f"{outdir}/validation_numbers.txt", "w") as f:
        f.write(f"Inputs: D={D} m, Ct={ct}\n")
        f.write(f"epsilon from Ct: {eps:.4f} (dimensionless, σ/D intercept)\n")
        for I in I_vals:
            f.write(f"k* for TI={I*100:.0f}%: {k_star_from_TI(I):.4f}\n")

if __name__ == "__main__":
    validate_and_plot()
    print("Wrote plots to outputs/.")

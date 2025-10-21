
from __future__ import annotations
import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from dataclasses import dataclass
from src.wake_formulas import gaussian_U_over_Uinf_centerline

@dataclass
class Params:
    D: float = 120.0
    ct: float = 0.8
    TI: float = 0.08           # 8% TI
    spacing_D: float = 6.0     # 6D spacing
    hours: int = 24

def synthetic_series(T=24, seed=1):
    rng = np.random.RandomState(seed)
    t = np.arange(T)
    # simple diurnal wind around 9 m/s
    U = 9 + 2*np.sin(2*np.pi*(t/24 - 0.25)) + 0.5*rng.randn(T)
    U = np.clip(U, 0, None)
    # simple price series inversely related to wind (just for illustration)
    price = 70 - 1.5*(U - U.mean())
    return pd.DataFrame({"U_inf": U, "price": price}, index=pd.RangeIndex(T, name="h"))

def simple_power_curve(u):
    # piecewise linear toy curve: cut-in 3, rated 12, cut-out 25; rated power=1
    u = np.asarray(u)
    p = np.where(u < 3, 0.0,
        np.where(u < 12, (u-3)/(12-3), 1.0))
    # cut-out not modelled for simplicity
    return p

def run_demo(params=Params(), outdir="outputs"):
    df = synthetic_series(params.hours)
    x = params.spacing_D * params.D
    # baseline: both turbines see U_inf
    df["P_T1_base"] = simple_power_curve(df["U_inf"])
    df["P_T2_base"] = simple_power_curve(df["U_inf"])
    # wake: turbine 2 sees Gaussian centerline reduction from turbine 1
    U2_over = gaussian_U_over_Uinf_centerline(x, params.D, params.ct, params.TI)  # constant over time for simplicity
    df["U_T2_wake"] = df["U_inf"] * U2_over
    df["P_T1_wake"] = df["P_T1_base"]
    df["P_T2_wake"] = simple_power_curve(df["U_T2_wake"])

    # capacity factor over T (mean power since rated=1)
    cf_base = (df["P_T1_base"] + df["P_T2_base"]).mean()/2
    cf_wake = (df["P_T1_wake"] + df["P_T2_wake"]).mean()/2
    # revenue proxies
    df["rev_base"] = df["price"] * (df["P_T1_base"] + df["P_T2_base"])
    df["rev_wake"] = df["price"] * (df["P_T1_wake"] + df["P_T2_wake"])
    R_base = df["rev_base"].sum()
    R_wake = df["rev_wake"].sum()

    # Bars
    fig, ax = plt.subplots()
    ax.bar(["Baseline","Wake"], [cf_base, cf_wake])
    ax.set_ylabel("Avg capacity factor")
    ax.set_title("CF: 2-turbine row, Gaussian wake on T2")
    fig.tight_layout()
    fig.savefig(f"{outdir}/demo_cf_bar.png")
    plt.close(fig)

    fig2, ax2 = plt.subplots()
    ax2.bar(["Baseline","Wake"], [R_base, R_wake])
    ax2.set_ylabel("Revenue proxy (price×energy; a.u.)")
    ax2.set_title("Revenue: 2-turbine row, Gaussian wake on T2")
    fig2.tight_layout()
    fig2.savefig(f"{outdir}/demo_revenue_bar.png")
    plt.close(fig2)

    # Time series price & power
    fig3, ax3 = plt.subplots()
    ax3.plot(df.index, df["price"], label="price")
    ax3.set_ylabel("price (a.u.)")
    ax3.set_xlabel("hour")
    ax3.set_title("Price profile")
    ax3.legend()
    fig3.tight_layout()
    fig3.savefig(f"{outdir}/demo_price_ts.png")
    plt.close(fig3)

    # Summary text
    with open(f"{outdir}/demo_summary.txt", "w") as f:
        f.write(f"Gaussian U2_over at {params.spacing_D}D, TI={params.TI*100:.0f}%, Ct={params.ct}: {U2_over:.3f}\n")
        f.write(f"Avg CF baseline={cf_base:.3f}, wake={cf_wake:.3f}, delta={(cf_wake-cf_base):.3f}\n")
        f.write(f"Revenue baseline={R_base:.1f}, wake={R_wake:.1f}, delta={R_wake-R_base:.1f}\n")

if __name__ == "__main__":
    run_demo()
    print("Wrote demo_* plots and summary to outputs/.")

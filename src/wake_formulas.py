
"""
Wake formula implementations with citations:

- Jensen/PARK (top-hat) centerline deficit and U(x):
  Eq. (6) in Ma et al. 2022 (Wind Energ. Sci.): 
  U(x)/U∞ = 1 - [2 a] / (1 + 2 k_w x / D)^2,  with  a = (1 - sqrt(1 - C_T))/2.
  Ref: Ma et al., 2022. The Jensen wind farm parameterization. WES 7, 2407–2431. Eq. (6)-(7).

- Gaussian Bastankhah & Porté-Agel with Niayifar k* (axisymmetric far wake):
  W(x,y,z) = (U - U∞)/U∞ = [ 1 - sqrt( 1 - C_T / (8 (σ/D)^2) ) ] * exp( - ((y - y0)^2 + (z - z_h)^2) / (2 σ^2) ).
  σ/D = k* (x/D) + ε,   ε = 0.2 * sqrt(β),   β = 0.5 * (1 + sqrt(1 - C_T)) / sqrt(1 - C_T)
  k* = 0.3837 * I + 0.003678 (I in absolute units, e.g. 0.06 for 6%).
  Ref: Aerts et al., 2023, arXiv:2302.07334, Eqs. (1)-(4). Based on Bastankhah & Porté-Agel (2014) and Niayifar & Porté-Agel (2016).

- Superposition helpers: Linear sum (Lissaman) and Sum-of-Squares (Katic et al., PARK).
  Ref: PyWake docs; Ma et al., 2022; Nature Sci. Rep. 2023 on optimized superposition.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Iterable, Tuple, List

# ----------------------------- Jensen / PARK --------------------------------

def induction_from_ct(ct: float) -> float:
    """a = (1 - sqrt(1 - Ct)) / 2"""
    if ct < 0 or ct > 1:
        raise ValueError("Ct must be in [0,1].")
    return (1.0 - math.sqrt(1.0 - ct)) / 2.0

def jensen_centerline_U_over_Uinf(x: float, D: float, ct: float, k_w: float) -> float:
    """Hub-height centerline wind ratio U(x)/U∞ for a single upstream wake.
    Eq. (6) Ma et al. (2022) WES.
    """
    if x <= 0:
        return 1.0
    a = induction_from_ct(ct)
    denom = (1.0 + 2.0 * k_w * (x / D)) ** 2
    return max(1.0 - 2.0 * a / denom, 0.0)

# ----------------------------- Gaussian (BPA + Niayifar) --------------------

def k_star_from_TI(I: float) -> float:
    """Niayifar & Porté-Agel linear fit: k* = 0.3837*I + 0.003678 (I as fraction)."""
    return 0.3837 * I + 0.003678

def epsilon_from_ct(ct: float) -> float:
    """ε = 0.2 * sqrt(β), β = 0.5 * (1 + sqrt(1 - Ct)) / sqrt(1 - Ct) ."""
    beta = 0.5 * (1.0 + math.sqrt(1.0 - ct)) / math.sqrt(1.0 - ct)
    return 0.2 * math.sqrt(beta)

def gaussian_centerline_deficit(x: float, D: float, ct: float, I: float) -> float:
    """Centerline normalized velocity deficit W(x) at y=0,z=z_h (axisymmetric far-wake).
    Using Eqs. (1)-(4) from Aerts et al. (2023) arXiv:2302.07334.
    Returns W = (U - U∞)/U∞ (negative), so U/U∞ = 1 + W.
    """
    if x <= 0:
        return 0.0
    ks = k_star_from_TI(I)
    eps = epsilon_from_ct(ct)
    sigma_over_D = ks * (x / D) + eps
    # amplitude C(x)
    denom = 8.0 * (sigma_over_D ** 2)  # axisymmetric: σ_y=σ_z=σ
    inside = max(1.0 - ct / denom, 0.0)
    Cx = 1.0 - math.sqrt(inside)
    # centerline -> exp term equals 1
    W = -Cx  # deficit is negative
    return W

def gaussian_U_over_Uinf_centerline(x: float, D: float, ct: float, I: float) -> float:
    """Return centerline U/U∞ using Gaussian model (axisymmetric)."""
    return 1.0 + gaussian_centerline_deficit(x, D, ct, I)

# ----------------------------- Superposition ---------------------------------

def linear_superposition(U_inf: float, deficits: Iterable[float]) -> float:
    """Freestream linear superposition of deficits (deficits negative)."""
    total_deficit = sum(deficits)
    return max(U_inf * (1.0 + total_deficit), 0.0)

def sum_of_squares_superposition(U_inf: float, deficits: Iterable[float]) -> float:
    """Sum-of-squares (RSS) superposition of velocity deficits (SOSFS)."""
    squared = sum((d)**2 for d in deficits)
    total = -math.sqrt(squared)  # negative deficit
    return max(U_inf * (1.0 + total), 0.0)

# ----------------------------- Utilities -------------------------------------

@dataclass
class Turbine:
    x: float
    y: float
    D: float
    ct: float

def two_turbines_inline_deficit(U_inf: float, D: float, ct: float, I: float, spacing_D: float,
                                model: str = "gaussian", superpose: str = "sos") -> Tuple[float,float]:
    """Compute U/U∞ at T1 and T2 centerline for two turbines aligned with flow.
    Returns (U1/U∞, U2/U∞).
    """
    x1 = 0.0
    x2 = spacing_D * D
    # Turbine 1 sees freestream
    U1 = U_inf
    # Turbine 2 sees deficit from turbine 1 at x = spacing*D
    if model == "gaussian":
        U2_over = gaussian_U_over_Uinf_centerline(x2 - x1, D, ct, I)
    elif model == "jensen":
        # choose k_w from rule-of-thumb: 0.075 onshore; 0.04 offshore (user/experiment)
        k_w = 0.075
        U2_over = jensen_centerline_U_over_Uinf(x2 - x1, D, ct, k_w)
    else:
        raise ValueError("model must be 'gaussian' or 'jensen'")
    U2 = U_inf * U2_over
    return (U1/U_inf, U2/U_inf)

"""Simply supported beam: reactions, shear force (SFD) and bending moment (BMD).

Sign convention:
  - Loads act downward (positive value = downward).
  - Shear force: positive when the left part tends to move upward.
  - Bending moment: positive = sagging (tension at bottom).
Units: use any consistent set (e.g. m, kN, kN/m -> kN.m).
"""

from dataclasses import dataclass, field
import numpy as np


@dataclass
class PointLoad:
    position: float  # distance from left support
    magnitude: float  # downward


@dataclass
class UDL:
    start: float
    end: float
    intensity: float  # load per unit length, downward


@dataclass
class Beam:
    length: float
    point_loads: list = field(default_factory=list)
    udls: list = field(default_factory=list)

    def __post_init__(self):
        if self.length <= 0:
            raise ValueError("Beam length must be positive.")

    def add_point_load(self, position, magnitude):
        if not 0 <= position <= self.length:
            raise ValueError("Point load must be within the beam length.")
        self.point_loads.append(PointLoad(position, magnitude))

    def add_udl(self, start, end, intensity):
        if not 0 <= start < end <= self.length:
            raise ValueError("UDL must satisfy 0 <= start < end <= length.")
        self.udls.append(UDL(start, end, intensity))

    def reactions(self):
        """Return (R_A, R_B): left and right support reactions (upward)."""
        total = sum(p.magnitude for p in self.point_loads)
        total += sum(u.intensity * (u.end - u.start) for u in self.udls)
        moment_about_a = sum(p.magnitude * p.position for p in self.point_loads)
        moment_about_a += sum(
            u.intensity * (u.end - u.start) * (u.start + u.end) / 2
            for u in self.udls
        )
        rb = moment_about_a / self.length
        return total - rb, rb

    def shear(self, x):
        ra, _ = self.reactions()
        v = ra
        for p in self.point_loads:
            if p.position <= x:
                v -= p.magnitude
        for u in self.udls:
            if x > u.start:
                v -= u.intensity * (min(x, u.end) - u.start)
        return v

    def moment(self, x):
        ra, _ = self.reactions()
        m = ra * x
        for p in self.point_loads:
            if p.position < x:
                m -= p.magnitude * (x - p.position)
        for u in self.udls:
            if x > u.start:
                length = min(x, u.end) - u.start
                centroid = u.start + length / 2
                m -= u.intensity * length * (x - centroid)
        return m

    def diagrams(self, n=1001):
        """Return arrays x, V(x), M(x)."""
        x = np.linspace(0, self.length, n)
        v = np.array([self.shear(xi) for xi in x])
        m = np.array([self.moment(xi) for xi in x])
        return x, v, m

    def max_moment(self, n=2001):
        x, _, m = self.diagrams(n)
        i = int(np.argmax(np.abs(m)))
        return float(x[i]), float(m[i])


def plot(beam, filename=None, show=False):
    import matplotlib

    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x, v, m = beam.diagrams()
    ra, rb = beam.reactions()
    xm, mm = beam.max_moment()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    ax1.plot(x, v, color="tab:blue")
    ax1.fill_between(x, v, alpha=0.2, color="tab:blue")
    ax1.axhline(0, color="k", lw=0.8)
    ax1.set_ylabel("Shear force V (kN)")
    ax1.set_title(f"SFD & BMD  |  R_A = {ra:.2f} kN, R_B = {rb:.2f} kN")
    ax1.grid(alpha=0.3)

    ax2.plot(x, m, color="tab:red")
    ax2.fill_between(x, m, alpha=0.2, color="tab:red")
    ax2.axhline(0, color="k", lw=0.8)
    ax2.invert_yaxis()  # sagging moment drawn on tension side (downward)
    ax2.plot(xm, mm, "ko")
    ax2.annotate(f"M_max = {mm:.2f} kN.m\nat x = {xm:.2f} m", (xm, mm),
                 textcoords="offset points", xytext=(10, -30))
    ax2.set_ylabel("Bending moment M (kN.m)")
    ax2.set_xlabel("x (m)")
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    if filename:
        fig.savefig(filename, dpi=150)
    if show:
        plt.show()
    plt.close(fig)

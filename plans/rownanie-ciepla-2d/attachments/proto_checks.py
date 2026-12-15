"""Prototype check of the accepted tolerances: convergence order (academic) and discrete energy balance (Robin plate).

Uses fast diagonalization of the Crank-Nicolson system built from 1D lumped-mass operators.
"""

import itertools

import numpy as np
import scipy.linalg as sla


def operator_1d(n: int, length: float, robin: float | None) -> tuple[np.ndarray, np.ndarray]:
    """Return lumped mass weights and dense stiffness for n nodes; robin=None means Dirichlet (interior nodes only)."""
    dx = length / (n - 1)
    if robin is None:
        m = n - 2
        w = np.full(m, dx)
        k = (np.diag(np.full(m, 2.0)) - np.diag(np.ones(m - 1), 1) - np.diag(np.ones(m - 1), -1)) / dx
        return w, k
    w = np.full(n, dx)
    w[0] = w[-1] = dx / 2
    k = (np.diag(np.full(n, 2.0)) - np.diag(np.ones(n - 1), 1) - np.diag(np.ones(n - 1), -1)) / dx
    k[0, 0] = k[-1, -1] = 1.0 / dx
    k[0, 0] += robin
    k[-1, -1] += robin
    return w, k


class FastCN:
    """Crank-Nicolson stepper for C*w*du/dt = -cond*(Kx+Ky)u - sink*w*(u-amb) + power, solved by fast diagonalization."""

    def __init__(self, wx, kx, wy, ky, cap, cond, sink, dt):
        self.wx, self.kx, self.wy, self.ky = wx, kx, wy, ky
        self.cap, self.cond, self.sink, self.dt = cap, cond, sink, dt
        lx, self.vx = sla.eigh(kx, np.diag(wx))
        ly, self.vy = sla.eigh(ky, np.diag(wy))
        self.diag = (cap + dt / 2 * sink) + dt / 2 * cond * (lx[:, None] + ly[None, :])

    def apply_k(self, u):
        """Return K u for the 2D operator (conduction plus surface sink, without ambient)."""
        w2 = np.outer(self.wx, self.wy)
        return self.cond * (self.kx @ u * self.wy[None, :] + self.wx[:, None] * u @ self.ky.T) + self.sink * w2 * u

    def step(self, u, rhs_extra):
        """Advance one step; rhs_extra is the time-averaged source/ambient term per node."""
        w2 = np.outer(self.wx, self.wy)
        rhs = self.cap * w2 * u - self.dt / 2 * self.apply_k(u) + self.dt * rhs_extra
        t = self.vx.T @ rhs @ self.vy
        return self.vx @ (t / self.diag) @ self.vy.T


def convergence() -> None:
    """Print academic errors and observed orders for N = 17, 33, 65, 129 with dt = dx / 4 at t = 0.125."""
    errs = []
    for n in (17, 33, 65, 129):
        wx, kx = operator_1d(n, 1.0, None)
        dx = 1.0 / (n - 1)
        dt = dx / 4
        x = np.linspace(0, 1, n)[1:-1]
        u = np.sin(np.pi * x)[:, None] * np.sin(np.pi * x)[None, :]
        cn = FastCN(wx, kx, wx, kx, 1.0, 1.0, 0.0, dt)
        steps = round(0.125 / dt)
        for _ in range(steps):
            u = cn.step(u, 0.0)
        exact = np.exp(-2 * np.pi**2 * 0.125) * np.sin(np.pi * x)[:, None] * np.sin(np.pi * x)[None, :]
        e = u - exact
        errs.append((np.max(np.abs(e)), np.sqrt(np.mean(e**2))))
        print(f"N={n:4d} steps={steps:4d} err_max={errs[-1][0]:.3e} err_rms={errs[-1][1]:.3e}")
    for a, b in itertools.pairwise(errs):
        print(f"order max={np.log2(a[0] / b[0]):.4f} rms={np.log2(a[1] / b[1]):.4f}")


def energy_balance() -> None:
    """Print discrete energy balance residual for an aluminium plate with edge Robin, surface sink and a source."""
    rho, cp, k, h, d, amb = 2702.0, 903.0, 237.0, 10.0, 0.0016, 20.0
    lx, ly, n = 0.1, 0.06, 81
    ny = round((n - 1) * ly / lx) + 1
    wx, kx = operator_1d(n, lx, h / k)
    wy, ky = operator_1d(ny, ly, h / k)
    cap, cond, sink = rho * cp * d, k * d, 2 * h
    dt = 0.5
    cn = FastCN(wx, kx, wy, ky, cap, cond, sink, dt)
    w2 = np.outer(wx, wy)
    edge = np.zeros((n, ny))
    edge[0, :] += wy
    edge[-1, :] += wy
    edge[:, 0] += wx
    edge[:, -1] += wx
    src = np.zeros((n, ny))
    src[35:46, 20:28] = w2[35:46, 20:28]
    src /= src.sum()
    u = np.full((n, ny), 20.0)
    e0 = cap * np.sum(w2 * u)
    supplied = 0.0
    for i in range(200):
        p_old = 5.0 if (i * dt) % 120 < 60 else 0.0
        p_new = 5.0 if ((i + 1) * dt) % 120 < 60 else 0.0
        amb_term = (sink * w2 + h * d * edge) * amb
        u_new = cn.step(u, (p_old + p_new) / 2 * src + amb_term)
        ubar = (u + u_new) / 2
        loss = np.sum(sink * w2 * (ubar - amb)) + np.sum(h * d * edge * (ubar - amb))
        supplied += dt * ((p_old + p_new) / 2 - loss)
        u = u_new
    e1 = cap * np.sum(w2 * u)
    resid = abs(e1 - e0 - supplied)
    print(f"dE={e1 - e0:.6e} J supplied={supplied:.6e} J residual={resid:.3e} relative={resid / max(abs(e1 - e0), 1e-30):.3e}")


if __name__ == "__main__":
    convergence()
    energy_balance()

"""Benchmark of Crank-Nicolson linear solves for the 2D thin-plate heat model.

Compares three ways of solving (M + dt/2 K) u_new = (M - dt/2 K) u_old + dt * b on an N x N node grid:
sparse LU (scipy splu), fast diagonalization (separable 1D eigenproblems + dense matmul),
and conjugate gradients with a Jacobi preconditioner warm-started from the previous step.
"""

import sys
import time

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
import scipy.sparse.linalg as spla

RHO, CP, K_COND = 2702.0, 903.0, 237.0
H_CONV, THICK, SIDE = 10.0, 0.002, 0.2


def build_1d(n: int, side: float, robin: float) -> tuple[sp.csr_matrix, sp.csr_matrix, np.ndarray]:
    """Return 1D lumped mass, stiffness with Robin ends and node weights for n nodes on [0, side]."""
    dx = side / (n - 1)
    w = np.full(n, dx)
    w[0] = w[-1] = dx / 2
    main = np.full(n, 2.0 / dx)
    main[0] = main[-1] = 1.0 / dx
    off = np.full(n - 1, -1.0 / dx)
    stiff = sp.diags([off, main, off], [-1, 0, 1]).tolil()
    stiff[0, 0] += robin
    stiff[n - 1, n - 1] += robin
    return sp.diags(w).tocsr(), stiff.tocsr(), w


def build_2d(n: int, dt: float) -> tuple[sp.csc_matrix, sp.csr_matrix, tuple]:
    """Assemble the CN left matrix A and right matrix B for an n x n plate."""
    mx, kx, wx = build_1d(n, SIDE, H_CONV / K_COND)
    m2 = sp.kron(mx, mx)
    k2 = K_COND * THICK * (sp.kron(kx, mx) + sp.kron(mx, kx)) + 2 * H_CONV * m2
    mass = RHO * CP * THICK * m2
    a = (mass + dt / 2 * k2).tocsc()
    b = (mass - dt / 2 * k2).tocsr()
    return a, b, (mx, kx, wx)


def time_it(fn, repeats: int) -> float:
    """Return mean wall time of fn over repeats calls, in milliseconds."""
    t0 = time.perf_counter()
    for _ in range(repeats):
        fn()
    return (time.perf_counter() - t0) / repeats * 1e3


def bench(n: int, dt: float) -> None:
    """Print setup and per-step timings of the three solvers for an n x n grid."""
    t0 = time.perf_counter()
    a, b, (mx, kx, _wx) = build_2d(n, dt)
    t_build = (time.perf_counter() - t0) * 1e3
    u = 20.0 + np.random.default_rng(0).random(n * n)
    rhs = b @ u

    line = f"N={n:5d} nodes={n * n:8d} build={t_build:8.1f}ms"
    if n <= 1000:
        t0 = time.perf_counter()
        lu = spla.splu(a)
        t_fact = (time.perf_counter() - t0) * 1e3
        t_solve = time_it(lambda: lu.solve(rhs), 5)
        line += f" | splu fact={t_fact:9.1f}ms solve={t_solve:8.2f}ms fill={lu.L.nnz + lu.U.nnz:10d}"
    else:
        line += " | splu skipped"

    t0 = time.perf_counter()
    lam, vec = sla.eigh(kx.toarray(), mx.toarray())
    c0 = RHO * CP * THICK + dt / 2 * 2 * H_CONV
    diag = c0 + dt / 2 * K_COND * THICK * (lam[:, None] + lam[None, :])
    t_fd_setup = (time.perf_counter() - t0) * 1e3
    rmat = rhs.reshape(n, n)

    def fd_solve() -> np.ndarray:
        """Solve A u = rhs by fast diagonalization."""
        t = vec.T @ rmat @ vec
        return vec @ (t / diag) @ vec.T

    t_fd = time_it(fd_solve, 5)
    if n <= 1000:
        err = np.max(np.abs(fd_solve().ravel() - lu.solve(rhs)))
        line += f" | FD setup={t_fd_setup:8.1f}ms solve={t_fd:8.2f}ms maxdiff={err:.1e}"
    else:
        line += f" | FD setup={t_fd_setup:8.1f}ms solve={t_fd:8.2f}ms"

    dinv = 1.0 / a.diagonal()
    precond = spla.LinearOperator(a.shape, matvec=lambda x: dinv * x)
    iters = [0]

    def count(_x: np.ndarray) -> None:
        """Count CG iterations."""
        iters[0] += 1

    t0 = time.perf_counter()
    spla.cg(a, rhs, x0=u, rtol=1e-10, M=precond, callback=count)
    t_cg = (time.perf_counter() - t0) * 1e3
    line += f" | CG jacobi={t_cg:8.1f}ms iters={iters[0]}"
    print(line, flush=True)


if __name__ == "__main__":
    dt_value = float(sys.argv[1])
    for size in [int(s) for s in sys.argv[2:]]:
        bench(size, dt_value)

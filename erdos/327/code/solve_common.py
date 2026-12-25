"""Shared helpers to run the PACE-2019 branch-and-reduce MIS kernel."""
import os
import subprocess
import time
from graph import forbidden_edges, adjacency, is_independent, check_condition_direct
from reductions import reduce_instance, reconstruct_witness


def solve_instance(n, variant=2, solver=None, timelimit=90.0, workdir=None):
    if solver is None:
        solver = os.path.join(os.path.dirname(__file__), 'bin', 'bnr')
    if workdir is None:
        workdir = os.path.dirname(os.path.dirname(__file__))
    log, verts, edges = reduce_instance(n, variant)
    edgefile = os.path.join(workdir, f'.tmp_red_{variant}_{n}.edges')
    with open(edgefile, 'w') as f:
        f.write(f'{len(verts)} {len(edges)}\n')
        for u, v in edges:
            f.write(f'{u} {v}\n')
    t0 = time.time()
    cp = subprocess.run(
        ['nice', '-n', '10', solver, edgefile, str(timelimit)],
        capture_output=True, text=True, timeout=timelimit + 60)
    dt = time.time() - t0
    try:
        os.remove(edgefile)
    except OSError:
        pass
    if cp.returncode != 0:
        raise RuntimeError(f'solver failed rc={cp.returncode}: {cp.stderr[-500:]}')
    lines = cp.stdout.strip().splitlines()
    if not lines or lines[0].startswith('TIMEOUT'):
        raise RuntimeError(f'solver timeout at n={n}')
    parts = lines[0].split()
    opt = int(parts[1])
    reduced_selection = list(map(int, lines[1].split()[1:]))
    if len(reduced_selection) != opt:
        raise RuntimeError('solver returned inconsistent witness length')
    S = reconstruct_witness(log, verts, reduced_selection)
    adj = adjacency(n, variant)
    ok, bad = is_independent(S, adj)
    if not ok:
        raise RuntimeError(f'reconstructed set has bad edge {bad}')
    ok, info = check_condition_direct(S, variant)
    if not ok:
        raise RuntimeError(f'direct definition check failed: {info}')
    return {
        'n': n,
        'value': len(S),
        'forced': len(log),
        'reduced_vertices': len(verts),
        'reduced_edges': len(edges),
        'solver_time_sec': dt,
        'witness': sorted(S),
    }

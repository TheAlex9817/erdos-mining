"""Sound exact reductions for maximum independent set, with reconstruction.

The reductions preserve alpha(G) exactly:
  * isolated vertex v: include v; alpha(G)=1+alpha(G-v)
  * leaf v with neighbour u: include v and delete u; exists a maximum IS
    containing v
  * degree-2 v with adjacent neighbours u,w: include v and delete {u,v,w}
  * degree-2 v with non-adjacent neighbours u,w: fold {u,v,w} to one new
    vertex v' adjacent to (N(u) U N(w)) \\ {u,v,w}; alpha(G)=alpha(G')+1.
    Reconstruction: select v' -> add u,w; do not select v' -> add v.
Every reduction is logged so an independent set of the reduced graph lifts
to an independent set of the original graph of size forced + reduced_size.
"""
from graph import adjacency


def reduce_instance(n, variant=2):
    adj = adjacency(n, variant)
    alive = set(range(1, n + 1))
    next_id = n + 1
    log = []  # ('iso',v) | ('leaf',v,u) | ('tri',v,u,w) | ('fold',v,u,w,newid)

    while True:
        changed = False
        while True:
            found = None
            for v in list(alive):
                if v < len(adj) and len(adj[v]) <= 2:
                    found = v
                    break
            if found is None:
                break
            v = found
            d = len(adj[v])
            if d == 0:
                log.append(('iso', v))
                alive.remove(v)
                changed = True
                continue
            if d == 1:
                u = next(iter(adj[v]))
                log.append(('leaf', v, u))
                alive.discard(v)
                alive.discard(u)
                for z in list(adj[u]):
                    if z != v:
                        adj[z].discard(u)
                adj[v].clear()
                adj[u].clear()
                changed = True
                continue
            u, w = tuple(adj[v])
            if w in adj[u]:
                log.append(('tri', v, u, w))
                for z in (v, u, w):
                    if z in alive:
                        for a in list(adj[z]):
                            adj[a].discard(z)
                        adj[z].clear()
                        alive.discard(z)
                changed = True
                continue
            # degree-2 folding with non-adjacent neighbours
            newnb = (adj[u] | adj[w]) - {v, u, w}
            for z in (v, u, w):
                if z in alive:
                    for a in list(adj[z]):
                        adj[a].discard(z)
                    adj[z].clear()
                    alive.discard(z)
            nid = next_id
            next_id += 1
            while len(adj) <= nid:
                adj.append(set())
            adj[nid] = set()
            alive.add(nid)
            for z in newnb:
                adj[nid].add(z)
                adj[z].add(nid)
            log.append(('fold', v, u, w, nid))
            changed = True
            continue
        if not changed:
            break

    verts = sorted(alive)
    index = {u: i + 1 for i, u in enumerate(verts)}
    edges = []
    for u in verts:
        for w in adj[u]:
            if w in alive and w > u:
                edges.append((index[u], index[w]))
    return log, verts, edges


def forced_count(log):
    return len(log)


def reconstruct_witness(log, verts, reduced_selection_1based):
    active = set(verts[i - 1] for i in reduced_selection_1based)
    for op in reversed(log):
        kind = op[0]
        if kind == 'iso':
            active.add(op[1])
        elif kind == 'leaf':
            active.add(op[1])
        elif kind == 'tri':
            active.add(op[1])
        elif kind == 'fold':
            _, v, u, w, nid = op
            if nid in active:
                active.remove(nid)
                active.add(u)
                active.add(w)
            else:
                active.add(v)
        else:
            raise ValueError(op)
    return active

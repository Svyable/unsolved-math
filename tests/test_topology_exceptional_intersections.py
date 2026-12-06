"""Exact Stallings certificates for exceptional Magnus intersections, issue #29."""

from collections import deque

Word = tuple[int, ...]
Graph = dict[tuple[int, int], int]


def inverse(w: Word) -> Word:
    return tuple(-v for v in reversed(w))


def reduce_word(w: Word) -> Word:
    result: list[int] = []
    for v in w:
        if result and result[-1] == -v:
            result.pop()
        else:
            result.append(v)
    return tuple(result)


def commutator(a: Word, b: Word) -> Word:
    return reduce_word(a + b + inverse(a) + inverse(b))


def fold(words: tuple[Word, ...]) -> Graph:
    """Fold a wedge of labelled loops; basepoint remains vertex 0."""
    parent = [0]
    edges: list[tuple[int, int, int]] = []
    for raw in words:
        word = reduce_word(raw)
        at = 0
        for j, letter in enumerate(word):
            end = 0 if j + 1 == len(word) else len(parent)
            if end != 0:
                parent.append(end)
            edges.extend(((at, letter, end), (end, -letter, at)))
            at = end

    def root(v: int) -> int:
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    while True:
        graph: Graph = {}
        changed = False
        for source, letter, target in edges:
            source, target = root(source), root(target)
            previous = graph.get((source, letter))
            if previous is not None and root(previous) != target:
                previous = root(previous)
                parent[max(previous, target)] = min(previous, target)
                changed = True
            else:
                graph[source, letter] = target
        if not changed:
            return graph


def product_component(a: Graph, b: Graph) -> Graph:
    """Reachable basepoint component of the pullback of folded graphs."""
    labels = {label for _, label in a} & {label for _, label in b}
    found = {(0, 0): 0}
    todo = deque([(0, 0)])
    result: Graph = {}
    while todo:
        u, v = todo.popleft()
        for label in sorted(labels):
            if (u, label) not in a or (v, label) not in b:
                continue
            nxt = a[u, label], b[v, label]
            if nxt not in found:
                found[nxt] = len(found)
                todo.append(nxt)
            result[found[u, v], label] = found[nxt]
    return result


def graph_rank(graph: Graph) -> int:
    vertices = {0} | {u for u, _ in graph} | set(graph.values())
    assert all(graph[v, -label] == u for (u, label), v in graph.items())
    return len(graph) // 2 - len(vertices) + 1


def accepts(graph: Graph, word: Word) -> bool:
    vertex = 0
    for letter in reduce_word(word):
        if (vertex, letter) not in graph:
            return False
        vertex = graph[vertex, letter]
    return vertex == 0


def adjacent_subgroups(r: int, s: int) -> tuple[Graph, Graph]:
    """In middle F(a1,a2), intersect previous right and next left images.

    Use labels 1=a1, 2=a2, W(a0,a1)=[a0**r,a1**s].
    """
    w = commutator((1,) * r, (2,) * s)
    return fold(((1,), w)), fold(((2,), reduce_word((-1,) + w)))


def graph_basis(graph: Graph) -> tuple[Word, ...]:
    """A spanning-tree basis of reduced based loops in a folded graph."""
    paths: dict[int, Word] = {0: ()}
    tree = set()
    todo = deque([0])
    while todo:
        u = todo.popleft()
        for (source, label), v in sorted(graph.items()):
            if u != source or v in paths:
                continue
            paths[v] = paths[u] + (label,)
            tree.add((u, label))
            tree.add((v, -label))
            todo.append(v)
    return tuple(reduce_word(paths[u] + (label,) + inverse(paths[v]))
                 for (u, label), v in sorted(graph.items())
                 if label > 0 and (u, label) not in tree)


def test_exceptional_pair_and_four_edge_vanishing() -> None:
    for r in range(2, 31):
        for s in range(1, 21):
            w = commutator((1,) * r, (2,) * s)
            u = reduce_word((-1,) + w)
            p, left = adjacent_subgroups(r, s)
            assert graph_rank(p) == graph_rank(left) == 2
            assert not accepts(p, (2,)) and not accepts(left, (1,))
            triple = product_component(p, left)
            assert graph_rank(triple) == 1
            assert graph_basis(triple) in ((u,), (inverse(u),))
            # The previous cyclic intersection transports by U = W_next.
            fourth = product_component(fold((w,)), left)
            assert graph_rank(fourth) == 0
            assert not graph_basis(fourth)


def test_ascending_boundary_case() -> None:
    for s in range(1, 21):
        p, left = adjacent_subgroups(1, s)
        assert accepts(left, (1,)) and accepts(left, (2,))
        assert graph_rank(product_component(p, left)) == 2

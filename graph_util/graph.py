from typing import NamedTuple, Literal
from collections.abc import Iterable, Container

type ShowConfig = Literal[True, False, "auto"]

# -------------------------------------------

class EdgeValue[E](NamedTuple):

    cost: float
    payload: E

    def update_cost(self, new_cost: float) -> EdgeValue[E]:
        return EdgeValue(new_cost, self.payload)

    def update_payload(self, new_payload: E) -> EdgeValue[E]:
        return EdgeValue(self.cost, new_payload)

    def display_form(
        self, dest_name: str | None = None,
        show_cost: ShowConfig = "auto", show_payload: ShowConfig = "auto"
    ) -> str:
        dest_name = dest_name if dest_name is not None else "(edge)"
        show_cost = show_cost if show_cost != "auto" else self.cost != 1
        show_payload = show_payload if show_payload != "auto" else self.payload is not None
        result: str = dest_name
        if show_cost:
            result += f": {self.cost}"
        if show_payload:
            result += f" [{self.payload}]"
        return result

# -------------------------------------------

class Node[V, E]:

    SYMMETRIC = sentinel("SYMMETRIC") # using python 3.15+ built-in sentinel

    def __init__(self, name: str | None = None, payload: V = None) -> None:
        self.name: str = name if name is not None else f"node_{id(self)}"
        self.payload: V = payload
        self.edges: dict[Node[V, E], EdgeValue[E]] = {}

    def create_edge(
        self, dest: Node[V, E], cost: float = 1, undirected: bool = True,
        payload: E = None, reversed_payload: E | SYMMETRIC = SYMMETRIC
    ) -> None:
        self.edges[dest] = EdgeValue(cost, payload)
        if undirected:
            if reversed_payload is Node.SYMMETRIC:
                dest.edges[self] = EdgeValue(cost, payload)
            else:
                dest.edges[self] = EdgeValue(cost, reversed_payload)

    def display_form_no_neighbours(self, show_node_payload: ShowConfig = "auto") -> str:
        show_node_payload = \
            show_node_payload if show_node_payload != "auto" else self.payload is not None
        if not show_node_payload:
            return self.name
        else:
            return f"{self.name} [{self.payload}]"

    def display_form(
        self, show_neighbours: ShowConfig = True, show_cost: ShowConfig = "auto",
        show_node_payload: ShowConfig = "auto", show_edge_payload: ShowConfig = "auto"
    ) -> str:
        show_neighbours = show_neighbours if show_neighbours != "auto" else len(self.edges) > 0
        result: str = self.display_form_no_neighbours(show_node_payload)
        if not show_neighbours:
            return result
        result += " -> "
        if len(self.edges) == 0:
            return result + "(no edges)"
        show_cost = show_cost if show_cost != "auto" else any(
            edge.cost != 1 for edge in self.edges.values()
        )
        show_edge_payload = show_edge_payload if show_edge_payload != "auto" else any(
            edge.payload is not None for edge in self.edges.values()
        )
        return result + ", ".join(
            edge.display_form(dest.name, show_cost, show_edge_payload)
            for dest, edge in self.edges.items()
        )

    def __repr__(self) -> str:
        return self.display_form()

    def all_reachable_nodes(self, ignore: Container[Node[V, E]] = ()) -> set[Node[V, E]]:
        if self in ignore:
            return set()
        result: set[Node[V, E]] = {self}
        frontier: list[Node[V, E]] = [self]
        while len(frontier) > 0:
            curr: Node[V, E] = frontier.pop()
            for neighbour in curr.edges:
                if neighbour not in result and neighbour not in ignore:
                    result.add(neighbour)
                    frontier.append(neighbour)
        return result

# -------------------------------------------

class Graph[V, E]:

    def __init__(self, nodes_or_node: Iterable[Node[V, E]] | Node[V, E] = ()) -> None:
        if isinstance(nodes_or_node, Node):
            self.nodes: list[Node[V, E]] = list(nodes_or_node.all_reachable_nodes())
        else:
            self.nodes = list(nodes_or_node)

    def display_form(
        self, show_neighbours: ShowConfig = True, show_cost: ShowConfig = "auto",
        show_node_payload: ShowConfig = "auto", show_edge_payload: ShowConfig = "auto"
    ) -> str:
        if len(self.nodes) == 0:
            return "(empty graph)"
        show_neighbours = show_neighbours if show_neighbours != "auto" else any(
            len(node.edges) > 0 for node in self.nodes
        )
        show_node_payload = show_node_payload if show_node_payload != "auto" else any(
            node.payload is not None for node in self.nodes
        )
        show_cost = show_cost if show_cost != "auto" else any(
            edge.cost != 1 for node in self.nodes for edge in node.edges.values()
        )
        show_edge_payload = show_edge_payload if show_edge_payload != "auto" else any(
            edge.payload is not None for node in self.nodes for edge in node.edges.values()
        )
        return "\n".join(
            node.display_form(show_neighbours, show_cost, show_node_payload, show_edge_payload)
            for node in self.nodes
        )

    def __repr__(self) -> str:
        return self.display_form()
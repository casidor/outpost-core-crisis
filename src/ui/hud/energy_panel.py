"""Energy panel: one summary per network, those with storage first."""

from arcade.gui import UIBoxLayout, UISpace

from src.game.network import Network, NetworkSystem
from src.ui.theme import px
from src.ui.widgets import Label, Panel

WIDTH = 280
ROW_SPACE = 2
EMPTY_TEXT = "Мереж немає"


def network_order(network: Network) -> tuple[bool, int]:
    """Sort key: networks with storage first, then bigger ones first."""
    return (not network.has_storage, -len(network.members))


def network_rows(index: int, network: Network) -> list[str]:
    buildings = len(network.members) - len(network.nodes)
    storage = "є" if network.has_storage else "немає"
    return [
        f"Мережа {index}: {network.consumed:g} / {network.produced:g} ({network.supply:.0%})",
        f"   вузлів {len(network.nodes)}, будівель {buildings}, сховище {storage}",
    ]


class EnergyPanel:
    """List of networks; rebuilt only when the network revision changes."""

    def __init__(self, network: NetworkSystem) -> None:
        self.network = network
        self._revision: int | None = None
        self.rows = UIBoxLayout(vertical=True, space_between=px(ROW_SPACE), align="left")
        self.panel = Panel(
            [UISpace(width=px(WIDTH), height=0), Label("Енергія"), self.rows],
            space=8,
            align="left",
            accent="blue",
        )
        self.panel.visible = False

    def update(self) -> None:
        if not self.panel.visible or self._revision == self.network.revision:
            return
        self._revision = self.network.revision
        self.rows.clear()
        networks = sorted(self.network.networks, key=network_order)
        if not networks:
            self.rows.add(Label(EMPTY_TEXT))
        for index, network in enumerate(networks, start=1):
            for text in network_rows(index, network):
                self.rows.add(Label(text))

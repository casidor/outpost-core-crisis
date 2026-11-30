from src.game.systems.base import System
from src.world.buildings import Processor


class ProcessingSystem(System):
    def update(self, state, delta_time):
        processors = [
            building
            for _, _, building in state.world.buildings.occupied()
            if isinstance(building, Processor) and building.operational
        ]
        stats = state.production
        stats.clear()
        for processor in processors:
            if processor.working:
                stats.add_job(processor.spec.outputs)
        for processor in processors:
            if not processor.working:
                self._assign(state, processor)

    def _assign(self, state, processor: Processor) -> None:
        if processor.idle_reason is not None:
            processor.waiting = None
            return
        spec = processor.spec
        stats = state.production
        if all(
            state.stock.get(kind) + stats.pending.get(kind, 0) >= state.targets.get(kind, 0)
            for kind in spec.outputs
        ):
            processor.waiting = "target"
            stats.add_satisfied(spec.outputs)
            return
        if not state.stock.take(spec.inputs):
            processor.waiting = "inputs"
            stats.add_starved(spec.outputs)
            return
        processor.start()
        stats.add_job(spec.outputs)

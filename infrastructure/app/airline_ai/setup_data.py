"""First start: make the synthetic lake and train the first models, unless they exist already.

Compose and Kubernetes run this once before the services start (the init job). Running it again
changes nothing, so a restart does not add model versions. To start over, delete the data volume.

Run:  python -m airline_ai.setup_data
"""

from __future__ import annotations

import os

from . import synth, train
from .config import settings
from .registry import Registry


def main() -> None:
    s = settings()
    if not os.path.exists(os.path.join(s.lake_dir, "flights", "baseline.csv")):
        for scenario in synth.SCENARIOS:
            synth.generate(s.lake_dir, scenario)
        print(f"lake ready in {s.lake_dir}")
    else:
        print("lake exists: kept")
    reg = Registry(s.models_dir)
    for name in ("delay", "noshow"):
        if reg.get(name, "production") is None:
            version = train.run(name, "baseline", promote=True)
            if not version["gate"]["passed"]:
                raise SystemExit(f"{name} failed its gate on first training: {version['gate']['reasons']}")
        else:
            print(f"{name}: production model v{reg.get(name)['version']} exists, kept")


if __name__ == "__main__":
    main()

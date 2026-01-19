from dataclasses import dataclass

@dataclass
class Asset:
    isin: str
    name: str
    value: float
    weight: float = 0.0

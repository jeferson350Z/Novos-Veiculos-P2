"""
Domain Layer — Modelos de negócio e lógica pura.
"""
from .builder import Veiculo, VeiculoBuilder, VeiculoConcreteBuilder, VeiculoDirector
from .composite import (
    ComponenteConcessionaria,
    Filial,
    RedeConcessionarias,
)

__all__ = [
    "Veiculo",
    "VeiculoBuilder",
    "VeiculoConcreteBuilder",
    "VeiculoDirector",
    "ComponenteConcessionaria",
    "Filial",
    "RedeConcessionarias",
]

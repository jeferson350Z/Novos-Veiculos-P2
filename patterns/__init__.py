"""
Pacote de Padrões de Projeto — Novos Veículos
==============================================
Exporta os padrões utilizados na aplicação.
"""

from .builder import VeiculoConcreteBuilder, VeiculoDirector, Veiculo
from .composite import Filial, RedeConcessionarias
from .facade import CompraVeiculoFacade
from .adapter import GatewayFactory

__all__ = [
    "VeiculoConcreteBuilder",
    "VeiculoDirector",
    "Veiculo",
    "Filial",
    "RedeConcessionarias",
    "CompraVeiculoFacade",
    "GatewayFactory",
]

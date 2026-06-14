"""
Serviço de Rede — gerencia hierarquia de concessionárias usando Composite.
"""
from typing import Dict, List
from domain.composite import ComponenteConcessionaria, Filial, RedeConcessionarias


class RedeService:
    """Serviço de Rede — orquestra hierarquia de filiais."""

    def __init__(self, rede_principal: RedeConcessionarias):
        self.rede = rede_principal

    def obter_informacoes_completas(self) -> Dict:
        """Retorna estrutura completa da rede."""
        return self.rede.to_dict()

    def obter_resumo(self) -> Dict:
        """Retorna resumo consolidado da rede."""
        return {
            "nome": self.rede.nome,
            "total_veiculos": self.rede.get_total_veiculos(),
            "faturamento_potencial": self.rede.get_faturamento_potencial(),
            "filiais": self.rede.listar_filiais(),
        }

    def adicionar_filial(self, filial: Filial):
        """Adiciona filial à rede."""
        self.rede.adicionar(filial)

    def adicionar_subrede(self, subrede: RedeConcessionarias):
        """Adiciona subrede à rede principal."""
        self.rede.adicionar(subrede)

    def listar_filiais(self) -> List[str]:
        """Lista todas as filiais."""
        return self.rede.listar_filiais()

    def get_total_veiculos(self) -> int:
        """Retorna total de veículos na rede."""
        return self.rede.get_total_veiculos()

    def get_faturamento_potencial(self) -> float:
        """Retorna faturamento potencial da rede."""
        return self.rede.get_faturamento_potencial()

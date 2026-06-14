"""
Serviço de Compra — orquestra todo o fluxo de compra via Facade.
"""
from typing import Dict, List
from patterns.facade import CompraVeiculoFacade


class CompraService:
    """Serviço de Compra — usa Facade para orquestração."""

    def __init__(self):
        self.facade = CompraVeiculoFacade()

    def simular_financiamento(
        self, valor: float, modalidade: str, num_parcelas: int
    ) -> Dict:
        """Simula financiamento sem processar compra."""
        return self.facade.calcular_financiamento(
            valor=valor,
            modalidade=modalidade,
            num_parcelas=num_parcelas,
        )

    def finalizar_compra(
        self,
        nome: str,
        cpf: str,
        renda_mensal: float,
        veiculo_id: str,
        veiculo_preco: float,
        modalidade: str,
        num_parcelas: int,
        estoque: List[Dict],
    ) -> Dict:
        """Finaliza compra orquestrando todos os subsistemas via Facade."""
        return self.facade.finalizar_compra(
            nome=nome,
            cpf=cpf,
            renda_mensal=renda_mensal,
            veiculo_id=veiculo_id,
            veiculo_preco=veiculo_preco,
            modalidade=modalidade,
            num_parcelas=num_parcelas,
            estoque=estoque,
        )

"""
Service Layer — Lógica de negócio.
Orquestra use cases e delega acesso a dados para repositories.
"""
from typing import List, Dict
from domain.builder import VeiculoConcreteBuilder, VeiculoDirector
from repositories import InMemoryVehicleRepository


class VehicleService:
    """Serviço de Veículos — gerencia catálogo e cadastro."""

    def __init__(self, vehicle_repository: InMemoryVehicleRepository):
        self.repository = vehicle_repository
        self.builder = VeiculoConcreteBuilder()
        self.director = VeiculoDirector(self.builder)

    def listar_todos(self) -> Dict:
        """Lista todos os veículos do catálogo."""
        veiculos = self.repository.listar_todos()
        return {
            "veiculos": veiculos,
            "total": len(veiculos),
        }

    def obter_detalhes(self, veiculo_id: str) -> Dict:
        """Obtém detalhes de um veículo específico."""
        veiculo = self.repository.obter_por_id(veiculo_id)
        if not veiculo:
            raise ValueError(f"Veículo {veiculo_id} não encontrado.")
        return veiculo

    def cadastrar(self, data: Dict) -> Dict:
        """
        Cadastra um novo veículo usando o Builder.
        Usa a API fluente para construir o objeto.
        """
        builder = VeiculoConcreteBuilder()
        builder.set_marca(data.get("marca", ""))
        builder.set_modelo(data.get("modelo", ""))
        builder.set_ano(int(data.get("ano", 2025)))
        builder.set_cor(data.get("cor", "Branco"))
        builder.set_combustivel(data.get("combustivel", "Flex"))
        builder.set_cambio(data.get("cambio", "Manual"))
        builder.set_quilometragem(int(data.get("quilometragem", 0)))
        builder.set_preco(float(data.get("preco", 0)))
        builder.set_descricao(data.get("descricao", ""))

        for op in data.get("opcionais", []):
            builder.add_opcional(op)

        veiculo = builder.build()
        v_dict = self.repository.salvar(veiculo)
        return v_dict

    def construir_sedan_basico(self, marca: str, modelo: str, ano: int, preco: float) -> Dict:
        """Construir um sedan básico usando o Director."""
        veiculo = self.director.construir_sedan_basico(
            marca, modelo, ano, preco)
        return self.repository.salvar(veiculo)

    def construir_suv_completo(self, marca: str, modelo: str, ano: int, preco: float) -> Dict:
        """Construir um SUV completo usando o Director."""
        veiculo = self.director.construir_suv_completo(
            marca, modelo, ano, preco)
        return self.repository.salvar(veiculo)

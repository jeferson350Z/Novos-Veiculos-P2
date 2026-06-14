"""
Padrão de Projeto: COMPOSITE
=============================
Contexto: Hierarquia de concessionárias e filiais.
O Composite permite tratar objetos individuais (uma filial)
e composições de objetos (rede de filiais) de forma uniforme.

Analogia: Assim como em uma folha de pagamento onde
funcionários e departamentos são tratados da mesma forma,
aqui filiais individuais e grupos de filiais calculam
seu estoque/faturamento da mesma maneira.
"""

from abc import ABC, abstractmethod
from typing import List


class ComponenteConcessionaria(ABC):
    """
    Componente abstrato — interface comum para
    filiais individuais e grupos de filiais.
    """

    def __init__(self, nome: str):
        self._nome = nome
        self._parent = None

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def parent(self):
        return self._parent

    @parent.setter
    def parent(self, parent):
        self._parent = parent

    @abstractmethod
    def get_total_veiculos(self) -> int:
        """Retorna total de veículos disponíveis."""
        pass

    @abstractmethod
    def get_faturamento_potencial(self) -> float:
        """Retorna soma dos preços de todos os veículos."""
        pass

    @abstractmethod
    def listar_filiais(self) -> List[str]:
        """Retorna lista de nomes de todas as filiais."""
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        pass

    def is_composite(self) -> bool:
        return False


class Filial(ComponenteConcessionaria):
    """
    Folha (Leaf) — unidade atômica da hierarquia.
    Representa uma filial individual da concessionária.
    """

    def __init__(self, nome: str, cidade: str, responsavel: str):
        super().__init__(nome)
        self._cidade = cidade
        self._responsavel = responsavel
        self._veiculos = []  # lista de dicts com dados do veículo

    @property
    def cidade(self) -> str:
        return self._cidade

    @property
    def responsavel(self) -> str:
        return self._responsavel

    def adicionar_veiculo(self, veiculo_dict: dict):
        self._veiculos.append(veiculo_dict)

    def remover_veiculo(self, modelo: str) -> bool:
        for v in self._veiculos:
            if v.get("modelo") == modelo:
                self._veiculos.remove(v)
                return True
        return False

    def get_veiculos(self) -> List[dict]:
        return list(self._veiculos)

    def get_total_veiculos(self) -> int:
        return len(self._veiculos)

    def get_faturamento_potencial(self) -> float:
        return sum(v.get("preco", 0) for v in self._veiculos)

    def listar_filiais(self) -> List[str]:
        return [f"{self._nome} ({self._cidade})"]

    def to_dict(self) -> dict:
        return {
            "tipo": "filial",
            "nome": self._nome,
            "cidade": self._cidade,
            "responsavel": self._responsavel,
            "total_veiculos": self.get_total_veiculos(),
            "faturamento_potencial": self.get_faturamento_potencial(),
            "veiculos": self._veiculos,
        }


class RedeConcessionarias(ComponenteConcessionaria):
    """
    Composite — agrupa filiais e outras redes.
    Delega operações para seus filhos de forma recursiva.
    """

    def __init__(self, nome: str):
        super().__init__(nome)
        self._filhos: List[ComponenteConcessionaria] = []

    def is_composite(self) -> bool:
        return True

    def adicionar(self, componente: ComponenteConcessionaria):
        self._filhos.append(componente)
        componente.parent = self

    def remover(self, componente: ComponenteConcessionaria):
        self._filhos.remove(componente)
        componente.parent = None

    def get_filhos(self) -> List[ComponenteConcessionaria]:
        return list(self._filhos)

    def get_total_veiculos(self) -> int:
        """Soma recursiva de todos os veículos na rede."""
        return sum(filho.get_total_veiculos() for filho in self._filhos)

    def get_faturamento_potencial(self) -> float:
        """Soma recursiva do faturamento potencial da rede."""
        return sum(filho.get_faturamento_potencial() for filho in self._filhos)

    def listar_filiais(self) -> List[str]:
        """Lista todas as filiais recursivamente."""
        filiais = []
        for filho in self._filhos:
            filiais.extend(filho.listar_filiais())
        return filiais

    def to_dict(self) -> dict:
        return {
            "tipo": "rede",
            "nome": self._nome,
            "total_veiculos": self.get_total_veiculos(),
            "faturamento_potencial": self.get_faturamento_potencial(),
            "filiais": self.listar_filiais(),
            "filhos": [filho.to_dict() for filho in self._filhos],
        }

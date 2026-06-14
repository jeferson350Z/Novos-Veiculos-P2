"""
Padrão de Projeto: BUILDER
==========================
Contexto: Montagem passo a passo de um veículo para venda.
O Builder permite construir objetos complexos separando a
construção da sua representação final.

Analogia: Assim como montar um computador peça a peça,
aqui montamos um veículo configurando cada atributo
de forma controlada e fluente.
"""


class Veiculo:
    """Produto final construído pelo Builder."""

    def __init__(self):
        self.marca = None
        self.modelo = None
        self.ano = None
        self.cor = None
        self.combustivel = None
        self.cambio = None
        self.quilometragem = 0
        self.preco = 0.0
        self.opcionais = []
        self.descricao = ""

    def __repr__(self):
        return (
            f"Veiculo({self.marca} {self.modelo} {self.ano}, "
            f"R${self.preco:,.2f})"
        )

    def to_dict(self):
        return {
            "marca": self.marca,
            "modelo": self.modelo,
            "ano": self.ano,
            "cor": self.cor,
            "combustivel": self.combustivel,
            "cambio": self.cambio,
            "quilometragem": self.quilometragem,
            "preco": self.preco,
            "opcionais": self.opcionais,
            "descricao": self.descricao,
        }


class VeiculoBuilder:
    """
    Builder abstrato — define a interface de construção
    que qualquer builder concreto deve seguir.
    """

    def __init__(self):
        self._veiculo = Veiculo()

    def set_marca(self, marca: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_modelo(self, modelo: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_ano(self, ano: int) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_cor(self, cor: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_combustivel(self, combustivel: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_cambio(self, cambio: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_quilometragem(self, km: int) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_preco(self, preco: float) -> "VeiculoBuilder":
        raise NotImplementedError

    def add_opcional(self, opcional: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def set_descricao(self, descricao: str) -> "VeiculoBuilder":
        raise NotImplementedError

    def build(self) -> Veiculo:
        raise NotImplementedError


class VeiculoConcreteBuilder(VeiculoBuilder):
    """
    Builder concreto — implementa cada etapa da construção.
    Usa encadeamento de métodos (method chaining) para
    uma API fluente e legível.
    """

    def set_marca(self, marca: str) -> "VeiculoConcreteBuilder":
        self._veiculo.marca = marca
        return self

    def set_modelo(self, modelo: str) -> "VeiculoConcreteBuilder":
        self._veiculo.modelo = modelo
        return self

    def set_ano(self, ano: int) -> "VeiculoConcreteBuilder":
        self._veiculo.ano = ano
        return self

    def set_cor(self, cor: str) -> "VeiculoConcreteBuilder":
        self._veiculo.cor = cor
        return self

    def set_combustivel(self, combustivel: str) -> "VeiculoConcreteBuilder":
        self._veiculo.combustivel = combustivel
        return self

    def set_cambio(self, cambio: str) -> "VeiculoConcreteBuilder":
        self._veiculo.cambio = cambio
        return self

    def set_quilometragem(self, km: int) -> "VeiculoConcreteBuilder":
        self._veiculo.quilometragem = km
        return self

    def set_preco(self, preco: float) -> "VeiculoConcreteBuilder":
        self._veiculo.preco = preco
        return self

    def add_opcional(self, opcional: str) -> "VeiculoConcreteBuilder":
        self._veiculo.opcionais.append(opcional)
        return self

    def set_descricao(self, descricao: str) -> "VeiculoConcreteBuilder":
        self._veiculo.descricao = descricao
        return self

    def build(self) -> Veiculo:
        """Finaliza a construção e retorna o veículo montado."""
        veiculo = self._veiculo
        # Reinicia para permitir nova construção
        self._veiculo = Veiculo()
        return veiculo


class VeiculoDirector:
    """
    Director — orquestra o Builder para criar veículos
    com configurações pré-definidas (receitas prontas).
    """

    def __init__(self, builder: VeiculoConcreteBuilder):
        self._builder = builder

    def construir_sedan_basico(
        self, marca: str, modelo: str, ano: int, preco: float
    ) -> Veiculo:
        return (
            self._builder.set_marca(marca)
            .set_modelo(modelo)
            .set_ano(ano)
            .set_cor("Branco")
            .set_combustivel("Flex")
            .set_cambio("Manual")
            .set_quilometragem(0)
            .set_preco(preco)
            .set_descricao(f"{marca} {modelo} {ano} — novo, sem opcionais.")
            .build()
        )

    def construir_suv_completo(
        self, marca: str, modelo: str, ano: int, preco: float
    ) -> Veiculo:
        return (
            self._builder.set_marca(marca)
            .set_modelo(modelo)
            .set_ano(ano)
            .set_cor("Prata")
            .set_combustivel("Híbrido")
            .set_cambio("Automático")
            .set_quilometragem(0)
            .set_preco(preco)
            .add_opcional("Teto Solar")
            .add_opcional("Câmera 360°")
            .add_opcional("Bancos em Couro")
            .add_opcional("Central Multimídia 12\"")
            .add_opcional("Piloto Automático Adaptativo")
            .set_descricao(
                f"SUV {marca} {modelo} {ano} completo com todos os opcionais."
            )
            .build()
        )

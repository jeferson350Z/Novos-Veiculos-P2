"""
Testes TDD — Builder Pattern
==============================
Testa a construção de veículos com o padrão Builder.
Escrito no estilo TDD: Red → Green → Refactor.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pytest
from patterns.builder import Veiculo, VeiculoConcreteBuilder, VeiculoDirector


class TestVeiculo:
    """Testes da entidade Veiculo."""

    def test_veiculo_criado_com_valores_padrao(self):
        v = Veiculo()
        assert v.marca is None
        assert v.modelo is None
        assert v.quilometragem == 0
        assert v.opcionais == []
        assert v.preco == 0.0

    def test_veiculo_to_dict_contem_campos_obrigatorios(self):
        v = Veiculo()
        d = v.to_dict()
        campos = ["marca", "modelo", "ano", "cor", "combustivel",
                  "cambio", "quilometragem", "preco", "opcionais", "descricao"]
        for campo in campos:
            assert campo in d, f"Campo '{campo}' ausente no dict"

    def test_veiculo_repr(self):
        v = Veiculo()
        v.marca = "Toyota"
        v.modelo = "Corolla"
        v.ano = 2025
        v.preco = 150000.0
        assert "Toyota" in repr(v)
        assert "Corolla" in repr(v)


class TestVeiculoConcreteBuilder:
    """Testes do Builder concreto — verifica encadeamento e construção."""

    def setup_method(self):
        self.builder = VeiculoConcreteBuilder()

    def test_build_retorna_objeto_veiculo(self):
        veiculo = self.builder.set_marca("Honda").set_modelo("Civic").build()
        assert isinstance(veiculo, Veiculo)

    def test_set_marca_encadeia_builder(self):
        resultado = self.builder.set_marca("Toyota")
        assert resultado is self.builder

    def test_set_modelo_encadeia_builder(self):
        resultado = self.builder.set_modelo("Corolla")
        assert resultado is self.builder

    def test_add_opcional_encadeia_e_acumula(self):
        veiculo = (
            self.builder
            .set_marca("Jeep")
            .set_modelo("Compass")
            .add_opcional("Teto Solar")
            .add_opcional("Câmera 360°")
            .build()
        )
        assert "Teto Solar" in veiculo.opcionais
        assert "Câmera 360°" in veiculo.opcionais
        assert len(veiculo.opcionais) == 2

    def test_build_reinicia_builder_para_nova_construcao(self):
        v1 = self.builder.set_marca("Ford").build()
        v2 = self.builder.set_marca("Fiat").build()
        assert v1.marca == "Ford"
        assert v2.marca == "Fiat"

    def test_veiculo_construido_com_todos_atributos(self):
        veiculo = (
            self.builder
            .set_marca("Toyota")
            .set_modelo("RAV4")
            .set_ano(2025)
            .set_cor("Prata")
            .set_combustivel("Híbrido")
            .set_cambio("Automático")
            .set_quilometragem(0)
            .set_preco(289990.0)
            .set_descricao("SUV completo")
            .build()
        )
        assert veiculo.marca == "Toyota"
        assert veiculo.modelo == "RAV4"
        assert veiculo.ano == 2025
        assert veiculo.cor == "Prata"
        assert veiculo.preco == 289990.0

    def test_preco_armazenado_como_float(self):
        veiculo = self.builder.set_preco(100000).build()
        assert isinstance(veiculo.preco, (int, float))

    def test_quilometragem_zero_por_padrao(self):
        veiculo = self.builder.build()
        assert veiculo.quilometragem == 0


class TestVeiculoDirector:
    """Testes do Director — verifica receitas pré-definidas."""

    def setup_method(self):
        self.builder = VeiculoConcreteBuilder()
        self.director = VeiculoDirector(self.builder)

    def test_construir_sedan_basico(self):
        veiculo = self.director.construir_sedan_basico("VW", "Virtus", 2025, 112990.0)
        assert veiculo.marca == "VW"
        assert veiculo.modelo == "Virtus"
        assert veiculo.ano == 2025
        assert veiculo.preco == 112990.0

    def test_sedan_basico_cor_padrao_branco(self):
        veiculo = self.director.construir_sedan_basico("VW", "Virtus", 2025, 112990.0)
        assert veiculo.cor == "Branco"

    def test_construir_suv_completo_tem_opcionais(self):
        veiculo = self.director.construir_suv_completo("Toyota", "RAV4", 2025, 289990.0)
        assert len(veiculo.opcionais) > 0

    def test_suv_completo_cambio_automatico(self):
        veiculo = self.director.construir_suv_completo("Jeep", "Compass", 2025, 219990.0)
        assert veiculo.cambio == "Automático"

    def test_director_pode_construir_multiplos_veiculos(self):
        v1 = self.director.construir_sedan_basico("Toyota", "Corolla", 2025, 149900.0)
        v2 = self.director.construir_suv_completo("Jeep", "Compass", 2025, 219990.0)
        assert v1.modelo == "Corolla"
        assert v2.modelo == "Compass"

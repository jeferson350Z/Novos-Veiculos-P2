"""
Testes TDD — Composite e Repository
======================================
Testa a hierarquia de concessionárias e o repositório de veículos.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pytest
from patterns.composite import Filial, RedeConcessionarias
from repositories import InMemoryVehicleRepository
from patterns.builder import VeiculoConcreteBuilder


# ─────────────────────────────────────────────
# Testes do Composite
# ─────────────────────────────────────────────

class TestFilial:

    def test_filial_criada_corretamente(self):
        f = Filial("Filial SP", "São Paulo", "Carlos")
        assert f.nome == "Filial SP"
        assert f.cidade == "São Paulo"
        assert f.responsavel == "Carlos"

    def test_filial_sem_veiculos_inicialmente(self):
        f = Filial("Filial RJ", "Rio", "Ana")
        assert f.get_total_veiculos() == 0

    def test_adicionar_veiculo_incrementa_total(self):
        f = Filial("Filial MG", "BH", "Pedro")
        f.adicionar_veiculo({"id": "1", "modelo": "Corolla", "preco": 149900})
        assert f.get_total_veiculos() == 1

    def test_faturamento_potencial_soma_precos(self):
        f = Filial("Filial SP", "SP", "Carlos")
        f.adicionar_veiculo({"preco": 100000})
        f.adicionar_veiculo({"preco": 200000})
        assert f.get_faturamento_potencial() == 300000

    def test_listar_filiais_retorna_nome_e_cidade(self):
        f = Filial("Filial SP", "São Paulo", "Carlos")
        lista = f.listar_filiais()
        assert len(lista) == 1
        assert "Filial SP" in lista[0]

    def test_filial_nao_e_composite(self):
        f = Filial("Filial SP", "SP", "Carlos")
        assert f.is_composite() is False

    def test_to_dict_contem_campos_obrigatorios(self):
        f = Filial("Filial SP", "SP", "Carlos")
        d = f.to_dict()
        for campo in ["tipo", "nome", "cidade", "responsavel",
                      "total_veiculos", "faturamento_potencial", "veiculos"]:
            assert campo in d


class TestRedeConcessionarias:

    def setup_method(self):
        self.rede = RedeConcessionarias("Rede Brasil")
        self.sp = Filial("Filial SP", "São Paulo", "Carlos")
        self.rj = Filial("Filial RJ", "Rio", "Ana")
        self.sp.adicionar_veiculo({"preco": 100000})
        self.rj.adicionar_veiculo({"preco": 200000})
        self.rj.adicionar_veiculo({"preco": 150000})

    def test_rede_e_composite(self):
        assert self.rede.is_composite() is True

    def test_rede_sem_filhos_total_zero(self):
        assert self.rede.get_total_veiculos() == 0

    def test_adicionar_filial_na_rede(self):
        self.rede.adicionar(self.sp)
        assert self.rede.get_total_veiculos() == 1

    def test_total_veiculos_soma_todas_filiais(self):
        self.rede.adicionar(self.sp)
        self.rede.adicionar(self.rj)
        assert self.rede.get_total_veiculos() == 3

    def test_faturamento_potencial_soma_toda_rede(self):
        self.rede.adicionar(self.sp)
        self.rede.adicionar(self.rj)
        assert self.rede.get_faturamento_potencial() == 450000

    def test_rede_hierarquica_soma_recursiva(self):
        """Rede → Regional → Filial (3 níveis)"""
        regional = RedeConcessionarias("Regional Norte")
        manaus = Filial("Filial Manaus", "Manaus", "Roberto")
        manaus.adicionar_veiculo({"preco": 50000})
        regional.adicionar(manaus)

        self.rede.adicionar(self.sp)
        self.rede.adicionar(regional)

        assert self.rede.get_total_veiculos() == 2  # sp=1 + manaus=1
        assert self.rede.get_faturamento_potencial() == 150000  # 100k + 50k

    def test_listar_filiais_retorna_todas(self):
        self.rede.adicionar(self.sp)
        self.rede.adicionar(self.rj)
        filiais = self.rede.listar_filiais()
        assert len(filiais) == 2

    def test_remover_filial_da_rede(self):
        self.rede.adicionar(self.sp)
        self.rede.adicionar(self.rj)
        self.rede.remover(self.sp)
        assert self.rede.get_total_veiculos() == 2  # só rj

    def test_parent_definido_ao_adicionar(self):
        self.rede.adicionar(self.sp)
        assert self.sp.parent is self.rede

    def test_parent_removido_ao_remover(self):
        self.rede.adicionar(self.sp)
        self.rede.remover(self.sp)
        assert self.sp.parent is None


# ─────────────────────────────────────────────
# Testes do Repository
# ─────────────────────────────────────────────

class TestInMemoryVehicleRepository:

    def setup_method(self):
        self.repo = InMemoryVehicleRepository()
        self.builder = VeiculoConcreteBuilder()

    def test_repositorio_vazio_inicialmente(self):
        assert self.repo.listar_todos() == []

    def test_salvar_veiculo_retorna_dict_com_id(self):
        veiculo = self.builder.set_marca("Toyota").set_modelo("Corolla").build()
        resultado = self.repo.salvar(veiculo)
        assert "id" in resultado
        assert resultado["id"] is not None

    def test_listar_todos_retorna_veiculos_salvos(self):
        v1 = self.builder.set_marca("Toyota").build()
        v2 = self.builder.set_marca("Honda").build()
        self.repo.salvar(v1)
        self.repo.salvar(v2)
        todos = self.repo.listar_todos()
        assert len(todos) == 2

    def test_obter_por_id_retorna_veiculo_correto(self):
        veiculo = self.builder.set_marca("Toyota").set_modelo("Corolla").build()
        salvo = self.repo.salvar(veiculo)
        encontrado = self.repo.obter_por_id(salvo["id"])
        assert encontrado["marca"] == "Toyota"

    def test_obter_id_inexistente_retorna_none(self):
        resultado = self.repo.obter_por_id("999")
        assert resultado is None

    def test_remover_veiculo_existente(self):
        veiculo = self.builder.set_marca("Fiat").build()
        salvo = self.repo.salvar(veiculo)
        removido = self.repo.remover(salvo["id"])
        assert removido is True
        assert self.repo.obter_por_id(salvo["id"]) is None

    def test_remover_veiculo_inexistente_retorna_false(self):
        removido = self.repo.remover("99999")
        assert removido is False

    def test_ids_sao_incrementais(self):
        v1 = self.repo.salvar(self.builder.set_marca("Toyota").build())
        v2 = self.repo.salvar(self.builder.set_marca("Honda").build())
        assert int(v2["id"]) > int(v1["id"])

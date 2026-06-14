"""
Steps BDD — Catálogo de Veículos
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from behave import given, when, then
from repositories import InMemoryVehicleRepository
from services import VehicleService


@given('que o sistema possui veículos cadastrados no estoque')
def step_sistema_com_estoque(context):
    context.repo = InMemoryVehicleRepository()
    context.service = VehicleService(context.repo)
    context.service.construir_sedan_basico("Toyota", "Corolla", 2025, 149900.0)
    context.service.construir_suv_completo("Jeep", "Compass", 2025, 219990.0)


@given('que existe um veículo com ID "{veiculo_id}"')
def step_veiculo_com_id(context, veiculo_id):
    context.veiculo_id_busca = veiculo_id


@given('os seguintes dados do veículo')
def step_dados_veiculo(context):
    context.dados_veiculo = {row['campo'].strip(): row['valor'].strip() for row in context.table}


@when('eu solicitar a listagem de veículos')
def step_listar_veiculos(context):
    context.resultado = context.service.listar_todos()


@when('eu buscar o veículo pelo ID "{veiculo_id}"')
def step_buscar_veiculo(context, veiculo_id):
    try:
        context.resultado = context.service.obter_detalhes(veiculo_id)
        context.erro = None
    except ValueError as e:
        context.resultado = None
        context.erro = str(e)


@when('eu cadastrar o veículo')
def step_cadastrar_veiculo(context):
    dados = getattr(context, 'dados_veiculo', {})
    context.resultado_cadastro = context.service.cadastrar(dados)
    context.resultado = context.service.listar_todos()


@then('devo receber uma lista com os veículos disponíveis')
def step_verificar_lista(context):
    assert context.resultado is not None
    assert "veiculos" in context.resultado


@then('o total de veículos deve ser maior que zero')
def step_verificar_total_maior_zero(context):
    assert context.resultado["total"] > 0


@then('devo receber os detalhes do veículo')
def step_verificar_detalhes(context):
    assert context.resultado is not None
    assert context.erro is None


@then('o veículo deve ter marca, modelo e preço informados')
def step_verificar_campos_veiculo(context):
    assert "marca" in context.resultado
    assert "modelo" in context.resultado
    assert "preco" in context.resultado


@then('devo receber um erro de veículo não encontrado')
def step_verificar_erro_nao_encontrado(context):
    assert context.resultado is None
    assert context.erro is not None


@then('o veículo deve ser salvo com sucesso')
def step_verificar_salvo(context):
    assert context.resultado_cadastro is not None
    assert "id" in context.resultado_cadastro


@then('o veículo deve aparecer na listagem')
def step_veiculo_na_listagem(context):
    todos = context.resultado["veiculos"]
    marcas = [v.get("marca") for v in todos]
    assert "Ford" in marcas

"""
Steps BDD — Processo de Compra de Veículo
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))

from behave import given, when, then
from patterns.facade import CompraVeiculoFacade
from repositories import InMemoryVehicleRepository
from services import VehicleService


@given('que o sistema possui veículos no estoque')
def step_estoque_compra(context):
    context.repo = InMemoryVehicleRepository()
    context.service = VehicleService(context.repo)
    context.service.construir_sedan_basico("Toyota", "Corolla", 2025, 149900.0)
    context.estoque = context.repo.listar_todos()
    context.facade = CompraVeiculoFacade()


@given('um comprador com nome "{nome}" e CPF "{cpf}"')
def step_comprador(context, nome, cpf):
    context.comprador_nome = nome
    context.comprador_cpf = cpf


@given('uma renda mensal de {renda:f}')
def step_renda(context, renda):
    context.renda_mensal = renda


@given('um veículo disponível no estoque com preço {preco:f}')
def step_veiculo_disponivel(context, preco):
    context.veiculo_preco = preco
    context.veiculo_id = "1"


@given('um veículo com preço de {preco:f}')
def step_veiculo_preco(context, preco):
    context.veiculo_preco = preco
    if not hasattr(context, 'facade'):
        context.facade = CompraVeiculoFacade()


@when('o comprador finalizar a compra com {parcelas:d} parcelas no "{modalidade}"')
def step_finalizar_compra(context, parcelas, modalidade):
    estoque = getattr(context, 'estoque', [{"id": "1", "modelo": "Corolla"}])
    context.resultado_compra = context.facade.finalizar_compra(
        nome=context.comprador_nome,
        cpf=context.comprador_cpf,
        renda_mensal=context.renda_mensal,
        veiculo_id=context.veiculo_id,
        veiculo_preco=context.veiculo_preco,
        modalidade=modalidade,
        num_parcelas=parcelas,
        estoque=estoque,
    )


@when('o comprador tentar finalizar a compra')
def step_tentar_compra(context):
    estoque = getattr(context, 'estoque', [{"id": "1", "modelo": "Corolla"}])
    veiculo_id = getattr(context, 'veiculo_id', "1")
    veiculo_preco = getattr(context, 'veiculo_preco', 149900.0)
    facade = getattr(context, 'facade', CompraVeiculoFacade())
    context.resultado_compra = facade.finalizar_compra(
        nome=context.comprador_nome,
        cpf=context.comprador_cpf,
        renda_mensal=context.renda_mensal,
        veiculo_id=veiculo_id,
        veiculo_preco=veiculo_preco,
        modalidade="financiamento",
        num_parcelas=48,
        estoque=estoque,
    )


@when('eu simular financiamento em {parcelas:d} parcelas')
def step_simular_financiamento(context, parcelas):
    facade = getattr(context, 'facade', CompraVeiculoFacade())
    context.resultado_simulacao = facade.calcular_financiamento(
        valor=context.veiculo_preco,
        modalidade="financiamento",
        num_parcelas=parcelas,
    )


@when('eu simular compra "{modalidade}" em {parcelas:d} parcela')
def step_simular_a_vista(context, modalidade, parcelas):
    facade = getattr(context, 'facade', CompraVeiculoFacade())
    context.resultado_simulacao = facade.calcular_financiamento(
        valor=context.veiculo_preco,
        modalidade=modalidade,
        num_parcelas=parcelas,
    )


@then('a compra deve ser concluída com sucesso')
def step_compra_sucesso(context):
    assert context.resultado_compra["sucesso"] is True


@then('um número de contrato deve ser gerado')
def step_contrato_gerado(context):
    assert "contrato" in context.resultado_compra
    assert context.resultado_compra["contrato"] is not None


@then('um protocolo de pagamento deve ser retornado')
def step_protocolo_retornado(context):
    assert "protocolo" in context.resultado_compra


@then('a compra deve ser recusada')
def step_compra_recusada(context):
    assert context.resultado_compra["sucesso"] is False


@then('a mensagem de erro deve mencionar documentação')
def step_erro_documentacao(context):
    assert "erro" in context.resultado_compra


@then('devo receber o valor da parcela mensal')
def step_verificar_parcela(context):
    assert "valor_parcela" in context.resultado_simulacao
    assert context.resultado_simulacao["valor_parcela"] > 0


@then('o total pago deve ser maior que o valor do veículo')
def step_total_maior_que_valor(context):
    assert context.resultado_simulacao["total_pago"] > context.resultado_simulacao["valor_veiculo"]


@then('os juros totais devem ser informados')
def step_juros_informados(context):
    assert "juros_total" in context.resultado_simulacao


@then('os juros totais devem ser zero')
def step_juros_zero(context):
    assert context.resultado_simulacao["juros_total"] == 0.0


@then('o total pago deve ser igual ao valor do veículo')
def step_total_igual_valor(context):
    assert context.resultado_simulacao["total_pago"] == context.resultado_simulacao["valor_veiculo"]

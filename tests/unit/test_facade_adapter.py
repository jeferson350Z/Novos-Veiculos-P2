"""
Testes TDD — Facade e Adapter
================================
Testa o processo de compra (Facade) e os gateways de pagamento (Adapter).
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pytest
from patterns.facade import (
    CompraVeiculoFacade,
    SubsistemaCredito,
    SubsistemaDocumentacao,
    SubsistemaEstoque,
    SubsistemaFinanceiro,
    SubsistemaNotificacao,
)
from patterns.adapter import (
    GatewayFactory,
    PagSeguroAdapter,
    MercadoPagoAdapter,
    GatewayPagamentoInterface,
)


# ─────────────────────────────────────────────
# Testes dos Subsistemas (unidades menores)
# ─────────────────────────────────────────────

class TestSubsistemaCredito:

    def test_credito_aprovado_quando_renda_suficiente(self):
        s = SubsistemaCredito()
        resultado = s.analisar("12345678901", 10000.0, 150000.0)
        assert resultado["aprovado"] is True

    def test_credito_reprovado_quando_renda_insuficiente(self):
        s = SubsistemaCredito()
        resultado = s.analisar("12345678901", 1000.0, 500000.0)
        assert resultado["aprovado"] is False

    def test_credito_limite_calculado_corretamente(self):
        s = SubsistemaCredito()
        resultado = s.analisar("12345678901", 5000.0, 100000.0)
        assert resultado["limite_credito"] == 5000.0 * 48

    def test_mensagem_retornada_na_aprovacao(self):
        s = SubsistemaCredito()
        resultado = s.analisar("12345678901", 10000.0, 100000.0)
        assert "mensagem" in resultado


class TestSubsistemaDocumentacao:

    def test_cpf_valido_aprovado(self):
        s = SubsistemaDocumentacao()
        resultado = s.verificar_documentos("123.456.789-09", "João Silva")
        assert resultado["valido"] is True

    def test_cpf_invalido_rejeitado(self):
        s = SubsistemaDocumentacao()
        resultado = s.verificar_documentos("123", "João Silva")
        assert resultado["valido"] is False

    def test_cpf_sem_formatacao_aprovado(self):
        s = SubsistemaDocumentacao()
        resultado = s.verificar_documentos("12345678901", "Maria")
        assert resultado["valido"] is True

    def test_gerar_contrato_retorna_string(self):
        s = SubsistemaDocumentacao()
        contrato = s.gerar_contrato({"nome": "João", "veiculo_id": "1"})
        assert isinstance(contrato, str)
        assert "CONTRATO" in contrato


class TestSubsistemaEstoque:

    def test_veiculo_disponivel_encontrado(self):
        s = SubsistemaEstoque()
        estoque = [{"id": "1", "modelo": "Corolla"}, {"id": "2", "modelo": "RAV4"}]
        resultado = s.verificar_disponibilidade("1", estoque)
        assert resultado["disponivel"] is True

    def test_veiculo_indisponivel_nao_encontrado(self):
        s = SubsistemaEstoque()
        estoque = [{"id": "1", "modelo": "Corolla"}]
        resultado = s.verificar_disponibilidade("99", estoque)
        assert resultado["disponivel"] is False

    def test_reservar_veiculo_retorna_codigo(self):
        s = SubsistemaEstoque()
        reserva = s.reservar_veiculo("1")
        assert "RESERVA" in reserva


class TestSubsistemaFinanceiro:

    def test_calculo_a_vista_sem_juros(self):
        s = SubsistemaFinanceiro()
        resultado = s.calcular_parcelas(100000.0, "à vista", 1)
        assert resultado["juros_total"] == 0.0

    def test_financiamento_tem_juros(self):
        s = SubsistemaFinanceiro()
        resultado = s.calcular_parcelas(100000.0, "financiamento", 48)
        assert resultado["juros_total"] > 0

    def test_consorcio_tem_taxa_menor_que_financiamento(self):
        s = SubsistemaFinanceiro()
        fin = s.calcular_parcelas(100000.0, "financiamento", 48)
        con = s.calcular_parcelas(100000.0, "consórcio", 48)
        assert con["juros_total"] < fin["juros_total"]

    def test_retorna_campos_obrigatorios(self):
        s = SubsistemaFinanceiro()
        resultado = s.calcular_parcelas(100000.0, "financiamento", 48)
        for campo in ["modalidade", "valor_veiculo", "num_parcelas",
                      "valor_parcela", "total_pago", "juros_total"]:
            assert campo in resultado

    def test_processar_pagamento_retorna_protocolo(self):
        s = SubsistemaFinanceiro()
        resultado = s.processar_pagamento({"valor": 100000.0})
        assert resultado["sucesso"] is True
        assert "protocolo" in resultado


# ─────────────────────────────────────────────
# Testes do Facade
# ─────────────────────────────────────────────

class TestCompraVeiculoFacade:

    def setup_method(self):
        self.facade = CompraVeiculoFacade()
        self.estoque = [{"id": "1", "modelo": "Corolla", "preco": 149900}]

    def test_finalizar_compra_com_sucesso(self):
        resultado = self.facade.finalizar_compra(
            nome="João Silva",
            cpf="12345678901",
            renda_mensal=10000.0,
            veiculo_id="1",
            veiculo_preco=149900.0,
            modalidade="financiamento",
            num_parcelas=48,
            estoque=self.estoque,
        )
        assert resultado["sucesso"] is True

    def test_compra_falha_cpf_invalido(self):
        resultado = self.facade.finalizar_compra(
            nome="João", cpf="123", renda_mensal=10000.0,
            veiculo_id="1", veiculo_preco=149900.0,
            modalidade="financiamento", num_parcelas=48,
            estoque=self.estoque,
        )
        assert resultado["sucesso"] is False
        assert "erro" in resultado

    def test_compra_falha_credito_insuficiente(self):
        resultado = self.facade.finalizar_compra(
            nome="Maria", cpf="12345678901", renda_mensal=100.0,
            veiculo_id="1", veiculo_preco=149900.0,
            modalidade="financiamento", num_parcelas=48,
            estoque=self.estoque,
        )
        assert resultado["sucesso"] is False

    def test_compra_falha_veiculo_inexistente(self):
        resultado = self.facade.finalizar_compra(
            nome="Carlos", cpf="12345678901", renda_mensal=10000.0,
            veiculo_id="999", veiculo_preco=149900.0,
            modalidade="financiamento", num_parcelas=48,
            estoque=self.estoque,
        )
        assert resultado["sucesso"] is False

    def test_compra_retorna_contrato(self):
        resultado = self.facade.finalizar_compra(
            nome="Ana", cpf="12345678901", renda_mensal=10000.0,
            veiculo_id="1", veiculo_preco=100000.0,
            modalidade="à vista", num_parcelas=1,
            estoque=self.estoque,
        )
        assert "contrato" in resultado

    def test_calcular_financiamento_retorna_parcelas(self):
        resultado = self.facade.calcular_financiamento(100000.0, "financiamento", 48)
        assert "valor_parcela" in resultado
        assert resultado["valor_parcela"] > 0


# ─────────────────────────────────────────────
# Testes do Adapter
# ─────────────────────────────────────────────

class TestGatewayAdapters:

    def test_pagseguro_adapter_implementa_interface(self):
        adapter = PagSeguroAdapter()
        assert isinstance(adapter, GatewayPagamentoInterface)

    def test_mercadopago_adapter_implementa_interface(self):
        adapter = MercadoPagoAdapter()
        assert isinstance(adapter, GatewayPagamentoInterface)

    def test_pagseguro_efetua_pagamento(self):
        adapter = PagSeguroAdapter()
        resultado = adapter.efetuar_pagamento(1000.0, "Compra de veículo")
        assert "sucesso" in resultado
        assert "transacao_id" in resultado
        assert resultado["gateway"] == "PagSeguro"

    def test_mercadopago_efetua_pagamento(self):
        adapter = MercadoPagoAdapter()
        resultado = adapter.efetuar_pagamento(2000.0, "Parcela veículo")
        assert resultado["sucesso"] is True
        assert resultado["gateway"] == "MercadoPago"

    def test_pagseguro_verificar_status(self):
        adapter = PagSeguroAdapter()
        resultado = adapter.verificar_status("PAGSEG-TXN-001")
        assert "status" in resultado
        assert "pago" in resultado

    def test_mercadopago_estornar(self):
        adapter = MercadoPagoAdapter()
        resultado = adapter.estornar("MP-PAY-99999")
        assert resultado["estornado"] is True

    def test_ambos_adapters_retornam_formato_padronizado(self):
        """Garante que a interface comum é respeitada pelos dois adapters."""
        campos_obrigatorios = ["sucesso", "transacao_id", "gateway", "valor", "status"]
        for adapter in [PagSeguroAdapter(), MercadoPagoAdapter()]:
            resultado = adapter.efetuar_pagamento(500.0, "Teste")
            for campo in campos_obrigatorios:
                assert campo in resultado, f"Campo '{campo}' ausente em {adapter.__class__.__name__}"


class TestGatewayFactory:

    def test_factory_cria_pagseguro(self):
        gateway = GatewayFactory.criar("pagseguro")
        assert isinstance(gateway, PagSeguroAdapter)

    def test_factory_cria_mercadopago(self):
        gateway = GatewayFactory.criar("mercadopago")
        assert isinstance(gateway, MercadoPagoAdapter)

    def test_factory_case_insensitive(self):
        gateway = GatewayFactory.criar("PagSeguro")
        assert isinstance(gateway, PagSeguroAdapter)

    def test_factory_gateway_invalido_lanca_erro(self):
        with pytest.raises(ValueError):
            GatewayFactory.criar("gateway_inexistente")

    def test_factory_lista_gateways_disponiveis(self):
        gateways = GatewayFactory.gateways_disponiveis()
        assert "pagseguro" in gateways
        assert "mercadopago" in gateways

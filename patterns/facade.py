"""
Padrão de Projeto: FACADE
==========================
Contexto: Processo de compra de um veículo.
O Facade fornece uma interface simplificada para um
conjunto complexo de subsistemas envolvidos na compra.

Analogia: Assim como ao comprar online você clica em
"Finalizar Pedido" sem precisar saber que por baixo
acontecem validação de pagamento, verificação de estoque,
cálculo de frete e geração de NF, aqui a compra de um
veículo envolve múltiplos subsistemas orquestrados pelo Facade.
"""

import uuid
import datetime
from typing import Optional


# ─────────────────────────────────────────────
# Sub-sistemas independentes
# ─────────────────────────────────────────────

class SubsistemaCredito:
    """Subsistema de análise de crédito do comprador."""

    def analisar(self, cpf: str, renda_mensal: float, valor_veiculo: float) -> dict:
        # Simulação: renda * 48 >= valor do veículo
        limite = renda_mensal * 48
        aprovado = limite >= valor_veiculo
        return {
            "aprovado": aprovado,
            "limite_credito": limite,
            "mensagem": (
                "Crédito aprovado!"
                if aprovado
                else f"Crédito negado. Limite disponível: R${limite:,.2f}"
            ),
        }


class SubsistemaDocumentacao:
    """Subsistema de verificação e geração de documentos."""

    def verificar_documentos(self, cpf: str, nome: str) -> dict:
        # Simulação: CPF com 11 dígitos numéricos é válido
        valido = cpf.replace(".", "").replace("-", "").isdigit() and len(
            cpf.replace(".", "").replace("-", "")
        ) == 11
        return {
            "valido": valido,
            "mensagem": (
                "Documentação verificada com sucesso."
                if valido
                else "CPF inválido. Verifique os dados."
            ),
        }

    def gerar_contrato(self, dados_compra: dict) -> str:
        numero = str(uuid.uuid4())[:8].upper()
        return f"CONTRATO-{numero}"


class SubsistemaEstoque:
    """Subsistema de controle de estoque de veículos."""

    def verificar_disponibilidade(self, veiculo_id: str, estoque: list) -> dict:
        disponivel = any(str(v.get("id")) == str(veiculo_id) for v in estoque)
        return {
            "disponivel": disponivel,
            "mensagem": (
                "Veículo disponível em estoque."
                if disponivel
                else "Veículo não disponível no momento."
            ),
        }

    def reservar_veiculo(self, veiculo_id: str) -> str:
        reserva_id = str(uuid.uuid4())[:6].upper()
        return f"RESERVA-{reserva_id}"


class SubsistemaFinanceiro:
    """Subsistema de processamento financeiro e pagamento."""

    TAXAS = {
        "à vista": 0.0,
        "financiamento": 0.018,   # 1.8% ao mês
        "consórcio": 0.008,       # 0.8% ao mês (taxa de administração)
    }

    def calcular_parcelas(
        self, valor: float, modalidade: str, num_parcelas: int
    ) -> dict:
        taxa = self.TAXAS.get(modalidade, 0.0)
        if taxa == 0 or modalidade == "à vista":
            total = valor
            parcela = valor
        else:
            # Fórmula Price
            parcela = valor * (taxa * (1 + taxa) ** num_parcelas) / (
                (1 + taxa) ** num_parcelas - 1
            )
            total = parcela * num_parcelas

        return {
            "modalidade": modalidade,
            "valor_veiculo": valor,
            "num_parcelas": num_parcelas,
            "valor_parcela": round(parcela, 2),
            "total_pago": round(total, 2),
            "juros_total": round(total - valor, 2),
        }

    def processar_pagamento(self, dados: dict) -> dict:
        protocolo = str(uuid.uuid4())[:10].upper()
        return {
            "sucesso": True,
            "protocolo": protocolo,
            "data_hora": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
        }


class SubsistemaNotificacao:
    """Subsistema de notificações ao cliente."""

    def enviar_confirmacao(self, nome: str, contrato: str, protocolo: str) -> dict:
        return {
            "enviado": True,
            "mensagem": (
                f"Confirmação enviada para {nome}. "
                f"Contrato: {contrato} | Protocolo: {protocolo}"
            ),
        }


# ─────────────────────────────────────────────
# FACADE
# ─────────────────────────────────────────────

class CompraVeiculoFacade:
    """
    FACADE — Interface única e simplificada que orquestra
    todos os subsistemas do processo de compra.

    O cliente chama apenas `finalizar_compra()` sem
    precisar conhecer nenhum dos subsistemas internos.
    """

    def __init__(self):
        self._credito = SubsistemaCredito()
        self._documentacao = SubsistemaDocumentacao()
        self._estoque = SubsistemaEstoque()
        self._financeiro = SubsistemaFinanceiro()
        self._notificacao = SubsistemaNotificacao()

    def calcular_financiamento(
        self, valor: float, modalidade: str, num_parcelas: int
    ) -> dict:
        """Expõe o cálculo de parcelas de forma simples."""
        return self._financeiro.calcular_parcelas(valor, modalidade, num_parcelas)

    def finalizar_compra(
        self,
        nome: str,
        cpf: str,
        renda_mensal: float,
        veiculo_id: str,
        veiculo_preco: float,
        modalidade: str,
        num_parcelas: int,
        estoque: list,
    ) -> dict:
        """
        Ponto único de entrada para todo o processo de compra.
        Orquestra os 5 subsistemas em sequência.
        """
        resultado = {"etapas": [], "sucesso": False}

        # 1. Verificar documentação
        doc = self._documentacao.verificar_documentos(cpf, nome)
        resultado["etapas"].append({"etapa": "Documentação", **doc})
        if not doc["valido"]:
            resultado["erro"] = doc["mensagem"]
            return resultado

        # 2. Verificar estoque
        estoque_check = self._estoque.verificar_disponibilidade(veiculo_id, estoque)
        resultado["etapas"].append({"etapa": "Estoque", **estoque_check})
        if not estoque_check["disponivel"]:
            resultado["erro"] = estoque_check["mensagem"]
            return resultado

        # 3. Analisar crédito
        credito = self._credito.analisar(cpf, renda_mensal, veiculo_preco)
        resultado["etapas"].append({"etapa": "Crédito", **credito})
        if not credito["aprovado"]:
            resultado["erro"] = credito["mensagem"]
            return resultado

        # 4. Calcular financiamento
        financiamento = self._financeiro.calcular_parcelas(
            veiculo_preco, modalidade, num_parcelas
        )
        resultado["financiamento"] = financiamento

        # 5. Reservar veículo e processar pagamento
        reserva = self._estoque.reservar_veiculo(veiculo_id)
        pagamento = self._financeiro.processar_pagamento(financiamento)
        resultado["etapas"].append(
            {"etapa": "Pagamento", "sucesso": pagamento["sucesso"],
             "protocolo": pagamento["protocolo"]}
        )

        # 6. Gerar contrato
        contrato = self._documentacao.gerar_contrato(
            {"nome": nome, "veiculo_id": veiculo_id, "preco": veiculo_preco}
        )

        # 7. Notificar cliente
        notif = self._notificacao.enviar_confirmacao(
            nome, contrato, pagamento["protocolo"]
        )
        resultado["etapas"].append({"etapa": "Notificação", **notif})

        resultado["sucesso"] = True
        resultado["contrato"] = contrato
        resultado["reserva"] = reserva
        resultado["protocolo"] = pagamento["protocolo"]
        resultado["data_hora"] = pagamento["data_hora"]
        resultado["mensagem"] = (
            f"Compra finalizada com sucesso! Contrato: {contrato}"
        )
        return resultado

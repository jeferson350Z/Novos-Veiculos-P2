"""
Padrão de Projeto: ADAPTER
===========================
Contexto: Integração com diferentes gateways de pagamento externos.
O Adapter converte a interface de uma classe (gateway externo)
para a interface esperada pelo sistema (interface padrão interna).

Analogia: Como um adaptador de tomada — você tem um plug
americano (gateway externo com sua própria API) e uma
tomada europeia (interface que o sistema espera). O Adapter
faz a conversão sem modificar nenhum dos dois lados.
"""

from abc import ABC, abstractmethod


# ─────────────────────────────────────────────
# Interface alvo (o que o sistema espera)
# ─────────────────────────────────────────────

class GatewayPagamentoInterface(ABC):
    """
    Interface alvo — contrato que o sistema interno utiliza.
    Todo gateway deve ser acessado por meio desta interface.
    """

    @abstractmethod
    def efetuar_pagamento(self, valor: float, descricao: str) -> dict:
        """Processa um pagamento e retorna status padronizado."""
        pass

    @abstractmethod
    def verificar_status(self, transacao_id: str) -> dict:
        """Verifica o status de uma transação pelo ID."""
        pass

    @abstractmethod
    def estornar(self, transacao_id: str) -> dict:
        """Estorna uma transação previamente processada."""
        pass


# ─────────────────────────────────────────────
# Adaptees — classes externas com APIs próprias
# (simulando SDKs de terceiros que não podemos modificar)
# ─────────────────────────────────────────────

class PagSeguroSDK:
    """
    SDK externo do PagSeguro — API incompatível com o sistema.
    Não podemos modificar esta classe (é uma lib de terceiro).
    """

    def iniciar_sessao(self) -> str:
        return "PAGSEG-SESSION-XYZ"

    def criar_transacao(self, montante_centavos: int, referencia: str) -> dict:
        # PagSeguro trabalha com centavos e tem campos próprios
        return {
            "code": "PAGSEG-TXN-001",
            "status": "AGUARDANDO",
            "reference": referencia,
            "grossAmount": montante_centavos / 100,
        }

    def consultar_transacao(self, code: str) -> dict:
        return {"code": code, "status": "PAGA", "lastEventDate": "2025-01-01"}

    def solicitar_cancelamento(self, code: str) -> dict:
        return {"code": code, "status": "CANCELADA"}


class MercadoPagoSDK:
    """
    SDK externo do Mercado Pago — API completamente diferente.
    Também não podemos modificar esta classe.
    """

    def create_payment(self, amount: float, description: str) -> dict:
        # Mercado Pago retorna em formato próprio em inglês
        return {
            "id": "MP-PAY-99999",
            "status": "approved",
            "status_detail": "accredited",
            "transaction_amount": amount,
            "description": description,
        }

    def get_payment(self, payment_id: str) -> dict:
        return {
            "id": payment_id,
            "status": "approved",
            "date_approved": "2025-01-01T10:00:00Z",
        }

    def refund_payment(self, payment_id: str) -> dict:
        return {"id": payment_id, "status": "refunded"}


# ─────────────────────────────────────────────
# Adapters — convertem as APIs externas
# ─────────────────────────────────────────────

class PagSeguroAdapter(GatewayPagamentoInterface):
    """
    Adapter para o PagSeguro.
    Converte a API do PagSeguro para a interface interna do sistema.
    """

    def __init__(self):
        self._sdk = PagSeguroSDK()
        self._sessao = self._sdk.iniciar_sessao()

    def efetuar_pagamento(self, valor: float, descricao: str) -> dict:
        # Converte reais → centavos (padrão do PagSeguro)
        centavos = int(valor * 100)
        resultado = self._sdk.criar_transacao(centavos, descricao)

        # Normaliza para o formato interno do sistema
        return {
            "sucesso": resultado["status"] in ("PAGA", "AGUARDANDO"),
            "transacao_id": resultado["code"],
            "gateway": "PagSeguro",
            "valor": resultado["grossAmount"],
            "status": resultado["status"],
        }

    def verificar_status(self, transacao_id: str) -> dict:
        resultado = self._sdk.consultar_transacao(transacao_id)
        return {
            "transacao_id": resultado["code"],
            "gateway": "PagSeguro",
            "status": resultado["status"],
            "pago": resultado["status"] == "PAGA",
        }

    def estornar(self, transacao_id: str) -> dict:
        resultado = self._sdk.solicitar_cancelamento(transacao_id)
        return {
            "transacao_id": resultado["code"],
            "gateway": "PagSeguro",
            "estornado": resultado["status"] == "CANCELADA",
        }


class MercadoPagoAdapter(GatewayPagamentoInterface):
    """
    Adapter para o Mercado Pago.
    Converte a API do Mercado Pago para a interface interna do sistema.
    """

    def __init__(self):
        self._sdk = MercadoPagoSDK()

    def efetuar_pagamento(self, valor: float, descricao: str) -> dict:
        resultado = self._sdk.create_payment(valor, descricao)

        # Normaliza campos em inglês → português (padrão interno)
        return {
            "sucesso": resultado["status"] == "approved",
            "transacao_id": resultado["id"],
            "gateway": "MercadoPago",
            "valor": resultado["transaction_amount"],
            "status": "APROVADO" if resultado["status"] == "approved" else "RECUSADO",
        }

    def verificar_status(self, transacao_id: str) -> dict:
        resultado = self._sdk.get_payment(transacao_id)
        return {
            "transacao_id": resultado["id"],
            "gateway": "MercadoPago",
            "status": resultado["status"].upper(),
            "pago": resultado["status"] == "approved",
        }

    def estornar(self, transacao_id: str) -> dict:
        resultado = self._sdk.refund_payment(transacao_id)
        return {
            "transacao_id": resultado["id"],
            "gateway": "MercadoPago",
            "estornado": resultado["status"] == "refunded",
        }


# ─────────────────────────────────────────────
# Factory de Adapters (bonus: integra com Builder)
# ─────────────────────────────────────────────

class GatewayFactory:
    """
    Cria o adapter correto baseado no gateway escolhido.
    O restante do sistema não precisa saber qual SDK está em uso.
    """

    _gateways = {
        "pagseguro": PagSeguroAdapter,
        "mercadopago": MercadoPagoAdapter,
    }

    @classmethod
    def criar(cls, gateway: str) -> GatewayPagamentoInterface:
        gateway_lower = gateway.lower().replace(" ", "")
        klass = cls._gateways.get(gateway_lower)
        if not klass:
            raise ValueError(
                f"Gateway '{gateway}' não suportado. "
                f"Opções: {list(cls._gateways.keys())}"
            )
        return klass()

    @classmethod
    def gateways_disponiveis(cls) -> list:
        return list(cls._gateways.keys())

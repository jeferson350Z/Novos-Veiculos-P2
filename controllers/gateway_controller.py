"""
Controller de Gateway — rotas para testes de pagamento.
"""
from flask import Blueprint, request, jsonify
from infra import GatewayFactory

gateway_bp = Blueprint('gateway', __name__, url_prefix='/api')


@gateway_bp.route('/gateways', methods=['GET'])
def listar_gateways():
    """GET /api/gateways — Lista gateways disponíveis."""
    return jsonify({"gateways": GatewayFactory.gateways_disponiveis()})


@gateway_bp.route('/gateway/pagar', methods=['POST'])
def pagar_gateway():
    """POST /api/gateway/pagar — Processa pagamento via gateway."""
    data = request.get_json()
    gateway_nome = data.get("gateway", "mercadopago")
    valor = float(data.get("valor", 0))
    descricao = data.get("descricao", "Compra de veículo")

    try:
        gateway = GatewayFactory.criar(gateway_nome)
        resultado = gateway.efetuar_pagamento(valor, descricao)
        return jsonify(resultado)
    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

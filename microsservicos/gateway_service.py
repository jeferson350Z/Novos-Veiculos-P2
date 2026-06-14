"""
Microsserviço de Pagamentos.
Responsabilidade: listar gateways e processar pagamento simulado.
"""
import os
from flask import Flask, jsonify, request
from patterns.adapter import GatewayFactory

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "pagamentos"})


@app.get("/api/gateways")
def listar_gateways():
    return jsonify({"gateways": GatewayFactory.gateways_disponiveis()})


@app.post("/api/gateway/pagar")
def pagar():
    data = request.get_json() or {}
    try:
        gateway = GatewayFactory.criar(data.get("gateway"))
        resultado = gateway.efetuar_pagamento(
            float(data.get("valor", 0)),
            data.get("descricao", "Compra"),
        )
        return jsonify(resultado)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5003)))

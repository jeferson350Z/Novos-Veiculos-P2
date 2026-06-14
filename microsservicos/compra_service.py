"""
Microsserviço de Compra e Financiamento.
Responsabilidade: simular financiamento e finalizar compra.
"""
import os
from flask import Flask, jsonify, request
from patterns.facade import CompraVeiculoFacade

app = Flask(__name__)
facade = CompraVeiculoFacade()
estoque_demo = [{"id": "1", "marca": "Toyota", "modelo": "Corolla", "preco": 149900.0}]


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "compras"})


@app.post("/api/financiamento/simular")
def simular_financiamento():
    data = request.get_json() or {}
    try:
        resultado = facade.calcular_financiamento(
            valor=float(data.get("valor", 0)),
            modalidade=data.get("modalidade", "financiamento"),
            num_parcelas=int(data.get("num_parcelas", 48)),
        )
        return jsonify(resultado)
    except Exception as erro:
        return jsonify({"erro": str(erro)}), 400


@app.post("/api/compra/finalizar")
def finalizar_compra():
    data = request.get_json() or {}
    try:
        resultado = facade.finalizar_compra(
            nome=data.get("nome", ""),
            cpf=data.get("cpf", ""),
            renda_mensal=float(data.get("renda_mensal", 0)),
            veiculo_id=data.get("veiculo_id", "1"),
            veiculo_preco=float(data.get("veiculo_preco", 0)),
            modalidade=data.get("modalidade", "financiamento"),
            num_parcelas=int(data.get("num_parcelas", 48)),
            estoque=estoque_demo,
        )
        status = 200 if resultado.get("sucesso") else 400
        return jsonify(resultado), status
    except Exception as erro:
        return jsonify({"erro": str(erro)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5002)))

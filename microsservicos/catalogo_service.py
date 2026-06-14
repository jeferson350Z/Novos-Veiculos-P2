"""
Microsserviço de Catálogo de Veículos.
Responsabilidade: cadastrar, listar e consultar veículos.
"""
import os
from flask import Flask, jsonify, request
from repositories import InMemoryVehicleRepository
from services import VehicleService

app = Flask(__name__)
repository = InMemoryVehicleRepository()
service = VehicleService(repository)
service.construir_sedan_basico("Toyota", "Corolla", 2025, 149900.0)
service.construir_suv_completo("Jeep", "Compass", 2025, 219990.0)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "catalogo"})


@app.get("/api/veiculos")
def listar_veiculos():
    return jsonify(service.listar_todos())


@app.get("/api/veiculos/<veiculo_id>")
def obter_veiculo(veiculo_id):
    try:
        return jsonify(service.obter_detalhes(veiculo_id))
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 404


@app.post("/api/veiculos")
def cadastrar_veiculo():
    try:
        veiculo = service.cadastrar(request.get_json() or {})
        return jsonify({"mensagem": "Veículo cadastrado com sucesso", "veiculo": veiculo}), 201
    except Exception as erro:
        return jsonify({"erro": str(erro)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5001)))

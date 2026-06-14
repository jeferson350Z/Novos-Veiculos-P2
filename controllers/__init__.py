"""
Controller Layer — Rotas HTTP que delegam para Services.
"""
from flask import Blueprint, request, jsonify
from services import VehicleService
from repositories import InMemoryVehicleRepository

vehicle_bp = Blueprint('vehicles', __name__, url_prefix='/api')


@vehicle_bp.route('/veiculos', methods=['GET'])
def listar_veiculos():
    """GET /api/veiculos — Lista todos os veículos."""
    service = VehicleService(request.vehicle_repository)
    result = service.listar_todos()
    return jsonify(result)


@vehicle_bp.route('/veiculos/<veiculo_id>', methods=['GET'])
def detalhar_veiculo(veiculo_id):
    """GET /api/veiculos/:id — Obtém detalhes de um veículo."""
    service = VehicleService(request.vehicle_repository)
    try:
        veiculo = service.obter_detalhes(veiculo_id)
        return jsonify(veiculo)
    except ValueError as e:
        return jsonify({"erro": str(e)}), 404


@vehicle_bp.route('/veiculos', methods=['POST'])
def cadastrar_veiculo():
    """POST /api/veiculos — Cadastra um novo veículo."""
    data = request.get_json()
    service = VehicleService(request.vehicle_repository)
    try:
        v_dict = service.cadastrar(data)
        return jsonify({
            "mensagem": "Veículo cadastrado com sucesso!",
            "veiculo": v_dict
        }), 201
    except Exception as e:
        return jsonify({"erro": str(e)}), 400

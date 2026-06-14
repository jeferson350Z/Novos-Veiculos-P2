"""
Controller de Rede — rotas para informações de rede de filiais.
"""
from flask import Blueprint, request, jsonify
from services.rede_service import RedeService

rede_bp = Blueprint('rede', __name__, url_prefix='/api')


@rede_bp.route('/rede', methods=['GET'])
def info_rede():
    """GET /api/rede — Informações completas da rede."""
    service = RedeService(request.rede_principal)
    return jsonify(service.obter_informacoes_completas())


@rede_bp.route('/rede/resumo', methods=['GET'])
def resumo_rede():
    """GET /api/rede/resumo — Resumo consolidado da rede."""
    service = RedeService(request.rede_principal)
    return jsonify(service.obter_resumo())

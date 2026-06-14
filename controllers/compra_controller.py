"""
Controller de Compra — rotas para financiamento e finalização de compra.
"""
from flask import Blueprint, request, jsonify
from services.compra_service import CompraService

compra_bp = Blueprint('compra', __name__, url_prefix='/api')
compra_service = CompraService()


@compra_bp.route('/financiamento/simular', methods=['POST'])
def simular_financiamento():
    """POST /api/financiamento/simular — Simula financiamento."""
    data = request.get_json()
    try:
        resultado = compra_service.simular_financiamento(
            valor=float(data.get("valor", 0)),
            modalidade=data.get("modalidade", "financiamento"),
            num_parcelas=int(data.get("num_parcelas", 48)),
        )
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"erro": str(e)}), 400


@compra_bp.route('/compra/finalizar', methods=['POST'])
def finalizar_compra():
    """POST /api/compra/finalizar — Finaliza compra com toda orquestração."""
    data = request.get_json()
    try:
        # Obtém estoque global da aplicação
        estoque = request.estoque_global

        resultado = compra_service.finalizar_compra(
            nome=data.get("nome", ""),
            cpf=data.get("cpf", ""),
            renda_mensal=float(data.get("renda_mensal", 0)),
            veiculo_id=data.get("veiculo_id", ""),
            veiculo_preco=float(data.get("veiculo_preco", 0)),
            modalidade=data.get("modalidade", "financiamento"),
            num_parcelas=int(data.get("num_parcelas", 48)),
            estoque=estoque,
        )
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"erro": str(e)}), 400

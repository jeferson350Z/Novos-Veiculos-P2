"""
app.py — Aplicação principal Flask
Sistema: Novos Veículos
Padrões aplicados: Builder, Composite, Facade, Adapter e Factory Method
"""

import os
from flask import Flask, render_template, request, jsonify

from patterns.builder import VeiculoConcreteBuilder, VeiculoDirector
from patterns.composite import Filial, RedeConcessionarias
from patterns.facade import CompraVeiculoFacade
from patterns.adapter import GatewayFactory
from domain.validators import ValidadorVeiculo, ValidadorCliente, ValidadorFinanciamento
from repositories import criar_repositorio
from services import VehicleService


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "novos-veiculos-secret-2025")

vehicle_repository = criar_repositorio()
vehicle_service = VehicleService(vehicle_repository)
facade = CompraVeiculoFacade()


# ─────────────────────────────────────────────
# Composite - Estrutura de rede
# ─────────────────────────────────────────────

def criar_rede():
    rede = RedeConcessionarias("Rede Novos Veículos Brasil")

    sp = Filial("Filial São Paulo", "São Paulo", "Carlos Mendes")
    rj = Filial("Filial Rio de Janeiro", "Rio de Janeiro", "Ana Souza")
    mg = Filial("Filial Belo Horizonte", "Belo Horizonte", "Pedro Lima")

    nordeste = RedeConcessionarias("Regional Nordeste")
    rec = Filial("Filial Recife", "Recife", "Juliana Ferreira")
    fortaleza = Filial("Filial Fortaleza", "Fortaleza", "Roberto Nunes")

    nordeste.adicionar(rec)
    nordeste.adicionar(fortaleza)

    rede.adicionar(sp)
    rede.adicionar(rj)
    rede.adicionar(mg)
    rede.adicionar(nordeste)

    return rede, [sp, rj, mg, rec, fortaleza]


rede_principal, lista_filiais = criar_rede()


# ─────────────────────────────────────────────
# Builder - Estoque inicial
# ─────────────────────────────────────────────

def criar_veiculos_iniciais():
    builder = VeiculoConcreteBuilder()
    director = VeiculoDirector(builder)

    veiculos = [
        director.construir_sedan_basico("Toyota", "Corolla", 2025, 149_900),
        director.construir_sedan_basico("Volkswagen", "Virtus", 2025, 112_990),
        director.construir_suv_completo("Toyota", "RAV4", 2025, 289_990),
        director.construir_suv_completo("Jeep", "Compass", 2025, 219_990),
        builder.set_marca("Honda").set_modelo("Civic").set_ano(2025)
        .set_cor("Vermelho").set_combustivel("Flex").set_cambio("CVT")
        .set_preco(179_900).add_opcional("Honda Sensing")
        .add_opcional("Teto Solar")
        .set_descricao("Civic Touring completo").build(),
        builder.set_marca("Fiat").set_modelo("Pulse").set_ano(2025)
        .set_cor("Azul").set_combustivel("Turbo Flex")
        .set_cambio("Automático").set_preco(129_990)
        .add_opcional("Câmera de Ré")
        .set_descricao("Pulse Impetus").build(),
    ]

    resultado = []
    for indice, veiculo in enumerate(veiculos):
        veiculo_dict = veiculo.to_dict()
        veiculo_dict["id"] = str(indice + 1)
        resultado.append(veiculo_dict)
    return resultado


def sincronizar_rede_com_catalogo():
    """Mantém o Composite da rede preenchido com o catálogo persistido."""
    for filial in lista_filiais:
        filial.veiculos = []

    for indice, veiculo in enumerate(vehicle_repository.listar_todos()):
        filial = lista_filiais[indice % len(lista_filiais)]
        filial.adicionar_veiculo(veiculo)


vehicle_repository.popular_inicial(criar_veiculos_iniciais())
sincronizar_rede_com_catalogo()


# ─────────────────────────────────────────────
# Rotas Web
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "novos-veiculos",
        "database": "postgresql" if os.getenv("DATABASE_URL") else "memory",
    })


# ─────────────────────────────────────────────
# API - Veículos (Builder + Repository)
# ─────────────────────────────────────────────

@app.route("/api/veiculos", methods=["GET"])
def listar_veiculos():
    return jsonify(vehicle_service.listar_todos())


@app.route("/api/veiculos/<veiculo_id>", methods=["GET"])
def obter_veiculo(veiculo_id):
    try:
        return jsonify(vehicle_service.obter_detalhes(veiculo_id))
    except ValueError:
        return jsonify({"erro": "Veículo não encontrado"}), 404


@app.route("/api/veiculos", methods=["POST"])
def criar_veiculo():
    """Cria um novo veículo com validação dos dados."""
    data = request.get_json() or {}

    try:
        marca = data.get("marca", "").strip()
        modelo = data.get("modelo", "").strip()
        ano = int(data.get("ano", 2025))
        preco = float(data.get("preco", 0))
        cor = data.get("cor", "Branco").strip()
        combustivel = data.get("combustivel", "Flex").strip()
        cambio = data.get("cambio", "Manual").strip()

        ValidadorVeiculo.validar_marca(marca)
        ValidadorVeiculo.validar_modelo(modelo)
        ValidadorVeiculo.validar_ano(ano)
        ValidadorVeiculo.validar_preco(preco)
        ValidadorVeiculo.validar_cor(cor)
        ValidadorVeiculo.validar_combustivel(combustivel)
        ValidadorVeiculo.validar_cambio(cambio)

        dados_validados = {
            "marca": marca,
            "modelo": modelo,
            "ano": ano,
            "preco": preco,
            "cor": cor,
            "combustivel": combustivel,
            "cambio": cambio,
            "quilometragem": int(data.get("quilometragem", 0)),
            "descricao": data.get("descricao", ""),
            "opcionais": [],
        }

        for opcional in data.get("opcionais", []):
            try:
                ValidadorVeiculo.validar_opcional(opcional)
                dados_validados["opcionais"].append(opcional)
            except ValueError:
                continue

        veiculo = vehicle_service.cadastrar(dados_validados)
        sincronizar_rede_com_catalogo()

        return jsonify({
            "mensagem": "Veículo cadastrado com sucesso",
            "veiculo": veiculo,
        }), 201

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except Exception as erro:
        return jsonify({"erro": f"Erro ao cadastrar veículo: {str(erro)}"}), 500


# ─────────────────────────────────────────────
# API - Composite (Rede)
# ─────────────────────────────────────────────

@app.route("/api/rede", methods=["GET"])
def obter_rede():
    sincronizar_rede_com_catalogo()
    return jsonify(rede_principal.to_dict())


@app.route("/api/rede/resumo", methods=["GET"])
def resumo_rede():
    sincronizar_rede_com_catalogo()
    return jsonify({
        "nome": rede_principal.nome,
        "total_veiculos": rede_principal.get_total_veiculos(),
        "faturamento_potencial": rede_principal.get_faturamento_potencial(),
        "filiais": rede_principal.listar_filiais(),
    })


# ─────────────────────────────────────────────
# API - Facade (Compra)
# ─────────────────────────────────────────────

@app.route("/api/financiamento/simular", methods=["POST"])
def simular():
    data = request.get_json() or {}

    try:
        valor = float(data.get("valor", 0))
        modalidade = data.get("modalidade", "financiamento")
        num_parcelas = int(data.get("num_parcelas", 48))

        ValidadorFinanciamento.validar_valor(valor)
        ValidadorFinanciamento.validar_modalidade(modalidade)
        ValidadorFinanciamento.validar_num_parcelas(num_parcelas)

        return jsonify(facade.calcular_financiamento(valor, modalidade, num_parcelas))

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except Exception as erro:
        return jsonify({"erro": f"Erro ao simular financiamento: {str(erro)}"}), 500


@app.route("/api/compra/finalizar", methods=["POST"])
def comprar():
    data = request.get_json() or {}

    try:
        nome = data.get("nome", "").strip()
        cpf = data.get("cpf", "").strip()
        renda_mensal = float(data.get("renda_mensal", 0))
        modalidade = data.get("modalidade", "financiamento")
        num_parcelas = int(data.get("num_parcelas", 48))

        ValidadorCliente.validar_nome(nome)
        ValidadorCliente.validar_cpf(cpf)
        ValidadorCliente.validar_renda_mensal(renda_mensal)
        ValidadorFinanciamento.validar_modalidade(modalidade)
        ValidadorFinanciamento.validar_num_parcelas(num_parcelas)

        resultado = facade.finalizar_compra(
            nome=nome,
            cpf=cpf,
            renda_mensal=renda_mensal,
            veiculo_id=data.get("veiculo_id"),
            veiculo_preco=float(data.get("veiculo_preco", 0)),
            modalidade=modalidade,
            num_parcelas=num_parcelas,
            estoque=vehicle_repository.listar_todos(),
        )

        return jsonify(resultado)

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except Exception as erro:
        return jsonify({"erro": f"Erro ao finalizar compra: {str(erro)}"}), 500


# ─────────────────────────────────────────────
# API - Adapter (Pagamentos)
# ─────────────────────────────────────────────

@app.route("/api/gateways", methods=["GET"])
def gateways():
    return jsonify({"gateways": GatewayFactory.gateways_disponiveis()})


@app.route("/api/gateway/pagar", methods=["POST"])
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
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", debug=True, port=port)

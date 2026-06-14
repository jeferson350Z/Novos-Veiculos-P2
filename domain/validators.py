"""
Validadores - Clean Code (Responsabilidade Única)
====================================================
Módulo que centraliza todas as validações do sistema.
Cada validador tem UMA responsabilidade clara.
"""


class ValidadorVeiculo:
    """Valida dados de veículos (Single Responsibility Principle)."""

    @staticmethod
    def validar_marca(marca: str) -> None:
        """Valida marca do veículo."""
        if not marca or not isinstance(marca, str):
            raise ValueError("Marca deve ser uma string não vazia.")

    @staticmethod
    def validar_modelo(modelo: str) -> None:
        """Valida modelo do veículo."""
        if not modelo or not isinstance(modelo, str):
            raise ValueError("Modelo deve ser uma string não vazia.")

    @staticmethod
    def validar_ano(ano: int) -> None:
        """Valida ano do veículo."""
        if not isinstance(ano, int):
            raise ValueError("Ano deve ser um inteiro.")
        if ano < 1900 or ano > 2100:
            raise ValueError("Ano inválido. Deve estar entre 1900 e 2100.")

    @staticmethod
    def validar_preco(preco: float) -> None:
        """Valida preço do veículo."""
        if not isinstance(preco, (int, float)):
            raise ValueError("Preço deve ser um número.")
        if preco < 0:
            raise ValueError("Preço deve ser positivo.")

    @staticmethod
    def validar_cor(cor: str) -> None:
        """Valida cor do veículo."""
        if not cor or not isinstance(cor, str):
            raise ValueError("Cor deve ser uma string não vazia.")

    @staticmethod
    def validar_combustivel(combustivel: str) -> None:
        """Valida tipo de combustível."""
        combustiveis_validos = {
            "Flex", "Gasolina", "Diesel", "Híbrido", 
            "Elétrico", "Turbo Flex"
        }
        if combustivel not in combustiveis_validos:
            raise ValueError(
                f"Combustível deve ser um de: {combustiveis_validos}"
            )

    @staticmethod
    def validar_cambio(cambio: str) -> None:
        """Valida tipo de câmbio."""
        cambios_validos = {"Manual", "Automático", "CVT", "Mecânico"}
        if cambio not in cambios_validos:
            raise ValueError(f"Câmbio deve ser um de: {cambios_validos}")

    @staticmethod
    def validar_quilometragem(km: int) -> None:
        """Valida quilometragem."""
        if not isinstance(km, int):
            raise ValueError("Quilometragem deve ser um inteiro.")
        if km < 0:
            raise ValueError("Quilometragem não pode ser negativa.")

    @staticmethod
    def validar_opcional(opcional: str) -> None:
        """Valida opcional do veículo."""
        if not opcional or not isinstance(opcional, str):
            raise ValueError("Opcional deve ser uma string não vazia.")


class ValidadorCliente:
    """Valida dados do cliente (SRP - Responsabilidade Única)."""

    @staticmethod
    def validar_cpf(cpf: str) -> None:
        """Valida CPF do cliente."""
        cpf_limpo = cpf.replace(".", "").replace("-", "")
        if not cpf_limpo.isdigit():
            raise ValueError("CPF deve conter apenas números.")
        if len(cpf_limpo) != 11:
            raise ValueError("CPF deve ter 11 dígitos.")

    @staticmethod
    def validar_nome(nome: str) -> None:
        """Valida nome do cliente."""
        if not nome or not isinstance(nome, str):
            raise ValueError("Nome deve ser uma string não vazia.")
        if len(nome) < 3:
            raise ValueError("Nome deve ter pelo menos 3 caracteres.")

    @staticmethod
    def validar_renda_mensal(renda: float) -> None:
        """Valida renda mensal do cliente."""
        if not isinstance(renda, (int, float)):
            raise ValueError("Renda deve ser um número.")
        if renda <= 0:
            raise ValueError("Renda deve ser positiva.")


class ValidadorFinanciamento:
    """Valida dados de financiamento (SRP)."""

    @staticmethod
    def validar_modalidade(modalidade: str) -> None:
        """Valida modalidade de pagamento."""
        modalidades_validas = {"à vista", "financiamento", "consórcio"}
        if modalidade not in modalidades_validas:
            raise ValueError(
                f"Modalidade deve ser uma de: {modalidades_validas}"
            )

    @staticmethod
    def validar_num_parcelas(num_parcelas: int) -> None:
        """Valida número de parcelas."""
        if not isinstance(num_parcelas, int):
            raise ValueError("Número de parcelas deve ser inteiro.")
        if num_parcelas < 1:
            raise ValueError("Deve ter pelo menos 1 parcela.")
        if num_parcelas > 84:
            raise ValueError("Máximo de 84 parcelas permitido.")

    @staticmethod
    def validar_valor(valor: float) -> None:
        """Valida valor do financiamento."""
        if not isinstance(valor, (int, float)):
            raise ValueError("Valor deve ser um número.")
        if valor <= 0:
            raise ValueError("Valor deve ser positivo.")

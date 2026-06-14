# language: pt

Funcionalidade: Catálogo de Veículos
  Como um cliente da concessionária
  Eu quero visualizar os veículos disponíveis
  Para que eu possa escolher o veículo que desejo comprar

  Contexto:
    Dado que o sistema possui veículos cadastrados no estoque

  Cenário: Listar todos os veículos disponíveis
    Quando eu solicitar a listagem de veículos
    Então devo receber uma lista com os veículos disponíveis
    E o total de veículos deve ser maior que zero

  Cenário: Buscar veículo por ID válido
    Dado que existe um veículo com ID "1"
    Quando eu buscar o veículo pelo ID "1"
    Então devo receber os detalhes do veículo
    E o veículo deve ter marca, modelo e preço informados

  Cenário: Buscar veículo com ID inexistente
    Quando eu buscar o veículo pelo ID "999"
    Então devo receber um erro de veículo não encontrado

  Cenário: Cadastrar novo veículo com dados válidos
    Dado os seguintes dados do veículo:
      | campo        | valor     |
      | marca        | Ford      |
      | modelo       | Fusion    |
      | ano          | 2025      |
      | cor          | Preto     |
      | combustivel  | Flex      |
      | cambio       | Automático|
      | preco        | 180000    |
    Quando eu cadastrar o veículo
    Então o veículo deve ser salvo com sucesso
    E o veículo deve aparecer na listagem

# language: pt

Funcionalidade: Processo de Compra de Veículo
  Como um comprador
  Eu quero realizar a compra de um veículo
  Para que eu possa adquirir meu veículo novo com segurança

  Contexto:
    Dado que o sistema possui veículos no estoque

  Cenário: Compra bem-sucedida com dados válidos
    Dado um comprador com nome "João Silva" e CPF "12345678901"
    E uma renda mensal de 10000.00
    E um veículo disponível no estoque com preço 149900.00
    Quando o comprador finalizar a compra com 48 parcelas no "financiamento"
    Então a compra deve ser concluída com sucesso
    E um número de contrato deve ser gerado
    E um protocolo de pagamento deve ser retornado

  Cenário: Compra recusada por CPF inválido
    Dado um comprador com nome "Maria" e CPF "123"
    E uma renda mensal de 10000.00
    Quando o comprador tentar finalizar a compra
    Então a compra deve ser recusada
    E a mensagem de erro deve mencionar documentação

  Cenário: Compra recusada por crédito insuficiente
    Dado um comprador com nome "Pedro" e CPF "98765432100"
    E uma renda mensal de 500.00
    E um veículo disponível no estoque com preço 149900.00
    Quando o comprador tentar finalizar a compra
    Então a compra deve ser recusada

  Cenário: Simulação de financiamento
    Dado um veículo com preço de 150000.00
    Quando eu simular financiamento em 48 parcelas
    Então devo receber o valor da parcela mensal
    E o total pago deve ser maior que o valor do veículo
    E os juros totais devem ser informados

  Cenário: Simulação de compra à vista sem juros
    Dado um veículo com preço de 100000.00
    Quando eu simular compra "à vista" em 1 parcela
    Então os juros totais devem ser zero
    E o total pago deve ser igual ao valor do veículo

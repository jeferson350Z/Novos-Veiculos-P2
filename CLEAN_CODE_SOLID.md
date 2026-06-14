# Evidências de Clean Code e SOLID

## Clean Code

O projeto usa nomes descritivos, separação por camadas e funções com responsabilidade clara. Exemplos:

- `ValidadorVeiculo`, `ValidadorCliente` e `ValidadorFinanciamento` centralizam validações.
- `VehicleService` concentra casos de uso do catálogo.
- `CompraVeiculoFacade` concentra a orquestração da compra sem expor a complexidade dos subsistemas.
- `GatewayFactory` evita espalhar condicionais de criação de gateways pela aplicação.

## SOLID

### Single Responsibility Principle
Cada classe possui uma responsabilidade principal. Os validadores validam, os serviços executam casos de uso e os repositórios cuidam do acesso aos dados.

### Open/Closed Principle
Novos gateways podem ser adicionados por extensão, criando um novo adapter, sem alterar o fluxo principal de compra.

### Liskov Substitution Principle
Os adapters de gateway podem substituir a interface esperada pelo sistema sem alterar quem usa o pagamento.

### Interface Segregation Principle
A interface `VehicleRepository` contém somente operações necessárias ao módulo de veículos.

### Dependency Inversion Principle
`VehicleService` depende da abstração de repositório recebida no construtor, não de detalhes concretos da infraestrutura.

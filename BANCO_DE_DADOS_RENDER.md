# Banco de Dados — PostgreSQL no Render

O projeto foi ajustado para usar **PostgreSQL** quando a variável `DATABASE_URL` estiver configurada.

## Por que PostgreSQL?

- É compatível com Render, Railway, AWS, Azure e Google Cloud.
- É adequado para produção, diferente de SQLite em filesystem efêmero.
- Demonstra melhor separação entre regra de negócio e infraestrutura.
- Reforça SOLID, principalmente Dependency Inversion e Open/Closed.

## Funcionamento no código

A aplicação usa a interface `VehicleRepository`.

Implementações disponíveis:

- `InMemoryVehicleRepository`: usada em testes TDD/BDD.
- `PostgresVehicleRepository`: usada em produção quando existe `DATABASE_URL`.

A escolha é feita pela factory `criar_repositorio()`.

## Render

No Render, crie um banco PostgreSQL e configure a variável:

```text
DATABASE_URL=postgresql://usuario:senha@host:porta/banco
```

Se usar o arquivo `render.yaml`, o próprio Render cria o banco e injeta a variável automaticamente.

## Local com Docker Compose

```bash
docker compose up -d --build
```

A aplicação sobe em:

```text
http://localhost:5000
```

O PostgreSQL local fica em:

```text
Host: localhost
Porta: 5432
Banco: novos_veiculos
Usuário: novos_user
Senha: novos_pass
```

## Validação

```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/veiculos
```

O `/health` deve retornar `database: postgresql` quando estiver usando PostgreSQL.

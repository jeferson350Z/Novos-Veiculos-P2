# Novos Veículos — Sistema de Concessionária

Sistema web/API para uma concessionária fictícia, desenvolvido em **Flask** para demonstrar, de forma prática, os conceitos exigidos na prova: **Clean Code, SOLID, Design Patterns, TDD, BDD, Arquitetura Limpa, Microsserviços, Docker e Deploy em servidor**.

---

## 1. Problema escolhido

Uma rede de concessionárias precisa controlar o catálogo de veículos, consultar filiais, simular financiamento, finalizar compra e integrar gateways de pagamento. O problema envolve regras diferentes de domínio, validações, cálculo financeiro, disponibilidade de estoque e comunicação com meios de pagamento.

## 2. Proposta de solução

A solução oferece:

- catálogo de veículos;
- cadastro e consulta de veículos;
- estrutura de rede de concessionárias e filiais;
- simulação de financiamento;
- finalização de compra;
- pagamento simulado por gateways diferentes;
- testes unitários com TDD;
- cenários BDD em Gherkin;
- execução via Docker/Docker Compose;
- configuração pronta para deploy no Render.

---

## 3. Organização com Arquitetura Limpa

```text
.
├── app.py                         # aplicação principal Flask para deploy
├── controllers/                   # camada de entrada HTTP
├── services/                      # casos de uso / regras de aplicação
├── domain/                        # regras de domínio e validadores
├── repositories/                  # abstração de persistência
├── patterns/                      # implementação dos padrões de projeto
├── infra/                         # integrações externas simuladas
├── microsservicos/                # APIs separadas para execução em microsserviços
├── templates/                     # interface HTML
├── static/                        # CSS e JS
└── tests/
    ├── unit/                      # testes unitários TDD
    └── bdd/                       # features e steps BDD
```

Fluxo principal de dependência:

```text
HTTP / Flask → Controllers / app.py → Services → Domain / Patterns / Repositories
```

A regra de negócio fica fora da interface web. Isso permite trocar a camada HTTP, banco de dados ou deploy sem alterar o domínio principal.

---

## 4. Microsserviços

O projeto contém uma aplicação principal em `app.py` para facilitar o deploy em uma única URL e também contém APIs separadas em `microsservicos/` para evidenciar a divisão por responsabilidade.

| Microsserviço | Arquivo | Porta local | Responsabilidade |
|---|---:|---:|---|
| Catálogo | `microsservicos/catalogo_service.py` | 5001 | listar, consultar e cadastrar veículos |
| Compras | `microsservicos/compra_service.py` | 5002 | simular financiamento e finalizar compra |
| Pagamentos | `microsservicos/gateway_service.py` | 5003 | listar gateways e processar pagamento simulado |
| Web/API principal | `app.py` | 5000 | interface web e gateway unificado para demonstração |

Rodar microsserviços com Docker Compose:

```bash
docker compose --profile microsservicos up --build
```

URLs locais:

- Web/API principal: `http://localhost:5000`
- Catálogo: `http://localhost:5001/api/veiculos`
- Compras: `http://localhost:5002/health`
- Pagamentos: `http://localhost:5003/api/gateways`

---

## 5. SOLID

| Princípio | Aplicação no projeto |
|---|---|
| SRP | Validadores, serviços, repositórios e adapters têm responsabilidades separadas. |
| OCP | Novos gateways podem ser adicionados criando novos adapters sem alterar o fluxo de compra. |
| LSP | Adapters de pagamento substituem a mesma interface esperada pelo sistema. |
| ISP | `VehicleRepository` expõe apenas operações necessárias para veículos. |
| DIP | `VehicleService` recebe o repositório por injeção de dependência. |

---

## 6. Design Patterns aplicados

| Pattern | Arquivo | Justificativa |
|---|---|---|
| Builder | `patterns/builder.py` e `domain/builder.py` | criação de veículos com muitos atributos sem construtor gigante |
| Composite | `patterns/composite.py` e `domain/composite.py` | rede de concessionárias composta por filiais e regionais |
| Facade | `patterns/facade.py` | simplifica o fluxo de compra envolvendo crédito, estoque, financeiro e notificação |
| Adapter | `patterns/adapter.py` | padroniza gateways de pagamento diferentes |
| Factory | `patterns/adapter.py` | escolhe o gateway correto a partir de uma string |
| Repository | `repositories/__init__.py` | abstrai a fonte de dados usada pelo serviço |

---

## 7. Clean Code — evidências

- nomes descritivos: `finalizar_compra`, `calcular_financiamento`, `validar_cpf`;
- funções pequenas e com objetivo claro;
- validações centralizadas em `domain/validators.py`;
- separação entre domínio, serviço, repositório e entrada HTTP;
- testes automatizados cobrindo regras importantes;
- ausência de arquivos gerados como `__pycache__` no pacote final.

---

## 8. TDD — testes unitários

Rodar testes unitários:

```bash
python -m pytest tests/unit/ -v
```

Resultado validado nesta versão:

```text
75 passed
```

---

## 9. BDD — cenários de comportamento

Rodar cenários BDD:

```bash
python -m behave tests/bdd/features/ --no-capture
```

Resultado validado nesta versão:

```text
2 features passed, 0 failed
9 scenarios passed, 0 failed
48 steps passed, 0 failed, 0 undefined
```

Features principais:

- `catalogo_veiculos.feature`
- `compra_veiculo.feature`

---

## 10. Banco de dados e compatibilidade com Render

O projeto foi ajustado para usar **PostgreSQL** em produção e no Docker Compose.

A aplicação mantém duas implementações da interface `VehicleRepository`:

| Implementação | Uso |
|---|---|
| `InMemoryVehicleRepository` | Testes unitários, BDD e execução simples sem infraestrutura |
| `PostgresVehicleRepository` | Docker Compose, Render e ambiente de produção |

A escolha é automática:

- se existir `DATABASE_URL`, o sistema usa PostgreSQL;
- se não existir `DATABASE_URL`, o sistema usa memória.

Isso demonstra **Dependency Inversion** e **Open/Closed**: a regra de negócio não depende diretamente do banco e a persistência pode ser trocada sem alterar o domínio.

No Render, use o PostgreSQL gerenciado e configure `DATABASE_URL`. O arquivo `render.yaml` já está preparado para criar o banco e injetar a variável automaticamente.

---

## 11. Docker e Docker Compose

Subir a aplicação principal:

```bash
docker compose up --build
```

Acessar:

```text
http://localhost:5000
```

Rodar testes dentro do Docker:

```bash
docker compose --profile testing run --rm tests
```

Rodar microsserviços:

```bash
docker compose --profile microsservicos up --build
```

---

## 12. Execução local sem Docker

No Windows PowerShell, dentro da pasta do projeto:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Acessar:

```text
http://127.0.0.1:5000
```

Testes:

```powershell
python -m pytest tests/unit/ -v
python -m behave tests/bdd/features/ --no-capture
```

---

## 13. Deploy no Render

Configuração recomendada no Render:

| Campo | Valor |
|---|---|
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2` |
| Health Check Path | `/health` |

Também foi incluído o arquivo `render.yaml`, que facilita o deploy por Blueprint.

Depois do deploy, acessar a URL gerada pelo Render, por exemplo:

```text
https://github.com/jeferson350Z/Novos-Veiculos-P2.git

https://novos-veiculos.onrender.com
```

Cole esse link no README antes de entregar ao professor.

---

## 14. Endpoints principais

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | interface web |
| GET | `/health` | verificação de saúde |
| GET | `/api/veiculos` | listar veículos |
| GET | `/api/veiculos/<id>` | consultar veículo por ID |
| POST | `/api/veiculos` | cadastrar veículo |
| GET | `/api/rede` | estrutura da rede |
| GET | `/api/rede/resumo` | resumo da rede |
| POST | `/api/financiamento/simular` | simular financiamento |
| POST | `/api/compra/finalizar` | finalizar compra |
| GET | `/api/gateways` | listar gateways |
| POST | `/api/gateway/pagar` | processar pagamento |

---

## 15. Checklist da prova

| Critério | Status |
|---|---|
| Descrição do problema e proposta da solução | Atendido |
| Clean Code | Atendido |
| SOLID | Atendido |
| Design Patterns, mínimo 4 | Atendido, há 6 padrões |
| Arquitetura Limpa | Atendido |
| Divisão em microsserviços | Atendido em `microsservicos/` e Docker Compose |
| TDD e testes unitários | Atendido, 75 testes passando |
| BDD e cenários de comportamento | Atendido, 9 cenários passando |
| Docker/Docker Compose | Atendido |
| Deploy ativo | Depende do aluno publicar no Render e colar o link |
| Justificativa técnica | Atendido neste README |

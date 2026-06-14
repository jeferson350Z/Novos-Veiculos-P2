# Como Rodar, Testar, Fazer Deploy e Entregar

## 1. Rodar localmente sem Docker

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Instalar dependências:

```bash
pip install -r requirements.txt
```

Rodar aplicação em memória:

```bash
python app.py
```

Acesse:

```text
http://localhost:5000
```

## 2. Rodar com Docker Compose e PostgreSQL

```bash
docker compose up -d --build
```

Testar:

```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/veiculos
```

No navegador:

```text
http://localhost:5000
```

## 3. Rodar testes TDD

```bash
python -m pytest tests/unit/ -v
```

## 4. Rodar testes BDD

```bash
python -m behave tests/bdd/features/ --no-capture
```

## 5. Rodar testes pelo Docker

```bash
docker compose --profile testing up --build tests
```

## 6. Subir no GitHub

```bash
git add .
git commit -m "feat: preparar prova com postgresql docker tdd bdd e render"
git push
```

## 7. Fazer deploy no Render

Use o arquivo `DEPLOY_RENDER.md`.

## 8. Checklist antes de entregar

- [ ] Código no GitHub.
- [ ] README atualizado.
- [ ] Testes unitários passando.
- [ ] Cenários BDD passando.
- [ ] Docker Compose funcionando.
- [ ] Render publicado.
- [ ] Link real do Render no README.
- [ ] Link do GitHub enviado ao professor.
- [ ] Link do sistema publicado enviado ao professor.

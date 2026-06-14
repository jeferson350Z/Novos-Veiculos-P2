# Deploy no Render — Passo a Passo

## 1. Subir o projeto para o GitHub

Dentro da pasta do projeto:

```bash
git init
git add .
git commit -m "feat: sistema novos veiculos com postgresql docker testes e deploy"
git branch -M main
git remote add origin URL_DO_SEU_REPOSITORIO
git push -u origin main
```

Se o repositório já existir, use apenas:

```bash
git add .
git commit -m "feat: adicionar postgresql e configuracao render"
git push
```

## 2. Criar o serviço no Render

1. Acesse o Render.
2. Clique em **New +**.
3. Escolha **Blueprint** se for usar `render.yaml`.
4. Conecte o repositório GitHub.
5. Confirme a criação do Web Service e do PostgreSQL.

O arquivo `render.yaml` já contém:

```yaml
startCommand: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2
```

## 3. Alternativa manual

Crie primeiro um PostgreSQL no Render.

Depois crie um Web Service com:

```text
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2
```

Adicione a variável de ambiente:

```text
DATABASE_URL=<Internal Database URL do PostgreSQL no Render>
```

## 4. Testar depois do deploy

Acesse:

```text
https://SEU-SERVICO.onrender.com/health
https://SEU-SERVICO.onrender.com/api/veiculos
```

## 5. Atualizar README antes de entregar

Substitua no README:

```text
Link do sistema publicado: COLE_AQUI_O_LINK_DO_RENDER
```

pelo link real do Render.

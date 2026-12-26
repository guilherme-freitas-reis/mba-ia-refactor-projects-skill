# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. O projeto foi refatorado pela skill para o padrão MVC. O relatório da auditoria está em [`../reports/audit-project-3.md`](../reports/audit-project-3.md).

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` apaga os dados atuais e popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo. **Rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias e não haverá administrador.

No macOS, o AirPlay costuma ocupar a porta 5000. Nesse caso, use `PORT=5001 python app.py`.

Um banco criado antes da refatoração guarda senhas em MD5, que não são mais aceitas. Rode o `seed.py` de novo ou redefina essas senhas.

## Configuração

Todas as variáveis são opcionais. Para defini-las, copie `.env.example` para `.env`.

| Variável | Padrão | Uso |
|---|---|---|
| `SECRET_KEY` | aleatória a cada início | Assina os tokens de login. Defina um valor fixo para que os tokens continuem válidos depois de reiniciar |
| `DATABASE_URL` | `sqlite:///tasks.db` | Conexão do banco |
| `DEBUG` | `false` | Modo debug do Flask |
| `HOST` | `0.0.0.0` | Endereço de escuta. Use `127.0.0.1` para aceitar só a própria máquina |
| `PORT` | `5000` | Porta |
| `CORS_ORIGINS` | `*` | Origens liberadas para navegador, separadas por vírgula. Restrinja em produção |
| `TOKEN_MAX_AGE_SECONDS` | `3600` | Validade do token |

## Autenticação

`POST /login` devolve um token assinado, que vai no cabeçalho `Authorization: Bearer <token>`. Só as operações que concedem acesso exigem o token:

| Operação | Exigência |
|---|---|
| Criar usuário com papel diferente de `user` | administrador |
| Mudar `role` em `PUT /users/<id>` | administrador |
| Reativar conta em `PUT /users/<id>` | administrador |
| Mudar `password` em `PUT /users/<id>` | o próprio usuário ou administrador |

Sem token válido a resposta é 401, e sem permissão é 403. As demais rotas seguem abertas, inclusive as exclusões.

Exemplo com o administrador criado pelo `seed.py`:

```bash
TOKEN=$(curl -s http://localhost:5000/login \
  -H 'Content-Type: application/json' \
  -d '{"email": "joao@email.com", "password": "1234"}' \
  | python -c 'import json, sys; print(json.load(sys.stdin)["token"])')

curl -X PUT http://localhost:5000/users/2 \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"role": "manager"}'
```

As senhas do `seed.py` são públicas e servem só para desenvolvimento. Troque a do administrador antes de expor a API.

## Estrutura

```
app.py              composition root: create_app() e inicialização
config/             leitura das variáveis de ambiente
database.py         instância do SQLAlchemy
models/             entidades, consultas e regras do domínio
controllers/        validação e fluxo de cada caso de uso
routes/             rotas HTTP e serialização
middlewares/        autenticação e tratamento de erros
utils/              data atual, percentual, erros de domínio e validação básica
seed.py             dados de exemplo
```

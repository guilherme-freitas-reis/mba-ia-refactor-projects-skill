# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`, já refatorada para MVC.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env
set -a; source .env; set +a
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

`python app.py` também funciona sem o `.env`. Nesse caso, as rotas administrativas recusam todas as chamadas.

## Configuração

| Variável | Padrão | Uso |
|---|---|---|
| `DATABASE_PATH` | `loja.db` | Caminho do arquivo SQLite |
| `HOST` | `0.0.0.0` | Interface de rede. Use `127.0.0.1` para aceitar só acesso local |
| `PORT` | `5000` | Porta. No macOS, o AirPlay pode ocupar a 5000 |
| `DEBUG` | `false` | Modo debug do Flask. Não ative com acesso externo |
| `AMBIENTE` | `producao` | Nome exibido em `/health` |
| `CORS_ORIGINS` | `*` | Origens permitidas, separadas por vírgula |
| `ADMIN_TOKEN` | vazio | Token das rotas administrativas (`/admin/*`) |

O token do `.env.example` é público. Troque o valor no `.env` antes de expor a aplicação.

## Usuários de exemplo

| Email | Senha | Tipo |
|---|---|---|
| `admin@loja.com` | `admin123` | admin |
| `joao@email.com` | `123456` | cliente |
| `maria@email.com` | `senha123` | cliente |

As senhas são públicas e servem só para desenvolvimento. No banco, ficam gravadas com hash.

Um `loja.db` da versão anterior é aproveitado: as senhas em texto puro são convertidas em hash no primeiro boot.

## Rotas administrativas

`POST /admin/query` e `POST /admin/reset-db` exigem o cabeçalho `X-Admin-Token`. Os exemplos usam o token do `.env.example`:

```bash
curl -X POST http://localhost:5000/admin/query \
  -H "X-Admin-Token: troque-este-token" -H "Content-Type: application/json" \
  -d '{"sql": "SELECT id, nome FROM produtos"}'

curl -X POST http://localhost:5000/admin/reset-db -H "X-Admin-Token: troque-este-token"
```

`/admin/query` aceita só `SELECT` e devolve a coluna `senha` como nula. `/admin/reset-db` apaga todos os dados.

## Estrutura

```
app.py              composition root
src/
├── config/         variáveis de ambiente
├── models/         acesso a dados e regras do domínio
├── controllers/    validação e fluxo
├── views/          rotas e serialização
└── middlewares/    conexão por requisição, erros e token administrativo
```

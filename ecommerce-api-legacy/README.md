# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`, refatorada para MVC.

## Como rodar

Requer Node.js 20.17 ou superior.

```bash
npm install
cp .env.example .env
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

O `.env.example` traz um `ADMIN_TOKEN` de exemplo, o mesmo usado em `api.http`. Ele é público: troque o valor fora do ambiente local. Sem `ADMIN_TOKEN`, o relatório financeiro recusa todas as requisições.

| Variável | Padrão | Uso |
|---|---|---|
| `PORT` | `3000` | Porta HTTP |
| `HOST` | vazio (todas as interfaces) | Endereço de escuta |
| `DATABASE_PATH` | `:memory:` | Caminho do arquivo SQLite |
| `ADMIN_TOKEN` | vazio | Credencial do relatório financeiro |
| `LOG_LEVEL` | `info` | `error`, `warn` ou `info` |

## Endpoints

| Método e rota | Credencial |
|---|---|
| `POST /api/checkout` | - |
| `GET /api/admin/financial-report` | Cabeçalho `X-Admin-Token` |
| `DELETE /api/users/:id` | - |

Sem a credencial correta, a resposta é `403`. Excluir um usuário preserva matrículas e pagamentos, sem vínculo com ele.

Exemplos de requisições estão em `api.http`.

## Estrutura

```
src/
├── app.js            composition root
├── errors.js         erros de domínio
├── config/           ambiente e logger
├── models/           acesso a dados, transações e regras
├── controllers/      validação e fluxo
├── views/            rotas e serialização
└── middlewares/      credencial do relatório e erros
```

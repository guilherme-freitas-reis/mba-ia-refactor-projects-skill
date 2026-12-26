# Playbook de refatoração

Cada padrão traz o antes e o depois. Os exemplos usam Python e JavaScript. Em outra linguagem, aplique a mesma ideia com os recursos dela.

## PB-01 Parametrizar consultas

```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "'")
```

```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
```

Filtros opcionais: monte a lista de condições com textos fixos e a lista de valores em paralelo.

```python
condicoes, valores = ["1 = 1"], []
if categoria:
    condicoes.append("categoria = ?")
    valores.append(categoria)
cursor.execute(f"SELECT * FROM produtos WHERE {' AND '.join(condicoes)}", valores)
```

Rota que executa SQL do cliente: aplique PB-09 e aceite só leitura, em conexão aberta em modo somente leitura.

## PB-02 Extrair configuração

```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.run(host="0.0.0.0", port=5000, debug=True)
```

```python
import os
import secrets


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
```

- Segredo ausente: gere um valor temporário, como acima, ou falhe no boot. Nunca use um padrão fixo.
- Valor sem uso no código: apague em vez de mover.
- Registre as variáveis em `.env.example`, sem valores reais.
- Segredo que já foi para o git deve ser trocado. Diga isso em "Remaining".

## PB-03 Dividir a God Class

```javascript
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  setupRoutes(app) {
    app.get('/courses', (req, res) => {
      this.db.all('SELECT * FROM courses', [], (err, rows) => res.json(rows));
    });
  }
}
```

```javascript
class CourseModel {
  constructor(db) { this.db = db; }
  findAll() { return this.db.all('SELECT id, title, price FROM courses'); }
}

class CourseController {
  constructor(courses) { this.courses = courses; }
  list() { return this.courses.findAll(); }
}

function courseRoutes(controller) {
  const router = express.Router();
  router.get('/courses', async (req, res) => res.json(await controller.list()));
  return router;
}
```

Separe por domínio primeiro e por camada depois. Mova um domínio de cada vez.

## PB-04 Serializar só o que é público

```python
return jsonify({"id": u["id"], "email": u["email"], "senha": u["senha"]})
```

```python
def serializar_usuario(usuario):
    return {
        "id": usuario["id"],
        "nome": usuario["nome"],
        "email": usuario["email"],
        "tipo": usuario["tipo"],
        "criado_em": usuario["criado_em"],
    }
```

Uma função por entidade, usada em todas as rotas. Em logs, registre identificadores. Nunca registre senha, token ou número de cartão.

## PB-05 Guardar senha com hash próprio para senha

```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```

```python
from werkzeug.security import check_password_hash, generate_password_hash

self.password = generate_password_hash(pwd)
valido = check_password_hash(self.password, pwd)
```

```javascript
const { randomBytes, scrypt, timingSafeEqual } = require('node:crypto');
const { promisify } = require('node:util');
const derive = promisify(scrypt);

async function hashPassword(password) {
  const salt = randomBytes(16).toString('hex');
  return `${salt}:${(await derive(password, salt, 64)).toString('hex')}`;
}

async function verifyPassword(password, stored) {
  const [salt, hash] = stored.split(':');
  return timingSafeEqual(Buffer.from(hash, 'hex'), await derive(password, salt, 64));
}
```

- Busque o usuário pelo email e compare o hash no código. Não compare senha no SQL.
- Atualize os seeds para gravar o hash das mesmas senhas de exemplo.
- Senhas já gravadas no formato antigo param de funcionar. Se o banco persiste entre versões, diga isso em "Remaining".
- Cliente não enviou senha e a API aceitava: gere uma aleatória. Nunca use uma fixa.

## PB-06 Tirar a regra do controller

```python
@app.route("/relatorios/vendas")
def relatorio():
    total = consultar_total()
    if total > 10000:
        desconto = total * 0.1
    return jsonify({"desconto": desconto})
```

```python
FAIXAS_DE_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def calcular_desconto(faturamento):
    for minimo, taxa in FAIXAS_DE_DESCONTO:
        if faturamento > minimo:
            return faturamento * taxa
    return 0
```

A regra vai para o model do domínio, ou para o service quando o projeto já tem essa camada. O controller só chama.

## PB-07 Eliminar estado global

```python
db_connection = None

def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection
```

```python
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
```

Crie tabelas e seeds uma vez, no boot. Cache ou contador global que ninguém lê deve ser apagado.

## PB-08 Injetar dependências

```javascript
class CheckoutController {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
}
```

```javascript
class CheckoutController {
  constructor({ users, courses, enrollments, gateway }) {
    Object.assign(this, { users, courses, enrollments, gateway });
  }
}

const controller = new CheckoutController({ users, courses, enrollments, gateway });
```

A montagem acontece só no entry point.

## PB-09 Proteger rota administrativa

```python
@app.route("/admin/reset-db", methods=["POST"])
def reset_database():
    ...
```

```python
import hmac
from functools import wraps

from flask import current_app, request


def exigir_admin(handler):
    @wraps(handler)
    def protegido(*args, **kwargs):
        esperado = current_app.config["ADMIN_TOKEN"]
        recebido = request.headers.get("X-Admin-Token", "")
        if not esperado or not hmac.compare_digest(recebido.encode(), esperado.encode()):
            raise AcessoNegado("Acesso negado")
        return handler(*args, **kwargs)
    return protegido
```

- Aplique só nos casos previstos em "Contrato da API", no `SKILL.md`. Exclusão comum de registro do domínio não entra.
- A rota continua existindo. Sem token configurado, ela recusa todos.
- O `.env.example` traz um token de exemplo, o mesmo usado nos exemplos de requisição, com o aviso de troca no README.
- Valide com e sem o token.
- Registre a mudança em "Contract changes" e no README do projeto.

## PB-10 Tornar a escrita atômica

```python
cursor.execute("INSERT INTO pedidos ...")
cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?", (qtd, pid))
db.commit()
```

```python
with db:
    pedido_id = db.execute("INSERT INTO pedidos (usuario_id, total) VALUES (?, ?)", (uid, total)).lastrowid
    alteradas = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?", (qtd, pid, qtd)
    ).rowcount
    if alteradas == 0:
        raise EstoqueInsuficiente(pid)
```

- A condição no `UPDATE` impede estoque negativo com pedidos simultâneos.
- Em exclusões, trate os dependentes na mesma transação. Registros financeiros devem ser preservados: anonimize ou desvincule em vez de apagar.
- Com uma única conexão compartilhada, garanta que duas requisições não misturem transações.

## PB-11 Eliminar N+1

```python
for pedido in pedidos:
    itens = db.execute("SELECT * FROM itens_pedido WHERE pedido_id = ?", (pedido["id"],))
```

```python
linhas = db.execute("""
    SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario, p.nome
    FROM itens_pedido i LEFT JOIN produtos p ON p.id = i.produto_id
""")
itens_por_pedido = defaultdict(list)
for linha in linhas:
    itens_por_pedido[linha["pedido_id"]].append(linha)
```

Com ORM, carregue a relação junto (`joinedload`, `include`, `with`) e conte com `GROUP BY`. Use `LEFT JOIN` quando o código original aceitava relação ausente.

## PB-12 Centralizar a validação

```python
if "nome" not in dados:
    return jsonify({"erro": "Nome é obrigatório"}), 400
```

```python
def validar_produto(dados):
    if not dados:
        raise ErroDeValidacao("Dados inválidos")
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if campo not in dados:
            raise ErroDeValidacao(f"{rotulo} é obrigatório")
```

Preserve as mensagens, os status e a **ordem** das checagens, porque os clientes dependem deles. Campo que antes causava erro 500 passa a devolver 400.

## PB-13 Centralizar erros e logs

```python
except Exception as e:
    print("ERRO: " + str(e))
    return jsonify({"erro": str(e)}), 500
```

```python
logger = logging.getLogger(__name__)


def registrar_tratamento_de_erros(app):
    @app.errorhandler(ErroDeDominio)
    def erro_de_dominio(erro):
        return jsonify({"erro": erro.mensagem}), erro.status

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        if isinstance(erro, HTTPException):
            return erro
        logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno"}), 500
```

```javascript
function errorHandler(err, req, res, next) {
  if (err instanceof DomainError) return res.status(err.status).send(err.message);
  console.error(err);
  return res.status(500).send('Erro interno');
}
```

No Express 4, um handler `async` precisa repassar a rejeição para `next`. Use o logger da linguagem ou o que o projeto já tem.

## PB-14 Trocar API deprecated

```python
created_at = db.Column(db.DateTime, default=datetime.utcnow)
usuario = User.query.get(user_id)
```

```python
def agora_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)


created_at = db.Column(db.DateTime, default=agora_utc)
usuario = db.session.get(User, user_id)
```

Uma coluna sem fuso devolve data sem fuso. Remova o `tzinfo`, como acima, para não quebrar comparações nem o formato da resposta. Ao final, execute com avisos ligados e confirme que nenhum veio do projeto.

## PB-15 Nomear valores e variáveis

```javascript
let cc = req.body.card;
let status = cc.startsWith("4") ? "PAID" : "DENIED";
```

```javascript
const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });
const APPROVED_CARD_PREFIX = '4';

const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
```

Mude só os nomes internos. Os nomes de campos da API fazem parte do contrato.

## PB-16 Substituir callbacks aninhados

```javascript
db.get('SELECT ...', [id], (err, course) => {
  db.run('INSERT ...', [course.id], function (err) {
    res.json({ id: this.lastID });
  });
});
```

```javascript
function wrap(db) {
  return {
    get: (sql, params = []) => new Promise((resolve, reject) =>
      db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)))),
    run: (sql, params = []) => new Promise((resolve, reject) =>
      db.run(sql, params, function (err) {
        if (err) reject(err);
        else resolve({ lastID: this.lastID, changes: this.changes });
      })),
  };
}

const course = await db.get('SELECT ...', [id]);
const { lastID } = await db.run('INSERT ...', [course.id]);
```

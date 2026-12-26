# Análise de projeto

Heurísticas para descobrir a stack e a arquitetura sem depender da linguagem.

## 1. Linguagem e gerenciador

Procure o manifesto na raiz. Ele vale mais que a extensão dos arquivos.

| Manifesto | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py` | Python |
| `package.json` | JavaScript, ou TypeScript se houver `tsconfig.json` |
| `go.mod` | Go |
| `pom.xml`, `build.gradle`, `build.gradle.kts` | Java ou Kotlin |
| `composer.json` | PHP |
| `Gemfile` | Ruby |
| `*.csproj`, `*.sln` | C# |
| `Cargo.toml` | Rust |

Sem manifesto, use a extensão predominante e diga que a linguagem foi inferida.

## 2. Framework

Confirme em dois lugares: dependência declarada e uso no código. Dependência declarada e nunca importada é um achado, não o framework.

| Sinal no código | Framework |
|---|---|
| `Flask(__name__)`, `Blueprint(` | Flask |
| `FastAPI(`, `APIRouter(` | FastAPI |
| `urlpatterns`, `INSTALLED_APPS` | Django |
| `express()`, `express.Router()` | Express |
| `@Controller(`, `NestFactory` | NestJS |
| `gin.Default(`, `http.HandleFunc(` | Gin, net/http |
| `@RestController`, `@SpringBootApplication` | Spring Boot |
| `Route::get(`, `artisan` | Laravel |
| `Rails.application.routes` | Rails |

Registre a versão declarada. Ela define quais APIs são deprecated.

## 3. Banco de dados

- **Driver ou ORM:** `sqlite3`, `psycopg`, `mysql`, `mongoose`, `sequelize`, `prisma`, `SQLAlchemy`, `typeorm`, `gorm`, `Hibernate`, `Eloquent`.
- **Tabelas:** `CREATE TABLE`, `__tablename__`, `@Entity`, `Schema(`, migrations, `schema.prisma`.
- **Forma de acesso:** SQL literal, query builder ou ORM.
- **Ciclo da conexão:** global, por requisição ou pool.

## 4. Endpoints

Liste método e rota de cada um: decoradores, `add_url_rule`, `app.get`, `router.post`, anotações, arquivos de rotas. Some prefixos de blueprint ou router. A lista será usada para validar a fase 3, então precisa estar completa.

## 5. Arquitetura atual

| Classificação | Sinal |
|---|---|
| Monolítica sem camadas | Rota, regra e SQL no mesmo arquivo ou na mesma classe |
| Camadas só no nome | Arquivos `models` e `controllers` existem, mas um faz o trabalho do outro |
| Parcialmente organizada | Existem pastas por camada, e as rotas ainda contêm regra e acesso a dados |
| MVC | Cada camada faz só o próprio papel, e as dependências apontam em um sentido |

Pastas com nome de camada não provam separação. Abra os arquivos e veja o que eles fazem.

## 6. Domínio

Deduza das tabelas, das rotas e dos textos de resposta. Escreva o tipo do sistema e as entidades, por exemplo: "E-commerce API (produtos, pedidos, usuários)".

## 7. Contagem

Conte os arquivos de código com um comando, sem estimar. Exclua dependências, ambientes virtuais, arquivos de lock, build e a própria pasta da skill.

## 8. Execução

Descubra o comando no README, nos scripts do manifesto ou no bloco de entrada. Anote porta, seeds e passos anteriores ao boot.

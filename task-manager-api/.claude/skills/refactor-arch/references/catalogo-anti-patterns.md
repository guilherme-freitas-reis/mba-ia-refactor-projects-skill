# Catálogo de anti-patterns

Percorra todos os itens. Os sinais são pontos de partida: confirme no código antes de registrar.

## Severidades

| Severidade | Critério |
|---|---|
| CRITICAL | Falha grave de segurança ou arquitetura: expõe dados sensíveis, permite injeção ou ignora por completo a separação de responsabilidades |
| HIGH | Violação forte de MVC ou SOLID que dificulta muito a manutenção e os testes |
| MEDIUM | Padronização, duplicação, validação ausente ou gargalo moderado de desempenho |
| LOW | Legibilidade, nomes, valores soltos e código morto |

A severidade de cada item é o padrão. Suba ou desça um nível quando o impacto real no projeto justificar, e explique no campo Impact.

## CRITICAL

### AP-01 Injeção
- **Sinais:** SQL, comando de shell ou caminho montado por concatenação, interpolação ou `format` com valor externo. Rota que executa SQL recebido do cliente. `eval`, `exec`, `os.system`, `child_process.exec` com entrada do usuário.
- **Confirme:** o valor chega de requisição, arquivo ou outro sistema, sem parametrização.
- **Não registre:** concatenação só de constantes, ou parâmetros com `?`, `%s` ou `:nome` passados ao driver.
- **Correção:** PB-01

### AP-02 Segredo no código
- **Sinais:** `password`, `secret`, `token`, `api_key`, `pass`, `key` recebendo literal. Prefixos `pk_live_`, `sk_`, `AKIA`. URL com usuário e senha.
- **Não registre:** nome de variável de ambiente, valor vazio ou exemplo em `.env.example`.
- **Correção:** PB-02

### AP-03 God Class ou God File
- **Sinais:** um arquivo ou classe reúne dois ou mais destes papéis: rotas, SQL, regra de negócio, validação, integração externa. Também um único arquivo com vários domínios sem relação.
- **Confirme:** liste os papéis encontrados. Tamanho sozinho não basta.
- **Correção:** PB-03

### AP-04 Exposição de dado sensível
- **Sinais:** senha, hash, segredo, token ou cartão em resposta, log ou mensagem de erro. Serialização da linha inteira do banco. Rota de saúde que devolve configuração.
- **Correção:** PB-04

### AP-05 Senha sem hash adequado
- **Sinais:** senha gravada ou comparada em texto puro. `md5`, `sha1` ou `sha256` simples para senha. Algoritmo próprio. Senha padrão atribuída quando o cliente não envia nenhuma.
- **Correção:** PB-05

## HIGH

### AP-06 Regra de negócio fora do lugar
- **Sinais:** cálculo, decisão de estado, regra de preço ou de estoque dentro de rota ou controller. Handler longo, com várias consultas e condicionais.
- **Correção:** PB-06

### AP-07 Estado global mutável
- **Sinais:** `global`, variável de módulo reatribuída, cache em objeto global sem limite, conexão única compartilhada entre threads, contador exportado.
- **Não registre:** constantes e objetos imutáveis.
- **Correção:** PB-07

### AP-08 Acoplamento forte
- **Sinais:** classe que instancia o próprio banco ou serviço externo. Camada de cima acessando detalhe da de baixo. Dependência que não pode ser trocada em teste.
- **Correção:** PB-08

### AP-09 Operação sensível sem proteção
- **Sinais:** rota administrativa, destrutiva ou financeira sem autenticação. Token previsível ou falso. Papel definido pelo próprio cliente no cadastro.
- **Severidade:** CRITICAL quando permite apagar dados ou assumir o sistema.
- **Correção:** PB-09

### AP-10 Escrita sem atomicidade
- **Sinais:** várias escritas relacionadas sem transação ou rollback. Exclusão que deixa registros órfãos. Leitura e gravação de saldo ou estoque sem controle de concorrência.
- **Correção:** PB-10

## MEDIUM

### AP-11 Consulta N+1
- **Sinais:** consulta dentro de laço ou de callback por item. Acesso a relação lazy dentro de laço. Várias contagens que caberiam em um `GROUP BY`.
- **Correção:** PB-11

### AP-12 Validação ausente ou inconsistente
- **Sinais:** campo usado sem checar presença ou tipo. Conversão que pode lançar erro sem tratamento. Criação e atualização com regras diferentes. `get_json()` ou `req.body` usado sem verificar nulo.
- **Correção:** PB-12

### AP-13 Duplicação
- **Sinais:** o mesmo bloco de serialização, validação ou cálculo em dois ou mais lugares. Função utilitária existente e ignorada.
- **Correção:** PB-04 ou PB-12

### AP-14 Tratamento de erro espalhado ou inseguro
- **Sinais:** `try/catch` repetido em todo handler. `except:` sem tipo. Erro ignorado em callback. Mensagem da exceção devolvida ao cliente.
- **Correção:** PB-13

### AP-15 API deprecated
- Veja a seção "APIs deprecated".
- **Correção:** PB-14

### AP-16 Configuração insegura
- **Sinais:** modo debug fixo, escuta em `0.0.0.0` com debug, CORS aberto a qualquer origem, porta e caminho do banco fixos.
- **Correção:** PB-02

### AP-21 Fluxo assíncrono aninhado
- **Sinais:** callbacks dentro de callbacks em três ou mais níveis, contadores manuais para saber quando tudo terminou, `self = this`, erro de callback ignorado.
- **Correção:** PB-16

## LOW

### AP-17 Valores soltos
- **Sinais:** números e textos com significado de negócio no meio do código: faixas, limites, listas de status.
- **Correção:** PB-15

### AP-18 Nomes ruins
- **Sinais:** variáveis de uma letra fora de laços curtos, abreviações, nomes que ocultam embutidos da linguagem, como `id`.
- **Correção:** PB-15

### AP-19 Saída no console como log
- **Sinais:** `print`, `console.log`, `echo` em código de produção.
- **Correção:** PB-13

### AP-20 Código morto
- **Sinais:** import, função, dependência ou constante sem uso.
- **Confirme:** busque o nome no projeto inteiro.
- **Correção:** apagar

## APIs deprecated

Use três fontes, nesta ordem:

1. **Avisos reais.** Execute o projeto com avisos ligados: `python -W default`, `node --trace-deprecation`, a saída de instalação do gerenciador ou o equivalente da linguagem.
2. **Tabela abaixo**, comparada com a versão declarada.
3. **Documentação oficial** da versão em uso, quando houver dúvida. Não registre de memória algo que você não confirmou.

| Stack | Obsoleto | Substituto |
|---|---|---|
| Python 3.12+ | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` |
| SQLAlchemy 2 | `Query.get()` | `Session.get(Modelo, id)` |
| Flask-SQLAlchemy 3 | `Modelo.query` (interface legada) | `db.session.execute(db.select(Modelo))` |
| Flask 2.3+ | `before_first_request`, `FLASK_ENV` | Código na criação da app, `FLASK_DEBUG` |
| Pydantic 2 | `.dict()`, `@validator` | `.model_dump()`, `@field_validator` |
| Node | `new Buffer()`, `url.parse()` | `Buffer.from()`, `new URL()` |
| Node | `crypto.createCipher()` | `crypto.createCipheriv()` |
| Express 4+ | `res.send(status)`, `req.param()`, `app.del()` | `res.sendStatus()`, `req.params`, `app.delete()` |
| Java 9+ | `new Integer()`, `Thread.stop()` | `Integer.valueOf()`, interrupção cooperativa |
| PHP 8 | `utf8_encode()`, `strftime()` | `mb_convert_encoding()`, `IntlDateFormatter` |
| Go | `ioutil.ReadFile`, `ioutil.ReadAll` | `os.ReadFile`, `io.ReadAll` |

Se a stack não usa nenhuma API obsoleta, escreva isso no relatório, depois do Summary, em uma linha: `Deprecated APIs: none found (<como foi verificado>)`.

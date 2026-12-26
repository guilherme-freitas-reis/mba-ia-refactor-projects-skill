# Skill `refactor-arch`: auditoria e refatoração para MVC

Skill do Claude Code que analisa um projeto de backend, audita a arquitetura e refatora para MVC, em qualquer linguagem. Foi executada em três projetos legados com stacks e níveis de organização diferentes.

Solução do desafio [mba-ia-refactor-projects-skill](https://github.com/devfullcycle/mba-ia-refactor-projects-skill), do MBA em Engenharia de Software com IA da Full Cycle.

| Projeto | Stack | Achados | Relatório |
|---|---|---|---|
| `code-smells-project` | Python/Flask | 20 | [audit-project-1.md](reports/audit-project-1.md) |
| `ecommerce-api-legacy` | Node.js/Express | 19 | [audit-project-2.md](reports/audit-project-2.md) |
| `task-manager-api` | Python/Flask | 18 | [audit-project-3.md](reports/audit-project-3.md) |

- [Análise Manual](#análise-manual)
- [Construção da Skill](#construção-da-skill)
- [Resultados](#resultados)
- [Como Executar](#como-executar)

## Análise Manual

Feita com a leitura integral do código e com chamadas às APIs originais, com apoio do Claude Code, antes de executar a skill. Os caminhos e linhas são os do código original, no commit `6d1ce62`.

### Projeto 1: code-smells-project (Python/Flask, e-commerce)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | SQL montado por concatenação em quase todas as consultas | `models.py:28`, `47-50`, `57-61`, `109-111`, `289-297` | `POST /login` com o email `admin@loja.com' --` entra como administrador sem senha. Um apóstrofo na descrição de um produto causa erro 500 |
| CRITICAL | Rotas administrativas abertas | `app.py:47-57`, `app.py:59-78` | Qualquer pessoa apaga o banco ou executa SQL livre com uma chamada |
| CRITICAL | Senha em texto puro, gravada e devolvida pela API | `models.py:83`, `99`, `126-129`, `database.py:75-83` | `GET /usuarios` entrega a senha de todos |
| CRITICAL | Segredo no código e na resposta de saúde | `app.py:7`, `controllers.py:289` | `GET /health` publica a chave que deveria proteger a aplicação |
| HIGH | Conexão única em variável global, compartilhada entre threads | `database.py:4`, `7-10` | Pedidos simultâneos dividem a mesma transação |
| HIGH | Regra de desconto e de estoque misturada ao acesso a dados | `models.py:133-169`, `256-262` | Não dá para testar a regra sem banco |
| MEDIUM | N+1 na listagem de pedidos | `models.py:187-193`, `219-225` | Cada item gera uma consulta a mais |
| MEDIUM | Validação diferente entre criar e atualizar produto | `controllers.py:43-54`, `87-90` | A atualização aceita nome vazio e categoria inexistente |
| MEDIUM | Serialização e montagem de pedidos duplicadas | `models.py:12-21`, `31-40`, `304-313`, `171-233` | Um campo novo exige mudança em vários pontos |
| LOW | Faixas de desconto e listas de status soltas | `models.py:257-262`, `controllers.py:52`, `242` | O significado dos números não está em lugar nenhum |
| LOW | `print` no lugar de log | `controllers.py:8`, `57`, `208-210`, `app.py:56` | Sem nível, sem formato e sem controle |

### Projeto 2: ecommerce-api-legacy (Node.js/Express, LMS com checkout)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | Número completo do cartão e chave do gateway no log | `src/AppManager.js:45` | Dado de pagamento exposto a quem lê os logs |
| CRITICAL | Credenciais de produção no código | `src/utils.js:2-5` | Senha do banco e chave `pk_live_` no repositório |
| CRITICAL | `AppManager` concentra conexão, schema, rotas, regra e pagamento | `src/AppManager.js:4-139` | Nada pode ser testado ou trocado isoladamente |
| CRITICAL | Hash de senha caseiro e senha padrão | `src/utils.js:17-23`, `src/AppManager.js:68` | Só os dois primeiros caracteres do base64 influenciam o resultado. Quem não envia senha recebe `123456` |
| HIGH | Checkout grava em quatro tabelas sem transação | `src/AppManager.js:50-63` | Uma falha no meio deixa matrícula sem pagamento |
| HIGH | Relatório financeiro e exclusão de usuário sem autenticação | `src/AppManager.js:80`, `131` | Receita e nomes de alunos públicos, e qualquer um apaga usuários |
| MEDIUM | Exclusão de usuário deixa registros órfãos | `src/AppManager.js:131-137` | A própria resposta admite que os dados "ficaram sujos" |
| MEDIUM | N+1 no relatório, com contadores manuais | `src/AppManager.js:89-127` | Uma consulta por matrícula, outra por usuário e outra por pagamento. Erros nesses callbacks são ignorados |
| LOW | Nomes sem significado | `src/AppManager.js:29-33` | `u`, `e`, `p`, `cid` e `cc` obrigam a adivinhar |
| LOW | Cache global que ninguém lê e contador sem uso | `src/utils.js:9-10`, `12-15` | Cresce a cada checkout e nunca é consultado |

### Projeto 3: task-manager-api (Python/Flask, gestão de tarefas)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | Senha com MD5 e hash devolvido pela API | `models/user.py:21`, `27-32` | `GET /users/1` e `POST /login` entregam um hash fácil de reverter |
| CRITICAL | Token de login falso e previsível | `routes/user_routes.py:210` | `fake-jwt-token-` seguido do id pode ser adivinhado |
| CRITICAL | Segredo da aplicação e senha de email no código | `app.py:13`, `services/notification_service.py:9-10` | Credenciais no repositório |
| HIGH | Regra, consulta e serialização dentro das rotas | `routes/report_routes.py:12-101`, `routes/task_routes.py:11-63` | As pastas sugerem camadas, mas a lógica está toda na rota |
| HIGH | Usuário escolhe o próprio papel no cadastro | `routes/user_routes.py:52`, `71-78` | Qualquer pessoa se cadastra como `admin` |
| MEDIUM | N+1 em tarefas, categorias e relatório | `routes/task_routes.py:42`, `51`, `routes/report_routes.py:56`, `163` | O número de consultas cresce com os registros |
| MEDIUM | Cálculo de atraso repetido, com o método pronto ignorado | `routes/task_routes.py:30-39`, `71-80`, `283-287`, `routes/report_routes.py:33-43`, `132-135`, `routes/user_routes.py:171-180` | `Task.is_overdue` já existe em `models/task.py:50` e ninguém usa |
| MEDIUM | APIs obsoletas | `datetime.utcnow()` em `models/task.py:15-16`, `Query.get()` em `routes/task_routes.py:67` | O Python 3.12+ emite aviso de remoção futura |
| MEDIUM | `except:` sem tipo | `routes/task_routes.py:62`, `137`, `236`, `routes/user_routes.py:130`, `149` | Esconde a causa e captura até interrupção do processo |
| LOW | Imports sem uso | `routes/task_routes.py:7`, `utils/helpers.py:3-7`, `app.py:7` | Ruído na leitura |
| LOW | Funções e constantes prontas que ninguém usa | `utils/helpers.py:9-116` | As rotas repetem à mão o que o módulo oferece |


## Construção da Skill

### Estrutura

```
.claude/skills/refactor-arch/
├── SKILL.md                         fases, pausa, validação e contrato da API
└── references/
    ├── analise-de-projeto.md        como descobrir linguagem, framework, banco e arquitetura
    ├── catalogo-anti-patterns.md    21 anti-patterns com sinais, exceções e severidade
    ├── template-relatorio.md        formato do relatório
    ├── guia-mvc.md                  papel de cada camada e sentido das dependências
    └── playbook-refatoracao.md      16 transformações com código antes e depois
```

### Decisões de design

| Decisão | Motivo |
|---|---|
| O `SKILL.md` tem só o processo. O conhecimento fica nas referências | Cada fase carrega apenas o que usa. Mudar um critério não mexe no fluxo |
| As fases 1 e 2 são somente leitura | A auditoria pode rodar em qualquer projeto sem risco |
| A fase 2 encerra a resposta depois da pergunta | Se a skill continuasse no mesmo turno, a confirmação seria só aparência |
| A skill grava as respostas da API antes de editar | "Os endpoints continuam funcionando" vira uma comparação, não uma opinião |
| O contrato da API é uma regra explícita | Refatorar não autoriza quebrar clientes. Só três tipos de mudança são aceitos, e todos são listados |
| O resultado final tem a seção "Remaining" | O que não foi corrigido aparece com o motivo |

### Anti-patterns do catálogo

| Severidade | Itens |
|---|---|
| CRITICAL | Injeção, segredo no código, God Class ou God File, exposição de dado sensível, senha sem hash adequado |
| HIGH | Regra de negócio fora do lugar, estado global mutável, acoplamento forte, operação sensível sem proteção, escrita sem atomicidade |
| MEDIUM | Consulta N+1, validação ausente ou inconsistente, duplicação, tratamento de erro espalhado, API deprecated, configuração insegura, fluxo assíncrono aninhado |
| LOW | Valores soltos, nomes ruins, saída no console como log, código morto |

A escolha partiu da análise manual: todo problema encontrado nela precisava de um item no catálogo. A severidade segue a escala do enunciado. A detecção de APIs deprecated tem uma seção própria, com uma tabela de API obsoleta e substituta. Ela também manda executar o projeto e ler os avisos, porque nenhuma tabela fica completa.

### Como a skill é agnóstica de tecnologia

- **Sinais descrevem o problema, não a sintaxe.** "Consulta dentro de um laço" vale para Python, Node ou Java. Os exemplos de código usam as duas linguagens dos projetos.
- **A stack é descoberta pelo manifesto.** A tabela cobre Python, JavaScript, Go, Java, PHP, Ruby, C# e Rust, e há um caminho para quando não existe manifesto.
- **A estrutura alvo se adapta.** Um projeto sem camadas recebe a árvore completa. Um projeto com camadas parciais mantém as pastas que já tem.
- **A mesma cópia roda nos três projetos.** Os arquivos da skill são idênticos, sem ajuste por projeto.

A execução comprova Python/Flask e Node.js/Express. As demais linguagens têm heurísticas, mas não foram testadas.

### Desafios e soluções

A skill passou por três iterações.

| Iteração | O que aconteceu | Correção |
|---|---|---|
| 1 | A refatoração passou do ponto. Exclusões comuns passaram a exigir token, o CORS veio fechado, o host mudou e os usuários de exemplo perderam a senha conhecida. A regra de contrato era vaga | A regra passou a listar as três mudanças aceitas, e incluiu seed, host, CORS e README no contrato |
| 2 | No projeto 1, `GET /relatorios/vendas` passou a exigir token, embora a API não a trate como administrativa | A exigência de credencial ficou limitada às rotas que a própria API identifica como administrativas e às operações que concedem acesso |
| 3 | Só o projeto 1 foi reexecutado. A rota voltou a ser pública | Nenhuma |

Outro desafio foi a contagem de linhas. Modelos erram número de linha com facilidade, então a skill relê cada trecho citado antes de fechar o relatório. Uma conferência por script nos três relatórios verificou 358 locais citados, todos existentes no código original.

## Resultados

### Achados por severidade

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|
| code-smells-project | 6 | 5 | 5 | 4 | 20 |
| ecommerce-api-legacy | 5 | 5 | 5 | 4 | 19 |
| task-manager-api | 4 | 3 | 7 | 4 | 18 |
| **Total** | **15** | **13** | **17** | **12** | **57** |

A skill encontrou todos os problemas da análise manual.

Os relatórios são a saída da fase 2. O único ajuste foi de quebra de linha, para a leitura no GitHub.

### Antes e depois

**code-smells-project**

```
antes                     depois
├── app.py                ├── app.py                  composition root
├── controllers.py        ├── .env.example
├── database.py           └── src/
└── models.py                 ├── config/             variáveis de ambiente
                              ├── models/             banco, produto, usuario, pedido, sistema
                              ├── controllers/        produto, usuario, pedido, sistema, validacao
                              ├── views/              rotas por domínio
                              └── middlewares/        conexao, erros, autenticacao
```

**ecommerce-api-legacy**

```
antes                     depois
└── src/                  ├── .env.example
    ├── app.js            └── src/
    ├── AppManager.js         ├── app.js              composition root
    └── utils.js              ├── errors.js
                              ├── config/             ambiente e logger
                              ├── models/             Database, schema, password e um model por entidade
                              ├── controllers/        Checkout, Report, User
                              ├── views/              rotas por domínio
                              └── middlewares/        adminAuth, errorHandler
```

**task-manager-api**

```
antes                     depois
├── app.py                ├── app.py                  composition root
├── database.py           ├── database.py
├── seed.py               ├── seed.py
├── models/               ├── .env.example
├── routes/               ├── config/                 novo
├── services/             ├── models/                 dados e regras
└── utils/                ├── controllers/            novo
                          ├── routes/                 só roteamento e serialização
                          ├── middlewares/            novo: auth, error_handler
                          └── utils/                  clock, errors, numbers, validation
```

`services/` e `utils/helpers.py` saíram por não terem uso.

### Comparação com a API original

Além da validação feita pela skill, um script à parte gravou 124 respostas das APIs originais e repetiu as mesmas chamadas nas refatoradas, em instalações limpas.

| Projeto | Respostas idênticas | Erros 5xx depois |
|---|---|---|
| code-smells-project | 42 de 50 | 0 |
| ecommerce-api-legacy | 9 de 11 | 0 |
| task-manager-api | 56 de 63 | 0 |

As 17 diferenças vêm das correções abaixo:

- **Projeto 1:** a senha saiu das respostas de usuário, e a chave saiu de `/health`. A injeção no login passou de 200 para 401. O apóstrofo na descrição de um produto passou de 500 para 201, o que também mudou os ids e a contagem seguintes.
- **Projeto 2:** a mensagem de exclusão deixou de dizer que os dados "ficaram sujos", porque o problema foi resolvido.
- **Projeto 3:** o hash da senha saiu das respostas. O token falso virou um token assinado. Criar usuário com papel elevado passou a exigir administrador.

Todas as mudanças de contrato, inclusive em casos que essa comparação não cobre:

| Projeto | Mudança |
|---|---|
| 1 | `/admin/reset-db` e `/admin/query` exigem o cabeçalho `X-Admin-Token`. A segunda aceita só `SELECT` |
| 1 | `PUT /produtos/<id>` aplica as mesmas regras de nome e categoria da criação |
| 1 | Pedido com quantidade zero, negativa ou com soma acima do estoque é recusado |
| 1 | Mudar o status de um pedido inexistente devolve 404 |
| 2 | `/api/admin/financial-report` exige `X-Admin-Token` |
| 2 | `card` ou `pwd` com tipo inválido devolve 400. Antes, um cartão numérico derrubava o servidor |
| 2 | Pagamento recusado não cadastra mais o usuário |
| 3 | Conceder papel, reativar conta e trocar senha exigem credencial |
| 3 | Cor de categoria fora do formato `#RRGGBB` devolve 400 |
| Todos | Dado de tipo inválido devolve 400 no lugar de 500, e o erro interno não expõe detalhes |

### Checklist de validação

| Fase 1: Análise | P1 | P2 | P3 |
|---|---|---|---|
| Linguagem detectada corretamente | [x] Python | [x] JavaScript | [x] Python |
| Framework detectado corretamente | [x] Flask 3.1.1 | [x] Express 4 | [x] Flask 3.0.0 |
| Domínio descrito corretamente | [x] E-commerce | [x] LMS com checkout | [x] Tarefas |
| Número de arquivos condiz com a realidade | [x] 4 | [x] 3 | [x] 15 |

| Fase 2: Auditoria | P1 | P2 | P3 |
|---|---|---|---|
| Relatório segue o template | [x] | [x] | [x] |
| Cada achado tem arquivo e linhas exatos | [x] | [x] | [x] |
| Achados ordenados de CRITICAL a LOW | [x] | [x] | [x] |
| Mínimo de 5 achados | [x] 20 | [x] 19 | [x] 18 |
| Detecção de APIs deprecated | [x] nenhuma | [x] dependências | [x] `utcnow()` e `Query.get()` |
| Pausa e confirmação antes da fase 3 | [x] | [x] | [x] |

| Fase 3: Refatoração | P1 | P2 | P3 |
|---|---|---|---|
| Estrutura segue o padrão MVC | [x] | [x] | [x] |
| Configuração em módulo próprio, sem segredo no código | [x] | [x] | [x] |
| Models abstraem os dados | [x] | [x] | [x] |
| Views ou routes separadas | [x] `views/` | [x] `views/` | [x] `routes/` |
| Controllers concentram o fluxo | [x] | [x] | [x] |
| Tratamento de erro centralizado | [x] | [x] | [x] |
| Entry point claro | [x] `app.py` | [x] `src/app.js` | [x] `app.py` |
| Aplicação inicia sem erros | [x] | [x] | [x] |
| Endpoints originais respondem corretamente | [x] | [x] | [x] |

As senhas dos usuários de exemplo continuam no seed, por contrato. São públicas e servem só para desenvolvimento.

### Aplicações rodando depois da refatoração

Portas alternativas, porque o AirPlay ocupa a 5000 no macOS.

**code-smells-project**

```
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:3401

GET /health
{"ambiente":"producao","counts":{"pedidos":0,"produtos":10,"usuarios":3},"database":"connected","status":"ok","versao":"1.0.0"} [200]

POST /login {"email":"admin@loja.com","senha":"admin123"}
{"dados":{"email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},"mensagem":"Login OK","sucesso":true} [200]

POST /login {"email":"admin@loja.com' --","senha":"x"}
{"erro":"Email ou senha inválidos","sucesso":false} [401]

POST /admin/reset-db, sem token
{"erro":"Acesso negado"} [403]
```

**ecommerce-api-legacy**

```
> node src/app.js
2026-12-26T05:43:28.334Z [INFO] Frankenstein LMS rodando na porta 3402...

POST /api/checkout {"usr":"Ana","eml":"ana@x.com","pwd":"s3nha","c_id":1,"card":"4111111111111111"}
{"msg":"Sucesso","enrollment_id":2} [200]

GET /api/admin/financial-report, sem token
Acesso negado [403]

GET /api/admin/financial-report, com X-Admin-Token
[{"course":"Clean Architecture","revenue":1994,"students":[{"student":"Leonan","paid":997},{"student":"Ana","paid":997}]},{"course":"Docker","revenue":0,"students":[]}] [200]
```

**task-manager-api**

```
Seed concluído com sucesso!
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:3403

GET /health
{"status":"ok","timestamp":"2026-12-26 02:43:29.807706"} [200]

GET /tasks/stats
{"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10} [200]

POST /users {"name":"Eva","email":"eva@x.com","password":"1234","role":"admin"}, sem token
{"error":"Autenticação necessária"} [401]
```

### Comportamento em stacks diferentes

- **Python sem camadas (P1):** foi o caso com maior mudança de estrutura. A injeção de SQL aparecia em quase todas as consultas.
- **Node.js (P2):** o problema central era o fluxo de callbacks. A skill trocou por `async/await`, colocou o checkout em uma transação e atualizou o `sqlite3` da versão 5 para a 6, que exige Node 20.17 ou superior.
- **Python com camadas parciais (P3):** a skill manteve `models/` e `routes/` e criou só o que faltava. Foi onde apareceram mais APIs deprecated no código. As consultas de `GET /tasks` caíram de 17 para 1, segundo a medição da skill.

### O que ficou de fora

A skill não declara "zero anti-patterns". Estes pontos continuam, com motivo registrado:

- As rotas de negócio seguem sem autenticação nos três projetos, inclusive as exclusões e o relatório de vendas do projeto 1. Exigir login quebraria os clientes atuais.
- O CORS aberto e a escuta em `0.0.0.0` continuam como padrão nos dois projetos Flask, mas agora são configuráveis.
- Os segredos antigos continuam no histórico do git. Em um projeto real, precisariam ser trocados.
- No projeto 2, o `npm audit` ainda aponta 2 vulnerabilidades em dependências indiretas. Eram 15.
- No projeto 3, senhas em MD5 de um banco antigo deixam de funcionar. É preciso rodar o seed ou redefini-las.

## Como Executar

### Pré-requisitos

- [Claude Code](https://code.claude.com/docs) instalado e autenticado
- Python 3.9 ou superior
- Node.js 20.17 ou superior
- Git e curl

### 1. Executar a skill

A branch `main` já contém os projetos refatorados. Para ver a skill em ação, use o código original em uma pasta separada:

```bash
git worktree add ../desafio-original 6d1ce62
for p in code-smells-project ecommerce-api-legacy task-manager-api; do
  cp -R $p/.claude ../desafio-original/$p/
done
```

Ordem sugerida: projeto 1, projeto 2 e projeto 3. Cada execução é independente.

```bash
cd ../desafio-original/code-smells-project
claude "/refactor-arch ../reports/audit-project-1.md"

cd ../ecommerce-api-legacy
claude "/refactor-arch ../reports/audit-project-2.md"

cd ../task-manager-api
claude "/refactor-arch ../reports/audit-project-3.md"
```

A skill imprime a análise e o relatório, e para em `Proceed with refactoring (Phase 3)? [y/n]`. Responda `y` para refatorar. O caminho do relatório é opcional.

O resultado pode variar entre execuções, porque a skill é conduzida por um modelo.

### 2. Rodar os projetos refatorados

Cada bloco parte da raiz do repositório e ocupa um terminal.

```bash
cd code-smells-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
set -a; source .env; set +a
PORT=5001 python app.py
```

```bash
cd ecommerce-api-legacy
npm install
cp .env.example .env
npm start
```

```bash
cd task-manager-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
PORT=5002 python app.py
```

### 3. Validar a refatoração

Com os três no ar:

```bash
curl -i http://localhost:5001/health
curl -i -X POST http://localhost:5001/login -H 'Content-Type: application/json' \
  -d "{\"email\":\"admin@loja.com' --\",\"senha\":\"x\"}"
curl -i -X POST http://localhost:5001/admin/reset-db

curl -i -X POST http://localhost:3000/api/checkout -H 'Content-Type: application/json' \
  -d '{"usr":"Ana","eml":"ana@x.com","pwd":"s3nha","c_id":1,"card":"4111111111111111"}'
curl -i http://localhost:3000/api/admin/financial-report

curl -i http://localhost:5002/tasks
curl -i http://localhost:5002/users/1
```

| Chamada | Esperado |
|---|---|
| `/health` | 200, sem `secret_key` |
| `/login` com injeção | 401. No original, 200 como administrador |
| `/admin/reset-db` sem token | 403 |
| `/api/checkout` | 200 com `enrollment_id`, sem número de cartão no log |
| `/api/admin/financial-report` sem token | 403 |
| `/tasks` | 200 com 10 tarefas |
| `/users/1` | 200, sem o campo `password` |

O README de cada projeto traz as variáveis de ambiente, as rotas protegidas e os usuários de exemplo.

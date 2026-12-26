================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project  
Stack:   Python + Flask 3.1.1  
Files:   4 analyzed | 780 lines of code

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 5 | LOW: 4

Deprecated APIs: none found (cópia isolada executada com `python -W default` no Python 3.13, cobrindo parte dos endpoints e o boot, e código comparado com a tabela do catálogo)

## Findings

### [CRITICAL] Rotas administrativas sem proteção (AP-09)
File: app.py:47-57, app.py:59-78  
Description: `POST /admin/reset-db` apaga as quatro tabelas e `POST /admin/query` executa qualquer SQL recebido no campo `sql`. Nenhuma das duas exige credencial.  
Impact: Qualquer pessoa com acesso à porta apaga a loja inteira ou lê e altera o banco. No teste, um `SELECT email, senha FROM usuarios` anônimo devolveu todas as senhas.  
Recommendation: Manter as rotas e exigir um token administrativo vindo do ambiente, negando o acesso quando ele não estiver configurado (PB-09)

### [CRITICAL] Injeção de SQL (AP-01)
File: models.py:47-50, models.py:57-61, models.py:109-111, models.py:126-129, models.py:140, models.py:148-151, models.py:155, models.py:157-161, models.py:163-166, models.py:289-299  
Description: `criar_produto`, `atualizar_produto`, `login_usuario`, `criar_usuario`, `criar_pedido` e `buscar_produtos` concatenam valores da requisição no SQL. As demais queries de models.py também concatenam, mas só com inteiros da rota, ids do banco ou status já validado.  
Impact: O login com o email `admin@loja.com' --` e senha errada entrou como administrador. Entradas legítimas também falham: cadastrar o produto `D'agua` devolve 500.  
Recommendation: Usar parâmetros `?` em todas as queries, inclusive nas que hoje não são exploráveis (PB-01)

### [CRITICAL] Senha em texto puro (AP-05)
File: database.py:75-83, models.py:109-111, models.py:126-129  
Description: O seed e `criar_usuario` gravam a senha como recebida, e `login_usuario` compara o texto puro dentro do SQL.  
Impact: Um vazamento de `loja.db` ou da API entrega as senhas prontas para uso, inclusive a do administrador.  
Recommendation: Gravar hash com `werkzeug.security`, já instalado com o Flask, e verificar a senha fora do SQL. Migrar bancos existentes (PB-05)

### [CRITICAL] Exposição de dado sensível (AP-04)
File: models.py:79-86, models.py:95-102, controllers.py:276-290  
Description: `get_todos_usuarios` e `get_usuario_por_id` incluem o campo `senha`. `health_check` devolve `secret_key`, `db_path` e `debug`.  
Impact: `GET /usuarios`, `GET /usuarios/<id>` e `GET /health` são públicos e entregam as senhas de todos os clientes e a chave da aplicação.  
Recommendation: Serializar só campos públicos e retirar a configuração interna do health check (PB-04)

### [CRITICAL] Segredo no código (AP-02)
File: app.py:7, controllers.py:289, database.py:76-78  
Description: `SECRET_KEY` recebe o literal `minha-***`, repetido na resposta do health check. As senhas dos usuários de exemplo, incluindo a do administrador (`adm***`), também são literais.  
Impact: A chave está no histórico do git e precisa ser trocada. Hoje nada é assinado com ela, mas qualquer sessão futura poderia ser forjada. O administrador nasce com senha conhecida.  
Recommendation: Ler a chave e as senhas do seed do ambiente e documentar as variáveis em `.env.example` (PB-02)

### [CRITICAL] God File (AP-03)
File: models.py:1-314, app.py:47-78, controllers.py:264-290, database.py:7-86  
Description: models.py reúne SQL, regra de negócio e serialização de produtos, usuários, pedidos e relatório. app.py acumula criação da app, rotas e SQL. `health_check` consulta o banco no controller. `get_db` conecta, cria o schema e popula os dados.  
Impact: Mudar a regra de desconto ou o formato de um produto exige editar o mesmo arquivo que contém o SQL de todos os domínios. Nada pode ser testado sem o banco real.  
Recommendation: Separar em config, models, controllers, views e middlewares, com um módulo por domínio (PB-03)

### [HIGH] Escrita sem atomicidade (AP-10)
File: models.py:133-169, models.py:65-70  
Description: `criar_pedido` confere o estoque em um laço e só baixa em outro, sem rollback em caso de erro e sem condição no `UPDATE`. `deletar_produto` apaga produtos que ainda têm linhas em `itens_pedido`.  
Impact: Um pedido com o mesmo produto em duas linhas de 5 unidades passou com estoque 8 e deixou o saldo em -2. Pedidos simultâneos têm o mesmo risco. Pedidos antigos de um produto apagado passam a exibir "Desconhecido".  
Recommendation: Usar uma transação única com rollback e baixa condicionada a `estoque >= ?`, e decidir o tratamento dos itens órfãos (PB-10)

### [HIGH] Rotas de negócio sem autenticação (AP-09)
File: app.py:14-16, app.py:18-19, app.py:23-28  
Description: Escrita de produtos, dados de usuários, pedidos, mudança de status e relatório não verificam identidade. `POST /login` não emite token nem sessão, e o pedido aceita o `usuario_id` enviado pelo cliente.  
Impact: Um anônimo altera preços, lê pedidos de qualquer cliente, compra em nome de outro e vê o faturamento.  
Recommendation: Adotar autenticação e autorização por papel. Como isso quebra os clientes atuais, planejar em separado e registrar em "Remaining" (PB-09)

### [HIGH] Estado global mutável (AP-07)
File: database.py:4-10, database.py:86  
Description: `db_connection` é uma variável de módulo reatribuída por `get_db` e compartilhada entre threads com `check_same_thread=False`.  
Impact: Requisições simultâneas dividem a mesma transação. O `commit` de uma grava a escrita parcial de outra, e uma falha sem rollback deixa pendências para a próxima requisição.  
Recommendation: Abrir uma conexão por requisição e fechá-la no teardown (PB-07)

### [HIGH] Regra de negócio fora do lugar (AP-06)
File: models.py:137-146, models.py:256-262, controllers.py:208-210, controllers.py:247-250  
Description: O total do pedido, a checagem de estoque e as faixas de desconto ficam nas funções de acesso a dados. Os controllers decidem quais notificações enviar.  
Impact: A regra de desconto não pode ser testada sem banco. Ao cancelar, o sistema imprime "Devolver estoque", mas o saldo não muda, como confirmado no teste.  
Recommendation: Levar regras e notificações para a camada definida no guia MVC, deixando os handlers só com HTTP (PB-06)

### [HIGH] Acoplamento forte (AP-08)
File: controllers.py:2-3, app.py:3-4, models.py:5, models.py:25, models.py:44, models.py:55, models.py:66, models.py:73, models.py:90, models.py:106, models.py:123, models.py:134, models.py:172, models.py:204, models.py:236, models.py:276, models.py:286  
Description: As 15 funções de models.py chamam `get_db()` diretamente. app.py e controllers.py também importam a conexão, e a aplicação é criada no import, sem fábrica.  
Impact: Não há como trocar o banco em testes. Importar `app` e chamar uma rota cria e usa o `loja.db` do diretório atual.  
Recommendation: Criar uma `create_app(config)` e injetar a conexão nos models (PB-08)

### [MEDIUM] Configuração insegura (AP-16)
File: app.py:8-9, app.py:88, database.py:5, controllers.py:286-288  
Description: Debug fixo em `True` com escuta em `0.0.0.0`, CORS aberto a qualquer origem, e porta e caminho do banco fixos. O health check informa `producao` com debug ativo.  
Impact: O depurador do Werkzeug, com stack traces e console protegido só por PIN, fica acessível pela rede. Qualquer site pode chamar a API pelo navegador da vítima.  
Recommendation: Ler debug, host, porta, origens e caminho do banco do ambiente, com debug desligado por padrão (PB-02)

### [MEDIUM] Validação ausente ou inconsistente (AP-12)
File: controllers.py:26-54, controllers.py:66-90, controllers.py:118-121, controllers.py:148-160, controllers.py:169-174, controllers.py:190-203, controllers.py:239-245  
Description: Tipos não são checados e o corpo JSON é usado sem verificar o formato. `atualizar_produto` não aplica as regras de nome e categoria da criação. `criar_pedido` não valida quantidade nem usuário, `criar_usuario` aceita email repetido e `atualizar_status_pedido` não confere se o pedido existe.  
Impact: Um pedido com quantidade -5 para o usuário inexistente 999 foi aceito, com total de -29999.95. Preço em texto, `preco_min=abc` e login sem JSON devolvem 500. Mudar o status do pedido 999 devolve sucesso.  
Recommendation: Centralizar a validação por entidade e reutilizá-la na criação e na atualização, respeitando o contrato atual da API (PB-12)

### [MEDIUM] Tratamento de erro espalhado e inseguro (AP-14)
File: controllers.py:10-12, controllers.py:21-22, controllers.py:60-62, controllers.py:95-96, controllers.py:108-109, controllers.py:125-126, controllers.py:133-134, controllers.py:143-144, controllers.py:164-165, controllers.py:185-186, controllers.py:218-220, controllers.py:226-227, controllers.py:234-235, controllers.py:254-255, controllers.py:261-262, controllers.py:291-292, app.py:77-78  
Description: Os 16 handlers de controllers.py e `executar_query` repetem `except Exception` e devolvem `str(e)` ao cliente.  
Impact: Mensagens internas, como `near "agua": syntax error`, chegam ao cliente e orientam uma injeção. Erros do cliente viram 500, e a maioria dos handlers não registra a falha.  
Recommendation: Usar um tratador central, com log no servidor e mensagem genérica na resposta (PB-13)

### [MEDIUM] Consulta N+1 (AP-11)
File: models.py:187-193, models.py:219-225, models.py:139-141, models.py:154-166, models.py:239-254, controllers.py:269-274  
Description: As listagens de pedidos fazem uma consulta por pedido e outra por item. `criar_pedido` consulta cada produto duas vezes. O relatório faz cinco consultas na mesma tabela.  
Impact: Listar 100 pedidos com 3 itens cada executa 401 consultas, em uma rota sem paginação.  
Recommendation: Buscar os itens com `JOIN` em uma consulta e agregar o relatório em outra (PB-11)

### [MEDIUM] Duplicação (AP-13)
File: models.py:12-21, models.py:31-40, models.py:304-313, models.py:79-86, models.py:95-102, models.py:178-199, models.py:211-231, controllers.py:28-46, controllers.py:72-90  
Description: A serialização de produto aparece três vezes, e as de usuário e de pedido, duas. A validação de produto foi copiada entre criação e atualização.  
Impact: As cópias já divergiram: a atualização aceita nome vazio e categoria inexistente. Remover `senha` da resposta exige mexer em dois pontos.  
Recommendation: Criar um serializador e um validador por entidade (PB-04, PB-12)

### [LOW] Saída no console como log (AP-19)
File: controllers.py:8, controllers.py:11, controllers.py:57, controllers.py:61, controllers.py:106, controllers.py:161, controllers.py:179, controllers.py:182, controllers.py:208-210, controllers.py:219, controllers.py:248, controllers.py:250, app.py:56, app.py:83-86  
Description: Eventos, erros e notificações simuladas usam `print`, inclusive com o email de quem tenta entrar.  
Impact: Não há nível, data nem filtro. As mensagens "ENVIANDO EMAIL" e "ENVIANDO SMS" sugerem envios que não acontecem.  
Recommendation: Trocar por `logging`, sem dados pessoais nas mensagens (PB-13)

### [LOW] Valores soltos (AP-17)
File: models.py:257-262, controllers.py:47-52, controllers.py:242  
Description: Faixas e percentuais de desconto, limites de tamanho do nome, categorias e status válidos estão no meio das funções.  
Impact: Incluir uma categoria ou um status exige procurar literais no código. Os status se repetem no SQL do relatório e em `criar_pedido`.  
Recommendation: Extrair constantes nomeadas por domínio (PB-15)

### [LOW] Nomes ruins (AP-18)
File: controllers.py:14, controllers.py:56, controllers.py:64, controllers.py:98, controllers.py:136, controllers.py:160, models.py:24, models.py:54, models.py:65, models.py:89, models.py:187, models.py:191, models.py:219, models.py:223  
Description: `id` oculta a função embutida do Python em parâmetros e variáveis. `cursor2` e `cursor3` não dizem o que consultam.  
Impact: Dificulta a leitura, principalmente nos laços aninhados de pedidos.  
Recommendation: Usar nomes como `produto_id` e `usuario_id` (PB-15)

### [LOW] Código morto (AP-20)
File: models.py:2, database.py:2  
Description: `import sqlite3` em models.py e `import os` em database.py não são usados.  
Impact: Sugere dependências que não existem nesses módulos.  
Recommendation: Apagar os imports

================================
Total: 20 findings
================================

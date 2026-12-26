================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api  
Stack:   Python + Flask  
Files:   15 analyzed | 1158 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 7 | LOW: 4

## Findings

### [CRITICAL] Operação sensível sem proteção (AP-09)
File: routes/user_routes.py:42-90, routes/user_routes.py:92-132, routes/user_routes.py:134-151, routes/user_routes.py:210-210, routes/task_routes.py:225-238, routes/report_routes.py:211-223  
Description: Nenhuma rota verifica credencial. `POST /users` aceita `role: admin` do próprio cliente, `PUT /users/<id>` troca senha e papel de qualquer conta, e os três `DELETE` são públicos. O login devolve `'fake-jwt-token-' + str(user.id)`, um valor previsível que nenhuma rota confere.  
Impact: Qualquer pessoa com acesso à rede vira administradora, assume a conta de outro usuário ou apaga usuários junto com as tasks deles. A severidade sobe para CRITICAL por permitir apagar dados e assumir o sistema.  
Recommendation: Exigir credencial administrativa nas rotas destrutivas e na atribuição de papel, e emitir token assinado no login (PB-09)

### [CRITICAL] Exposição de dado sensível (AP-04)
File: models/user.py:16-25, routes/user_routes.py:33-33, routes/user_routes.py:85-85, routes/user_routes.py:129-129, routes/user_routes.py:209-209  
Description: `User.to_dict()` inclui o campo `password`. O hash sai em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.  
Impact: Um `GET /users/1` sem autenticação devolve o hash MD5 da senha do administrador. Basta percorrer os ids para coletar os hashes de todos.  
Recommendation: Remover `password` da serialização e manter um único serializador público de usuário (PB-04)

### [CRITICAL] Senha sem hash adequado (AP-05)
File: models/user.py:27-32  
Description: `set_password` e `check_password` usam `hashlib.md5` sem salt e comparam os valores com `==`.  
Impact: Senhas iguais geram hashes iguais, e o MD5 é revertido em segundos por tabela pronta. Como a senha mínima tem 4 caracteres e o hash é exposto pela API, a senha original é recuperável na prática.  
Recommendation: Usar `generate_password_hash` e `check_password_hash` do Werkzeug, já instalado com o Flask (PB-05)

### [CRITICAL] Segredo no código (AP-02)
File: app.py:13-13, services/notification_service.py:9-10  
Description: `SECRET_KEY` recebe o literal `super-***`, e `NotificationService` traz o usuário SMTP e a senha `sen***`.  
Impact: Os valores estão no histórico do git. Hoje a chave não assina nada e o serviço de e-mail não é chamado, mas qualquer sessão ou token assinado com essa chave poderia ser forjado. As senhas de exemplo do `seed.py` são dados de demonstração e não entram neste achado.  
Recommendation: Ler os segredos de variáveis de ambiente, com `.env.example` sem valores reais, e trocar os que foram expostos (PB-02)

### [HIGH] Regra de negócio fora do lugar (AP-06)
File: routes/task_routes.py:11-63, routes/task_routes.py:85-154, routes/task_routes.py:156-223, routes/task_routes.py:273-299, routes/report_routes.py:12-101, routes/report_routes.py:103-155, routes/user_routes.py:42-90, routes/user_routes.py:92-132, routes/user_routes.py:185-211  
Description: Os handlers calculam atraso, taxa de conclusão e produtividade, validam campos, consultam o banco e montam o JSON. `summary_report` tem 90 linhas e faz tudo isso em uma função.  
Impact: Nenhuma regra pode ser testada ou reutilizada sem uma requisição HTTP, e mudar a definição de "atrasada" exige editar três arquivos de rotas.  
Recommendation: Deixar nas rotas só o mapeamento HTTP, levar o fluxo para controllers e as regras e consultas para os models (PB-06)

### [HIGH] God File (AP-03)
File: routes/report_routes.py:12-223  
Description: O arquivo reúne dois domínios, relatórios (linhas 12-155) e o CRUD de categorias (linhas 157-223), e quatro papéis: rotas, consultas, validação e cálculo.  
Impact: O CRUD de categorias fica escondido no blueprint `reports`. A severidade desce para HIGH porque o esquema já está separado em `models/`.  
Recommendation: Separar categorias em rota e controller próprios (PB-03)

### [HIGH] Acoplamento forte (AP-08)
File: app.py:9-31, seed.py:2-2, services/notification_service.py:5-20, routes/task_routes.py:147-148, routes/user_routes.py:81-82, routes/report_routes.py:183-184  
Description: A aplicação é criada no import, com URI fixa e `db.create_all()` executado ali mesmo. As rotas manipulam `db.session` diretamente, e `NotificationService` define o próprio servidor e abre a conexão SMTP dentro do método.  
Impact: Importar `app` já abre o `tasks.db`. Não há como subir a API com outro banco ou trocar o envio de e-mail em um teste sem alterar o código.  
Recommendation: Criar uma função `create_app(config)` e receber as dependências por parâmetro (PB-08)

### [MEDIUM] Validação ausente ou inconsistente (AP-12)
File: routes/task_routes.py:96-96, routes/task_routes.py:113-113, routes/task_routes.py:142-142, routes/task_routes.py:167-167, routes/task_routes.py:182-182, routes/task_routes.py:211-211, routes/task_routes.py:261-261, routes/task_routes.py:264-264, routes/user_routes.py:61-61, routes/user_routes.py:106-106, routes/user_routes.py:125-125, routes/report_routes.py:180-180, routes/report_routes.py:196-202  
Description: Os tipos não são conferidos antes do uso. Em execução, devolveram 500: `priority: "alta"`, `title: 12345` e `tags: [1, 2]` em `POST /tasks`; `title: null` em `PUT /tasks/1`; `email: 5` em `POST /users`; corpo `null` em `PUT /categories/1`; e `/tasks/search` com `priority=abc` ou `user_id=abc`. `POST /categories` aceitou a cor `invalida-longa` com 201.  
Impact: Erros do cliente aparecem como falha do servidor, em HTML, e cores inválidas são gravadas apesar da coluna `String(7)`.  
Recommendation: Centralizar a validação e usá-la na criação e na atualização, respondendo 400 em JSON (PB-12)

### [MEDIUM] Consulta N+1 (AP-11)
File: routes/task_routes.py:41-57, routes/task_routes.py:275-281, routes/report_routes.py:15-30, routes/report_routes.py:53-61, routes/report_routes.py:161-163, routes/user_routes.py:14-22  
Description: `get_tasks` busca usuário e categoria por task, `summary_report` consulta as tasks de cada usuário, `get_categories` conta por categoria e `get_users` carrega `u.tasks` só para contar. Estatísticas usam um `count()` por status e por prioridade.  
Impact: Com o seed (10 tasks, 3 usuários, 4 categorias) foram medidas 17 consultas em `/tasks`, 19 em `/reports/summary`, 6 em `/tasks/stats`, 5 em `/categories` e 4 em `/users`. O número cresce com os dados nas quatro listagens e relatórios que consultam por item.  
Recommendation: Carregar relações com `joinedload` e contar com `GROUP BY` (PB-11)

### [MEDIUM] Duplicação (AP-13)
File: models/task.py:50-60, routes/task_routes.py:17-39, routes/task_routes.py:71-80, routes/task_routes.py:110-110, routes/task_routes.py:177-177, routes/task_routes.py:283-287, routes/task_routes.py:296-296, routes/report_routes.py:33-37, routes/report_routes.py:67-67, routes/report_routes.py:132-135, routes/report_routes.py:151-151, routes/user_routes.py:61-61, routes/user_routes.py:106-106, routes/user_routes.py:162-180, utils/helpers.py:14-23, utils/helpers.py:57-108  
Description: O cálculo de atraso está em seis blocos de rota, embora `Task.is_overdue()` exista. A serialização de task, a lista de status, a regex de e-mail e a taxa de conclusão também se repetem, mesmo com `calculate_percentage` e `validate_email` prontos em `utils/helpers.py`.  
Impact: Uma correção em um ponto não chega aos outros, e as respostas de task podem divergir entre rotas.  
Recommendation: Usar um serializador e um validador por entidade e chamar `Task.is_overdue()` em todos os pontos (PB-04, PB-12)

### [MEDIUM] Configuração insegura (AP-16)
File: app.py:11-11, app.py:15-15, app.py:34-34  
Description: `app.run(debug=True, host='0.0.0.0', port=5000)` está fixo, `CORS(app)` libera qualquer origem, e o caminho do banco é literal.  
Impact: O depurador do Werkzeug, com console protegido só por PIN, fica acessível na rede, e erros 500 mostram o traceback. Qualquer site pode chamar a API pelo navegador.  
Recommendation: Ler debug, host, porta, origens e banco do ambiente, com debug desligado por padrão (PB-02)

### [MEDIUM] Tratamento de erro espalhado ou inseguro (AP-14)
File: routes/task_routes.py:62-63, routes/task_routes.py:137-138, routes/task_routes.py:151-154, routes/task_routes.py:204-205, routes/task_routes.py:221-223, routes/task_routes.py:236-238, routes/user_routes.py:87-90, routes/user_routes.py:130-132, routes/user_routes.py:149-151, routes/report_routes.py:186-188, routes/report_routes.py:207-209, routes/report_routes.py:221-223, utils/helpers.py:46-50, utils/helpers.py:88-89, services/notification_service.py:23-25  
Description: Cada escrita repete `try/except/rollback`, boa parte com `except:` sem tipo e sem registrar a causa. Não há tratador global.  
Impact: `GET /tasks` responde "Erro interno" sem deixar rastro no log, e erros fora desses blocos saem em HTML, enquanto o resto da API responde JSON.  
Recommendation: Registrar tratadores de erro centrais que façam rollback, gravem log e respondam JSON (PB-13)

### [MEDIUM] API deprecated: datetime.utcnow() (AP-15)
File: models/category.py:11-11, models/task.py:15-16, models/task.py:52-52, models/user.py:14-14, routes/task_routes.py:31-31, routes/task_routes.py:72-72, routes/task_routes.py:215-215, routes/task_routes.py:285-285, routes/report_routes.py:35-35, routes/report_routes.py:42-42, routes/report_routes.py:45-45, routes/report_routes.py:71-71, routes/report_routes.py:133-133, routes/user_routes.py:172-172, services/notification_service.py:35-35, utils/helpers.py:38-38, seed.py:66-67, seed.py:69-70, seed.py:74-74  
Description: O projeto usa `datetime.utcnow()`. Com `python -W default` no Python 3.12 foi emitido `DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version`.  
Impact: Models, rotas e seed deixam de funcionar quando a função for removida.  
Recommendation: Usar `datetime.now(timezone.utc)` em um ponto único, removendo o fuso antes de gravar para manter o formato atual das datas (PB-14)

### [MEDIUM] API deprecated: Query.get() e Model.query (AP-15)
File: routes/task_routes.py:14-14, routes/task_routes.py:42-42, routes/task_routes.py:51-51, routes/task_routes.py:67-67, routes/task_routes.py:117-117, routes/task_routes.py:122-122, routes/task_routes.py:158-158, routes/task_routes.py:188-188, routes/task_routes.py:195-195, routes/task_routes.py:227-227, routes/task_routes.py:247-247, routes/task_routes.py:275-281, routes/report_routes.py:15-30, routes/report_routes.py:46-51, routes/report_routes.py:53-56, routes/report_routes.py:105-109, routes/report_routes.py:159-163, routes/report_routes.py:192-192, routes/report_routes.py:213-213, routes/user_routes.py:12-12, routes/user_routes.py:29-35, routes/user_routes.py:67-67, routes/user_routes.py:94-94, routes/user_routes.py:109-109, routes/user_routes.py:136-140, routes/user_routes.py:155-159, routes/user_routes.py:197-197, seed.py:11-13, seed.py:94-96  
Description: `Model.query.get()` emitiu `LegacyAPIWarning: The Query.get() method is considered legacy` na execução. As demais chamadas usam `Model.query`, interface legada do Flask-SQLAlchemy 3, que não emite aviso.  
Impact: O acesso a dados inteiro depende de uma interface legada. A versão do SQLAlchemy não está fixada em `requirements.txt` (foi instalada a 2.1.10), então uma instalação futura pode mudar o comportamento.  
Recommendation: Usar `db.session.get(Modelo, id)` e `db.session.execute(db.select(Modelo))` (PB-14)

### [LOW] Código morto (AP-20)
File: app.py:7-7, models/task.py:3-3, models/task.py:38-60, models/user.py:34-38, routes/task_routes.py:7-7, routes/user_routes.py:6-6, routes/report_routes.py:7-8, services/notification_service.py:1-48, utils/helpers.py:1-116, requirements.txt:4-6  
Description: `NotificationService` nunca é instanciado, e nenhuma função ou constante de `utils/helpers.py` é usada: `report_routes.py` importa duas e não as chama. Também não têm uso `validate_status`, `validate_priority`, `is_overdue`, `is_admin`, imports como `os`, `sys`, `json` e `time`, e as dependências `marshmallow`, `requests` e `python-dotenv`.  
Impact: O código sugere notificações e validações que a API não executa, e a instalação traz três pacotes sem função.  
Recommendation: Apagar o que não tem uso e passar a usar o que resolve duplicação, como `is_overdue`

### [LOW] Valores soltos (AP-17)
File: routes/task_routes.py:96-99, routes/task_routes.py:104-104, routes/task_routes.py:110-113, routes/task_routes.py:167-169, routes/task_routes.py:177-182, routes/user_routes.py:64-64, routes/user_routes.py:71-71, routes/user_routes.py:115-115, routes/user_routes.py:120-120, routes/report_routes.py:45-45, routes/report_routes.py:129-129, routes/report_routes.py:180-180  
Description: Limites de título, faixa de prioridade, senha mínima, papéis, janela de 7 dias e cor padrão são literais, embora parte deles exista como constante em `utils/helpers.py:110-116`.  
Impact: Mudar um limite exige localizar cada literal, e as constantes existentes dão a falsa impressão de controlar a regra.  
Recommendation: Definir constantes nomeadas junto da entidade e usá-las em todo o código (PB-15)

### [LOW] Saída no console como log (AP-19)
File: routes/task_routes.py:149-149, routes/task_routes.py:153-153, routes/task_routes.py:219-219, routes/task_routes.py:234-234, routes/user_routes.py:83-83, routes/user_routes.py:89-89, routes/user_routes.py:147-147, services/notification_service.py:21-21, services/notification_service.py:24-24, utils/helpers.py:39-41  
Description: Eventos e erros são escritos com `print`. As mensagens do `seed.py` são saída de linha de comando e não entram no achado.  
Impact: Não há nível nem filtro, e o erro de criação perde o traceback.  
Recommendation: Usar `logging` com um logger por módulo (PB-13)

### [LOW] Nomes ruins (AP-18)
File: models/category.py:14-14, models/task.py:45-45, routes/report_routes.py:24-28, routes/task_routes.py:16-16, routes/report_routes.py:55-55, routes/user_routes.py:14-14, utils/helpers.py:25-25  
Description: Há nomes como `d`, `p`, `s`, `p1` a `p5`, e `t` e `u` em laços longos.  
Impact: Em `summary_report`, o leitor precisa descer até a linha 84 para descobrir que `p1` significa prioridade crítica.  
Recommendation: Usar nomes que digam o conteúdo, como `task`, `user` e `priority` (PB-15)

================================
Total: 18 findings
================================

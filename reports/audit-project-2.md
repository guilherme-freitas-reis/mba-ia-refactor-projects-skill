================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy  
Stack:   JavaScript (Node.js) + Express 4  
Files:   3 analyzed | 180 lines of code

## Summary
CRITICAL: 5 | HIGH: 5 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Operação sensível sem proteção (AP-09)
File: src/AppManager.js:131-137, src/AppManager.js:80-129  
Description: `DELETE /api/users/:id` e `GET /api/admin/financial-report` não exigem nenhuma credencial.  
Impact: Qualquer pessoa com acesso à porta apaga usuários por ID sequencial e lê a receita por curso com o nome e o valor pago de cada aluno.  
Recommendation: Exigir credencial administrativa nas duas rotas por meio de um middleware, com o token lido do ambiente (PB-09)

### [CRITICAL] Exposição de dado sensível (AP-04)
File: src/AppManager.js:45  
Description: O checkout grava no console o número completo do cartão (`cc`) e a chave do gateway (`config.paymentGatewayKey`).  
Impact: Cada tentativa de pagamento, inclusive as recusadas, deixa cartão e chave em texto puro nos logs.  
Recommendation: Remover cartão e chave do log e registrar só dados não sensíveis (PB-04)

### [CRITICAL] Segredo no código (AP-02)
File: src/utils.js:3-4  
Description: O objeto `config` contém os literais `dbPass` ("sen***") e `paymentGatewayKey` ("pk_live_***").  
Impact: Quem lê o repositório obtém a senha e a chave, cujo prefixo indica produção. Trocar um valor exige alterar código, e os atuais continuam no histórico do git.  
Recommendation: Ler a chave do ambiente, apagar a senha sem uso e trocar os valores expostos (PB-02)

### [CRITICAL] Senha sem hash adequado (AP-05)
File: src/utils.js:17-23, src/AppManager.js:18, src/AppManager.js:68  
Description: `badCrypto` repete os 2 primeiros caracteres do base64 da senha e corta em 10. Não há salt. O seed grava a senha '123' em texto puro, e o checkout usa "123456" quando `pwd` não vem.  
Impact: Senhas diferentes geram o mesmo valor: na execução, "senha1" e "senha2" resultaram em "c2c2c2c2c2". Contas criadas sem senha recebem uma senha conhecida.  
Recommendation: Usar `crypto.scrypt` com salt aleatório, inclusive no seed, e eliminar a senha padrão (PB-05)

### [CRITICAL] God Class (AP-03)
File: src/AppManager.js:4-139  
Description: `AppManager` reúne conexão, esquema, seeds, rotas HTTP, validação, SQL, decisão de pagamento, relatório financeiro e auditoria.  
Impact: Usuários, cursos, matrículas e pagamentos mudam no mesmo arquivo. Nenhuma regra pode ser testada sem Express e SQLite.  
Recommendation: Separar em config, models, controllers, routes e middlewares (PB-03)

### [HIGH] Validação ausente ou inconsistente (AP-12)
File: src/AppManager.js:29-35, src/AppManager.js:46, src/AppManager.js:68, src/AppManager.js:132  
Description: O checkout só verifica a presença de `usr`, `eml`, `c_id` e `card`, sem checar tipos. `cc.startsWith` e `Buffer.from(pwd)` recebem o valor cru dentro de callbacks. O `id` da exclusão também não é validado.  
Impact: Severidade elevada de MEDIUM para HIGH: uma única requisição anônima com `card` numérico ou `pwd` em objeto encerra o processo com TypeError. Os dois casos foram reproduzidos. Como o banco é em memória, todos os dados se perdem.  
Recommendation: Validar presença e tipo na entrada e responder 400 (PB-12)

### [HIGH] Escrita sem atomicidade (AP-10)
File: src/AppManager.js:50-63, src/AppManager.js:69-72, src/AppManager.js:133-135, src/AppManager.js:12  
Description: Usuário, matrícula, pagamento e auditoria são gravados em sequência, sem transação. O usuário é criado antes da decisão do pagamento. A exclusão remove só a linha de `users`, e `users.email` não tem restrição UNIQUE.  
Impact: Pagamento recusado deixa usuário cadastrado, e falha no pagamento deixa matrícula sem cobrança. Após excluir o usuário 1, o relatório passou a mostrar "Unknown" nas matrículas dele. Checkouts simultâneos podem duplicar o email.  
Recommendation: Agrupar as escritas em transação com rollback e remover os registros dependentes na exclusão (PB-10)

### [HIGH] Regra de negócio fora do lugar (AP-06)
File: src/AppManager.js:43-64, src/AppManager.js:89-127  
Description: A aprovação do pagamento (`cc.startsWith("4")`), a criação da matrícula e o cálculo de `revenue` estão dentro dos handlers das rotas.  
Impact: Mudar a regra de pagamento ou de receita exige editar código HTTP, e a regra não pode ser reutilizada nem testada isoladamente.  
Recommendation: Mover as regras para a camada própria e deixar o handler só com entrada e saída (PB-06)

### [HIGH] Acoplamento forte (AP-08)
File: src/AppManager.js:7, src/AppManager.js:2, src/app.js:8-10  
Description: O construtor de `AppManager` instancia `sqlite3.Database(':memory:')`, e a classe importa `config` e `logAndCache` diretamente.  
Impact: Não é possível trocar o banco em teste nem apontar para um arquivo persistente sem editar a classe.  
Recommendation: Criar as dependências no entry point e injetá-las nas camadas (PB-08)

### [HIGH] Estado global mutável (AP-07)
File: src/utils.js:9-15, src/AppManager.js:59  
Description: `globalCache` é um objeto de módulo exportado. `logAndCache` grava nele uma chave por usuário a cada checkout, e nenhum código o lê.  
Impact: A memória cresce com o número de compradores, sem limite nem expiração e sem nenhum benefício.  
Recommendation: Remover o cache, já que não há leitura (PB-07)

### [MEDIUM] Tratamento de erro espalhado ou inseguro (AP-14)
File: src/AppManager.js:38, src/AppManager.js:41, src/AppManager.js:51, src/AppManager.js:55, src/AppManager.js:57-61, src/AppManager.js:70, src/AppManager.js:84, src/AppManager.js:92-93, src/AppManager.js:104-106, src/AppManager.js:133-135, src/app.js:5-6  
Description: Cada callback trata o erro à sua maneira. Erro de banco na busca do curso vira 404. Erros da auditoria, das consultas internas do relatório e da exclusão são ignorados. Não há middleware de erro.  
Impact: A exclusão responde sucesso mesmo se o banco falhar. Um erro ao buscar matrículas derruba o processo em `enrollments.length`. JSON malformado devolve ao cliente o stack trace com caminhos do servidor, o que foi observado na execução.  
Recommendation: Propagar os erros para um middleware central que registra o detalhe e devolve mensagem genérica (PB-13)

### [MEDIUM] Consulta N+1 (AP-11)
File: src/AppManager.js:83, src/AppManager.js:89-127  
Description: O relatório consulta as matrículas de cada curso e, para cada matrícula, faz mais duas consultas: usuário e pagamento.  
Impact: São 1 + C + 2M consultas para C cursos e M matrículas. Com 10 cursos e 1.000 matrículas, são 2.011 consultas por chamada.  
Recommendation: Usar uma única consulta com JOIN e agrupar o resultado (PB-11)

### [MEDIUM] Fluxo assíncrono aninhado (AP-21)
File: src/AppManager.js:26, src/AppManager.js:37-77, src/AppManager.js:81-128  
Description: O checkout aninha até seis callbacks de banco e usa `self = this`. O relatório controla o término com `coursesPending` e `enrPending`, e repete o bloco de finalização nas linhas 96-98 e 119-121.  
Impact: A ordem dos cursos e alunos no relatório depende de qual callback termina primeiro. Um contador errado deixa a requisição sem resposta.  
Recommendation: Encapsular o driver em Promises e usar async/await (PB-16)

### [MEDIUM] API deprecated (AP-15)
File: package.json:11  
Description: `sqlite3` ^5.1.6 instala a 5.1.7. O `npm ci` emite 9 avisos de pacotes deprecated, todos trazidos por ela: inflight, @npmcli/move-file, npmlog, rimraf, glob, prebuild-install, are-we-there-yet, gauge e tar.  
Impact: A instalação depende de pacotes sem manutenção. Os avisos de glob e tar citam vulnerabilidades conhecidas. O código do projeto não chama nenhuma API obsoleta.  
Recommendation: Avaliar a versão 6.0.1, a mais recente no npm, e confirmar a compatibilidade antes de trocar (PB-14)

### [MEDIUM] Configuração insegura (AP-16)
File: src/utils.js:6, src/AppManager.js:7  
Description: A porta 3000 e o banco `:memory:` são fixos no código.  
Impact: Não há como trocar a porta nem persistir dados sem editar o fonte. Todo reinício apaga usuários, matrículas e pagamentos.  
Recommendation: Ler porta e caminho do banco do ambiente, mantendo os valores atuais como padrão (PB-02)

### [LOW] Valores soltos (AP-17)
File: src/AppManager.js:46, src/AppManager.js:48, src/AppManager.js:108, src/utils.js:19-22  
Description: O prefixo "4", os status "PAID" e "DENIED" e os números 10000, 2 e 10 aparecem sem nome.  
Impact: O critério de aprovação fica implícito, e um erro de digitação em um status altera a receita sem gerar erro.  
Recommendation: Extrair constantes nomeadas (PB-15)

### [LOW] Nomes ruins (AP-18)
File: src/AppManager.js:29-33, src/AppManager.js:52, src/AppManager.js:89, src/AppManager.js:102, src/AppManager.js:4  
Description: Variáveis `u`, `e`, `p`, `cid`, `cc`, `enrId`, `c` e `enr`. O nome `AppManager` não indica responsabilidade.  
Impact: É preciso voltar ao início do handler para saber que `p` é a senha e `cc` é o cartão.  
Recommendation: Usar nomes descritivos no código e manter os campos atuais só no contrato JSON (PB-15)

### [LOW] Saída no console como log (AP-19)
File: src/AppManager.js:45, src/utils.js:13, src/app.js:13  
Description: Os registros da aplicação usam `console.log` direto, sem nível nem formato.  
Impact: Não dá para filtrar por severidade nem silenciar os registros em teste.  
Recommendation: Centralizar em um logger simples com níveis (PB-13)

### [LOW] Código morto (AP-20)
File: src/utils.js:2-3, src/utils.js:5, src/utils.js:10, src/utils.js:25, src/AppManager.js:2  
Description: `dbUser`, `dbPass` e `smtpUser` nunca são lidos. `totalRevenue` é exportado e importado, mas nunca usado.  
Impact: Sugere integrações com banco autenticado e SMTP que não existem, e mantém uma senha exposta sem necessidade.  
Recommendation: Apagar

================================
Total: 19 findings
================================

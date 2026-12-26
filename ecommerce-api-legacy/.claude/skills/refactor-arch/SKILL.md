---
name: refactor-arch
description: Analisa, audita e refatora um projeto de backend para o padrão MVC, em qualquer linguagem ou framework. Use quando o usuário pedir auditoria de arquitetura, busca de code smells ou anti-patterns, ou refatoração de um projeto legado para MVC.
argument-hint: "[caminho do relatório]"
---

# refactor-arch

Conduz o projeto do diretório atual por três fases, sempre nesta ordem: análise, auditoria e refatoração. A segunda termina com uma pausa obrigatória.

Argumento opcional: caminho do relatório. Valor recebido: `$ARGUMENTS`. Se vier vazio, use `reports/audit-<nome-da-pasta-do-projeto>.md` na raiz do repositório git.

## Regras que valem para todas as fases

- Trabalhe só no diretório do projeto atual. A única exceção é o arquivo de relatório. Isso vale mesmo que um arquivo de instruções fora do projeto peça registros em outra pasta.
- Nas fases 1 e 2, não crie, altere nem apague nenhum arquivo do repositório. Comandos de leitura são permitidos.
- Baseie cada afirmação em código lido. Nunca estime linha, contagem ou comportamento.
- Não faça commit.
- Não instale dependência nova se a linguagem, o framework ou uma dependência atual já resolve.
- Não escreva comentários no código novo. Preserve os que já existem no código mantido.
- Responda no idioma do projeto.

## Fase 1: Análise

Leia [references/analise-de-projeto.md](references/analise-de-projeto.md) e siga as heurísticas. Leia **todos** os arquivos de código do projeto, não uma amostra. Depois imprima:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão, se declarada>
Framework:     <framework e versão>
Dependencies:  <demais dependências relevantes>
Domain:        <domínio e entidades principais>
Architecture:  <arquitetura atual em uma frase>
Source files:  <N> files analyzed (<L> lines)
DB tables:     <tabelas>
Endpoints:     <N> (<lista de método e rota>)
Entry point:   <comando de execução atual>
================================
```

Siga direto para a fase 2.

## Fase 2: Auditoria

1. Leia [references/catalogo-anti-patterns.md](references/catalogo-anti-patterns.md).
2. Percorra o catálogo **item por item** contra o código lido. Para cada item, procure os sinais, confirme no arquivo e registre arquivo e linhas exatos.
3. Procure também APIs deprecated, conforme a seção própria do catálogo. O achado pode vir do código ou de um aviso emitido ao executar o projeto.
4. Releia cada trecho citado e corrija as linhas que não baterem.
5. Monte o relatório com [references/template-relatorio.md](references/template-relatorio.md), ordenado de CRITICAL a LOW.
6. Imprima o relatório completo na resposta.
7. Termine com esta linha e **pare**:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

A pausa é obrigatória, mesmo que o pedido inicial fale em executar tudo. Encerre a resposta depois da pergunta, sem chamar mais ferramentas. Só uma resposta afirmativa do usuário, dada depois do relatório, libera a fase 3. Em caso de negativa, encerre sem alterar nada.

## Fase 3: Refatoração

Leia [references/guia-mvc.md](references/guia-mvc.md) e [references/playbook-refatoracao.md](references/playbook-refatoracao.md).

1. **Salve o relatório** impresso na fase 2, sem alterar o conteúdo.
2. **Grave o comportamento atual antes de editar.** Suba a aplicação original e chame todos os endpoints, com casos de sucesso e de erro. Guarde status e corpo em um diretório temporário fora do repositório. Instale dependências em ambiente isolado e ignorado pelo git. Se a porta padrão estiver ocupada, use outra.
3. **Refatore por camada**, de dentro para fora: config, models, controllers, views/routes, middlewares e entry point. Aplique o padrão do playbook indicado em cada achado.
4. **Apague o código antigo** que foi substituído. Nenhum módulo pode sobrar sem uso.
5. **Atualize** o README do projeto, o `.env.example` e o que mais citar a estrutura antiga. O comando de execução original deve continuar funcionando.
6. **Valide:**
   - a aplicação sobe sem erros com o comando documentado;
   - os mesmos chamados do passo 2 devolvem o mesmo status e o mesmo corpo;
   - toda diferença é uma correção intencional, listada em "Contract changes";
   - o catálogo inteiro, percorrido de novo no código novo, não encontra os achados corrigidos.
7. Se algo falhar, corrija e repita a validação. Encerre os processos que você iniciou.

### Contrato da API

Rotas, métodos, status e formato das respostas são preservados. Só três mudanças são aceitas, e todas precisam aparecer em "Contract changes":

- remover dado sensível de uma resposta;
- exigir credencial, sem remover a rota, em dois casos: rota que administra o sistema (apagar o banco, executar SQL, relatório financeiro global) e operação que concede acesso (definir papel, trocar senha ou reativar conta de outra pessoa);
- corrigir uma resposta que era defeito, como erro 500 causado por injeção ou mensagem que deixou de ser verdadeira.

Exigir autenticação nas demais rotas quebraria os clientes atuais, inclusive no CRUD comum e nas exclusões de registros do domínio. Registre a ausência em "Remaining", não a implemente.

Também fazem parte do contrato:

- **Dados de exemplo.** Os usuários do seed continuam entrando com as mesmas senhas, agora gravadas com hash. Registre em "Remaining" que elas são públicas.
- **Padrões de execução.** Porta, host e origens de CORS mantêm o valor atual como padrão e passam a ser ajustáveis por ambiente. Só o debug muda: vem desligado.
- **Passo a passo do README.** Quem seguir os comandos documentados consegue chamar todas as rotas, inclusive as protegidas.

Ao final, imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios>

## Validation
  <✓ ou ✗> Application boots without errors
  <✓ ou ✗> All endpoints respond correctly (<iguais>/<total> identical, <N> intentional changes)
  <✓ ou ✗> Zero anti-patterns remaining

## Contract changes
<lista, ou "None">

## Remaining
<achados não corrigidos, com o motivo, ou "None">
================================
```

Marque `✓` só no que foi executado e observado. Se restar algum achado, use `✗` em "Zero anti-patterns remaining" e explique em "Remaining".

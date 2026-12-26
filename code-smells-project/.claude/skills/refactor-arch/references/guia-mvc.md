# Guia da arquitetura alvo: MVC

## Camadas

| Camada | Faz | Não faz |
|---|---|---|
| **Config** | Lê variáveis de ambiente, define padrões e falha cedo quando falta algo obrigatório | Guardar segredo no código |
| **Models** | Acesso a dados, transações e regras do domínio (cálculo, estado válido, invariantes) | Conhecer requisição, resposta ou status HTTP |
| **Controllers** | Conduzem o fluxo: recebem dados já extraídos, validam, chamam models e devolvem o resultado | SQL, cálculo de negócio ou formatação de resposta HTTP |
| **Views / Routes** | Mapeiam método e rota, extraem parâmetros, serializam a saída e escolhem o status | Regra de negócio ou acesso a dados |
| **Middlewares** | Tratamento de erros, autenticação, log de requisição | Regra de negócio |
| **Entry point** | Composition root: cria a app, liga as camadas e inicia o servidor | Definir rotas ou regras |

## Sentido das dependências

```
entry point -> views/routes -> controllers -> models -> banco
                    config <- todas as camadas
```

Nenhuma camada importa a que está à esquerda dela. Models não importam o framework web, exceto quando o ORM é uma extensão dele.

## Estrutura de pastas

**Projeto sem camadas:**

```
<entrada original>        composition root, no mesmo caminho de antes
src/
├── config/
├── models/               um arquivo por entidade
├── controllers/          um arquivo por domínio
├── views/                rotas e serialização, um arquivo por domínio
└── middlewares/
```

**Projeto com camadas parciais:** preserve as pastas e os nomes atuais e crie só o que falta. `routes/` cumpre o papel de Views. Uma camada `services/` já existente continua onde está. Mudar tudo de lugar aumenta o diff sem ganho.

O entry point fica no caminho original para que o comando de execução não mude.

## Regras

1. **Domínio por arquivo.** Produto, usuário e pedido não dividem o mesmo model.
2. **Injeção pela borda.** O entry point cria as dependências e as entrega. Classes não instanciam banco nem serviços externos.
3. **Conexão com dono.** A conexão pertence à requisição, ao pool ou à instância injetada. Nunca a uma variável global mutável.
4. **Erro por exceção de domínio.** Models e controllers lançam exceções com significado (`NotFound`, `ValidationError`). O middleware as converte em resposta, no formato que a API já usava.
5. **Erro inesperado não vaza.** O detalhe vai para o log. O cliente recebe uma mensagem genérica.
6. **Validação em um só lugar.** A criação e a atualização compartilham regras e constantes.
7. **Serialização explícita.** Cada entidade tem uma função que escolhe os campos públicos. Nunca devolva a linha inteira do banco.
8. **Escritas relacionadas são atômicas.** Uma transação por caso de uso.
9. **Mesmo idioma e estilo.** Nomes novos seguem a convenção do projeto.

## Proporção

Crie um arquivo só quando ele tiver um papel real. Interface com uma implementação, camada que só repassa chamadas e pasta com um arquivo vazio são problemas novos, não arquitetura.

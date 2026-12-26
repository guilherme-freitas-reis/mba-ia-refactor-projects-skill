# Template do relatório de auditoria

Use esta estrutura sem mudar títulos, ordem ou formato.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | <L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [<SEVERIDADE>] <nome do anti-pattern> (<ID do catálogo>)
File: <arquivo>:<linha inicial>-<linha final>
Description: <o que o código faz, com o trecho ou nome relevante>
Impact: <consequência concreta neste projeto>
Recommendation: <o que fazer> (<ID do playbook>)

...

================================
Total: <n> findings
================================
```

## Regras de preenchimento

- **Ordem:** CRITICAL, HIGH, MEDIUM, LOW. Dentro da mesma severidade, do maior impacto para o menor.
- **File:** caminho relativo ao projeto e linhas exatas. Para o mesmo problema em vários pontos, crie um achado e liste os locais separados por vírgula.
- **Um achado por causa.** Dez queries concatenadas são um achado com dez locais, não dez achados.
- **Description:** cite nomes de funções, rotas ou variáveis. "Código ruim" não é descrição.
- **Impact:** diga o que acontece neste sistema, não a definição do anti-pattern.
- **Segredos:** mostre só o começo do valor, seguido de `***`. O relatório vai para o repositório.
- **Summary e Total:** conte os achados escritos e confira se os números batem.
- **Sem achado em uma severidade:** escreva `0`. Não invente para preencher.

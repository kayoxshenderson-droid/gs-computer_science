# Citizen Assist AI: Módulo de Decisão Lógica ("Sou obrigado a votar?")

Projeto da Global Solution 2026.2 (FIAP), disciplina de Computer Science.

O projeto transforma as regras da Constituição sobre voto obrigatório e facultativo (CF/88, art. 14, §§ 1º e 2º) em expressões booleanas. As expressões foram simplificadas com mapa de Karnaugh e implementadas de duas formas: um programa em Python e um simulador visual do circuito lógico em HTML.

> Protótipo acadêmico. Não é um canal oficial da Justiça Eleitoral.

## Variáveis de entrada (na data da eleição)

| Bit | 1 | 0 |
|---|---|---|
| A | 18 anos ou mais | 16 ou 17 anos |
| B | 70 anos ou mais | menos de 70 anos |
| C | alfabetizado(a) | analfabeto(a) |
| D | conscrito em serviço militar obrigatório | não |

A combinação A=0 e B=1 é impossível (don't care) e é rejeitada como entrada inválida.

## Saídas

| Saída | Expressão | Significado |
|---|---|---|
| O | A·B'·C·D' | voto obrigatório |
| F | (D + A·B'·C)' = A'D' + BD' + C'D' | voto facultativo |
| I | D | alistamento impedido (conscrito) |

## Como executar

Python 3.8 ou superior. Não precisa de bibliotecas externas.

```bash
python citizen_assist_voto.py              # menu interativo
python citizen_assist_voto.py --bits 1010  # avalia A B C D direto
python citizen_assist_voto.py --testar     # valida as 16 combinações
```

O modo `--testar` confere as 12 combinações válidas, verifica que as 4 combinações impossíveis são rejeitadas e testa entradas malformadas.

## Simulador do circuito

Abra `simulador_circuito.html` no navegador. Dá para clicar nas chaves A, B, C e D ou digitar os 4 bits e clicar em "Aplicar".

Atalho por URL: `simulador_circuito.html?bits=1100`

## Arquivos

- `citizen_assist_voto.py`: programa
- `simulador_circuito.html`: simulador gráfico dos circuitos
- `Relatorio_GS26_2_Citizen_Assist_AI.pdf`: relatório técnico
- `prints/`: telas dos testes, do simulador, dos circuitos e do mapa de Karnaugh
- `LEIA-ME.txt`: instruções resumidas

## Autor

Kayo Henderson, Ciência da Computação, FIAP.

## Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE).

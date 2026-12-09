# Skill /diagnostico (OAK Agência)

Skill do Claude Code que faz o diagnóstico rápido de um cliente com os dados do dash da OAK
(https://dash.oakagencia.com.br): o que mudou contra o período anterior, por quê, problemas de
rastreamento e conexão, e o que fazer. Só lê (`GET /api/diagnostico`) e sugere; nunca mexe em
campanha.

## Precisa de
- Claude Code, Python 3.
- A chave pessoal do dash em `~/.oak/report-key.txt` (página **Skills** do dash; a mesma da skill
  `/relatorio-mensal`). Qualquer conta com acesso ao cliente pode rodar.

## Instalar
Clone este repositório em `~/.claude/skills/diagnostico` (Windows:
`%USERPROFILE%\.claude\skills\diagnostico`) e reinicie o Claude Code. Não tem dependências além do
Python.

## Usar
`/diagnostico Pacifiq` ou "o que aconteceu com a Braga essa semana?". Padrão: últimos 7 dias fechados
contra os 7 anteriores; dá para pedir outro período ("últimos 14 dias", "de 01/12 a 07/12").

O script sozinho:
```
python scripts/diagnostico.py listar
python scripts/diagnostico.py rodar pacifiq --dias 7 --saida .
```

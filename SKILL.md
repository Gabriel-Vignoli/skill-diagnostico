---
name: diagnostico
description: Diagnóstico rápido de um cliente da OAK Agência com os dados do dash (Meta Ads, Google Ads, GA4, Search Console, Merchant e loja): o que mudou contra o período anterior, por quê, problemas de rastreamento e conexão, e o que fazer. Só lê e sugere, nunca mexe em campanha. Use quando pedirem "/diagnostico <cliente>", "diagnóstico da <cliente>", "o que aconteceu com a <cliente>", "por que caiu a <cliente>", "como está a <cliente> essa semana" ou similar. Usa a chave pessoal do dash (página Skills).
---

# Diagnóstico de cliente no dash da OAK

A pessoa quer saber, em menos de 1 minuto: **o que mudou, por quê e o que fazer**. Você puxa os
números do dash com `scripts/diagnostico.py`, interpreta com as regras abaixo e responde no chat.
**Só lê e sugere.** Nunca pause, ative ou mude orçamento: isso é com a pessoa, no dash ou nas
plataformas.

Pasta da skill: a pasta deste arquivo. Nos comandos, `python` pode ser `py` no Windows ou `python3`
no macOS.

## 1. Conferir o ambiente (sempre)

Se algo falhar, pare e explique em português simples o que falta. Não finja que deu certo.

1. **Python 3**: `python --version`. Sem Python, oriente como na skill de relatório (página Skills do
   dash, passo 1).
2. **Chave**: confira só se `~/.oak/report-key.txt` existe (Windows:
   `Test-Path "$HOME\.oak\report-key.txt"`), **sem abrir, mostrar ou copiar o conteúdo**. Sem chave:
   "No dash, abra a página Skills e gere a sua chave (o comando vai no PowerShell ou no Terminal, não
   aqui no chat)." Nunca peça a chave no chat.

## 2. Entender o pedido

- **Cliente**: `python "<pasta>/scripts/diagnostico.py" listar` e ache o slug pelo nome ("Braga" →
  `braga-camisaria`). Na dúvida, pergunte uma vez mostrando a lista.
- **Período**: padrão **últimos 7 dias fechados** (até ontem), contra os 7 anteriores. "Últimos 14
  dias" → `--dias 14`; datas → `--de AAAA-MM-DD --ate AAAA-MM-DD`. Máximo 90 dias.

## 3. Puxar os números

```
python "<pasta>/scripts/diagnostico.py" rodar <slug> [--dias N | --de ... --ate ...] --saida "<pasta de trabalho>"
```

Use como `--saida` o diretório de trabalho da sessão ou o scratchpad. O script imprime um resumo
(módulos principais, top 10 campanhas e top 5 anúncios) e salva a resposta inteira em
`arquivo_completo`. Abra o arquivo completo só se precisar explicar uma mudança pelos detalhes
(`google_terms`, `google_adgroups`, `ga4_channels`, `tray_ec`/`tray_mk`, `shopify_ec`/`shopify_sb`).

Erros: 401 = chave inválida (gerar outra na página Skills); 403 = sem acesso ao cliente ou chave
antiga (o dash explica); 404 = slug errado; 429 = esperar 15 minutos. Não tente contornar.

O que vem: `totais.<módulo>.<métrica>` = `{atual, anterior, variacao}` (% ; `null` sem base),
`diario`, `campanhas`, `anuncios`, `sinais` (`gasto_sem_resultado`, `dias_sem_dado`), `conexoes`
(`status` `ok`/`erro`/`instavel`, `ultima_sync`), `alertas` do período e `metas`.

## 4. Diagnosticar (as regras)

Cada achado precisa de um número que o sustente. Sem número, não entra.

**🔴 Rastreamento ou conexão quebrada** (sempre primeiro):
- `sinais.<meta|google>.gasto_sem_resultado.dias` >= 3 **e** `gasto` >= R$ 50 (ou 50 na moeda do
  cliente): "gastou R$ X em N dias sem nenhuma conversão". Provável tag/pixel quebrado ou conversão
  desligada. Abaixo de R$ 50, no máximo 🟡.
- Conexão com `status` `erro`, ou `ultima_sync` com mais de 2 dias: o número pode estar velho.
  `instavel` é 🟡 (uma falha só; a próxima sync costuma resolver).
- GA4 com sessões zeradas ou queda brusca de conversões com cliques estáveis.

**🟡 / 🟢 Mudanças relevantes**: variação de **20% ou mais** e volume que importe (gasto do período
>= R$ 50, ou pelo menos 10 conversões/pedidos em um dos lados). Olhe nesta ordem: resultado do
negócio (faturamento, pedidos, leads), custo por resultado (`cost_per_conversion`, `cost_per_lead`,
gasto / compras), gasto, tráfego (cliques, sessões, CTR).

**Explique o porquê** descendo um nível: qual campanha ou anúncio puxou a mudança (`campanhas`,
`anuncios`), qual canal (`detalhes_disponiveis` no arquivo completo). Anúncio cansado = frequência
subindo e CTR caindo contra o período anterior.

**Antes de alarmar, confira** (o teste real de 2026-12-09 mostrou cada um):
1. **Data forte no período anterior** (Black Friday, Cyber Week, Natal, Dia das Mães, Dia dos
   Namorados, liquidação): queda de vendas logo depois é esperada. Diga isso, não marque 🔴.
2. **Fonte quebrada no período anterior** (ex.: anterior quase zerado e atual normal, como o GA4 da
   Pacifiq antes de 01/12/2026): a variação não vale. Diga "sem base para comparar".
3. **Detalhamento repete o principal**: `google_types` e `google_adgroups` repetem o `google`; não
   conte a mesma mudança duas vezes.
4. **`dias_sem_dado` em loja** (`tray`, `shopify`, `nuvemshop`) pode ser só dia sem pedido. Em
   Meta/Google/GA4 com gasto ou tráfego normal nos outros dias, é dado faltando.
5. **Volume pequeno**: 3 leads contra 8 é -62%, mas é pouco. Fale em números absolutos.

**Metas**: se houver meta mensal (`metas`), projete o mês pela média diária do período e diga se
está no ritmo. Meta de `roas` = faturamento / gasto.

## 5. Responder

Curto, em português, neste formato:

```
<Cliente> · 02/12 a 08/12 contra 25/11 a 01/12

🔴 Google Ads sem conversões há 7 dias (gasto R$ 231,64). Provável tag de conversão quebrada.
🟡 Meta: compras 213 → 53 (-75%), semana depois da Cyber Week; queda esperada.
🟢 Google: custo por conversão R$ 24,89 → R$ 14,67 (-41%).

O que fazer
1. Conferir a tag de conversão do Google Ads no GTM (Tag Assistant) e a ação de conversão primária.
2. ...

Não deu para ver: Search Console (sem conexão).
```

- No máximo **5 achados** e **5 ações**, em ordem de impacto. Ação concreta: onde mexer e o quê.
- Dinheiro em R$ com vírgula (ou na moeda do cliente, ex.: € na Pacifiq). Datas DD/MM.
- Termine com o que não deu para ver (fonte sem conexão, sem dado, sem base).
- Se estiver tudo normal, diga isso em 2 linhas. Não invente problema.

# Ambas Marcam — Site (Streamlit)

Este projeto cria um site simples que aplica **as métricas do BTTS (Ambas Marcam)** nos jogos do seu dataset.

## Métricas aplicadas
- `BTTS%` dos dois times **≥ 60%** (ajustável)
- Duas médias precisam ser **≥ 1.45** (ajustável):
  - `media_1 = (gols marcados em casa do mandante + gols sofridos fora do visitante) / 2`
  - `media_2 = (gols marcados fora do visitante + gols sofridos em casa do mandante) / 2`
- Opcional: `PL1 + PL2` mínimo

## Como usar (Passo a passo)
1. **Crie um repositório no GitHub** (ex.: `ambas-site`).
2. Envie estes arquivos: `app.py`, `requirements.txt`, `sample_data.csv` e este `README.md`.
3. **(Opcional) Google Sheets como fonte de dados**
   - Abra sua planilha com as colunas:
     ```
     league,date,home,away,btts_home,btts_away,g_for_home,g_against_home,g_for_away,g_against_away,pl1,pl2,odds_btts_yes
     ```
   - Publique como CSV:
     - Arquivo → Compartilhar → Publicar na Web → escolher CSV
     - Ou compartilhe e troque o final do link: `/edit` → `/export?format=csv`
4. **Deploy grátis no Streamlit Cloud**
   - Acesse https://share.streamlit.io
   - Conecte ao seu GitHub, escolha o repositório e o arquivo principal `app.py`
   - Clique em Deploy
5. **Usando o site**
   - No menu lateral, cole a **URL do CSV** da sua planilha
   - Ajuste os parâmetros (BTTS mínimo, médias, PL, odd mínima)
   - Veja os jogos filtrados e baixe o CSV.

## Dicas
- O arquivo `sample_data.csv` serve para testes. Substitua pela sua fonte real.
- Se quiser integrar scraping, adicione um script que popula um CSV com os dados antes de carregar no app.

Boa sorte e bons greens! ⚽

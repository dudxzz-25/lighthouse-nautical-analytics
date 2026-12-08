# Lighthouse Nautical Analytics — Data Analytics Case Study

[![CI](https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml)

An end-to-end technical challenge covering retail data exploration, PostgreSQL ingestion, customer analysis, demand forecasting, product recommendations and dashboard reporting.

![Dashboard overview](assets/dashboard_overview.png)

**Business use case:** identify customer loyalty patterns, evaluate physical-store sales by weekday, estimate demand and discover related products.

## Deliverables

- SQL exploratory analysis and relational database schema.
- Python scripts for schema generation, CSV ingestion, moving-average forecasting and item-to-item cosine similarity.
- Aggregated analytical outputs and dashboard/report files.

**Stack:** Python, Pandas, PostgreSQL, SQL, scikit-learn.

## Reproduce with authorized source data

```bash
pip install -r requirements.txt
python src/generate_schema.py data/raw sql/02_schema.sql
```

Configure PostgreSQL using environment variables (see `.env.example`) and create the appropriate schema before running:

```bash
python src/load_csvs.py data/raw
python src/forecast.py data/raw
python src/recommender.py data/raw
```

The raw source files are intentionally not included. Review [data instructions](data/README.md) before running. Published reports and aggregated outputs can be inspected without reproducing the entire pipeline.

**Scope:** portfolio technical challenge, not employment or client work for the organization behind it. Some report labels remain in Portuguese.

[Leia a documentação em português](#português-brasil)

---

## Português (Brasil)

# LH Nautical - Data Analytics Challenge

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-Analytics-3776AB?logo=python&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white">
  <img alt="Machine Learning" src="https://img.shields.io/badge/ML-Forecast%20%26%20Recommendation-F7931E">
  <a href="https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml/badge.svg"></a>
</p>


[![CI](https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/dudxzz-25/lighthouse-nautical-analytics/actions/workflows/ci.yml)

Projeto de portfólio baseado em um desafio técnico de dados, reorganizado para apresentar uma solução end-to-end com **Python, SQL, PostgreSQL, análise exploratória, previsão de demanda, recomendação e dashboard**.

> Este repositório representa uma solução de desafio técnico e **não** uma experiência profissional na empresa responsável pelo processo seletivo.

<p align="center">
  <img src="assets/dashboard_overview.png" alt="Visão geral do dashboard LH Nautical" width="100%">
</p>

## Visão geral

O projeto trabalha com um cenário de e-commerce e operações náuticas. A solução cobre desde a estruturação dos dados até análises de negócio e modelos simples de previsão e recomendação.

Principais entregas:

- EDA da base de pedidos;
- inferência automática de tipos e geração de schema PostgreSQL;
- carga de arquivos CSV para PostgreSQL;
- análise de clientes fiéis;
- calendário completo para análise de vendas físicas;
- previsão de demanda com média móvel de 3 meses;
- recomendação item-to-item por similaridade de cosseno;
- dashboard executivo e relatório analítico.

## Resultados principais

| Indicador | Resultado |
|---|---:|
| Pedidos analisados | **48.998** |
| Ticket médio | **R$ 28.704,99** |
| Menor pedido | **R$ 32,62** |
| Maior pedido | **R$ 127.262,02** |
| Período da tabela `orders` | **01/01/2020 - 31/12/2026** |
| Menor média de vendas POS | **Quinta-feira - R$ 151.027,72** |
| Previsão Q1/2026 | **149 unidades** |
| MAE da previsão | **19,44 unidades** |
| Produto mais similar ao Motor de Popa 1949 | **Motor de Popa 5331** |
| Similaridade de cosseno | **0,2566** |

## Análises

### 1. EDA

A tabela `orders` contém 48.998 registros. A análise inicial avaliou período, valores mínimo/máximo/médio e consistência dos campos principais.

O maior pedido, de R$ 127.262,02, está significativamente acima do ticket médio e foi tratado como um ponto que merece validação em análises mais avançadas.

### 2. PostgreSQL e carga de dados

O projeto inclui um gerador de schema que percorre os CSVs e infere tipos como `BOOLEAN`, `BIGINT`, `NUMERIC`, `DATE`, `TIMESTAMP` e `TEXT`.

A versão de portfólio também preserva como texto campos identificadores que não devem sofrer operações matemáticas, como CPF/CNPJ, telefone, códigos e chaves.

A carga utiliza `COPY FROM STDIN` via `psycopg2`, com parâmetros de conexão definidos por variáveis de ambiente.

### 3. Clientes fiéis

Foram considerados clientes com compras em **13 ou mais categorias distintas**, ordenados pelo maior ticket médio.

No Top 10, a categoria com maior volume comprado foi **Hélices**, com **492 itens**.

### 4. Calendário e vendas em lojas físicas

Para não superestimar as médias, a análise cria um calendário diário e considera **R$ 0,00** nos dias sem vendas POS.

Usando o corte reproduzível de **16/08/2026**, quinta-feira apresentou a menor média: **R$ 151.027,72**.

### 5. Previsão de demanda

Para o produto **Bússola de Bordo 702**, foi utilizado um baseline de média móvel dos três meses anteriores.

| Mês | Previsto | Real | Erro absoluto |
|---|---:|---:|---:|
| Jan/2026 | 38,67 | 79 | 40,33 |
| Fev/2026 | 53,67 | 68 | 14,33 |
| Mar/2026 | 56,33 | 60 | 3,67 |

A previsão total do trimestre foi de aproximadamente **149 unidades**, com **MAE de 19,44**.

### 6. Sistema de recomendação

Foi construída uma matriz binária **cliente x produto** (`1` quando o cliente já comprou o produto) e calculada a similaridade de cosseno entre os vetores dos produtos.

Top 5 itens similares ao **Motor de Popa 1949**:

| Ranking | Produto | Similaridade |
|---:|---|---:|
| 1 | Motor de Popa 5331 | 0,2566 |
| 2 | Cabo Náutico 2105 | 0,2562 |
| 3 | Vela Mestra 1913 | 0,2558 |
| 4 | Cabo Náutico 9048 | 0,2393 |
| 5 | GPS Plotter 6249 | 0,2377 |

## Estrutura

```text
lighthouse-nautical-analytics/
├── assets/
│   └── dashboard_overview.png
├── data/
│   ├── README.md
│   └── raw/
│       └── .gitkeep
├── outputs/
│   ├── forecast_q1_2026.csv
│   ├── key_metrics.csv
│   ├── loyal_customers.csv
│   ├── pos_weekday_average.csv
│   ├── recommendations.csv
│   └── top_categories_loyal_customers.csv
├── reports/
│   ├── dashboard_lighthouse.pdf
│   ├── dashboard_lighthouse.xlsx
│   └── relatorio_analitico_lighthouse.pdf
├── sql/
│   ├── 01_eda_orders.sql
│   ├── 02_schema.sql
│   ├── 04_loyal_customers.sql
│   ├── 05_pos_calendar.sql
│   └── 05_pos_weekday_average.sql
├── src/
│   ├── forecast.py
│   ├── generate_schema.py
│   ├── load_csvs.py
│   └── recommender.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Como executar

### 1. Ambiente Python

```bash
python -m venv .venv
```

No Windows:

```bash
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

### 2. Dados

Os CSVs originais do desafio **não são versionados neste repositório**. Coloque os arquivos autorizados em:

```text
data/raw/
```

### 3. Gerar o schema PostgreSQL

```bash
python src/generate_schema.py data/raw sql/02_schema.sql
```

### 4. Carregar os CSVs no PostgreSQL

Defina as variáveis de ambiente conforme `.env.example` e execute:

```bash
python src/load_csvs.py data/raw
```

### 5. Previsão

```bash
python src/forecast.py data/raw
```

### 6. Recomendação

```bash
python src/recommender.py data/raw
```

## Dashboard e relatório

Os materiais finais estão em `reports/`:

- `dashboard_lighthouse.xlsx`: dashboard com visão executiva e abas detalhadas;
- `dashboard_lighthouse.pdf`: versão exportada do dashboard;
- `relatorio_analitico_lighthouse.pdf`: síntese dos principais resultados e limitações.

## Limitações

- O baseline de previsão por média móvel é simples e interpretável, mas não modela sazonalidade, tendência complexa ou mudanças bruscas de demanda.
- O recomendador usa apenas histórico binário de compra; não incorpora preço, categoria, perfil do cliente ou atributos do produto.
- Produtos novos e clientes com pouco histórico tendem a ter menor qualidade de recomendação.
- Os dados brutos fornecidos para o desafio não são redistribuídos aqui até haver autorização explícita para publicação.

## Tecnologias

`Python` · `Pandas` · `scikit-learn` · `SQL` · `PostgreSQL` · `psycopg2` · `Excel` · `Git`

## Contexto de portfólio

Este repositório é uma versão reorganizada da solução desenvolvida para o **Desafio Lighthouse / LH Nautical**. O objetivo é demonstrar raciocínio analítico, SQL, Python, modelagem de dados, previsão, recomendação e comunicação de resultados.


---

Desenvolvido por **Eduardo de Toledo Dias**.

[Portfólio](https://dudxzz-25.github.io/portfolio-web/) · [GitHub](https://github.com/dudxzz-25) · [LinkedIn](https://www.linkedin.com/in/eduardo-de-toledo-dias-880b9834b/)

## Segurança, qualidade e limitações operacionais

As credenciais PostgreSQL são fornecidas por variáveis de ambiente; use uma conta de menor privilégio e nunca versione senhas ou CSVs privados. A carga rejeita nomes de tabelas vazios ou duplicados após normalização. Relatórios e outputs precisam de revisão de privacidade antes de divulgação; o repositório não inclui os CSVs brutos, portanto a reprodução integral exige uma fonte de dados autorizada.

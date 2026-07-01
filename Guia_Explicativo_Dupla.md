# 📖 Guia Completo do Projeto: Previsão de Demanda e Estoque V2.0
*(Material de estudo e alinhamento para a apresentação em dupla)*

---

## 🎯 1. Visão Geral: O que é o nosso projeto?

Nosso trabalho é o **Sistema de Previsão de Demanda e Estoque (Versão 2.0 Multiclasse)**, desenvolvido para a disciplina de Inteligência Artificial da **UFOPA**.

### Qual é o problema real que estamos resolvendo?
Imagine um restaurante ou bar. A gestão de estoque é um desafio diário complexo:
* Se o estabelecimento compra **Cerveja** ou **Pratos Feitos** de menos antes de um fim de semana ensolarado ou feriado, falta produto, gerando prejuízo financeiro e insatisfação dos clientes.
* Se compra em excesso e ocorre uma semana chuvosa, sobra mercadoria, ingredientes estragam e o capital de giro fica imobilizado no estoque.

### A nossa solução:
Criamos um sistema inteligente capaz de **prever a quantidade exata de vendas para 4 produtos específicos** nos próximos 7 dias:
1. 🍺 **Cerveja 600ml**
2. 🥤 **Refrigerante 2L**
3. 🍟 **Porção de Fritas**
4. 🍛 **Prato Feito (PF)**

Para alcançar alta precisão preditiva, o sistema integra **Inteligência Artificial (Random Forest)** com dados meteorológicos em tempo real via **API de Clima (Open-Meteo)** e o **Calendário Oficial de Feriados Nacionais (`holidays`)**.

---

## 🏗️ 2. Arquitetura do Sistema: Como o projeto está estruturado?

O projeto é estruturado em 3 arquivos principais que atuam em um fluxo de dados contínuo (pipeline):

```
[ data_generator.py ] ➔ Gera o histórico sintético de vendas de 2 anos (dataset_vendas.csv)
          ⬇️
[ model_pipeline.py ] ➔ Treina os algoritmos de IA e salva o dicionário de modelos (demand_model.pkl)
          ⬇️
[ app.py ]            ➔ Interface visual interativa (Streamlit) com APIs de Clima em tempo real
```

---

## 💻 3. Mergulho Detalhado no Código (Arquivo por Arquivo)

### 📂 Arquivo 1: `data_generator.py` (Gerador de Dados Sintéticos)
Como não dispomos do banco de dados real de 2 anos de um restaurante, criamos um gerador estatístico que simula o comportamento diário de vendas durante **730 dias** (2 anos).

* **Principais Mecanismos:**
  * **Feriados Nacionais:** Utiliza a biblioteca oficial `holidays.BR()` para marcar dias de feriado automaticamente.
  * **Datas Comemorativas:** A função `is_data_comemorativa(d)` identifica dias de pico de consumo em restaurantes (Dia das Mães, Dia dos Namorados, Dia dos Pais, Black Friday).
  * **Dias de Pagamento:** Simula o efeito do salário no bolso dos clientes (dias 5, 6, 20 e 21 de cada mês).
  * **Clima:** Sorteia probabilisticamente o clima diário (`Ensolarado`, `Chuvoso`, `Nublado`).

* **Lógica de Demanda por Produto:**
  No laço principal (`for date in dates:`), modelamos regras de negócio adicionando variação aleatória através de uma **distribuição normal (`np.random.normal`)**:
  * 🍺 **Cerveja 600ml:** Pico às sextas e sábados (base 100). Em dias ensolarados, sobe +40% (`* 1.4`). Em dias chuvosos, reduz à metade (`* 0.5`). Feriados e dias de pagamento também impulsionam as vendas.
  * 🥤 **Refrigerante 2L:** Maior saída aos domingos (almoço familiar) e picos acentuados em datas comemorativas (`* 1.4`).
  * 🍟 **Porção de Fritas:** Possui correlação direta com a cerveja (calculada como ~40% do volume de cerveja vendido).
  * 🍛 **Prato Feito (PF):** Alta demanda de segunda a sexta-feira no almoço comercial (base 80). Em feriados reduz (`* 0.4`), mas em datas como Dia das Mães/Namorados multiplica por 3 (`* 3.0`).
* **Saída:** Exporta o histórico estruturado para o arquivo `dataset_vendas.csv`.

---

### 📂 Arquivo 2: `model_pipeline.py` (Treinamento da Inteligência Artificial)
Responsável por carregar o dataset histórico e treinar os modelos preditivos para cada item do cardápio.

* **Por que o algoritmo `Random Forest Regressor`?**
  * Diferente de modelos lineares simples, a **Floresta Aleatória (`Random Forest`)** é um conjunto de múltiplas árvores de decisão (`n_estimators=100`) que aprendem relações não-lineares e interações complexas (ex.: *Sábado + Ensolarado + Dia de Pagamento*). É robusto contra *overfitting* e ideal para previsão de demanda mista.

* **Tratamento de Dados (Pré-processamento):**
  * Entradas (`X`): `Dia_da_Semana`, `Dia_do_Mes`, `Clima`, `Dia_de_Pagamento`, `Feriado`, `Data_Comemorativa`.
  * Como o atributo `Clima` é categórico em texto, utilizamos um **`ColumnTransformer` com `OneHotEncoder`**, que converte as palavras em variáveis numéricas binárias (0 e 1) de forma automatizada no Pipeline.

* **Abordagem Multiclasse:**
  * Treinamos **4 pipelines independentes** (um para cada produto do vetor `targets`).
  * A divisão dos dados segue o padrão **80% para treino** e **20% para teste** (`train_test_split`).
  * O desempenho é validado via métricas de erro estatístico: **MAE (Erro Médio Absoluto)** e **R² (Coeficiente de Determinação)**.
* **Saída:** O dicionário contendo os 4 modelos treinados é serializado e salvo no arquivo `demand_model.pkl` através da biblioteca `joblib`.

---

### 📂 Arquivo 3: `app.py` (Dashboard Interativo e Integração com APIs)
Interface gráfica de usuário em formato de painel web, desenvolvida com **Streamlit** e visualizações de dados via **Plotly**.

* **Integração com API Meteorológica em Tempo Real (`get_weather_forecast`):**
  * O usuário não precisa informar manualmente a previsão do tempo para a próxima semana.
  * O sistema executa requisições HTTP (`requests.get`) à API gratuita **Open-Meteo**.
  * Através do geocoding (`search_locations`), busca-se a latitude e longitude da cidade selecionada (ex.: Santarém, PA). A aplicação baixa a previsão diária de chuva (mm) e os códigos meteorológicos, classificando automaticamente cada um dos próximos 7 dias em *Ensolarado*, *Nublado* ou *Chuvoso*.

* **Simulação Preditiva de Demanda:**
  * Para cada um dos próximos 7 dias, a aplicação compila os parâmetros reais do calendário (verificando feriados dinamicamente com a biblioteca `holidays`) e o clima da API.
  * Esses dados são processados pelos modelos carregados de `demand_model.pkl`, retornando a previsão de vendas diárias para os 4 produtos.

* **Geração da Lista Semanal de Reposição de Estoque:**
  * A ferramenta traduz a previsão estatística em decisão acionável de gestão:
    1. Soma a demanda prevista dos próximos 7 dias por produto.
    2. Adiciona uma **Margem de Segurança** (%) ajustável na interface pelo usuário para imprevistos.
    3. Subtrai o **Estoque Atual** informado na barra lateral.
    4. Retorna a **quantidade exata sugerida para compra imediata**, evitando tanto a ruptura de estoque quanto o desperdício.

---

## 🚀 4. Resumo das Tecnologias Utilizadas

* **Python:** Linguagem base de programação.
* **Pandas & NumPy:** Manipulação de estruturas de dados e modelagem estatística.
* **Scikit-Learn:** Construção e avaliação dos modelos de Inteligência Artificial (`Random Forest Regressor`, `OneHotEncoder`).
* **Joblib:** Serialização e salvamento dos modelos de ML em disco.
* **Streamlit:** Framework de interface web interativa.
* **Plotly Express:** Biblioteca de gráficos interativos e dinâmicos.
* **Requests:** Comunicação web e consumo de APIs REST (Open-Meteo).
* **Holidays:** Identificação de feriados nacionais no calendário civil brasileiro.

---

## 🎙️ 5. Sugestão de Divisão para a Apresentação

### 👤 Colega — Introdução, Contexto e Geração dos Dados (~3 a 4 min)
1. **Contexto e Motivação:** Apresentar o problema prático de gestão de estoque em restaurantes e bares (falta de produto vs. desperdício).
2. **Evolução V2.0:** Explicar a migração para o modelo **Multiclasse**, focando na previsão específica de 4 produtos-chave do cardápio.
3. **Engenharia de Dados (`data_generator.py`):** Detalhar como o histórico de 2 anos foi gerado contemplando variáveis comportamentais reais: dias de pagamento, feriados nacionais (`holidays`), datas comemorativas e o impacto do clima no consumo de cada produto.

### 👤 Você — Inteligência Artificial, APIs e Demonstração (~4 a 5 min)
1. **Pipeline de ML (`model_pipeline.py`):** Explicar a escolha do **Random Forest Regressor** pela sua capacidade de capturar padrões complexos e não-lineares, além da utilização do `OneHotEncoder` no Pipeline para pré-processamento do clima.
2. **Apresentação Prática (`app.py`):** Demonstrar a interface interativa ao vivo, evidenciando:
   * A busca de localização conectada à API **Open-Meteo** em tempo real.
   * Os gráficos dinâmicos de tendência diária gerados via **Plotly**.
   * O cálculo automático da **Lista Semanal de Reposição de Estoque**, que aplica margem de segurança sobre a previsão da IA para subsidiar as compras do estabelecimento.

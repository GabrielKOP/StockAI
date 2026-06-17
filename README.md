# Sistema de Previsão de Demanda e Estoque (Versão 2.0 Multiclasse)

Trabalho Final da disciplina de Inteligência Artificial da **Universidade Federal do Oeste do Pará (UFOPA)**.

## Equipe
- [Seu Nome]
- [Nome da Dupla]

---

## Descrição do Projeto
Nesta Versão 2.0, o sistema foi inteiramente reestruturado. Ele prevê a demanda de **produtos específicos** (Cerveja, Fritas, Prato Feito, Refrigerante) integrando IAs independentes (Random Forest Regressor) com chamadas automáticas à APIs de clima em tempo real (**Open-Meteo**) e calendários oficiais de feriados nacionais (**holidays**). A interface conta com um dashboard interativo focado na elaboração da *Lista Semanal de Reposição de Estoque*.

## Como Executar

### 1. Pré-requisitos
Recomenda-se o uso de um ambiente virtual (venv).
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Instalação
Novas bibliotecas gráficas (plotly) e de rede (requests) foram adicionadas.
```bash
pip install -r requirements.txt
```

### 3. Execução
```bash
# A: Gerar histórico Multiclasse para 4 Produtos
python data_generator.py

# B: Treinar 4 IAs Distintas (Modelos Salvos em Dicionário)
python model_pipeline.py

# C: Abrir Painel Interativo de Estoque (com Gráficos e APIs)
streamlit run app.py
```
*(Caso enfrente erro com o comando `streamlit` direto no terminal do VS Code, utilize `python -m streamlit run app.py`)*

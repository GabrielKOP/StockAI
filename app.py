import streamlit as st
import pandas as pd
import joblib
import datetime
import os
import requests
import holidays
import plotly.express as px

# --- CONFIGURAÇÕES DA PÁGINA ---
st.set_page_config(page_title="Previsão de Demanda V2", page_icon="📈", layout="wide")

st.markdown("""
    <style>
    .metric-card { background-color: #f8f9fa; color: #1e1e1e; padding: 20px; border-radius: 8px; border-left: 5px solid #3498db; margin-bottom: 10px; }
    .alert-card { background-color: #fff3cd; color: #856404; padding: 20px; border-radius: 8px; border-left: 5px solid #ffc107; margin-bottom: 10px; }
    .metric-card h4, .metric-card h2, .metric-card p { color: #1e1e1e; }
    .alert-card h4, .alert-card h2, .alert-card p { color: #856404; }
    </style>
""", unsafe_allow_html=True)

st.title("📈 Sistema de Previsão de Demanda de Produtos")
st.markdown("Gestão automatizada de estoque baseada em IA, Clima e Calendário.")

# --- CARREGAMENTO DE MODELOS ---
MODEL_PATH = 'demand_model.pkl'

@st.cache_resource
def load_models():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None

models = load_models()
if not models:
    st.error("⚠️ Modelos não encontrados! Execute o script 'model_pipeline.py' primeiro.")
    st.stop()

# --- FUNÇÕES DE API ---
@st.cache_data(ttl=3600)
def get_weather_forecast(start_date, end_date, lat=-2.4431, lon=-54.7083):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=precipitation_sum,weather_code&start_date={start_date}&end_date={end_date}&timezone=America%2FSao_Paulo"
        resp = requests.get(url)
        resp.raise_for_status()
        data = resp.json()
        
        weather_map = {}
        if 'daily' in data:
            for i, d in enumerate(data['daily']['time']):
                precip = data['daily']['precipitation_sum'][i]
                wcode = data['daily']['weather_code'][i]
                
                # Considera Chuvoso se:
                # - Código >= 61 (Chuva, pancadas, tempestade)
                # - Código >= 51 (Garoa) MAS com volume considerável (>= 1.0mm)
                # - Ou precipitação >= 2.0mm
                if wcode >= 61 or (wcode >= 51 and precip >= 1.0) or precip >= 2.0:
                    clima = "Chuvoso"
                elif wcode in [2, 3, 45, 48] or (wcode >= 51 and precip < 1.0):
                    clima = "Nublado"
                else:
                    clima = "Ensolarado"
                weather_map[d] = clima
        return weather_map
    except Exception as e:
        return {}

@st.cache_data(ttl=86400)
def search_locations(query):
    if not query:
        return []
    try:
        url = "https://geocoding-api.open-meteo.com/v1/search"
        # A API Open-Meteo funciona melhor apenas com o nome da cidade, sem estados ou siglas
        clean_query = query.split(',')[0].split('-')[0].strip()
        params = {'name': clean_query, 'count': 5, 'language': 'pt', 'format': 'json'}
        resp = requests.get(url, params=params)
        data = resp.json()
        if 'results' in data:
            return data['results']
        return []
    except Exception:
        return []

def is_data_comemorativa(d):
    # Dia dos Namorados: 12/06
    if d.month == 6 and d.day == 12: return 1
    # Dia da Mulher: 08/03
    if d.month == 3 and d.day == 8: return 1
    # Dia do Cliente: 15/09
    if d.month == 9 and d.day == 15: return 1
    # Dia das Mães: 2º Domingo de Maio (dias 8 a 14)
    if d.month == 5 and d.weekday() == 6 and 8 <= d.day <= 14: return 1
    # Dia dos Pais: 2º Domingo de Agosto (dias 8 a 14)
    if d.month == 8 and d.weekday() == 6 and 8 <= d.day <= 14: return 1
    # Black Friday: Última sexta de Novembro (dias 24 a 30)
    if d.month == 11 and d.weekday() == 4 and 24 <= d.day <= 30: return 1
    return 0

# --- MODAIS (DIALOGS) ---
@st.dialog("🌧️ Impactos do Clima no Estoque")
def modal_clima(dias_chuva, dias_sol):
    st.write(f"A previsão indica **{dias_chuva} dias de chuva** e **{dias_sol} dias de sol** neste período.")
    st.subheader("Como isso afeta os produtos?")
    st.write("- **Cerveja 600ml:** A demanda cai drasticamente em dias chuvosos (aprox. -50%) e sobe em dias ensolarados (+40%).")
    st.write("- **Prato Feito:** Sofre pouca variação com o clima, pois depende mais do fluxo de trabalhadores almoçando.")
    st.write("- **Refrigerante 2L:** Fica relativamente estável, mas tem leve aumento no calor.")
    st.info("💡 **Recomendação:** Em períodos com muita chuva, evite comprar excesso de bebidas geladas e invista em delivery ou pratos quentes. Se houver muito sol, reforce os freezers com antecedência!")

@st.dialog("📅 Impactos do Calendário no Estoque")
def modal_calendario(tem_feriado, tem_comemorativa):
    if not (tem_feriado or tem_comemorativa):
        st.write("Nenhum evento especial detectado neste período.")
        st.write("As vendas seguirão o ritmo normal da rotina da semana.")
        return

    st.write("A IA detectou os seguintes eventos automáticos neste período:")
    if tem_feriado:
        st.subheader("🎉 Feriados Nacionais")
        st.write("- **Prato Feito:** Queda brusca, empresas fechadas na região.")
        st.write("- **Refrigerante e Cerveja:** Aumento pelo caráter de lazer.")
    if tem_comemorativa:
        st.subheader("💝 Data Comemorativa (ex: Dia das Mães, Namorados)")
        st.write("- **Prato Feito:** Forte alta. Muitas famílias e casais saem para almoçar ou jantar.")
        st.write("- **Refrigerante 2L:** Acompanha o crescimento das refeições em grupo.")

@st.dialog("📊 Análise Detalhada do Produto")
def modal_produto(produto, df_preds):
    st.subheader(f"Produto: {produto}")
    
    # Justificativas lógicas da IA para o produto
    justificativas = {
        "Cerveja 600ml": "A IA prevê saltos de venda aos finais de semana, dias ensolarados e dias de pagamento (5º dia útil/dia 20).",
        "Refrigerante 2L": "A IA associa este produto a famílias, prevendo altas aos domingos e feriados.",
        "Porcao Fritas": "Produto que geralmente acompanha a Cerveja, mas com variações mais suaves. A IA acompanha a tendência de happy hours e finais de semana.",
        "Prato Feito": "Produto voltado para dias úteis (Seg-Sex). A IA prevê forte queda aos fins de semana e feriados."
    }
    
    st.write(f"**Lógica Preditiva:** {justificativas.get(produto, '')}")
    
    # Gráfico individual
    fig = px.line(df_preds, x='Data', y=produto, markers=True, title=f"Previsão de Vendas - {produto}", template="plotly_white")
    fig.update_layout(yaxis_title=f"Vendas Previstas de {produto} (unidades)", xaxis_title="Data")
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabela de dados brutos para o produto
    st.write("**Dados Diários:**")
    df_show = df_preds[['Data', 'Dia_da_Semana_Nome', 'Clima', 'Feriado', produto]].copy()
    df_show = df_show.rename(columns={produto: f'Vendas Previstas de {produto} (unidades)'})
    st.dataframe(df_show, hide_index=True)


# --- INTERFACE DE ENTRADA ---
st.sidebar.header("🗓️ Período de Análise")
date_range = st.sidebar.date_input(
    "Período (Data Inicial e Final)", 
    (datetime.date.today(), datetime.date.today() + datetime.timedelta(days=7))
)

if len(date_range) != 2:
    st.sidebar.warning("Por favor, selecione a data inicial e a data final.")
    st.stop()

start_date, end_date = date_range

if end_date < start_date:
    st.sidebar.error("Erro: Data Final menor que Data Inicial.")
    st.stop()

delta_days = (end_date - start_date).days
if delta_days > 30:
    st.sidebar.error("Erro: Por favor, selecione um intervalo máximo de 30 dias.")
    st.stop()

st.sidebar.header("📍 Localidade (Clima)")
city_query = st.sidebar.text_input("Buscar Cidade ou Local", "Santarém")

# Autofill/Seleção de localidade
locations = search_locations(city_query)

if locations:
    options = {}
    for loc in locations:
        parts = [loc.get('name')]
        if loc.get('admin1'): parts.append(loc.get('admin1'))
        if loc.get('country'): parts.append(loc.get('country'))
        display_name = ", ".join([p for p in parts if p])
        
        if display_name in options:
            display_name += f" (Lat: {loc.get('latitude')})"
            
        options[display_name] = (float(loc.get('latitude')), float(loc.get('longitude')))

    selected_name = st.sidebar.selectbox("Selecione o local exato:", list(options.keys()))
    lat, lon = options[selected_name]
else:
    if city_query:
        st.sidebar.warning("Nenhum local encontrado. Usando padrão.")
    lat, lon = -2.4431, -54.7083

st.sidebar.map(pd.DataFrame({'lat': [lat], 'lon': [lon]}), zoom=10, use_container_width=True)

# --- PROCESSAMENTO AUTOMATIZADO ---
with st.spinner('Consultando APIs e gerando previsões...'):
    br_holidays = holidays.BR()
    weather_dict = get_weather_forecast(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), lat=lat, lon=lon)
    
    dates = [start_date + datetime.timedelta(days=i) for i in range(delta_days + 1)]
    predictions = []
    
    dias_semana_nomes = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    
    for d in dates:
        date_str = d.strftime('%Y-%m-%d')
        dw = d.weekday()
        dm = d.day
        
        clima = weather_dict.get(date_str, "Ensolarado")
        is_holiday = 1 if d in br_holidays else 0
        is_payday = 1 if dm in [5, 6, 20, 21] else 0
        data_comemorativa = is_data_comemorativa(d)
        
        input_df = pd.DataFrame({
            'Dia_da_Semana': [dw], 'Dia_do_Mes': [dm], 
            'Clima': [clima], 'Dia_de_Pagamento': [is_payday], 'Feriado': [is_holiday],
            'Data_Comemorativa': [data_comemorativa]
        })
        
        pred_day = {
            'Data': d, 
            'Dia_da_Semana_Nome': dias_semana_nomes[dw],
            'Clima': clima, 
            'Feriado': "Sim" if is_holiday else "Não",
            'Data_Comemorativa': "Sim" if data_comemorativa else "Não"
        }
        for prod_name, model in models.items():
            friendly_name = prod_name.replace('Vendas_', '').replace('_', ' ')
            pred_day[friendly_name] = int(model.predict(input_df)[0])
            
        predictions.append(pred_day)

    df_preds = pd.DataFrame(predictions)

# --- DESTAQUES E ALERTAS ---
st.header("💡 Destaques da Semana")
col1, col2, col3 = st.columns(3)

produtos = [c for c in df_preds.columns if c not in ['Data', 'Dia_da_Semana_Nome', 'Clima', 'Feriado', 'Data_Comemorativa']]
totais = df_preds[produtos].sum().sort_values(ascending=False)
produto_top = totais.index[0]
total_top = totais.iloc[0]

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <h4>🔥 Campeão de Vendas</h4>
        <h2>{produto_top}</h2>
        <p>Previsão: {total_top} unidades.</p>
    </div>
    """, unsafe_allow_html=True)
    # Justificativa automática baseada no campeão
    justif = "Impulsionado pela rotina da semana" if produto_top == "Prato Feito" else "Impulsionado pelo fim de semana ou calor"
    st.caption(f"*Motivo:* {justif}.")

with col2:
    dias_chuva = len(df_preds[df_preds['Clima'] == 'Chuvoso'])
    dias_sol = len(df_preds[df_preds['Clima'] == 'Ensolarado'])
    st.markdown(f"""
    <div class="metric-card">
        <h4>🌧️ Previsão do Tempo</h4>
        <h2>{dias_chuva} dias chuvosos</h2>
        <p>Restante do período: {delta_days + 1 - dias_chuva} dias sem chuva.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Ver impactos do clima", key="btn_clima", use_container_width=True):
        modal_clima(dias_chuva, dias_sol)

with col3:
    tem_feriado = (df_preds['Feriado'] == 'Sim').any()
    tem_comemorativa = (df_preds['Data_Comemorativa'] == 'Sim').any()
    
    eventos = []
    if tem_feriado: eventos.append("Feriado")
    if tem_comemorativa: eventos.append("Data Especial")
    
    titulo_evento = " + ".join(eventos) if eventos else "Rotina Normal"
    
    st.markdown(f"""
    <div class="alert-card">
        <h4>📅 Calendário</h4>
        <h2>{titulo_evento}</h2>
        <p>A IA analisa o contexto de todos os dias.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Ver impactos do calendário", key="btn_feriado", use_container_width=True):
        modal_calendario(tem_feriado, tem_comemorativa)

st.markdown("---")

# --- LISTAGEM DE PRODUTOS INDIVIDUAIS ---
st.header("🛒 Previsão Resumida por Produto")
st.write("Selecione um produto abaixo para visualizar os detalhes, motivos das variações e gráficos completos.")

cols_produtos = st.columns(len(produtos))

for idx, produto in enumerate(produtos):
    with cols_produtos[idx]:
        total_prod = totais[produto]
        media_diaria = int(total_prod / (delta_days + 1))
        
        st.markdown(f"""
        <div style="background-color: white; padding: 15px; border-radius: 8px; border: 1px solid #ddd; display: flex; flex-direction: column; align-items: center; justify-content: center; margin-bottom: 10px;">
            <h4 style="color: #333; margin-bottom: 5px; text-align: center;">{produto}</h4>
            <h2 style="color: #27ae60; margin: 0; text-align: center;">{total_prod}</h2>
            <p style="color: #777; font-size: 0.9em; margin-top: 5px; text-align: center;">Vendas previstas no período<br>(Média: {media_diaria} unidades/dia)</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(f"Abrir Detalhes", key=f"btn_prod_{idx}", use_container_width=True):
            modal_produto(produto, df_preds)

st.markdown("---")
st.caption("Esta aplicação coleta o clima em tempo real via Open-Meteo e feriados do Brasil para gerar previsões assertivas com IAs especializadas (Random Forest Regressor).")

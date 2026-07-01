import pandas as pd
import numpy as np
import datetime
import random
import holidays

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

def generate_data(num_days=730, output_file='dataset_vendas.csv'):
    """
    Gera um dataset fictício de histórico de vendas de produtos específicos para um restaurante.
    Simula vendas diárias baseadas em clima, dia da semana, dias de pagamento e feriados.
    Produtos: Cerveja 600ml, Refrigerante 2L, Porção de Fritas, Prato Feito.
    """
    print(f"Gerando dataset com {num_days} dias de histórico...")
    
    end_date = datetime.date.today()
    start_date = end_date - datetime.timedelta(days=num_days - 1)
    dates = [start_date + datetime.timedelta(days=i) for i in range(num_days)]
    
    br_holidays = holidays.BR()
    
    weather_options = ['Ensolarado', 'Chuvoso', 'Nublado']
    weather_probs = [0.5, 0.2, 0.3]
    
    data = []
    
    for date in dates:
        day_of_week = date.weekday() # 0 = Segunda, 6 = Domingo
        day_of_month = date.day
        
        weather = np.random.choice(weather_options, p=weather_probs)
        
        # Simula Dia de Pagamento (Quinto dia útil e dia 20) / Aposentadoria (início do mês)
        # Simplificação: consideraremos dias 5, 6, 20 como pagamentos gerais
        is_payday = 1 if day_of_month in [5, 6, 20, 21] else 0
        
        # Feriado usando a biblioteca oficial
        is_holiday = 1 if date in br_holidays else 0
        
        # Datas Comemorativas automáticas
        data_comemorativa = is_data_comemorativa(date)
        
        # Lógica por Produto
        
        # 1. Cerveja 600ml (Alta no calor, fins de semana, pagamentos)
        base_cerveja = 100 if day_of_week in [4, 5] else (70 if day_of_week == 6 else 30)
        if weather == 'Ensolarado': base_cerveja *= 1.4
        if weather == 'Chuvoso': base_cerveja *= 0.5
        if is_payday: base_cerveja *= 1.3
        if is_holiday: base_cerveja *= 1.5
        cerveja = max(0, int(np.random.normal(loc=base_cerveja, scale=base_cerveja*0.15)))
        
        # 2. Refrigerante 2L (Alta aos domingos, feriados e datas comemorativas - perfil família)
        base_refri = 50 if day_of_week == 6 else 20
        if is_holiday: base_refri *= 1.6
        if data_comemorativa: base_refri *= 1.4
        refri = max(0, int(np.random.normal(loc=base_refri, scale=base_refri*0.15)))
        
        # 3. Porção de Fritas (Acompanha cerveja)
        base_fritas = base_cerveja * 0.4
        fritas = max(0, int(np.random.normal(loc=base_fritas, scale=base_fritas*0.1)))
        
        # 4. Prato Feito / Refeição (Alta em dias úteis no almoço e estrondo em datas comemorativas)
        base_pf = 80 if day_of_week < 5 else 20
        if is_holiday: base_pf *= 0.4 # Cai nos feriados se for restaurante comercial
        if data_comemorativa: base_pf *= 3.0 # Dia das mães, namorados puxa muita refeição
        pf = max(0, int(np.random.normal(loc=base_pf, scale=base_pf*0.1)))
        
        data.append({
            'Data': date,
            'Dia_da_Semana': day_of_week,
            'Dia_do_Mes': day_of_month,
            'Clima': weather,
            'Dia_de_Pagamento': is_payday,
            'Feriado': is_holiday,
            'Data_Comemorativa': data_comemorativa,
            'Vendas_Cerveja_600ml': cerveja,
            'Vendas_Refrigerante_2L': refri,
            'Vendas_Porcao_Fritas': fritas,
            'Vendas_Prato_Feito': pf
        })
        
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    print(f"Dataset multiclasse gerado com sucesso e salvo como '{output_file}'.")
    return df

if __name__ == "__main__":
    generate_data()

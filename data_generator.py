import pandas as pd
import numpy as np
import datetime
import random
import holidays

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
        
        # Lógica por Produto
        
        # 1. Cerveja 600ml (Alta no calor, fins de semana e pagamentos)
        base_cerveja = 100 if day_of_week in [4, 5] else (70 if day_of_week == 6 else 30)
        if weather == 'Ensolarado': base_cerveja *= 1.4
        if weather == 'Chuvoso': base_cerveja *= 0.5
        if is_payday: base_cerveja *= 1.3
        if is_holiday: base_cerveja *= 1.5
        cerveja = max(0, int(np.random.normal(loc=base_cerveja, scale=base_cerveja*0.15)))
        
        # 2. Refrigerante 2L (Alta aos domingos e feriados - perfil família)
        base_refri = 50 if day_of_week == 6 else 20
        if is_holiday: base_refri *= 1.6
        refri = max(0, int(np.random.normal(loc=base_refri, scale=base_refri*0.15)))
        
        # 3. Porção de Fritas (Acompanha cerveja, mas com menos variação do clima)
        base_fritas = base_cerveja * 0.4
        fritas = max(0, int(np.random.normal(loc=base_fritas, scale=base_fritas*0.1)))
        
        # 4. Prato Feito / Refeição (Alta em dias úteis no almoço)
        base_pf = 80 if day_of_week < 5 else 20
        if is_holiday: base_pf *= 0.4 # Cai nos feriados se for restaurante comercial
        pf = max(0, int(np.random.normal(loc=base_pf, scale=base_pf*0.1)))
        
        data.append({
            'Data': date,
            'Dia_da_Semana': day_of_week,
            'Dia_do_Mes': day_of_month,
            'Clima': weather,
            'Dia_de_Pagamento': is_payday,
            'Feriado': is_holiday,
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

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib
import os

def train_and_evaluate_model(data_path='dataset_vendas.csv', model_path='demand_model.pkl'):
    """
    Treina e avalia modelos de machine learning para previsão multiclasse (por produto).
    """
    if not os.path.exists(data_path):
        print(f"Erro: Arquivo {data_path} não encontrado.")
        return None

    print("Carregando os dados multiclasse...")
    df = pd.read_csv(data_path)
    
    # Features (X)
    X = df[['Dia_da_Semana', 'Dia_do_Mes', 'Clima', 'Dia_de_Pagamento', 'Feriado', 'Data_Comemorativa']]
    
    # Targets (Y) - Múltiplos produtos
    targets = [
        'Vendas_Cerveja_600ml', 
        'Vendas_Refrigerante_2L', 
        'Vendas_Porcao_Fritas', 
        'Vendas_Prato_Feito'
    ]
    
    preprocessor = ColumnTransformer(
        transformers=[('cat', OneHotEncoder(drop='first', sparse_output=False), ['Clima'])],
        remainder='passthrough'
    )
    
    models = {}
    
    # Treina um modelo para cada produto
    for target in targets:
        print(f"\n--- Treinando modelo para: {target} ---")
        y = df[target]
        
        # Divisão 80/20
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Cria Pipeline
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
        ])
        
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"MAE: {mae:.2f} unidades | R²: {r2:.2f}")
        
        # Salva o pipeline no dicionário
        models[target] = pipeline

    # Salva o dicionário de modelos
    joblib.dump(models, model_path)
    print(f"\nTodos os modelos salvos com sucesso no dicionário '{model_path}'.")
    
    return models

if __name__ == "__main__":
    train_and_evaluate_model()

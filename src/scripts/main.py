import pandas as pd
import os 
import glob
import re  # Necessário para a extração da campanha e IGNORECASE

# 1. Configuração de caminhos
folder_path = r'src\data\raw'
# Lista todos os arquivos de excel
excel_files = glob.glob(os.path.join(folder_path, '*.xlsx'))

# 2. Tratamento caso não possua arquivos
if not excel_files:
    print('Nenhum arquivo compatível encontrado na pasta raw.')
else:
    # Lista para guardar os conteúdos dos arquivos 
    dfs = []

    for excel_file in excel_files:
        try:
            # Lê o arquivo atual
            df_temp = pd.read_excel(excel_file) 
            
            # Limpa espaços extras nos nomes das colunas (evita erro de 'utm_link ')
            df_temp.columns = df_temp.columns.str.strip()
            
            # Pega o nome do arquivo para definir a localização (br, fr, it)
            file_name = os.path.basename(excel_file).lower()
            
            if 'brasil' in file_name:
                df_temp['location'] = 'br'
            elif 'france' in file_name:
                df_temp['location'] = 'fr'
            elif 'italian' in file_name:
                df_temp['location'] = 'it'
            else:
                df_temp['location'] = 'unknown'

            # Extração da campanha do utm_link
            # O padrão [^&]+ garante que pegamos o texto até o próximo '&' ou fim da linha
            df_temp['campaign'] = df_temp['utm_link'].str.extract(r'utm_campaign=([^&]+)', flags=re.IGNORECASE)

            # Adiciona o resultado na lista global
            dfs.append(df_temp)
            print(f'Arquivo processado com sucesso: {file_name}')

        except Exception as e:
            print(f'Erro ao processar o arquivo {excel_file}: {e}')

    # 3. Consolidação e salvamento dos dados
    if dfs:
        # Concatena todas as tabelas em uma única
        result = pd.concat(dfs, ignore_index=True)
        
        # Garante que a pasta de destino exista (ready)
        output_dir = os.path.join('src', 'data', 'ready')
        os.makedirs(output_dir, exist_ok=True)
        
        # Define o nome do arquivo final (usando .xlsx)
        output_file = os.path.join(output_dir, 'clean.xlsx') 

        # Uso do 'with' para salvar: o arquivo é fechado automaticamente sem precisar de .save()
        with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
            result.to_excel(writer, index=False)

        print("\n" + "="*30)
        print("--- PROCESSAMENTO CONCLUÍDO ---")
        print(f"Total de registros: {len(result)}")
        print(f"Arquivo salvo em: {output_file}")
        print("="*30)
    else:
        print('Nenhum dado válido foi encontrado para salvar.')
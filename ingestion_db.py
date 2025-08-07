import pandas as pd
import os
import gc
from sqlalchemy import create_engine
import logging
import time

logging.basicConfig(
    filename="logs/ingestion_db.log", 
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s", 
    filemode="a"
)

engine = create_engine('sqlite:///inventory.db')

def ingest_db_chunked(filepath, table_name, engine):
    '''this function will ingest the CSV file in chunks to avoid memory issues'''
    first_chunk = True
    total_rows = 0
    
    for chunk in pd.read_csv(filepath, chunksize=50000):
        if first_chunk:
            chunk.to_sql(table_name, con=engine, if_exists='replace', index=False)
            first_chunk = False
        else:
            chunk.to_sql(table_name, con=engine, if_exists='append', index=False)
        
        total_rows += len(chunk)
        print(f"Processed {total_rows} rows...")
        logging.info(f"Processed {total_rows} rows for {table_name}")
    
    return total_rows



def load_raw_data():
    '''this function will load the CSVs as dataframe and ingest into db'''
    start = time.time()
    
    for file in os.listdir('data'):
        if '.csv' in file:
            print(f"Processing {file}...")
            filepath = f'data/{file}'
            table_name = file[:-4]
            
            logging.info(f'Starting ingestion of {file} into db')
            total_rows = ingest_db_chunked(filepath, table_name, engine)
            
            print(f"Completed {file}: {total_rows} total rows")
            logging.info(f'Completed {file}: {total_rows} total rows')
            gc.collect()
    
    end = time.time()
    total_time = (end - start) / 60
    logging.info('--Ingestion Complete--')
    logging.info(f'Total Time Taken: {total_time} minutes')
    print(f'Total Time Taken: {total_time} minutes')

if __name__ == '__main__':
    load_raw_data()
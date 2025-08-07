# import sqlite3
# import pandas as pd 
# import logging
# from ingestion_db import ingest_db_chunked

# logging.basicConfig(
#     filename = "logs/get_vendor_summary.logs",
#     level = logging.DEBUG,
#     format = "%(asctime)s - %(levelname)s - %(message)s",
#     filemode = "a"
# )

# def create_vendor_summary(conn):
#     ''' this function will merge the different tables to get the overall vendor summary and adding new columns in the resultant data'''
#     vendor_sales_summary = pd.read_sql_query(""" WITH FreightSummary AS (
#         SELECT 
#             VendorNumber,
#             SUM(Freight) AS FreightCost
#         FROM vendor_invoice
#         GROUP BY VendorNumber
# ),
#     PurchaseSummary AS (
#         SELECT
#             P.VendorNumber,
#             p.VendorName,
#             p.Brand,
#             p.Description,
#             p.PurchasePrice,
#             pp.Price AS ActualPrice,
#             pp.Volume,
#             SUM(p.Quantity) AS TotalPurchaseQuantity,
#             SUM(p.Dollars) AS TotalPurchaseDollars
#         FROM purchases p
#         JOIN purchase_prices pp
#             ON p.Brand = pp.Brand
#         WHERE p.PurchasePrice > 0
#         GROUP BY p.VendorNumber, p.VendorName, p.Brand, p.Description, p.PurchasePrice, pp.Price, pp.Volume
#     ),

#     SalesSummary AS (
#         SELECT
#             VendorNo,
#             Brand,
#             SUM(SalesQuantity) As TotalSalesQuantity,
#             SUM(SalesDollars) As TotalSalesDollars,
#             SUM(SalesPrice) As TotalSalesPrice,
#             SUM(ExciseTax) As TotalExciseTax,
#         FROM sales
#         GROUP BY VendorNo, Brand
#     )

#     SELECT 
#         ps. VendorNumber, 
#         ps. VendorName, 
#         ps. Brand,
#         ps.Description, 
#         ps. PurchasePrice, 
#         ps.ActualPrice, 
#         ps. Volume,
#         ps.TotalPurchaseQuantity, 
#         ps. TotalPurchaseDollars, 
#         ss.TotalSalesQuantity, 
#         ss.TotalSalesDollars,
#         ss.TotalSalesPrice,
#         ss.TotalExciseTax,
#         fs.FreightCost
#     FROM PurchaseSummary ps
#     LEFT JOIN SalesSummary ss
#         ON ps. VendorNumber = ss. VendorNo
#         AND ps. Brand = ss. Brand
# I
#     LEFT JOIN FreightSummary fs
#         ON ps. VendorNumber = fs. VendorNumber
#     ORDER BY ps.TotalPurchaseDollars DESC""", conn)

#     return vendor_sales_summary

# def clean_data(df) :
#     '''this function will clean the data'''
#     # changing datatype to float
#     df ['Volume'] = df ['Volume'].astype( 'float')
    
#     # filling
#     missing value with 0
#     df. fillna(0, inplace = True)
    
#     # removing spaces from categorical columns
#     df ['VendorName'] = df ['VendorName'].str.strip()
#     df ['Description'] = df['Description'].str.strip()
    
#     # creating new columns for better analysis
#     vendor_sales_summary ['GrossProfit'] = vendor_sales_summary ['TotalSalesDollars'] - vendor_sales_summary ['TotalPurchaseDollars']
#     vendor_sales_summary ['ProfitMargin'] = (vendor_sales_summary ['GrossProfit'] / vendor_sales_summary ['TotalSalesDollars'])*100
#     vendor_sales_summary ['StockTurnover'] = vendor_sales_summary ['TotalSalesQuantity'] / vendor_sales_summary ['TotalPurchaseQuantity']
#     vendor_sales_summary ['SalesToPurchaseRatio'] = vendor_sales_summary ['TotalSalesDollars'] / vendor_sales_summary ['TotalPurchaseDollars']

#     return df
# if __name__ == '__main__':
#     # creating database connection
#     conn = sqlite3. connect (' inventory.db')
    
#     Logging. info('Creating Vendor Summary Table....')
#     summary_df = create_vendor_summary (conn)
#     logging. info (summary_df.head())

#     logging. info( 'Cleaning Data.....')
#     clean_df = clean_data (summary_df)
#     logging. info(clean_df.head())

#     logging. info( 'Ingesting data.....') 
#     ingest_db_chunked(clean_df, 'vendor_sales_summary' , conn)
#     logging. info( 'Completed' )    
            
import sqlite3
import pandas as pd 
import logging
from ingestion_db import ingest_db_chunked
import os

# Configure logging specifically for this script
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Create file handler which logs to get_vendor_summary.log
fh = logging.FileHandler('logs/get_vendor_summary.log')
fh.setLevel(logging.DEBUG)

# Create formatter and add it to the handlers
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)

# Add the handlers to the logger
logger.addHandler(fh)

import sqlite3
import pandas as pd 
import logging
from ingestion_db import ingest_db_chunked
import os

# Configure logging specifically for this script
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Create file handler which logs to get_vendor_summary.log
fh = logging.FileHandler('logs/get_vendor_summary.log')
fh.setLevel(logging.DEBUG)

# Create formatter and add it to the handlers
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)

# Add the handlers to the logger
logger.addHandler(fh)

def create_vendor_summary(conn):
    '''Create vendor summary from database tables'''
    query = """WITH FreightSummary AS (
        SELECT 
            VendorNumber,
            SUM(Freight) AS FreightCost
        FROM vendor_invoice
        GROUP BY VendorNumber
    ),
    PurchaseSummary AS (
        SELECT
            P.VendorNumber,
            p.VendorName,
            p.Brand,
            p.Description,
            p.PurchasePrice,
            pp.Price AS ActualPrice,
            pp.Volume,
            SUM(p.Quantity) AS TotalPurchaseQuantity,
            SUM(p.Dollars) AS TotalPurchaseDollars
        FROM purchases p
        JOIN purchase_prices pp
            ON p.Brand = pp.Brand
        WHERE p.PurchasePrice > 0
        GROUP BY p.VendorNumber, p.VendorName, p.Brand, p.Description, p.PurchasePrice, pp.Price, pp.Volume
    ),
    SalesSummary AS (
        SELECT
            VendorNo,
            Brand,
            SUM(SalesQuantity) As TotalSalesQuantity,
            SUM(SalesDollars) As TotalSalesDollars,
            SUM(SalesPrice) As TotalSalesPrice,
            SUM(ExciseTax) As TotalExciseTax
        FROM sales
        GROUP BY VendorNo, Brand
    )
    SELECT 
        ps.VendorNumber, 
        ps.VendorName, 
        ps.Brand,
        ps.Description, 
        ps.PurchasePrice, 
        ps.ActualPrice, 
        ps.Volume,
        ps.TotalPurchaseQuantity, 
        ps.TotalPurchaseDollars, 
        ss.TotalSalesQuantity, 
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalExciseTax,
        fs.FreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss
        ON ps.VendorNumber = ss.VendorNo
        AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs
        ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC"""
    
    return pd.read_sql_query(query, conn)

def clean_data(df):
    '''Clean and enhance the DataFrame'''
    # Data cleaning
    df['Volume'] = df['Volume'].astype('float')
    df.fillna(0, inplace=True)
    df['VendorName'] = df['VendorName'].str.strip()
    df['Description'] = df['Description'].str.strip()
    
    # Add calculated columns
    df['GrossProfit'] = df['TotalSalesDollars'] - df['TotalPurchaseDollars']
    df['ProfitMargin'] = (df['GrossProfit'] / df['TotalSalesDollars']) * 100
    df['StockTurnover'] = df['TotalSalesQuantity'] / df['TotalPurchaseQuantity']
    df['SalesToPurchaseRatio'] = df['TotalSalesDollars'] / df['TotalPurchaseDollars']
    
    return df

def save_and_ingest(df, table_name, conn):
    '''Save DataFrame to temp CSV and ingest'''
    temp_file = f"temp_{table_name}.csv"
    try:
        df.to_csv(temp_file, index=False)
        ingest_db_chunked(temp_file, table_name, conn)
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)

# if __name__ == '__main__':
#     # Create database connection
#     conn = sqlite3.connect('inventory.db')
    
#     try:
#         logger.info('Creating Vendor Summary Table....')
#         summary_df = create_vendor_summary(conn)
#         logger.info(summary_df.head())

#         logger.info('Cleaning Data.....')
#         clean_df = clean_data(summary_df)
#         logger.info(clean_df.head())

#         logger.info('Ingesting data.....')
#         save_and_ingest(clean_df, 'vendor_sales_summary', conn)
        
#         logger.info('Completed')
#     except Exception as e:
#         logger.error(f"Error occurred: {str(e)}", exc_info=True)
#     finally:
#         conn.close()

if __name__ == '__main__':
    # Create database connection
    conn = sqlite3.connect('inventory.db')
    
    try:
        logger.info('Creating Vendor Summary Table....')
        summary_df = create_vendor_summary(conn)
        logger.info('\nVendor Summary Head:\n' + summary_df.head().to_string(index=False))

        logger.info('Cleaning Data.....')
        clean_df = clean_data(summary_df)
        logger.info('\nCleaned Data Head:\n' + clean_df.head().to_string(index=False))

        logger.info('Ingesting data.....')
        save_and_ingest(clean_df, 'vendor_sales_summary', conn)
        
        logger.info('Completed')
    except Exception as e:
        logger.error(f"Error occurred: {str(e)}", exc_info=True)
    finally:
        conn.close()
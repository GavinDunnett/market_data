import pandas as pd
import yfinance as yf
from datetime import datetime
import os
import logging
import time

logging.basicConfig(
    filename='market_data.log',
    level=logging.INFO,
    format='%(asctime)s – %(levelname)s – %(message)s',
    filemode='a')

NOMINAL_NOW = datetime.now()
HOLDINGS_FILE_PATH = 'holdings.csv'
PARQUET_FILE_PATH = 'market_data.parquet'
YF_RATE_PER_SEC = 3
logging.info(f"{NOMINAL_NOW=}")
logging.info(f"{HOLDINGS_FILE_PATH=}")
logging.info(f"{PARQUET_FILE_PATH=}")
logging.info(f"{YF_RATE_PER_SEC=}")

### Ticker Series to be Queryed Today
tickers = pd.read_csv(HOLDINGS_FILE_PATH, usecols=['ticker'])
tickers = tickers['ticker']
tickers.drop_duplicates(inplace=True)
logging.info(f"Loaded {len(tickers)} tickers.")


tickers = tickers.head(5)



### Yahoo Finance
def yf_data(ticker):
    try:
        info = yf.Ticker(ticker).info
    except Exception:
        logging.error(f"[{ticker}] yd_data(ticker")
        return None
    logging.info(f"Today's [{ticker}] {info.get('marketCap')=}")
    time.sleep(1 / YF_RATE_PER_SEC)
    return info
    
### Query today's tickers to obtain today's market data
_rows = [yf_data(t) for t in tickers]
todays_market_data = pd.DataFrame(_rows)
todays_market_data.insert(0, 'queryDate', NOMINAL_NOW)
logging.info(f"Final {len(todays_market_data)=}")

### Prior Market Data
if not os.path.exists(PARQUET_FILE_PATH):
    prior_market_data = pd.DataFrame()
    prior_market_data.to_parquet(PARQUET_FILE_PATH, index=False)
    logging.info(f"Created new Parquet file {len(prior_market_data)=}")
else:
    prior_market_data = pd.read_parquet(PARQUET_FILE_PATH)
    logging.info(
        f"Loaded existing Parquet file {len(prior_market_data)=}")

# Write today's market data along with prior data
market_data = pd.concat([todays_market_data, prior_market_data],
                        axis='rows',
                       ignore_index=True,)
market_data.to_parquet(PARQUET_FILE_PATH)
logging.info(f"Wrote {len(market_data)} rows to {PARQUET_FILE_PATH}. Finished.")
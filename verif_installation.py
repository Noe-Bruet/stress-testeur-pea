import pandas as pd
import yfinance as yf

print("pandas :", pd.__version__)
print("yfinance :", yf.__version__)

prix = yf.download("MC.PA", period="5d", auto_adjust=True, progress=False)
print(prix)
import yfinance as yf
import pandas as pd
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def download_historical_from_portfolio(portfolio_csv="data/real_portfolio.csv", period="5y"):
    """100% DINAMICO + BULLETPROOF MultiIndex INVERTITO"""
    
    portfolio = pd.read_csv(portfolio_csv)
    if 'ticker' not in portfolio.columns:
        raise ValueError("❌ CSV deve avere 'ticker'")
    
    print(f"📖 Portfolio: {len(portfolio)} ETF | €{portfolio['value_eur'].sum():.0f}")
    print(f"📈 Ticker: {list(portfolio['ticker'])}")
    
    tickers = portfolio['ticker'].unique().tolist()
    print(f"\n📥 Download {period}...")
    
    data = yf.download(tickers, period=period, progress=False)
    print(f"📊 Shape: {data.shape}")
    
    if isinstance(data.columns, pd.MultiIndex):
        print(f"📋 Levels: {data.columns.levels}")
        
        # 🔥 FIX: MultiIndex INVERTITO → level=0=field, level=1=ticker
        if 'Close' in data.columns.levels[0]:
            prices = data.xs('Close', level=0, axis=1)  # level=0 ha 'Close'
            print("✅ Usa 'Close' (level=0)")
        elif 'Adj Close' in data.columns.levels[0]:
            prices = data.xs('Adj Close', level=0, axis=1)
            print("✅ Usa 'Adj Close' (level=0)")
        else:
            print("❌ No Close/Adj Close trovato!")
            print("Available levels[0]:", data.columns.levels[0].tolist())
            return None
    else:
        prices = data['Close'] if 'Close' in data.columns else data.iloc[:, 0]
    
    # 🔄 RINOMINA → ISIN (ticker → ISIN)
    ticker_to_isin = dict(zip(portfolio['ticker'], portfolio['isin']))
    historical = prices.rename(columns=ticker_to_isin)
    
    # 💾 RETURNS
    returns = historical.pct_change().dropna()
    output_path = Path("data/historical_returns.csv")
    returns.to_csv(output_path)
    
    print(f"\n✅ SALVATO: {output_path}")
    print(f"📊 Shape: {returns.shape}")
    print(f"📈 Range: {returns.index[0].date()} → {returns.index[-1].date()}")
    
    metadata = {
        'tickers_used': dict(zip(portfolio['isin'], portfolio['ticker'])),
        'portfolio_total': float(portfolio['value_eur'].sum()),
        'period': period,
        'price_type': 'Close',
        'n_assets': len(portfolio)
    }
    pd.DataFrame([metadata]).to_json("data/download_metadata.json", indent=2)
    
    return returns

if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    download_historical_from_portfolio()
    print("\n🎯 PRONTO BacktesterAgent!")

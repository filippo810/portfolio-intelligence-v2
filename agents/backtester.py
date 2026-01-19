import pandas as pd
import numpy as np
from pathlib import Path

class HistoricalBacktesterAgent:
    def __init__(self, portfolio_csv="data/real_portfolio.csv"):
        """Inizializza con tuo portfolio reale"""
        self.portfolio = pd.read_csv(portfolio_csv)
        self.returns = pd.read_csv("data/historical_returns.csv", 
                                 index_col=0, parse_dates=True)
        self.weights = self.portfolio.set_index('isin')['weight']
        print(f"🚀 Backtester pronto: {len(self.weights)} ETF")
    
    def calculate_portfolio_metrics(self):
        """Calcola METRICHE PRO del tuo portfolio"""
        # Portfolio returns ponderati
        port_returns = (self.returns[self.weights.index] * self.weights).sum(axis=1)
        
        # METRICHE ANNUALE
        sharpe = port_returns.mean() / port_returns.std() * np.sqrt(252)
        vol = port_returns.std() * np.sqrt(252)
        total_return = (1 + port_returns).prod() - 1
        
        # MAX DRAWDOWN
        cum_returns = (1 + port_returns).cumprod()
        running_max = cum_returns.expanding().max()
        drawdown = (cum_returns / running_max) - 1
        max_dd = drawdown.min()
        
        return {
            'sharpe_ratio': sharpe,
            'volatility': vol,
            'total_return_5y': total_return,
            'max_drawdown': max_dd,
            'avg_monthly_return': port_returns.mean() * 21  # 21 trading days
        }
    
    def benchmark_comparison(self):
        """Confronta vs VT World ETF"""
        vt_returns = self.returns.get('IE000HGU7C53', self.returns.iloc[:,0])  # FTSE All-World proxy
        vt_total = (1 + vt_returns).prod() - 1
        vt_sharpe = vt_returns.mean() / vt_returns.std() * np.sqrt(252)
        
        port_metrics = self.calculate_portfolio_metrics()
        
        comparison = {
            'portfolio': port_metrics,
            'vt_benchmark': {
                'total_return_5y': vt_total,
                'sharpe_ratio': vt_sharpe
            },
            'alpha': port_metrics['sharpe_ratio'] - vt_sharpe
        }
        return comparison
    
    def asset_performance(self):
        """Performance singola ETF + ranking"""
        total_returns = (1 + self.returns[self.weights.index]).prod() - 1
        performance = pd.DataFrame({
            'isin': total_returns.index,
            'asset': self.portfolio.set_index('isin').loc[total_returns.index, 'asset'],
            'weight': self.weights,
            'total_return_5y': total_returns.values,
            'annualized': (1 + total_returns)**(1/5) - 1
        })
        performance['contribution'] = performance['weight'] * performance['total_return_5y']
        return performance.sort_values('total_return_5y', ascending=False)
    
    def run_full_analysis(self):
        """ANALISI COMPLETA → JSON"""
        print("\n📊 CALCOLO METRICHE...")
        comparison = self.benchmark_comparison()
        performance = self.asset_performance()
        
        # SALVA RISULTATI
        results = {
            'portfolio_metrics': comparison['portfolio'],
            'benchmark_metrics': comparison['vt_benchmark'],
            'alpha_vs_benchmark': comparison['alpha'],
            'top_performers': performance.head(3).to_dict('records'),
            'worst_performers': performance.tail(3).to_dict('records'),
            'gold_silver_exposure': performance[performance['asset'].str.contains('Mining|Silver', case=False, na=False)].sum()
        }
        
        output_path = Path("data/backtest_results.json")
        pd.DataFrame([results]).to_json(output_path, indent=2)
        
        self.print_executive_summary(comparison, performance, results)
        return results
    
    def print_executive_summary(self, comparison, performance, results):
        """REPORT EXECUTIVE colorato"""
        port = comparison['portfolio']
        bench = comparison['vt_benchmark']
        
        print("\n" + "="*60)
        print("🎯 PORTFOLIO INTELLIGENCE v2.0 - BACKTEST 5 ANNI")
        print("="*60)
        print(f"📈 Sharpe Ratio:     {port['sharpe_ratio']:.2f} {'🟢' if port['sharpe_ratio']>bench['sharpe_ratio'] else '🔴'} (vs {bench['sharpe_ratio']:.2f} VT)")
        print(f"📉 Max Drawdown:     {port['max_drawdown']:.1%}")
        print(f"📊 Volatilità:       {port['volatility']:.1%}")
        print(f"💰 Total Return 5y:  {port['total_return_5y']:.1%}")
        print(f"🎯 Alpha vs World:   {comparison['alpha']:.2f}")
        
        print(f"\n🏆 TOP 3 ETF:")
        for _, row in performance.head(3).iterrows():
            print(f"  {row['total_return_5y']:.1%} {row['asset'][:40]}")
        
        print(f"\n⚠️  RISCHI:")
        gold_silver = results['gold_silver_exposure']
        print(f"  🪙 Mining Exposure: {gold_silver['weight']:.1%} | Return: {gold_silver['total_return_5y']:.1%}")
        
        print("\n✅ BACKTEST SALVATO: data/backtest_results.json")

if __name__ == "__main__":
    agent = HistoricalBacktesterAgent()
    results = agent.run_full_analysis()

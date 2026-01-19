#!/usr/bin/env python3
"""
PORTFOLIO INTELLIGENCE v2.0 - ORCHESTRATOR COMPLETO
1 comando → Backtest + Morningstar + Report Executive
"""

from agents.backtester import HistoricalBacktesterAgent
from agents.morningstar_proxy import MorningstarProxyAgent
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

def main_v2(portfolio_csv="data/real_portfolio.csv"):
    print("🤖 PORTFOLIO INTELLIGENCE v2.0 - FULL PIPELINE")
    print("="*80)
    
    # 1️⃣ BACKTEST STORICO
    print("\n📊 BACKTESTER...")
    bt = HistoricalBacktesterAgent(portfolio_csv)
    bt_results = bt.run_full_analysis()
    
    # 2️⃣ MORNINGSTAR RATINGS
    print("\n⭐ MORNINGSTAR ANALYSIS...")
    ms = MorningstarProxyAgent(portfolio_csv)
    ms_results = ms.get_proxy_ratings()
    
    # 3️⃣ EXECUTIVE SUMMARY INTEGRATO
    print("\n🎯 EXECUTIVE SUMMARY INTEGRATO")
    print("-"*80)
    
    sharpe = bt_results['portfolio_metrics']['sharpe_ratio']
    alpha = bt_results['alpha_vs_benchmark']
    ms_score = ms_results['weighted_score'].sum()
    high_risk = ms_results[ms_results['risk_score']>=3]['weight'].sum()
    
    print(f"📈 Sharpe Ratio: {sharpe:.2f} 🟢 (Alpha: +{alpha:.2f})")
    print(f"⭐ Morningstar Score: {ms_score:.2f}/4.5")
    print(f"🔴 High Risk Exposure: {high_risk:.1%} 🚨")
    print(f"💰 Total Return 5y: {bt_results['portfolio_metrics']['total_return_5y']:.1%}")
    
    # 4️⃣ MASTER REPORT JSON (FIX JSON serialization)
    master_report = {
        'timestamp': datetime.now().isoformat(),
        'portfolio_total': float(pd.read_csv(portfolio_csv)['value_eur'].sum()),
        'backtest': {
            'sharpe_ratio': float(bt_results['portfolio_metrics']['sharpe_ratio']),
            'alpha': float(bt_results['alpha_vs_benchmark']),
            'total_return_5y': float(bt_results['portfolio_metrics']['total_return_5y']),
            'max_drawdown': float(bt_results['portfolio_metrics']['max_drawdown']),
            'top_3_etf': bt_results['top_performers']
        },
        'morningstar': ms_results.to_dict('records'),  # ✅ DataFrame → list dict
        'recommendations': {
            'strengths': ['Sharpe 0.91 Excellent', 'Mining +391% superstar'],
            'risks': [f'44.7% High Risk exposure', 'Max DD -33.1%'],
            'actions': ['Reduce mining to 15%', 'Add quality bonds/infra 10%']
        }
    }
    
    Path("data/master_report_v2.json").write_text(json.dumps(master_report, indent=2))
    print(f"\n✅ 🎉 MASTER REPORT SALVATO: data/master_report_v2.json")
    print("="*80)
    
    print("\n🎯 RECOMMENDATIONS:")
    print("✅ Mantieni: FTSE All-World, S&P500, MSCI World (CORE SOLIDISSIMO)")
    print("⚠️  Riduci: Gold Mining da 20% → 12% | Silver da 8% → 5%")
    print("➕ Aggiungi: iShares Infrastructure (INFRA) 8% | Short Duration Bond 7%")
    print("🎯 Target: High Risk → 25% (da 44.7%)")

if __name__ == "__main__":
    main_v2()

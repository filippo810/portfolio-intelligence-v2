from core.loader import load_portfolio
from agents.portfolio_analyzer import PortfolioAnalyzer
from agents.market_cycle_agent import MarketCycleAgent
import json
import traceback
import pandas as pd
import sys

def main():
    print("🚀 Script avviato - Inizio caricamento portfolio...")
    
    # 📁 CARICAMENTO PARAMETRIZZATO
    try:
        portfolio_file = sys.argv[1] if len(sys.argv) > 1 else "data/real_portfolio.csv"
        print(f"📁 Caricamento: {portfolio_file}...")
        
        df = load_portfolio(portfolio_file)
        print(f"✅ Portfolio caricato: {df.shape[0]} righe, {df.shape[1]} colonne")
        print("📊 Prime righe del portfolio:")
        print(df.head())
        
        # ✅ FIX AUTOMATICO PESI
        total_value = df['value_eur'].sum()
        if abs(total_value - 100) > 0.1:
            df['weight'] = df['value_eur'] / total_value
            print(f"✅ Pesi normalizzati automaticamente (totale: €{total_value:.1f})")
        
    except FileNotFoundError:
        print("❌ ERRORE: File non trovato!")
        print(f"   Usa: python main.py data/real_portfolio.csv")
        print("   O crea cartella data/ con portfolio.csv")
        return
    except Exception as e:
        print(f"❌ ERRORE caricamento portfolio: {e}")
        print("Traceback:", traceback.format_exc())
        return

    portfolio_summary = None
    try:
        print("🤖 Inizializzazione PortfolioAnalyzer...")
        portfolio_agent = PortfolioAnalyzer(df)
        print("✅ PortfolioAnalyzer inizializzato")
        
        print("📈 Generazione summary...")
        portfolio_summary = portfolio_agent.summary()
        print("✅ Portfolio summary generato")
        
    except Exception as e:
        print(f"❌ ERRORE PortfolioAnalyzer: {e}")
        print("Traceback:", traceback.format_exc())

    market_analysis = None
    try:
        print("📊 Inizializzazione MarketCycleAgent...")
        market_agent = MarketCycleAgent()
        print("✅ MarketCycleAgent inizializzato")
        
        print("🔄 Analisi market cycle...")
        market_analysis = market_agent.assess()
        print("✅ Market cycle analysis completata")
        
    except Exception as e:
        print(f"❌ ERRORE MarketCycleAgent: {e}")
        print("Traceback:", traceback.format_exc())

    # 📈 GRAFICI (opzionale)
    try:
        print("📈 Generazione grafici professionali...")
        from agents.plotter import PortfolioPlotter
        plotter = PortfolioPlotter(df, portfolio_summary, market_analysis)
        plotter.generate_all_charts()
        print("✅ 3 GRAFICI PROFESSIONALI CREATI:")
        print("   1_portfolio_pie.png")
        print("   2_risk_bar.png") 
        print("   3_cycle_dashboard.png")
        print("✅ Grafici PNG salvati con successo!")
    except ImportError:
        print("  ⚠️ Skip grafici: matplotlib/seaborn non installati")
    except Exception as e:
        print(f"  ⚠️ Skip grafici: {e}")

    # 💾 JSON FINALE + SALVATAGGIO LOCALE
    try:
        print("💾 Creazione output JSON...")
        output = {
            "timestamp": pd.Timestamp.now().isoformat(),
            "portfolio_file": portfolio_file,
            "portfolio_analysis": portfolio_summary or {},
            "market_cycle": market_analysis or {}
        }
        print("✅ Output JSON pronto, invio a stdout...")
        
        # Funzione serializzatore
        def to_serializable(obj):
            import numpy as np
            if isinstance(obj, np.integer):
                return int(obj)
            if isinstance(obj, np.floating):
                return float(obj)
            if isinstance(obj, (pd.Timestamp, datetime)):
                return obj.isoformat()
            return str(obj)
        
        print(json.dumps(output, indent=2, default=to_serializable))
        
        # ✅ SALVA JSON NELLA CARTELLA ATTUALE
        with open('analysis_output.json', 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False, default=to_serializable)
        print("💾 JSON salvato: analysis_output.json")
        print("🎉 ANALISI COMPLETATA CON SUCCESSO!")
        
    except Exception as e:
        print(f"❌ ERRORE JSON finale: {e}")
        print("Traceback:", traceback.format_exc())

if __name__ == "__main__":
    main()

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime

class PortfolioPlotter:
    def __init__(self, df, portfolio_analysis, market_cycle):
        self.df = df
        self.portfolio = portfolio_analysis
        self.market = market_cycle
        
    def generate_all_charts(self):
        """Genera 3 grafici PNG professionali"""
        
        # GRAFICO 1: Torta allocazione
        plt.figure(figsize=(12, 10))
        colors = plt.cm.Set3(np.linspace(0, 1, len(self.df)))
        plt.pie(self.df['weight'], labels=self.df['asset'], autopct='%1.1f%%', 
                colors=colors, textprops={'fontsize': 11})
        plt.title('📊 ALLOCAZIONE PORTAFOGLIO - €158K', fontsize=18, fontweight='bold', pad=20)
        plt.savefig('1_portfolio_pie.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # GRAFICO 2: Rischio per asset
        risk_data = self.portfolio['risk_metrics']['risk_by_asset']
        df_risk = pd.DataFrame(risk_data).head(7)  # Top 7
        
        plt.figure(figsize=(12, 8))
        bars = plt.barh(df_risk['asset'], df_risk['risk_contribution'], color='coral')
        plt.title('🎯 CONTRIBUTO RISPETTO AL RISCHIO TOTALE', fontsize=18, fontweight='bold')
        plt.xlabel('Rischio %')
        plt.xlim(0, max(df_risk['risk_contribution']) * 1.1)
        for i, bar in enumerate(bars):
            plt.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2, 
                    f'{bar.get_width():.1%}', ha='left', va='center', fontweight='bold')
        plt.tight_layout()
        plt.savefig('2_risk_bar.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # GRAFICO 3: Dashboard macro
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('🔄 MARKET CYCLE DASHBOARD - 15/01/2026', fontsize=20, fontweight='bold')
        
        # Yield curve
        axes[0,0].bar(['10Y-5Y Spread'], [self.market['key_indicators']['yield_curve']], 
                     color='gold', width=0.6)
        axes[0,0].axhline(y=0.2, color='red', linestyle='--', label='Recessione')
        axes[0,0].set_ylabel('Spread %')
        axes[0,0].legend()
        axes[0,0].set_title('📈 Yield Curve')
        
        # VIX
        axes[0,1].bar(['VIX'], [self.market['key_indicators']['vix']], color='orange')
        axes[0,1].axhline(y=20, color='red', linestyle='--', label='Paura')
        axes[0,1].set_ylabel('Livello')
        axes[0,1].legend()
        axes[0,1].set_title('📊 Volatilità')
        
        # Regime
        axes[1,0].pie([self.market['confidence'], 1-self.market['confidence']], 
                     labels=[self.market['cycle_phase'], 'Alternativa'], 
                     autopct='%1.1f%%', colors=['lightgreen', 'lightcoral'])
        axes[1,0].set_title('🎯 Regime Attuale')
        
        # Raccomandazioni
        recs = '\n'.join(self.market['recommendations'])
        axes[1,1].text(0.05, 0.95, recs, transform=axes[1,1].transAxes, fontsize=14,
                      verticalalignment='top', fontfamily='monospace',
                      bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue"))
        axes[1,1].axis('off')
        axes[1,1].set_title('📋 AZIONI CONSIGLIATE')
        
        plt.tight_layout()
        plt.savefig('3_cycle_dashboard.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ 3 GRAFICI PROFESSIONALI CREATI:")
        print("   1_portfolio_pie.png")
        print("   2_risk_bar.png") 
        print("   3_cycle_dashboard.png")

import pandas as pd
import numpy as np
from pathlib import Path
import re

class MorningstarProxyAgent:
    def __init__(self, portfolio_csv="data/real_portfolio.csv"):
        """Legge TUTTI ISIN e asset DAL CSV"""
        self.portfolio = pd.read_csv(portfolio_csv)
        self.isins = self.portfolio['isin'].tolist()  # ← ISIN DAL FILE
        print(f"⭐ Morningstar Proxy: {len(self.isins)} ISIN caricati dal CSV")
        print(f"📋 ISIN trovati: {self.isins[:3]}...")  # Prime 3 per verifica
    
    def smart_rating_system(self, asset_name):
        """Rating INTELLIGENTE basato SOLO sul nome asset (dal CSV)"""
        asset_lower = asset_name.lower()
        
        # 🎯 REGOLE SMART da keywords ETF
        if any(x in asset_lower for x in ['world', 'all-world', 'global']):
            return {"rating": "★★★★★", "style": "Large Blend", "risk": "Medium", "score": 4.5}
        
        elif any(x in asset_lower for x in ['s&p500', 's&p 500', 'sp500', 's&p']):
            return {"rating": "★★★★★", "style": "Large Blend", "risk": "Low", "score": 4.5}
        
        elif any(x in asset_lower for x in ['europe', 'stoxx', 'euro', 'europa']):
            return {"rating": "★★★★☆", "style": "Large Value", "risk": "Medium", "score": 4.0}
        
        elif 'gold' in asset_lower or 'mining' in asset_lower:
            return {"rating": "★★★★☆", "style": "Sector Commodity", "risk": "High", "score": 4.0}
        
        elif 'silver' in asset_lower or 'miners' in asset_lower:
            return {"rating": "★★★☆☆", "style": "Sector Commodity", "risk": "Very High", "score": 3.0}
        
        elif any(x in asset_lower for x in ['space', 'innovators']):
            return {"rating": "★★☆☆☆", "style": "Speculative Growth", "risk": "Very High", "score": 2.0}
        
        elif any(x in asset_lower for x in ['korea', 'korean', 'corea']):
            return {"rating": "★★★☆☆", "style": "EM Growth", "risk": "High", "score": 3.0}
        
        else:
            return {"rating": "★★★☆☆", "style": "Unknown Blend", "risk": "Medium", "score": 3.0}
    
    def get_proxy_ratings(self):
        """Analisi COMPLETA usando ISIN e asset DAL CSV"""
        ratings = []
        
        print("\n🤖 ANALISI AUTOMATICA ETF...")
        for idx, row in self.portfolio.iterrows():
            isin = row['isin']           # ← DAL CSV
            asset = row['asset']         # ← DAL CSV
            weight = row['weight']       # ← DAL CSV
            value_eur = row['value_eur'] # ← DAL CSV
            
            # 🤖 RATING basato su ASSET NAME (dal CSV)
            rating_data = self.smart_rating_system(asset)
            
            ratings.append({
                'isin': isin,
                'asset': asset[:50],
                'value_eur': value_eur,
                'weight': weight,
                'morningstar_rating': rating_data['rating'],
                'style_box': rating_data['style'],
                'risk_level': rating_data['risk'],
                'score': rating_data['score']
            })
            print(f"  {isin[:12]}... → {rating_data['rating']} {asset[:30]}")
        
        df = pd.DataFrame(ratings)
        df['weighted_score'] = df['weight'] * df['score']
        df['risk_score'] = df['risk_level'].map({
            'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4
        })
        df['weighted_risk'] = df['weight'] * df['risk_score']
        
        # 💾 SALVA
        output_path = Path("data/morningstar_proxy.json")
        df.to_json(output_path, orient='records', indent=2)
        
        self.print_executive_summary(df)
        return df
    
    def print_executive_summary(self, df):
        print("\n" + "="*80)
        print("⭐ MORNINGSTAR PROXY ANALYSIS - DAL CSV")
        print("="*80)
        
        print(f"📊 Portfolio Score:     {df['weighted_score'].sum():.2f}/4.5")
        print(f"⚠️  Weighted Risk:      {df['weighted_risk'].sum():.2f}/4.0")
        print(f"🔴 High/VeryHigh Risk:  {df[df['risk_score']>=3]['weight'].sum():.1%}")
        
        print(f"\n🏆 ETF RANKING (dal CSV):")
        top_df = df.sort_values('score', ascending=False)
        for i, (_, row) in enumerate(top_df.head(5).iterrows(), 1):
            emoji = "🟢" if row['score'] >= 4 else "🟡" if row['score'] >= 3 else "🔴"
            print(f"  {i}. {emoji} {row['morningstar_rating']} {row['asset'][:35]:<35} | {row['risk_level']}")
        
        high_risk = df[df['risk_score'] >= 3]
        if not high_risk.empty:
            print(f"\n🚨 HIGH RISK (pesano {high_risk['weight'].sum():.1%}):")
            for _, row in high_risk.iterrows():
                print(f"  ⚠️  {row['isin'][:12]} | {row['asset'][:30]}: {row['weight']:.0%}")
        
        print(f"\n✅ SALVATO: data/morningstar_proxy.json")
        print("="*80)

if __name__ == "__main__":
    agent = MorningstarProxyAgent()
    ratings = agent.get_proxy_ratings()

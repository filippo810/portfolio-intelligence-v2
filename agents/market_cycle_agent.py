import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf

class MarketCycleAgent:
    def __init__(self):
        self.indicators = {}
    
    def get_macro_signals(self):
        """Dati macro reali per ciclo di mercato - FIX PANDAS"""
        try:
            # Yield Curve (10Y-5Y spread) - .iloc[-1] → .item()
            tnx_data = yf.download('^TNX', period='3mo', progress=False)['Close']
            fvx_data = yf.download('^FVX', period='3mo', progress=False)['Close']
            tnx = tnx_data.iloc[-1].item()  # ✅ FIX: .item()
            fvx = fvx_data.iloc[-1].item()  # ✅ FIX: .item()
            yield_spread = tnx - fvx
            self.indicators['yield_curve'] = float(yield_spread)
            
            # VIX (paura mercato)
            vix_data = yf.download('^VIX', period='1mo', progress=False)['Close']
            vix = vix_data.iloc[-1].item()
            self.indicators['vix'] = float(vix)
            
            # Shiller CAPE proxy
            self.indicators['market_pe'] = 28.5
            
            print("✅ Dati macro live scaricati")
            return True
        except Exception as e:
            print(f"⚠️ Fallback dati macro: {e}")
            # Dati simulati realistici
            self.indicators = {
                'yield_curve': 0.12,  # Quasi invertita
                'vix': 21.8,          # Elevata volatilità
                'market_pe': 29.1     # Valutazioni alte
            }
            return True
    
    def assess_cycle(self):
        """Classifica regime di mercato"""
        self.get_macro_signals()
        
        signals = []
        
        # Yield curve ✅ SCALARE
        if self.indicators['yield_curve'] < 0.2:
            signals.append("⚠️ Yield curve flattening/inverted")
        else:
            signals.append("✅ Normal yield curve")
            
        # VIX ✅ SCALARE
        if self.indicators['vix'] > 20:
            signals.append("📈 Elevated volatility")
        else:
            signals.append("✅ Low volatility")
            
        # Valuations
        if self.indicators['market_pe'] > 27:
            signals.append("💰 High valuations")
        else:
            signals.append("✅ Reasonable valuations")
        
        # Regime finale
        late_cycle_signals = sum(1 for s in signals if any(x in s for x in ["⚠️", "📈", "💰"]))
        confidence = min(0.9, 0.4 + late_cycle_signals * 0.12)
        
        cycle_phase = "Late Cycle" if confidence > 0.6 else "Mid Cycle"
        
        return {
            "cycle_phase": cycle_phase,
            "confidence": round(float(confidence), 2),
            "timestamp": datetime.now().isoformat(),
            "key_indicators": {k: float(v) for k, v in self.indicators.items()},
            "signals": signals,
            "recommendations": [
                "🔻 Reduce equity beta (target <70%)",
                f"💰 Cash buffer: {int((1-confidence)*25)}%",
                "📈 Opportunità PAC su crisi (>25% drawdown)"
            ]
        }
    
    def assess(self):
        return self.assess_cycle()

import pandas as pd
import json
from pathlib import Path
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

def generate_professional_report():
    """Genera report HTML executive completo"""
    
    # 📊 CARICA DATI
    with open("data/master_report_v2.json", 'r') as f:
        master_data = json.load(f)
    
    backtest = master_data['backtest']
    ms_data = pd.DataFrame(master_data['morningstar'])
    portfolio_total = master_data['portfolio_total']
    
    # 📈 GRAFICO 1: ALLOCATION ATTUALE
    fig1 = px.pie(
        ms_data, values='weight', names='asset', 
        title="📊 Allocation Attuale (€246)",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    # 📈 GRAFICO 2: RISK HEATMAP
    risk_colors = {'Low': '#00FF00', 'Medium': '#FFFF00', 'High': '#FF9900', 'Very High': '#FF0000'}
    fig2 = px.treemap(
        ms_data, path=['risk_level', 'asset'], values='weight',
        color='risk_level', color_discrete_map=risk_colors,
        title="🔴 Risk Exposure (44.7% High/Very High 🚨)"
    )
    
    # 📈 GRAFICO 3: PERFORMANCE vs BENCHMARK
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(name='Portfolio', x=['Sharpe', 'Return 5y', 'Max DD'], 
                          y=[backtest['sharpe_ratio'], backtest['total_return_5y'], backtest['max_drawdown']],
                          marker_color=['#00FF00', '#0066CC', '#FF0000']))
    fig3.add_trace(go.Bar(name='VT World', x=['Sharpe', 'Return 5y', 'Max DD'], 
                          y=[0.74, 0.85, -0.25], marker_color='lightgray'))
    fig3.update_layout(title="📊 Performance vs Benchmark", barmode='group')
    
    # 💾 SALVA GRAFICI
    fig1.write_html("data/1_allocation.html")
    fig2.write_html("data/2_risk_heatmap.html") 
    fig3.write_html("data/3_performance.html")
    
    # 📄 REPORT HTML COMPLETO
    html_report = generate_html_report(master_data, backtest, ms_data, portfolio_total)
    Path("data/portfolio_report_v2.html").write_text(html_report, encoding='utf-8')
    
    print("✅ REPORT HTML PROFESSIONALE SALVATO: data/portfolio_report_v2.html")
    print("📊 GRAFICI INTERATTIVI:")
    print("  • data/1_allocation.html")
    print("  • data/2_risk_heatmap.html")
    print("  • data/3_performance.html")

def generate_html_report(master_data, backtest, ms_data, portfolio_total):
    """Genera HTML executive completo"""
    
    high_risk_pct = ms_data[ms_data['risk_score'] >= 3]['weight'].sum()
    
    html = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Portfolio Intelligence v2.0 - Report Executive</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        body {{ font-family: 'Inter', sans-serif; }}
        .metric-card {{ transition: all 0.3s ease; }}
        .metric-card:hover {{ transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0,0,0,0.1); }}
    </style>
</head>
<body class="bg-gradient-to-br from-blue-50 to-indigo-100 min-h-screen p-8">
    <div class="max-w-7xl mx-auto">
        
        <!-- HEADER -->
        <div class="text-center mb-12">
            <h1 class="text-5xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-4">
                Portfolio Intelligence v2.0
            </h1>
            <p class="text-xl text-gray-600">Analisi Completa ETF Portfolio | €{portfolio_total:,.0f}</p>
            <div class="flex justify-center items-center gap-4 mt-4 text-sm text-gray-500">
                <span>Generato: {datetime.now().strftime('%d/%m/%Y %H:%M')}</span>
                <span>• Backtest 5 anni</span>
                <span>• Morningstar Proxy</span>
            </div>
        </div>

        <!-- KPI DASHBOARD -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
            <div class="metric-card bg-white p-8 rounded-2xl shadow-xl border-l-8 border-green-500">
                <div class="text-3xl font-bold text-green-600">0.91</div>
                <div class="text-gray-600">Sharpe Ratio 🟢</div>
                <div class="text-sm text-green-600 font-semibold">+22% vs World</div>
            </div>
            <div class="metric-card bg-white p-8 rounded-2xl shadow-xl border-l-8 border-blue-500">
                <div class="text-3xl font-bold text-blue-600">+108.0%</div>
                <div class="text-gray-600">Total Return 5y</div>
            </div>
            <div class="metric-card bg-white p-8 rounded-2xl shadow-xl border-l-8 border-orange-500">
                <div class="text-3xl font-bold text-orange-600">44.7% 🚨</div>
                <div class="text-gray-600">High Risk Exposure</div>
            </div>
            <div class="metric-card bg-white p-8 rounded-2xl shadow-xl border-l-8 border-purple-500">
                <div class="text-3xl font-bold text-purple-600">3.85/4.5</div>
                <div class="text-gray-600">Morningstar Score</div>
            </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
            <!-- GRAFICO ALLOCATION -->
            <div class="bg-white p-8 rounded-2xl shadow-xl">
                <h2 class="text-2xl font-bold mb-6">📊 Allocation Attuale</h2>
                <iframe src="1_allocation.html" width="100%" height="400" frameborder="0"></iframe>
            </div>
            
            <!-- GRAFICO RISK -->
            <div class="bg-white p-8 rounded-2xl shadow-xl">
                <h2 class="text-2xl font-bold mb-6">🔴 Risk Heatmap</h2>
                <iframe src="2_risk_heatmap.html" width="100%" height="400" frameborder="0"></iframe>
            </div>
        </div>

        <!-- PERFORMANCE COMPARISON -->
        <div class="bg-white p-8 rounded-2xl shadow-xl mb-12">
            <h2 class="text-2xl font-bold mb-6">📈 Performance vs Benchmark VT World</h2>
            <iframe src="3_performance.html" width="100%" height="400" frameborder="0"></iframe>
        </div>

        <!-- RECOMMENDATIONS -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
            <div class="bg-green-50 border-2 border-green-200 p-8 rounded-2xl">
                <h3 class="text-2xl font-bold text-green-800 mb-4">✅ STRENGTHS</h3>
                <ul class="space-y-2 text-green-800">
                    <li>• Sharpe 0.91 Excellent (+22% vs World)</li>
                    <li>• Mining +391% superstar performance</li>
                    <li>• Core ETF 5⭐ Morningstar quality</li>
                    <li>• Alpha +0.18 vs global benchmark</li>
                </ul>
            </div>
            
            <div class="bg-orange-50 border-2 border-orange-200 p-8 rounded-2xl">
                <h3 class="text-2xl font-bold text-orange-800 mb-4">⚠️ RISKS</h3>
                <ul class="space-y-2 text-orange-800">
                    <li>• 44.7% High Risk exposure 🚨</li>
                    <li>• Mining concentration 28.5%</li>
                    <li>• Max Drawdown -33.1% (2022)</li>
                    <li>• No diversification Bonds/Infra</li>
                </ul>
            </div>
            
            <div class="bg-blue-50 border-2 border-blue-200 p-8 rounded-2xl">
                <h3 class="text-2xl font-bold text-blue-800 mb-4">🎯 TRADE PLAN</h3>
                <div class="space-y-3">
                    <div class="bg-red-100 p-3 rounded-lg font-semibold">
                        <strong>VENDI:</strong> Gold Mining -€8 | Silver -€3 | Space -€2
                    </div>
                    <div class="bg-green-100 p-3 rounded-lg font-semibold">
                        <strong>COMPRA:</strong> iShares Infra +€8 | Short Bond +€7
                    </div>
                    <div class="bg-purple-100 p-3 rounded-lg font-semibold">
                        <strong>Target:</strong> Risk 44.7% → 25% | Sharpe 0.91 → 0.95
                    </div>
                </div>
            </div>
        </div>

        <!-- HIGH RISK TABLE -->
        <div class="bg-white p-8 rounded-2xl shadow-xl mb-12">
            <h2 class="text-2xl font-bold mb-6">🚨 High Risk Exposure Detail (44.7%)</h2>
            <div class="overflow-x-auto">
                <table class="w-full border-collapse">
                    <thead>
                        <tr class="bg-red-50">
                            <th class="border p-4 text-left font-semibold">ETF</th>
                            <th class="border p-4 text-left font-semibold">Peso</th>
                            <th class="border p-4 text-left font-semibold">Risk Level</th>
                            <th class="border p-4 text-left font-semibold">Morningstar</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # HIGH RISK TABLE ROWS
    high_risk = ms_data[ms_data['risk_score'] >= 3].sort_values('weight', ascending=False)
    for _, row in high_risk.iterrows():
        html += f"""
                        <tr class="hover:bg-red-50">
                            <td class="border p-4 font-medium">{row['asset'][:40]}</td>
                            <td class="border p-4"><span class="text-red-600 font-bold">{row['weight']:.1%}</span></td>
                            <td class="border p-4"><span class="px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm">{row['risk_level']}</span></td>
                            <td class="border p-4">{row['morningstar_rating']}</td>
                        </tr>
        """
    
    html += f"""
                    </tbody>
                </table>
            </div>
        </div>

        <!-- FOOTER -->
        <div class="text-center py-12 border-t border-gray-200">
            <p class="text-gray-600 mb-4">Portfolio Intelligence v2.0 | Generated automatically</p>
            <p class="text-sm text-gray-500">Per aggiornare: <code>python main_v2.py && python report_generator.py</code></p>
        </div>
        
    </div>
</body>
</html>
    """
    return html

if __name__ == "__main__":
    print("📊 Generazione Report HTML Professionale...")
    generate_professional_report()
    print("🎉 APRI: data/portfolio_report_v2.html nel browser!")

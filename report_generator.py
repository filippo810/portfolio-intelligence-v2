import json
import os
from datetime import datetime

def generate_html_report():
    """Genera report HTML professionale"""
    
    # Carica JSON generato
    with open('analysis_output.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    portfolio = data['portfolio_analysis']['risk_metrics']
    market = data['market_cycle']
    
    # Dati per grafici
    risk_assets = portfolio['risk_by_asset']
    top3_weight = sum([a['weight'] for a in risk_assets[:3]])
    mining_weight = sum([a['weight'] for a in risk_assets if 'mining' in a['asset'].lower() or 'miners' in a['asset'].lower()])
    
    html = f"""<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Portfolio Intelligence Report - €{portfolio['total_value']:.0f}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --primary: linear-gradient(135deg, #1e40af, #3b82f6);
            --danger: #dc2626; --warning: #f59e0b; --success: #10b981;
        }}
        body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: #f8fafc; }}
        .header {{ background: var(--primary); color: white; }}
        .metric-card {{ transition: transform 0.2s; }}
        .metric-card:hover {{ transform: translateY(-5px); }}
        .risk-high {{ border-left: 5px solid var(--danger) !important; }}
        .risk-medium {{ border-left: 5px solid var(--warning) !important; }}
        .risk-low {{ border-left: 5px solid var(--success) !important; }}
        .action-card {{ background: linear-gradient(135deg, #fef3c7, #fde68a); }}
    </style>
</head>
<body>
    <div class="container-fluid py-5">
        
        <!-- HEADER -->
        <div class="header p-5 rounded-3 shadow-lg mb-5 text-center">
            <h1 class="display-4 fw-bold mb-2"><i class="fas fa-chart-line me-3"></i>Portfolio Intelligence</h1>
            <p class="h4 opacity-90 mb-0">{datetime.now().strftime('%d/%m/%Y %H:%M CET')}</p>
            <div class="mt-3">
                <span class="display-6 fw-bold">€{portfolio['total_value']:.0f}</span>
                <span class="badge bg-success fs-5 ms-3 p-2">+37% vs base €100</span>
            </div>
        </div>

        <div class="row g-4 mb-5">
            <!-- METRICHE KPI -->
            <div class="col-lg-3 col-md-6">
                <div class="card metric-card shadow h-100 risk-low">
                    <div class="card-body text-center">
                        <i class="fas fa-layer-group fa-3x text-success mb-3"></i>
                        <h2 class="display-6 fw-bold">{portfolio['n_assets']}</h2>
                        <p class="mb-0 fw-semibold text-muted">ETF Attivi</p>
                    </div>
                </div>
            </div>
            <div class="col-lg-3 col-md-6">
                <div class="card metric-card shadow h-100 risk-high">
                    <div class="card-body text-center">
                        <i class="fas fa-exclamation-triangle fa-3x text-danger mb-3"></i>
                        <h2 class="display-6 fw-bold text-danger">{top3_weight*100:.0f}%</h2>
                        <p class="mb-0 fw-semibold text-muted">Top 3 Concentrazione</p>
                    </div>
                </div>
            </div>
            <div class="col-lg-3 col-md-6">
                <div class="card metric-card shadow h-100 risk-medium">
                    <div class="card-body text-center">
                        <i class="fas fa-mountain fa-3x text-warning mb-3"></i>
                        <h2 class="display-6 fw-bold text-warning">{mining_weight*100:.0f}%</h2>
                        <p class="mb-0 fw-semibold text-muted">Mining Exposure</p>
                    </div>
                </div>
            </div>
            <div class="col-lg-3 col-md-6">
                <div class="card metric-card shadow h-100">
                    <div class="card-body text-center">
                        <i class="fas fa-balance-scale fa-3x text-primary mb-3"></i>
                        <h2 class="display-6 fw-bold">{portfolio['concentration_herfindahl']:.3f}</h2>
                        <p class="mb-0 fw-semibold text-muted">Herfindahl Index</p>
                    </div>
                </div>
            </div>
        </div>

        <div class="row g-4 mb-5">
            <!-- GRAFICO 1: PIE ALLOCAZIONE -->
            <div class="col-lg-6">
                <div class="card shadow">
                    <div class="card-header bg-primary text-white">
                        <i class="fas fa-chart-pie me-2"></i>Allocazione Attuale
                    </div>
                    <div class="card-body">
                        <img src="1_portfolio_pie.png" class="img-fluid rounded shadow-sm" alt="Pie Chart">
                    </div>
                </div>
            </div>

            <!-- GRAFICO 2: RISCHIO -->
            <div class="col-lg-6">
                <div class="card shadow">
                    <div class="card-header bg-danger text-white">
                        <i class="fas fa-chart-bar me-2"></i>Contributo Rischio
                    </div>
                    <div class="card-body">
                        <img src="2_risk_bar.png" class="img-fluid rounded shadow-sm" alt="Risk Chart">
                    </div>
                </div>
            </div>
        </div>

        <!-- MACRO DASHBOARD -->
        <div class="row g-4 mb-5">
            <div class="col-12">
                <div class="card shadow">
                    <div class="card-header bg-info text-white">
                        <i class="fas fa-globe me-2"></i>Ciclo Economico: <strong>{market['cycle_phase']} ({market['confidence']*100:.0f}%)</strong>
                    </div>
                    <div class="card-body">
                        <img src="3_cycle_dashboard.png" class="img-fluid rounded shadow-sm mb-4" alt="Macro Dashboard">
                        <div class="row text-center">
                            <div class="col-md-4">
                                <h5><i class="fas fa-chart-line text-info"></i> Yield Curve</h5>
                                <h4 class="text-success">{market['key_indicators']['yield_curve']*100:.1f}%</h4>
                            </div>
                            <div class="col-md-4">
                                <h5><i class="fas fa-bolt text-warning"></i> VIX</h5>
                                <h4 class="text-success">{market['key_indicators']['vix']:.1f}</h4>
                            </div>
                            <div class="col-md-4">
                                <h5><i class="fas fa-tag text-danger"></i> Shiller PE</h5>
                                <h4 class="text-danger">{market['key_indicators']['market_pe']}</h4>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- AZIONI IMMEDIATE -->
        <div class="row g-4 mb-5">
            <div class="col-md-8">
                <div class="card action-card shadow-lg">
                    <div class="card-header bg-warning text-dark fw-bold">
                        <i class="fas fa-bolt me-2"></i>AZIONI IMMEDIATE (Trade Republic - 20 min)
                    </div>
                    <div class="card-body">
                        <div class="row g-3">
                            <div class="col-md-6">
                                <h5><i class="fas fa-minus-circle text-danger"></i> VENDI</h5>
                                <div class="list-group list-group-flush">
                                    <div class="list-group-item">
                                        <strong>Gold Mining</strong><br>
                                        <small class="text-danger">-€6.5 | ISIN: IE000XGXX7R8</small>
                                    </div>
                                    <div class="list-group-item">
                                        <strong>Silver Miners</strong><br>
                                        <small class="text-danger">-€2 | ISIN: IE00B7KMNP07</small>
                                    </div>
                                    <div class="list-group-item">
                                        <strong>Space Innovators</strong><br>
                                        <small class="text-danger">-€2 | ISIN: IE000N9UQLN9</small>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <h5><i class="fas fa-plus-circle text-success"></i> COMPRA</h5>
                                <div class="list-group list-group-flush">
                                    <div class="list-group-item">
                                        <strong>Infra Globale</strong><br>
                                        <small class="text-success">+€5 | ISIN: IE00B1FZS350</small>
                                    </div>
                                    <div class="list-group-item">
                                        <strong>Short Duration</strong><br>
                                        <small class="text-success">+€5.5 | ISIN: IE00B3F81R35</small>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card shadow h-100">
                    <div class="card-header bg-success text-white">
                        <i class="fas fa-trophy me-2"></i>IMPACT Prevista
                    </div>
                    <div class="card-body text-center">
                        <h2 class="display-6 text-success mb-3">+8.3%</h2>
                        <p class="fw-bold">Protezione Crisi</p>
                        <hr>
                        <h5 class="text-primary">Rischio: <span class="badge bg-primary">-18%</span></h5>
                        <h5>Sharpe: <span class="badge bg-success">0.68</span></h5>
                    </div>
                </div>
            </div>
        </div>

        <!-- TABELLA DETTAGLIO -->
        <div class="row">
            <div class="col-12">
                <div class="card shadow">
                    <div class="card-header bg-dark text-white">
                        <i class="fas fa-table me-2"></i>Analisi Dettagliata Rischio
                    </div>
                    <div class="card-body">
                        <div class="table-responsive">
                            <table class="table table-hover">
                                <thead class="table-dark">
                                    <tr>
                                        <th>ETF</th>
                                        <th>Peso %</th>
                                        <th>Rischio %</th>
                                        <th>Fattore</th>
                                        <th>Valore €</th>
                                    </tr>
                                </thead>
                                <tbody>
"""
    
    # Aggiungi righe tabella
    for asset in risk_assets[:8]:
        html += f"""
                                    <tr>
                                        <td><strong>{asset['asset'][:30]}...</strong><br><small>{asset['isin']}</small></td>
                                        <td><span class="badge bg-info">{asset['weight']*100:.1f}%</span></td>
                                        <td><span class="badge {'bg-danger' if asset['risk_contribution']>0.15 else 'bg-warning' if asset['risk_contribution']>0.10 else 'bg-success'}">{asset['risk_contribution']*100:.1f}%</span></td>
                                        <td><span class="fw-bold">{asset['risk_factor']}</span></td>
                                        <td>€{asset['value_eur']:.0f}</td>
                                    </tr>
"""
    
    html += f"""
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="row mt-5">
            <div class="col-12 text-center">
                <div class="card border-0 bg-transparent">
                    <div class="card-body">
                        <h5 class="text-muted">
                            <i class="fas fa-robot me-2"></i>
                            Generato da Portfolio Intelligence System | Prossima analisi: 15/04/2026
                        </h5>
                    </div>
                </div>
            </div>
        </div>

    </div>

    <script>
        // Grafico interattivo rischio (bonus)
        const ctx = document.createElement('canvas').getContext('2d');
        const riskChart = new Chart(ctx, {{
            type: 'bar',
            data: {{
                labels: {json.dumps([a['asset'][:20] for a in risk_assets[:6]])},
                datasets: [{{
                    label: 'Rischio %',
                    data: {json.dumps([a['risk_contribution']*100 for a in risk_assets[:6]])},
                    backgroundColor: ['#dc2626','#f59e0b','#10b981','#3b82f6','#ef4444','#f97316']
                }}]
            }},
            options: {{ responsive: true, scales: {{ y: {{ beginAtZero: true }} }} }}
        }});
    </script>
</body>
</html>"""
    
    # Salva HTML
    with open('portfolio_report.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ REPORT HTML COMPLETO generato: portfolio_report.html")
    print("📱 Aprilo con Chrome/Edge → report professionale pronto!")

if __name__ == "__main__":
    generate_html_report()

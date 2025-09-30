import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Carregar os dados
df = pd.read_csv('Vendas.csv', sep=';')

# Calcular métricas importantes
df['Receita'] = df['Conversao'] * df['TicketMedio']
df['ROI'] = ((df['Receita'] - df['Investimento']) / df['Investimento']) * 100

# ✅ Corrigido: Devolução já vem como decimal (ex: 0.08 = 8%)
df['Receita_Liquida'] = df['Receita'] - (df['Receita'] * df['Devolucao%'])
df['ROI_Liquido'] = ((df['Receita_Liquida'] - df['Investimento']) / df['Investimento']) * 100

# Taxa de conversão
df['Taxa_Conversao'] = (df['Conversao'] / df['Cliques']) * 100

# ✅ Corrigido: usar ROI_Liquido no score
df['Score_Recomendacao'] = (
    (df['ROI_Liquido'] / df['ROI_Liquido'].max()) * 0.4 +
    (df['Taxa_Conversao'] / df['Taxa_Conversao'].max()) * 0.3 +
    (df['Conversao'] / df['Conversao'].max()) * 0.3
)
df_recomendacao = df.sort_values('Score_Recomendacao', ascending=False)

# Identificar destaques
melhor_roi = df.loc[df['ROI'].idxmax()]
melhor_roi_liquido = df.loc[df['ROI_Liquido'].idxmax()]
melhor_conversao = df.loc[df['Conversao'].idxmax()]
melhor_taxa_conversao = df.loc[df['Taxa_Conversao'].idxmax()]

# Dashboard visual e storytelling
fig = make_subplots(
    rows=3, cols=2,
    subplot_titles=(
        'Vendas (Conversões) por Canal',
        'ROI (%) por Canal',
        'Investimento vs Receita por Canal',
        'Taxa de Conversão (%) por Canal',
        'ROI Líquido (%) - Após Devoluções',
        'Comparação: ROI vs ROI Líquido'
    ),
    specs=[[{"type": "bar"}, {"type": "bar"}],
           [{"type": "bar"}, {"type": "bar"}],
           [{"type": "bar"}, {"type": "bar"}]],
    vertical_spacing=0.08,  # Menor espaço para acomodar 3 linhas
    horizontal_spacing=0.10 # Espaço horizontal mantido
)

# Gráfico 1: Vendas por canal
cores_volume = ['#1f77b4' if canal != melhor_conversao['Canal'] else '#ff7f0e' for canal in df['Canal']]
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['Conversao'],
        name='Conversões',
        marker_color=cores_volume,
        text=df['Conversao'],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Conversões: %{y}<extra></extra>'
    ),
    row=1, col=1
)

# Gráfico 2: ROI por canal
cores_roi = ['#2ca02c' if canal != melhor_roi['Canal'] else '#d62728' for canal in df['Canal']]
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['ROI'],
        name='ROI (%)',
        marker_color=cores_roi,
        text=[f"{roi:.1f}%" for roi in df['ROI']],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>ROI: %{y:.1f}%<extra></extra>'
    ),
    row=1, col=2
)

# Gráfico 3: Investimento vs Receita
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['Investimento'],
        name='Investimento',
        marker_color='rgba(255,99,99,0.8)',
        opacity=0.85,
        hovertemplate='<b>%{x}</b><br>Investimento: R$ %{y:,.0f}<extra></extra>'
    ),
    row=2, col=1
)
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['Receita'],
        name='Receita',
        marker_color='rgba(99,255,99,0.8)',
        opacity=0.85,
        hovertemplate='<b>%{x}</b><br>Receita: R$ %{y:,.0f}<extra></extra>'
    ),
    row=2, col=1
)

# Gráfico 4: Taxa de conversão
cores_taxa = ['#ff7f0e' if canal != melhor_taxa_conversao['Canal'] else '#9467bd' for canal in df['Canal']]
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['Taxa_Conversao'],
        name='Taxa Conversão (%)',
        marker_color=cores_taxa,
        text=[f"{taxa:.2f}%" for taxa in df['Taxa_Conversao']],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Taxa: %{y:.2f}%<extra></extra>'
    ),
    row=2, col=2
)

# Gráfico 5: ROI Líquido (após devoluções)
melhor_roi_liquido = df.loc[df['ROI_Liquido'].idxmax()]
cores_roi_liquido = ['#8e44ad' if canal != melhor_roi_liquido['Canal'] else '#e74c3c' for canal in df['Canal']]
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['ROI_Liquido'],
        name='ROI Líquido (%)',
        marker_color=cores_roi_liquido,
        text=[f"{roi:.1f}%" for roi in df['ROI_Liquido']],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>ROI Líquido: %{y:.1f}%<br>Taxa de Devolução: %{customdata}%<extra></extra>',
        customdata=df['Devolucao%']
    ),
    row=3, col=1
)

# Gráfico 6: Comparação ROI vs ROI Líquido
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['ROI'],
        name='ROI Bruto',
        marker_color='rgba(46,160,44,0.7)',
        hovertemplate='<b>%{x}</b><br>ROI Bruto: %{y:.1f}%<extra></extra>'
    ),
    row=3, col=2
)
fig.add_trace(
    go.Bar(
        x=df['Canal'],
        y=df['ROI_Liquido'],
        name='ROI Líquido',
        marker_color='rgba(214,39,40,0.7)',
        hovertemplate='<b>%{x}</b><br>ROI Líquido: %{y:.1f}%<extra></extra>'
    ),
    row=3, col=2
)

# Layout e storytelling
fig.update_layout(
    title={
        'text': 'Dashboard Completo - Análise de Performance por Canal de Vendas<br><sub>Incluindo Análise de ROI Líquido (Após Devoluções)</sub>',
        'x': 0.5,
        'xanchor': 'center',
        'font': {'size': 22}
    },
    showlegend=True,
    height=1200,  # Altura maior para acomodar 3 linhas
    width=1400,  # Largura mantida
    margin=dict(t=100, b=50, l=50, r=50),  # Margem superior maior para o título
    plot_bgcolor='rgba(245,245,245,1)',
    paper_bgcolor='white'
)

fig.update_xaxes(title_text="Canal de Marketing", row=1, col=1)
fig.update_yaxes(title_text="Número de Conversões", row=1, col=1)
fig.update_xaxes(title_text="Canal de Marketing", row=1, col=2)
fig.update_yaxes(title_text="ROI (%)", row=1, col=2)
fig.update_xaxes(title_text="Canal de Marketing", row=2, col=1)
fig.update_yaxes(title_text="Valor (R$)", row=2, col=1)
fig.update_xaxes(title_text="Canal de Marketing", row=2, col=2)
fig.update_yaxes(title_text="Taxa de Conversão (%)", row=2, col=2)
fig.update_xaxes(title_text="Canal de Marketing", row=3, col=1)
fig.update_yaxes(title_text="ROI Líquido (%)", row=3, col=1)
fig.update_xaxes(title_text="Canal de Marketing", row=3, col=2)
fig.update_yaxes(title_text="ROI (%)", row=3, col=2)

# Anotações para storytelling
fig.add_annotation(
    text=f"🏆 Canal recomendado para maior investimento: <b>{df_recomendacao.iloc[0]['Canal']}</b>",
    xref="paper", yref="paper", x=0.01, y=1.07,
    showarrow=False, align="left",
    font=dict(size=16, color="white"),
    bgcolor="rgba(0,123,255,0.8)",
    bordercolor="white", borderwidth=2,
    borderpad=10
)
melhor_roi_liquido = df.loc[df['ROI_Liquido'].idxmax()]
fig.add_annotation(
    text=f"💡 Destaques:<br>- Melhor ROI: {melhor_roi['Canal']} ({melhor_roi['ROI']:.1f}%)<br>- Melhor ROI Líquido: {melhor_roi_liquido['Canal']} ({melhor_roi_liquido['ROI_Liquido']:.1f}%)<br>- Mais conversões: {melhor_conversao['Canal']} ({melhor_conversao['Conversao']})<br>- Melhor taxa: {melhor_taxa_conversao['Canal']} ({melhor_taxa_conversao['Taxa_Conversao']:.2f}%)",
    xref="paper", yref="paper", x=0.99, y=1.09,
    showarrow=False, align="right",
    font=dict(size=12, color="#333"),
    bgcolor="rgba(255,255,255,0.95)",
    bordercolor="#007bff", borderwidth=1,
    borderpad=8
)

# Salvar dashboard HTML
fig.write_html(
    "analise_vendas_completa.html",
    include_plotlyjs=True,
    config={'displayModeBar': True, 'displaylogo': False},
    full_html=True,
    auto_open=False
)

print("\n=== ANÁLISE DETALHADA ===")
print("\n1. PERFORMANCE POR CANAL:")
for index, row in df.iterrows():
    print(f"\n{row['Canal']}:")
    print(f"   - Investimento: R$ {row['Investimento']:,.2f}")
    print(f"   - Receita: R$ {row['Receita']:,.2f}")
    print(f"   - ROI: {row['ROI']:.2f}%")
    print(f"   - ROI Líquido: {row['ROI_Liquido']:.2f}%")
    print(f"   - Taxa de Conversão: {row['Taxa_Conversao']:.2f}%")
    print(f"   - Conversões: {row['Conversao']}")
    print(f"   - Taxa de Devolução: {row['Devolucao%']}%")

melhor_roi_liquido = df.loc[df['ROI_Liquido'].idxmax()]

print(f"\n=== DESTAQUES ===")
print(f"🏆 Melhor ROI: {melhor_roi['Canal']} ({melhor_roi['ROI']:.2f}%)")
print(f"🏆 Melhor ROI Líquido: {melhor_roi_liquido['Canal']} ({melhor_roi_liquido['ROI_Liquido']:.2f}%)")
print(f"🏆 Mais Conversões: {melhor_conversao['Canal']} ({melhor_conversao['Conversao']} conversões)")
print(f"🏆 Melhor Taxa de Conversão: {melhor_taxa_conversao['Canal']} ({melhor_taxa_conversao['Taxa_Conversao']:.2f}%)")

print(f"\n=== RECOMENDAÇÃO PARA PRÓXIMO MÊS ===")
print(f"\n🎯 CANAL RECOMENDADO PARA MAIOR INVESTIMENTO: {df_recomendacao.iloc[0]['Canal']}")
print(f"\nMotivos:")
print(f"   ✅ ROI: {df_recomendacao.iloc[0]['ROI']:.2f}%")
print(f"   ✅ Taxa de Conversão: {df_recomendacao.iloc[0]['Taxa_Conversao']:.2f}%")
print(f"   ✅ Volume de Conversões: {df_recomendacao.iloc[0]['Conversao']}")
print(f"   ✅ Score de Recomendação: {df_recomendacao.iloc[0]['Score_Recomendacao']:.3f}")

print(f"\n📊 RANKING DE CANAIS (por recomendação):")
for i, (index, row) in enumerate(df_recomendacao.iterrows(), 1):
    print(f"{i}º {row['Canal']} (Score: {row['Score_Recomendacao']:.3f})")

print(f"\n📁 Arquivo gerado:")
print(f"   - analise_vendas_completa.html (dashboard completo com todos os gráficos e explicações)")

print(f"\n" + "="*50)
print("ANÁLISE CONCLUÍDA!")
print("Abra o arquivo 'analise_vendas_completa.html' no seu navegador para visualizar o dashboard completo.")
print("="*50)

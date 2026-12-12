from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import pandas as pd

# 1. Leitura do arquivo em um DataFrame
df = pd.read_csv('ecommerce_estatistica.csv')

# Opções do filtro (Gênero)
lista_genero = df['Gênero'].unique()
options = [{'label': genero, 'value': genero} for genero in lista_genero]


def cria_graficos(selecao_genero):
    filtro_df = df[df['Gênero'].isin(selecao_genero)]

    # Histograma
    fig1 = px.histogram(filtro_df, x='Preço', nbins=30, title='Distribuição de Preços',
                        color_discrete_sequence=['#1f77b4'])
    fig1.update_layout(
        xaxis_title='Preço (R$)', yaxis_title='Quantidade de Produtos')

    # Gráfico de Pizza
    fig2 = px.pie(filtro_df, names='Temporada', hole=0.2, title='Produtos por Temporada',
                  color_discrete_sequence=px.colors.sequential.RdBu)

    # Gráfico de Bolha
    fig3 = px.scatter(filtro_df, x='Nota', y='Preço', size='Qtd_Vendidos_Cod', color='Gênero', hover_name='Título',
                      size_max=60)
    fig3.update_layout(title='Preço por Nota e Quantidade Vendida', xaxis_title='Nota', yaxis_title='Preço (R$)')

    # Gráfico de Barra - Top 10 marcas mais vendidas
    top_marcas = (filtro_df.groupby('Marca')['Qtd_Vendidos_Cod'].sum().nlargest(10).reset_index())
    fig4 = px.bar(top_marcas, x='Marca', y='Qtd_Vendidos_Cod', color='Marca',
                  color_discrete_sequence=px.colors.qualitative.Bold)
    fig4.update_layout(
        title='Top 10 Marcas por Quantidade Vendida',
        xaxis_title='Marca',
        yaxis_title='Quantidade Vendida',
        showlegend=False,
        plot_bgcolor='rgba(222, 255, 253, 1)',
        paper_bgcolor='rgba(186, 245, 241, 1)',
    )

    # Mapa de Calor de Correlação
    df_corr = filtro_df[
        ['Nota', 'N_Avaliações', 'Desconto', 'Preço', 'Qtd_Vendidos_Cod', 'Marca_Freq', 'Material_Freq']].corr()
    fig5 = px.imshow(df_corr, text_auto='.2f', aspect='auto', color_continuous_scale='Viridis',
                     title='Mapa de Calor de Correlação')

    # Gráfico 3D
    fig6 = px.scatter_3d(filtro_df, x='Nota', y='Preço', z='Desconto', color='Gênero', hover_name='Título')
    fig6.update_layout(
        title='Nota vs Preço vs Desconto',
        scene=dict(
            xaxis_title='Nota',
            yaxis_title='Preço',
            zaxis_title='Desconto (%)'
        )
    )

    # Gráfico de Área - Preço médio por Desconto
    preco_desconto = filtro_df.groupby('Desconto')['Preço'].mean().reset_index()
    fig7 = px.area(preco_desconto, x='Desconto', y='Preço', title='Preço Médio por Percentual de Desconto')
    fig7.update_layout(xaxis_title='Desconto (%)', yaxis_title='Preço Médio (R$)')

    return fig1, fig2, fig3, fig4, fig5, fig6, fig7

# 2. Cria App
def cria_app():
    app = Dash(__name__)

    app.layout = html.Div([
        html.H1('Dashboard E-commerce'),
        html.Div('''
        Análise dos produtos do e-commerce. Selecione o gênero para filtrar os gráficos.
        '''),
        html.Br(),
        dcc.Checklist(
            id='id_selecao_genero',
            options=options,
            value=['Masculino', 'Feminino'],  # Valor padrão
            inline=True
        ),
        dcc.Graph(id='id_histograma'),
        dcc.Graph(id='id_pizza'),
        dcc.Graph(id='id_bolha'),
        dcc.Graph(id='id_barra'),
        dcc.Graph(id='id_mapa_calor'),
        dcc.Graph(id='id_3d'),
        dcc.Graph(id='id_area'),
    ])

    @app.callback(
        [
            Output('id_histograma', 'figure'),
            Output('id_pizza', 'figure'),
            Output('id_bolha', 'figure'),
            Output('id_barra', 'figure'),
            Output('id_mapa_calor', 'figure'),
            Output('id_3d', 'figure'),
            Output('id_area', 'figure'),
        ],
        [Input('id_selecao_genero', 'value')]
    )
    def atualiza_graficos(selecao_genero):
        return list(cria_graficos(selecao_genero))

    return app


# Executa App
if __name__ == '__main__':
    app = cria_app()
    app.run(debug=True, port=8050)  # Default 8050
# dashboard financiero
import plotly.express as px
import numpy as np
import pandas as pd
import pathlib
# Librerías necesarias
from dash import Dash, html, dcc, Input, Output, dash_table
import dash_bootstrap_components as dbc

# Iniciar app con tema Bootstrap
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Línea para github
server = app.server
app.title = "Dashboard Financiero"

# Leer el archivo 
df = pd.read_csv("empresas.csv")

sales_list = [
    "Total Revenues", "Cost of Revenue", "Gross Profit", "Total Operating Expenses",
    "Operating Income", "Net Income", "Shares Outstanding", "Close Stock Price",
    "Market Cap", "Multiple of Revenue"
]

# Paso 2_: layout del dashboard
app.layout = html.Div([
    # Línea al inicio del dashboard con todos los dropdown y filtros 
    html.Div([
        # Primer dropdown (selección de empresa)
        html.Div(
            dcc.Dropdown(
                id="stockdropdown",
                value=["Amazon", "Tesla", "Microsoft", "Apple", "Google"],
                options=[{"label": x, "value": x} for x in sorted(df["Company"].unique())],
                multi=True,
                className="six columns",
                style={
                    "width": "100%",
                    "whiteSpace": "nowrap",
                    "overflow": "hidden",
                    "textOverflow": "ellipsis"
                }
            ),
            style={"flex": "1"}
        ),

        # Segundo dropdown (selección de variable numérica)
        html.Div(
            dcc.Dropdown(
                id="numericdropdown",
                value="Total Revenues",
                clearable=False,
                options=[{"label": x, "value": x} for x in sales_list],
                className="six columns",
                style={"width": "100%"}
            ),
            style={"flex": "1"}
        ),
    ], className="custom-dropdown", style={
        "display": "flex",
        "gap": "20px",
        "alignItems": "center",
        "marginBottom": "20px"
    }),

    # Gráficas
    html.Div([dcc.Graph(id="bar", figure={})]),
    html.Div([dcc.Graph(id="boxplot", figure={})]),

    # Tabla
    html.Div([html.Div(id="table-container_1", style={"marginBottom": "15px", "marginTop": "0px"})])
])

# Paso 3_: callback para actualizar las gráficas y la tabla
@app.callback(
    [Output("bar", "figure"),
     Output("boxplot", "figure"),
     Output("table-container_1", "children")],
    [Input("stockdropdown", "value"),
     Input("numericdropdown", "value")]
)
def display_value(selected_stock, selected_numeric):
    # Si no hay empresa seleccionada, usar las 5 por defecto
    if not selected_stock or len(selected_stock) == 0:
        dfv_fltrd = df[df["Company"].isin(["Amazon", "Tesla", "Microsoft", "Apple", "Google"])]
        selected_stock = ["Amazon", "Tesla", "Microsoft", "Apple", "Google"]
    else:
        dfv_fltrd = df[df["Company"].isin(selected_stock)]

    # Gráfica de líneas
    fig = px.line(
        dfv_fltrd,
        color="Company",
        x="Quarter",
        y=selected_numeric,
        markers=True,
        width=1000,
        height=500
    )

    fig.update_layout(
        title=f"{selected_numeric} de {', '.join(selected_stock)}",
        xaxis_title="Quarters"
    )
    fig.update_traces(line=dict(width=2))

    # Gráfica boxplot
    fig2 = px.box(
        dfv_fltrd,
        color="Company",
        x="Company",
        y=selected_numeric,
        width=1000,
        height=500
    )
    fig2.update_layout(title=f"{selected_numeric} de {', '.join(selected_stock)}")

    # Tabla
    df_reshaped = dfv_fltrd.pivot(index="Company", columns="Quarter", values=selected_numeric)
    df_reshaped2 = df_reshaped.reset_index()

    # Tabla Dash
    table = dash_table.DataTable(
        columns=[{"name": i, "id": i} for i in df_reshaped2.columns],
        data=df_reshaped2.to_dict("records"),
        export_format="csv",
        fill_width=True,
        style_cell={"fontSize": "12px", "textAlign": "center"},
        style_header={"backgroundColor": "#2C3E50", "color": "white", "fontWeight": "bold"},
        style_data={"backgroundColor": "white", "color": "black"},
        style_table={"overflowX": "auto"}
    )

    return fig, fig2, table

# Paso 5_: correr el app con la versión para github
if __name__ == "__main__":
    app.run_server(debug=False, host="0.0.0.0", port=10000)

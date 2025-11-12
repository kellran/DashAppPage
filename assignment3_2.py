import numpy as np
from dash import Dash, dcc, html, Input, Output
import plotly.graph_objs as go

def equation(s, P_L_Y, P_Y, P_NOTL_NOT_Y):
    # P(~L|Y) = 1 - P(L|Y)
    P_NOTL_Y = 1.0 - P_L_Y
    # P(~Y) = 1 - P(Y)
    P_NOT_Y = 1.0 - P_Y

    longEquation = (P_L_Y * P_Y) + (P_NOTL_NOT_Y * P_NOT_Y)

    pi1 = (P_Y**4) *      1     * (P_NOTL_Y**7) *   1    *         1
    pi2 = (P_Y**3) *      1     * (P_NOTL_Y**6) * (s**1) * (longEquation**1)
    pi3 = (P_Y**2) *      1     * (P_NOTL_Y**5) * (s**2) * (longEquation**2)
    pi4 = (P_Y**1) *      1     * (P_NOTL_Y**4) * (s**3) * (longEquation**3)
    pi5 =    1     *      1     * (P_NOTL_Y**3) * (s**4) * (longEquation**4)
    pi6 =    1     * (P_L_Y**1) * (P_NOTL_Y**2) * (s**5) * (longEquation**5)
    pi7 =    1     * (P_L_Y**2) * (P_NOTL_Y**1) * (s**6) * (longEquation**6)
    pi8 =    1     * (P_L_Y**3) *       1       * (s**7) * (longEquation**7)
    pi = np.array([pi1, pi2, pi3, pi4, pi5, pi6, pi7, pi8], dtype=float)
    pi = pi / pi.sum()

    return pi
    

app = Dash(__name__)
server = app.server

state_labels = [f"π{i}" for i in range(1, 9)]

app.layout = html.Div(
    style={"fontFamily": "Arial", "maxWidth": "900px", "margin": "24px auto"},
    children=[
        html.H2("Interactive stationary distribution — 8 states"),
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "12px"},
            children=[
                html.Div(
                    children=[
                        html.Label("s slider"),
                        dcc.Slider(
                            id="s-slider",
                            min=1.0,
                            max=25.0,
                            step=0.1,
                            value=4.0,
                            marks={1: "1", 5: "5", 10: "10", 15: "15", 20: "20", 25: "25"},
                        ),

                    ]
                ),
                html.Div(
                    children=[
                        html.Label("P(L | Y)"),
                        dcc.Slider(
                            id="p_L_Y-slider",
                            min=0.0,
                            max=1.0,
                            step=0.01,
                            value=0.5,
                            marks={0: "0.0", 0.5: "0.5", 1.0: "1.0"},
                        ),
                    ]
                ),
                html.Div(
                    children=[
                        html.Label("P(Y)"),
                        dcc.Slider(
                            id="p_Y-slider",
                            min=0.0,
                            max=1.0,
                            step=0.01,
                            value=0.25,
                            marks={0: "0.0", 0.25: "0.25", 0.5: "0.5", 1.0: "1.0"},
                        ),
                    ]
                ),
                html.Div(
                    children=[
                        html.Label("P(~L | ~Y)"),
                        dcc.Slider(
                            id="p_NOTL_NOTY-slider",
                            min=0.0,
                            max=1.0,
                            step=0.01,
                            value=0.95,
                            marks={0: "0.0", 0.5: "0.5", 1.0: "1.0"},
                        ),
                    ]
                ),
            ],
        ),
        html.Div(id="computed-values", style={"marginTop": "12px", "fontSize": "14px", "fontWeight": "600"}),
        dcc.Graph(id="stationary-bar", style={"height": "520px"}),
    ],
)


@app.callback(
    Output("computed-values", "children"),
    Output("stationary-bar", "figure"),
    Input("s-slider", "value"),
    Input("p_L_Y-slider", "value"),
    Input("p_Y-slider", "value"),
    Input("p_NOTL_NOTY-slider", "value"),
)

def updateFigure(s, P_L_Y, P_Y, P_NOTL_NOT_Y):
    P_NOTL_Y = 1.0 - P_L_Y
    P_NOT_Y = 1.0 - P_Y

    computed_div = html.Div(
        [
            html.Span(f"P(~L | Y) = {P_NOTL_Y:.4f}", style={"marginRight": "20px"}),
            html.Span(f"P(~Y) = {P_NOT_Y:.4f}"),
        ]
    )
    pi = equation(s, P_L_Y, P_Y, P_NOTL_NOT_Y)

    x = list(range(1, 9))
    fig = go.Figure(
        data=[
            go.Bar(
                x=x,
                y=pi,
                text=[f"{v:.4f}" for v in pi],
                textposition="auto",
                hovertemplate="State %{x}<br>π = %{y:.6f}<extra></extra>",
            )
        ]
    )


    fig.update_layout(
        title=f"Stationary distribution",
        xaxis=dict(title="State (1 - 8)", tickmode="array", tickvals=x, ticktext=[str(i) for i in x]),
        yaxis=dict(title="π", range=[0, max(0.2, pi.max() * 1.15)]),
        margin=dict(l=40, r=20, t=60, b=60),
    )
    
    fig.update_layout(
        shapes=[
            dict(
                type="line",
                x0=4.5,
                x1=4.5,
                y0=0,
                y1=1.0,
                xref="x",
                yref="paper",
                line=dict(color="black", width=1, dash="dash"),
            )
        ],
        annotations=[
            dict(x=2.5, y=1.03, xref="x domain", yref="paper", showarrow=False, text="Forgotten"),
            dict(x=6, y=1.03, xref="x domain", yref="paper", showarrow=False, text="Memorized"),
        ],
    )

    return computed_div, fig


if __name__ == "__main__":
    app.run(debug=True)

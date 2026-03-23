import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import dash
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output, State
from src.mock_data import generate_mock_city
from src.engine import RuleEngine
from src.visualizer import visualize_city

# Initialize the city data and Rule Engine once
print("Initializing City Data...")
city = generate_mock_city(num_buildings=50, grid_size=100.0)
engine = RuleEngine(city)

# Build the initial blank/unhighlighted map
initial_fig = visualize_city(city, [], return_fig=True)

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col(html.H1("City Data Verification Interface"), className="mt-4 mb-4 text-center")
    ]),
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H4("Rule Editor", className="mb-0")),
                dbc.CardBody([
                    html.P("Write declarative geography rules to verify the city. Violations will be visualized in real-time.", className="text-muted"),
                    dbc.Textarea(
                        id="rule-input",
                        value="when A.color == B.color then distance(A, B) >= 15.0",
                        style={"height": 200},
                        className="mb-3 font-monospace"
                    ),
                    dbc.Button("Evaluate Rule", id="eval-button", color="primary", className="w-100"),
                    html.Div(id="error-msg", className="mt-3 text-danger fw-bold"),
                    html.Div(id="success-msg", className="mt-3 text-success fw-bold")
                ])
            ], className="shadow-sm")
        ], width=4),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id="city-map", 
                        figure=initial_fig, 
                        style={"height": "80vh"}
                    )
                ])
            ], className="shadow-sm")
        ], width=8)
    ])
], fluid=True, className="bg-light pb-5", style={"min-height": "100vh"})

@app.callback(
    [Output("city-map", "figure"), 
     Output("error-msg", "children"), 
     Output("success-msg", "children")],
    [Input("eval-button", "n_clicks")],
    [State("rule-input", "value")]
)
def evaluate_rule(n_clicks, rule_str):
    if not rule_str or not rule_str.strip():
        # Empty string
        return initial_fig, "Please enter a valid rule.", ""
        
    try:
        # Run engine evaluation
        violations = engine.evaluate_rule(rule_str)
        
        # De-duplicate bi-directional violations strictly for clean UI
        seen_pairs = set()
        unique_v = []
        for v in violations:
            pair = tuple(sorted([v.b1.id, v.b2.id]))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                unique_v.append(v)
                
        # Generate new figure highlighting only these violations
        fig = visualize_city(city, unique_v, return_fig=True)
        
        return fig, "", f"Evaluation Successful. Found {len(unique_v)} distinct violating pairs."
    except Exception as e:
        # Gracefully surface validation and parsing errors
        error_text = f"Syntax or evaluation error: {str(e)}"
        return initial_fig, error_text, ""

if __name__ == "__main__":
    app.run(debug=True, port=8050)

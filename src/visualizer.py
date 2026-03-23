import plotly.graph_objects as go
from typing import List
from src.models import City
from src.engine import RuleViolation

def visualize_city(city: City, violations: List[RuleViolation], output_file: str = "city_visualization.html", return_fig: bool = False):
    """
    Generates an interactive Plotly HTML dashboard showing the city layout,
    building properties, and highlighting rule violations.
    """
    fig = go.Figure()
    
    # Extract basic info
    x_coords = [b.x for b in city.buildings]
    y_coords = [b.y for b in city.buildings]
    
    # Build detailed HTML hover texts
    hover_texts = []
    for b in city.buildings:
        # Use model_dump to extract dynamic attributes too
        props = b.model_dump()
        text = "<br>".join([f"<b>{k}</b>: {v}" for k, v in props.items()])
        hover_texts.append(text)
        
    # Map color safely using predefined CSS colors
    colors = []
    for b in city.buildings:
        colors.append(b.color.lower()) # Assume the color attribute is a valid CSS color
        
    # Plot all buildings
    fig.add_trace(go.Scatter(
        x=x_coords,
        y=y_coords,
        mode='markers',
        marker=dict(
            size=15,
            color=colors,
            line=dict(width=2, color='DarkSlateGrey'),
            opacity=0.8
        ),
        text=hover_texts,
        hoverinfo='text',
        name='Buildings'
    ))
    
    # Overlap lines and markers for violations
    for i, v in enumerate(violations):
        x_pair = [v.b1.x, v.b2.x, None]
        y_pair = [v.b1.y, v.b2.y, None]
        
        mid_x = (v.b1.x + v.b2.x) / 2
        mid_y = (v.b1.y + v.b2.y) / 2
        
        # Red dashed line connecting the pair
        fig.add_trace(go.Scatter(
            x=x_pair,
            y=y_pair,
            mode='lines',
            line=dict(color='red', width=2, dash='dash'),
            hoverinfo='none',
            showlegend=(i==0),
            name='Violated Rules'
        ))
        
        # Midpoint marker holding the error message
        fig.add_trace(go.Scatter(
            x=[mid_x],
            y=[mid_y],
            mode='markers',
            marker=dict(symbol='x', color='red', size=10),
            text=[f"<b>Violation</b>: {v.reason}<br>Between: {v.b1.id} and {v.b2.id}"],
            hoverinfo='text',
            showlegend=False
        ))

    fig.update_layout(
        title='City Data Verification Dashboard',
        xaxis_title='X Coordinate',
        yaxis_title='Y Coordinate',
        hovermode='closest',
        width=1000,
        height=800,
        template='plotly_white'
    )
    
    if return_fig:
        return fig
        
    fig.write_html(output_file)
    print(f"Visualization saved to {output_file}")

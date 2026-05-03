import plotly.express as px
import plotly.graph_objects as go

THEME = 'plotly_white'

def temperature_line_chart(df, city_name):
    fig = px.line(
        df,
        x='date',
        y='temperature_c',
        title=f'Temperature Trend - {city_name}',
        labels={'temperature_c': 'Temp (C)', 'date': 'Date'},
        template=THEME
    )
    return fig

def humidity_bar_chart(df):
    fig = px.bar(
        df,
        x='location_name',
        y='humidity_pct',
        title='Average Humidity by City',
        labels={'humidity_pct': 'Humidity (%)', 'location_name': 'City'},
        template=THEME
    )
    return fig

def correlation_heatmap(corr_data):
    fig = px.imshow(
        corr_data,
        text_auto=True,
        title='Variable Correlations',
        template=THEME,
        color_continuous_scale='RdBu'
    )
    return fig

def forecast_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['temperature_c'],
        mode='lines+markers',
        name='Forecast'
    ))
    fig.update_layout(
        template=THEME,
        title='7-Day Temperature Forecast'
    )
    return fig
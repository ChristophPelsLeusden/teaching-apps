import numpy as np
import plotly.graph_objects as go
import streamlit as st


# ------------------------------------------------------------
# Streamlit-App: stationäre Antwort eines fußpunkterregten
# Einmassenschwingers (entsprechend dem hochgeladenen Modell)
# ------------------------------------------------------------

st.set_page_config(
    page_title="Stationäre Bewegung des Point Absorbers bei Wellenanregung",
    page_icon="〰️",
    layout="wide",
)

st.title("Stationäre Bewegung des Point Absorbers bei Wellenanregung")
st.markdown(
    "Visualisierung der Wellenanregung und der stationären Bewegung "
    "eines Point Absorbers. Die Parameter können links verändert werden."
)

# Federkonstante bleibt wie im ursprünglichen Skript fest eingestellt.
k = 9810.0  # N/m

# ------------------------------------------------------------
# Eingabeparameter in der Streamlit-Sidebar
# ------------------------------------------------------------
st.sidebar.header("Einstellungen")
T = st.sidebar.slider(
    "Periodendauer T [s]", min_value=2.0, max_value=16.0,
    value=10.0, step=0.1
)
u_hat = st.sidebar.slider(
    "Wellenamplitude û [m]", min_value=0.1, max_value=4.0,
    value=1.0, step=0.1
)
m = st.sidebar.slider(
    "Masse m [kg]", min_value=1000, max_value=3000,
    value=2000, step=50
)
d = st.sidebar.slider(
    "Dämpfung d [Ns/m]", min_value=1000, max_value=30000,
    value=5000, step=100
)

# Größere Frame-Dauer bedeutet eine langsamere Animation.
frame_duration_ms = st.sidebar.slider(
    "Animationsgeschwindigkeit (Dauer je Schritt) [ms]",
    min_value=40, max_value=500, value=160, step=20,
    help="Je höher der Wert, desto langsamer läuft die Animation.",
)

# ------------------------------------------------------------
# Stationäre Antwort
# Modellgleichung: m*x'' + d*x' + k*x = k*u(t)
# mit u(t) = û*cos(omega*t)
# ------------------------------------------------------------
omega = 2.0 * np.pi / T
omega_0 = np.sqrt(k / m)

denominator = np.sqrt((k - m * omega**2) ** 2 + (d * omega) ** 2)
X_hat = (k * u_hat) / denominator
phi = np.arctan2(d * omega, k - m * omega**2)
phi_deg = np.degrees(phi)

# Mittlere Dämpfungsleistung gemäß Ansatz des ursprünglichen Skripts
power = 0.5 * d * (X_hat * omega) ** 2

# ------------------------------------------------------------
# Kennwerte
# ------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Eigenkreisfrequenz ω₀", f"{omega_0:.3f} rad/s")
col2.metric("Erregerkreisfrequenz ω", f"{omega:.3f} rad/s")
col3.metric("Amplitude X̂", f"{X_hat:.3f} m")
#col4.metric("Phasenverschiebung φ", f"{phi_deg:.1f}°")
col4.metric("Mittlere Dämpfungsleistung P", f"{power:,.2f} W")

# ------------------------------------------------------------
# Plotly-Animation: zwei bewegte Punkte und Verbindungslinie
# ------------------------------------------------------------
number_of_frames = 121
time_values = np.linspace(0.0, 4.0 * T, number_of_frames)

# Die y-Achse passt sich an die berechnete Antwortamplitude an.
y_limit = max(4.5, 1.25 * max(abs(u_hat), abs(X_hat)))

# Startposition zum Zeitpunkt t = 0
u0 = u_hat
x0 = X_hat * np.cos(-phi)

fig = go.Figure(
    data=[
        go.Scatter(
             x=[0, 0], y=[u0, x0],
             mode="lines", name="Kopplung",
             line=dict(color="gray", width=3, dash="dash"),
        ),
        go.Scatter(
            x=[0], y=[u0], mode="markers", name="Welle",
            marker=dict(color="royalblue", size=22),
        ),
        go.Scatter(
            x=[0], y=[x0], mode="markers", name="Point Absorber",
            marker=dict(color="crimson", size=10),
        ),
    ]
)

frames = []
for index, time in enumerate(time_values):
    u = u_hat * np.cos(omega * time)
    x = X_hat * np.cos(omega * time - phi)
    frames.append(
        go.Frame(
            name=str(index),
            data=[
                go.Scatter(y=[u, x]),
                go.Scatter(y=[u]),
                go.Scatter(y=[x]),
            ],
            traces=[0, 1, 2],
        )
    )

fig.frames = frames

fig.update_layout(
    #title="Stationäre Bewegung des Point Absorbers bei Wellenanregung",
    height=590,
    margin=dict(l=50, r=30, t=90, b=70),
    xaxis=dict(
        range=[-0.5, 0.5],
        tickmode="array",
        #tickvals=[-0.1, 0.1],
        #ticktext=["Wellenbewegung", "Bewegung Point Absorber"],
        title="",
        zeroline=False,
    ),
    yaxis=dict(
        title="Auslenkung [m]",
        range=[-y_limit, y_limit],
        zeroline=True,
        zerolinecolor="gray",
        gridcolor="rgba(128,128,128,0.25)",
    ),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    updatemenus=[
        dict(
            type="buttons",
            direction="left",
            x=0.0,
            y=1.18,
            showactive=False,
            buttons=[
                dict(
                    label="▶ Start",
                    method="animate",
                    args=[
                        None,
                        {
                            "frame": {"duration": frame_duration_ms, "redraw": True},
                            "fromcurrent": True,
                            "transition": {"duration": 0},
                        },
                    ],
                ),
                dict(
                    label="⏸ Pause",
                    method="animate",
                    args=[
                        [None],
                        {
                            "frame": {"duration": 0, "redraw": False},
                            "mode": "immediate",
                            "transition": {"duration": 0},
                        },
                    ],
                ),
            ],
        )
    ],
    # annotations=[
    #     dict(
    #         x=0.01, y=0.98, xref="paper", yref="paper",
    #         text=f"P = {power:,.1f} W | X̂ = {X_hat:.2f} m | φ = {phi_deg:.1f}°",
    #         showarrow=False,
    #         xanchor="left", yanchor="top",
    #         bgcolor="rgba(255,255,255,0.8)",
    #         bordercolor="rgba(120,120,120,0.5)",
    #         borderwidth=1,
    #     )
    # ],
)

st.plotly_chart(fig, width="stretch")
st.caption(
    "Mit ▶ Start wird die Animation abgespielt. Über den Regler links lässt "
    "sich die Geschwindigkeit einstellen: größere Millisekundenwerte bedeuten "
    "eine langsamere Animation. Änderungen an den übrigen Reglern berechnen "
    "die stationäre Antwort mit den neuen Parametern."
)

st.write("Herleitung und Annahmen: siehe Neue Systeme der Kraftwerkstechnik (BHT Berlin)")



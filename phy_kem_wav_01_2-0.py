import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from matplotlib.animation import FuncAnimation

# Berechnung der stationären (eingeschwungenen) Lösung eines harmonisch erregten Schwingers
# Differentialgleichung: m*x'' + d*x' + k*x = k * u(t) mit Erregung u(t) = u_hat * cos(Omega * t)
def stationaere_antwort(t, omega, k, d, m, u_hat):
    # Erregung (Fußpunktanregung)
    u = u_hat * np.cos(omega * t)
    
    # Stationäre Amplitude X_hat und Phasenverschiebung phi (exakte stationäre Lösung)
    nenner = np.sqrt((k - m * omega**2)**2 + (d * omega)**2)
    X_hat = (k * u_hat) / nenner
    phi = np.arctan2(d * omega, k - m * omega**2)
    
    # Stationäre Antwort x(t)
    x = X_hat * np.cos(omega * t - phi)
    return u, x, X_hat, np.degrees(phi)

# Startparameter
#omega_init = 1.5   # Erregerfrequenz
T_init = 10         # Periodendauer in s
u_hat_init = 1.0   # Wellenhöhe in m 
m_init = 2000      # Masse in kg 
k_init = 9810.0    # Federkonstante in N/m (Eigenfrequenz omega_0 = sqrt(4/1) = 2.0)
d_init = 5000       # Dämpfung in Ns/m

# Plot-Setup
fig, ax = plt.subplots(figsize=(8, 6))
plt.subplots_adjust(bottom=0.32)

# Achsen & Optik
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-4.5, 4.5)
ax.axhline(0, color="gray", lw=0.8, ls=":")
ax.set_xticks([-0.5, 0.5])
ax.set_xticklabels(["Wellenbewegung", "Bewegung Point Absorber"])
ax.set_ylabel("Auslenkung")
ax.set_title("Stationäre Lösung: Bewegung Point Absorber bei Wellenanregung")
ax.grid(True, axis="y", alpha=0.3)

# Verbindungslinie (symbolisiert die Feder/Kopplung) & die 2 bewegten Punkte
feder_linie, = ax.plot([-0.5, 0.5], [0, 0], color="gray", lw=1.5, ls="--", alpha=0.6)
punkt_erregung, = ax.plot([-0.5], [0], "o", color="royalblue", markersize=16, label="Welle")
punkt_antwort, = ax.plot([0.5], [0], "o", color="crimson", markersize=16, label="Point Absorber")

# Info-Text für Amplitude und Phase
info_text = ax.text(0.02, 0.92, "", transform=ax.transAxes, fontsize=10,
                    bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

ax.legend(loc="upper right")

# Schieberegler anlegen
ax_T = plt.axes([0.22, 0.20, 0.63, 0.03])
ax_u = plt.axes([0.22, 0.14, 0.63, 0.03])
ax_m = plt.axes([0.22, 0.08, 0.63, 0.03])
ax_d = plt.axes([0.22, 0.02, 0.63, 0.03])

slider_T = Slider(ax_T, "Priodendauer T [s]", 2, 16.0, valinit=T_init)
slider_u = Slider(ax_u, "Wellenamplitute z [m]", 0.1, 4.0, valinit=u_hat_init)
#slider_k = Slider(ax_k, "Federkonstante k", 1.0, 9.0, valinit=k_init)
slider_m = Slider(ax_m, "Masse m [kg]", 1000.0, 3000.0, valinit=m_init)
slider_d = Slider(ax_d, "Dämpfung k [Ns/m]", 1000, 30000, valinit=d_init)

# Zeitvariable für kontinuierliche Animation
dt = 0.03
t_aktuell = 0.0

def animate(frame):
    global t_aktuell
    t_aktuell += dt
    
    omega = 2.0 * (3.1416 / slider_T.val)
    u_hat = slider_u.val
    k = k_init
    d = slider_d.val
    m = slider_m.val
    
    u, x, X_hat, phi_deg = stationaere_antwort(t_aktuell, omega, k, d, m, u_hat)
    
    # Positionen der beiden Punkte aktualisieren
    punkt_erregung.set_ydata([u])
    punkt_antwort.set_ydata([x])
    feder_linie.set_ydata([u, x])
    
    # Kennwerte einblenden
    omega_0 = np.sqrt(k)
    power = 0.5 * d * pow (X_hat * omega, 2.0)
    #info_text.set_text(f"Eigenfrequenz ω₀: {omega_0:.2f} | Amplitude: {X_hat:.2f} | Phase φ: {phi_deg:.1f}°")
    info_text.set_text(f"Mittlere Leistung P: {power:.2f} W")
 
    ax.text(
       0.1, 0.1,               
        "Annahmen gemäß Modul Neue System der Kraftwerkstechnik (BHT Berlin)", 
         transform=ax.transAxes,   # Relative Koordinaten aktivieren
         verticalalignment='top',  # Ankerpunkt oben am Text
        bbox=dict(boxstyle='round', facecolor='white', alpha=0.5) # Optionale Box
    )
    
    #info_text.set_text(f"Annahmen gemäß Modul Neue System der Kraftwerkstechnik (BHT Berlin)")
    
    return punkt_erregung, punkt_antwort, feder_linie, info_text

ani = FuncAnimation(fig, animate, interval=20, blit=True, cache_frame_data=False)
plt.show()

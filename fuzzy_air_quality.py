import numpy as np
import matplotlib.pyplot as plt
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ==============================
# 1. Definisi Variabel Fuzzy
# ==============================

# Input 1: PM2.5
pm25 = ctrl.Antecedent(np.arange(0, 501, 1), 'PM2_5')
# Input 2: AQI
aqi = ctrl.Antecedent(np.arange(0, 501, 1), 'AQI')
# Output: Kualitas Udara
kualitas = ctrl.Consequent(np.arange(0, 101, 1), 'Kualitas')

# ==============================
# 2. Membership Function
# ==============================

# PM2.5
pm25['Baik'] = fuzz.trimf(pm25.universe, [0, 0, 50])
pm25['Sedang'] = fuzz.trimf(pm25.universe, [25, 50, 150])
pm25['Tidak_Sehat'] = fuzz.trimf(pm25.universe, [50, 150, 250])
pm25['Berbahaya'] = fuzz.trimf(pm25.universe, [150, 500, 500])

# AQI
aqi['Baik'] = fuzz.trimf(aqi.universe, [0, 0, 50])
aqi['Sedang'] = fuzz.trimf(aqi.universe, [25, 75, 125])
aqi['Tidak_Sehat'] = fuzz.trimf(aqi.universe, [100, 150, 200])
aqi['Berbahaya'] = fuzz.trimf(aqi.universe, [175, 500, 500])

# Output: Kualitas
kualitas['Sangat_Baik'] = fuzz.trimf(kualitas.universe, [0, 0, 25])
kualitas['Baik'] = fuzz.trimf(kualitas.universe, [15, 35, 55])
kualitas['Sedang'] = fuzz.trimf(kualitas.universe, [45, 60, 75])
kualitas['Buruk'] = fuzz.trimf(kualitas.universe, [65, 80, 90])
kualitas['Sangat_Buruk'] = fuzz.trimf(kualitas.universe, [85, 100, 100])

# ==============================
# 3. Visualisasi Membership Function
# ==============================
def plot_membership():
    fig, axs = plt.subplots(3, 1, figsize=(9, 10))
    axs[0].set_title('Fungsi Keanggotaan PM2.5')
    for label in pm25.terms:
        axs[0].plot(pm25.universe, pm25[label].mf, label=label)
    axs[0].legend()

    axs[1].set_title('Fungsi Keanggotaan AQI')
    for label in aqi.terms:
        axs[1].plot(aqi.universe, aqi[label].mf, label=label)
    axs[1].legend()

    axs[2].set_title('Fungsi Keanggotaan Kualitas Udara')
    for label in kualitas.terms:
        axs[2].plot(kualitas.universe, kualitas[label].mf, label=label)
    axs[2].legend()

    plt.tight_layout()
    plt.show()

# ==============================
# 4. Definisi Rule Fuzzy
# ==============================
rule1  = ctrl.Rule(pm25['Baik'] & aqi['Baik'], kualitas['Sangat_Baik'])
rule2  = ctrl.Rule(pm25['Baik'] & aqi['Sedang'], kualitas['Baik'])
rule3  = ctrl.Rule(pm25['Sedang'] & aqi['Baik'], kualitas['Baik'])
rule4  = ctrl.Rule(pm25['Sedang'] & aqi['Sedang'], kualitas['Sedang'])
rule5  = ctrl.Rule(pm25['Tidak_Sehat'] | aqi['Tidak_Sehat'], kualitas['Buruk'])
rule6  = ctrl.Rule(pm25['Berbahaya'] | aqi['Berbahaya'], kualitas['Sangat_Buruk'])
rule7  = ctrl.Rule(pm25['Baik'] & aqi['Tidak_Sehat'], kualitas['Sedang'])
rule8  = ctrl.Rule(pm25['Tidak_Sehat'] & aqi['Sedang'], kualitas['Buruk'])
rule9  = ctrl.Rule(pm25['Sedang'] & aqi['Tidak_Sehat'], kualitas['Buruk'])
rule10 = ctrl.Rule(pm25['Berbahaya'] & aqi['Sedang'], kualitas['Sangat_Buruk'])
rule11 = ctrl.Rule(pm25['Tidak_Sehat'] & aqi['Berbahaya'], kualitas['Sangat_Buruk'])
rule12 = ctrl.Rule(pm25['Baik'] & aqi['Berbahaya'], kualitas['Buruk'])

# ==============================
# 5. Sistem Inferensi (Mamdani)
# ==============================
kualitas_ctrl = ctrl.ControlSystem([
    rule1, rule2, rule3, rule4, rule5, rule6,
    rule7, rule8, rule9, rule10, rule11, rule12
])

prediksi = ctrl.ControlSystemSimulation(kualitas_ctrl)

# ==============================
# 6. Pengujian (5 Test Case)
# ==============================
test_cases = [
    (10, 20),    # Sangat Baik
    (40, 60),    # Baik
    (160, 180),  # Sangat Buruk
    (80, 40),    # Sedang
    (25, 200)    # Buruk
]

def interpret(value):
    """Interpretasi hasil defuzzifikasi ke label linguistik"""
    if value <= 20:
        return "Sangat Baik"
    elif value <= 40:
        return "Baik"
    elif value <= 65:
        return "Sedang"
    elif value <= 82:
        return "Buruk"
    else:
        return "Sangat Buruk"

# ==============================
# 7. Eksekusi dan Output
# ==============================
if __name__ == "__main__":
    print("=== Visualisasi Membership Function ===")
    plot_membership()

    print("\n=== HASIL PREDIKSI (Defuzzifikasi) ===")
    for i, (pm, aq) in enumerate(test_cases, 1):
        prediksi.input['PM2_5'] = pm
        prediksi.input['AQI'] = aq
        prediksi.compute()

        hasil = prediksi.output['Kualitas']
        print(f"Test {i}: PM2.5={pm}, AQI={aq} => Kualitas = {hasil:.2f} ({interpret(hasil)})")

        # Plot output untuk tiap kasus
        kualitas.view(sim=prediksi)

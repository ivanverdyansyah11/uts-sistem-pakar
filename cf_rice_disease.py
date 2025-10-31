from typing import Dict, List, Tuple
import sys

# ----------------------------
# Knowledge base (rules + CF)
# ----------------------------
# Gejala (G1..G8) deskripsi:
GEJALA = {
    'G1': 'Daun menguning',
    'G2': 'Bercak coklat pada daun',
    'G3': 'Daun mengering',
    'G4': 'Batang busuk dan berbau',
    'G5': 'Pertumbuhan terhambat',
    'G6': 'Daun berlubang',
    'G7': 'Daun berkerut',
    'G8': 'Tanaman kerdil'
}

# Penyakit dan rules (format: penyakit: list of tuples (gejala_id, CF_rule))
KB = {
    'P1_Hawar_Daun_Bakteri': {
        'name': 'Hawar Daun Bakteri',
        'rules': [('G1', 0.6), ('G2', 0.8), ('G6', 0.7)],
        'recommendation': 'Lakukan sanitasi tanaman, semprot bakterisida sesuai anjuran, rotasi tanaman.'
    },
    'P2_Blas': {
        'name': 'Blas',
        'rules': [('G2', 0.7), ('G3', 0.8), ('G5', 0.6)],
        'recommendation': 'Gunakan varietas tahan, pengaturan jarak tanam, dan fungisida jika perlu.'
    },
    'P3_Busuk_Batang': {
        'name': 'Busuk Batang',
        'rules': [('G4', 0.9), ('G5', 0.7), ('G1', 0.5)],
        'recommendation': 'Periksa drainase, pangkas bagian terinfeksi, gunakan tindakan kultur teknis.'
    },
    'P4_Tungro': {
        'name': 'Tungro',
        'rules': [('G1', 0.8), ('G7', 0.9), ('G8', 0.85)],
        'recommendation': 'Kontrol vektor (kutu), gunakan benih sehat, dan pemantauan intensif.'
    }
}

# ----------------------------
# Helper functions
# ----------------------------
def validate_cf_input(s: str) -> float:
    """Validasi input CF user, harus float antara 0 dan 1."""
    try:
        val = float(s)
    except ValueError:
        raise ValueError("Input bukan angka valid.")
    if val < 0 or val > 1:
        raise ValueError("Nilai CF harus antara 0 dan 1 (inklusif).")
    return val

def combine_cf(cf_old: float, cf_new: float) -> float:
    """
    Kombinasi multiple evidence:
    CF_comb = CF_old + CF_new * (1 - CF_old)
    """
    return cf_old + cf_new * (1 - cf_old)

def compute_disease_cf(user_evidence: Dict[str, float]) -> Dict[str, float]:
    """
    Hitung CF untuk setiap penyakit.
    user_evidence: mapping gejala_id -> CF_user (0..1)
    Return: mapping disease_key -> CF_combined (0..1)
    """
    result = {}
    for dkey, dval in KB.items():
        cf_acc = 0.0  # mulai dari 0
        # untuk setiap rule: jika gejala diberi userCF > 0, hitung CF(H,E) = userCF * CF_rule
        for (g_id, cf_rule) in dval['rules']:
            user_cf = user_evidence.get(g_id, 0.0)
            if user_cf > 0:
                cf_he = user_cf * cf_rule  # CF(H,E)
                # gabungkan
                cf_acc = combine_cf(cf_acc, cf_he)
        result[dkey] = cf_acc
    return result

def present_results(disease_cfs: Dict[str, float]) -> None:
    """Tampilkan penyakit dengan CF>0, ranking, kesimpulan, rekomendasi."""
    # Filter > 0
    positives = [(k, v) for k, v in disease_cfs.items() if v > 0]
    if not positives:
        print("\nTidak ditemukan indikasi penyakit (semua CF = 0).")
        return
    # Sort by CF descending
    positives.sort(key=lambda x: x[1], reverse=True)
    print("\n=== Hasil Diagnosa (CF > 0) ===")
    print(f"{'Rank':<5}{'Penyakit':<30}{'CF (0-1)':<10}{'CF (%)':<8}")
    print("-" * 60)
    for idx, (dkey, cfv) in enumerate(positives, start=1):
        print(f"{idx:<5}{KB[dkey]['name']:<30}{cfv:<10.3f}{cfv*100:<8.1f}")
    # Kesimpulan: penyakit teratas
    top_key, top_cf = positives[0]
    print("\n--- Kesimpulan ---")
    print(f"Penyakit teratas: {KB[top_key]['name']} (CF = {top_cf:.3f}, {top_cf*100:.1f}%)")
    print("Rekomendasi singkat:")
    print(KB[top_key]['recommendation'])
    # Jika ada penyakit lain dengan CF cukup tinggi juga, tampilkan
    if len(positives) > 1 and positives[1][1] > 0.4:
        print("\nCatatan: Ada penyakit lain dengan kemungkinan cukup tinggi, sebaiknya diperiksa lebih lanjut:")
        for dkey, cfv in positives[1:]:
            if cfv > 0.4:
                print(f" - {KB[dkey]['name']} (CF {cfv:.2f})")

# ----------------------------
# CLI Interface
# ----------------------------
def interactive_cli():
    print("=== Sistem Pakar Diagnosa Penyakit Tanaman Padi (CF) ===")
    print("Silakan masukkan nilai keyakinan (CF) untuk masing-masing gejala.")
    print("Nilai CF pada input adalah keyakinan user bahwa gejala tersebut ada (0.0 - 1.0).")
    print("Jika gejala TIDAK ada, masukkan 0 atau tekan Enter.\n")

    user_evidence = {}
    for gid, desc in GEJALA.items():
        while True:
            try:
                raw = input(f"{gid} - {desc} (CF user 0..1) [enter=0]: ").strip()
                if raw == '':
                    val = 0.0
                else:
                    val = validate_cf_input(raw)
                user_evidence[gid] = val
                break
            except ValueError as e:
                print("Input error:", e)
    # Compute
    disease_cfs = compute_disease_cf(user_evidence)
    present_results(disease_cfs)

# ----------------------------
# Test cases (minimal 3)
# ----------------------------
def run_test_cases():
    """
    Menjalankan minimal 3 test case:
    Test case disusun sebagai dictionary gejala->userCF (0..1)
    """
    tests = [
        # Test 1: Kuat ke Hawar Daun Bakteri (G1, G2, G6)
        {
            'name': 'Case 1 - Tipikal Hawar Daun Bakteri',
            'evidence': {'G1': 0.8, 'G2': 0.9, 'G6': 0.7}
        },
        # Test 2: Kuat ke Tungro (G1, G7, G8) tapi G1 juga mendukung Busuk Batang & Hawar
        {
            'name': 'Case 2 - Tipikal Tungro',
            'evidence': {'G1': 0.7, 'G7': 0.9, 'G8': 0.8}
        },
        # Test 3: Kombinasi gejala tumpang tindih => Blas & Busuk Batang mungkin
        {
            'name': 'Case 3 - Kombinasi Blas & Busuk Batang',
            'evidence': {'G2': 0.6, 'G3': 0.8, 'G4': 0.7, 'G5': 0.5}
        }
    ]

    for idx, t in enumerate(tests, start=1):
        print("\n" + "="*60)
        print(f"TEST {idx}: {t['name']}")
        print("Evidence (gejala CF user):")
        for g, v in t['evidence'].items():
            print(f"  {g} - {GEJALA[g]} : userCF = {v}")
        # compute
        disease_cfs = compute_disease_cf(t['evidence'])
        present_results(disease_cfs)
        print("="*60 + "\n")

# ----------------------------
# Main entry
# ----------------------------
def main():
    print("Pilih mode:")
    print("1. Interactive input (masukkan CF tiap gejala secara manual)")
    print("2. Run contoh test cases (3 kasus otomatis)")
    print("3. Exit")
    choice = input("Pilihan [1/2/3]: ").strip()
    if choice == '1':
        interactive_cli()
    elif choice == '2':
        run_test_cases()
    else:
        print("Keluar. Terima kasih.")
        sys.exit(0)

if __name__ == '__main__':
    main()

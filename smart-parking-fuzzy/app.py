"""Streamlit arayuzu: Bulanik Mantik Tabanli Akilli Park Asistani."""

from __future__ import annotations

import time

import pandas as pd
import streamlit as st

from fuzzy_controller import ParkingFuzzyController, get_test_scenarios
from simulation import draw_parking_simulation, plot_defuzzification, plot_membership_functions


st.set_page_config(
    page_title="Akıllı Araç Park Asistanı",
    page_icon="P",
    layout="wide",
    initial_sidebar_state="expanded",
)


CUSTOM_CSS = """
<style>
    .main { background: #f8fafc; }
    h1, h2, h3 { color: #0f172a; }
    .result-panel {
        border: 1px solid #dbe3ef;
        border-radius: 8px;
        padding: 18px 20px;
        background: linear-gradient(135deg, #ffffff 0%, #eef6ff 100%);
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
    }
    .status-dot {
        display: inline-block;
        width: 13px;
        height: 13px;
        border-radius: 50%;
        margin-right: 8px;
        vertical-align: middle;
    }
    .rule-card {
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        border-radius: 8px;
        padding: 10px 12px;
        margin: 8px 0;
        background: #ffffff;
        color: #0f172a;
        line-height: 1.45;
    }
    .rule-title {
        color: #0f172a;
        font-weight: 800;
        margin-bottom: 4px;
    }
    .rule-badge {
        display: inline-block;
        margin-left: 8px;
        padding: 2px 8px;
        border-radius: 999px;
        background: #dbeafe;
        color: #1e3a8a;
        font-size: 0.85rem;
        font-weight: 700;
    }
    .rule-text {
        color: #334155;
        font-size: 0.95rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def load_controller() -> ParkingFuzzyController:
    return ParkingFuzzyController()


def risk_color(risk: str) -> str:
    return {"Güvenli": "#22c55e", "Riskli": "#facc15", "Kritik": "#ef4444"}.get(risk, "#64748b")


TEST_PRESETS = {
    "Manuel giriş": None,
    "Kritik: Çok dar ve yakın": (25, 20, 3.7),
    "Kontrollü: İdeal park": (85, 90, 5.0),
    "Güvenli: Geniş alan": (230, 165, 6.5),
    "Riskli: Yan mesafe düşük": (145, 35, 5.4),
    "Riskli: Arka mesafe sınırda": (60, 130, 4.3),
}


def init_state() -> None:
    defaults = {
        "rear_distance": 120,
        "side_distance": 90,
        "parking_space": 5.0,
        "applied_preset": "Manuel giriş",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def apply_test_preset(selected_preset: str) -> None:
    values = TEST_PRESETS.get(selected_preset)
    if values is None:
        st.session_state.applied_preset = selected_preset
        return

    if st.session_state.get("applied_preset") != selected_preset:
        rear, side, space = values
        st.session_state.rear_distance = rear
        st.session_state.side_distance = side
        st.session_state.parking_space = space
        st.session_state.applied_preset = selected_preset


def run_auto_parking(controller: ParkingFuzzyController) -> tuple[int, int, float]:
    placeholder = st.empty()
    rear = float(st.session_state.rear_distance)
    side = float(st.session_state.side_distance)
    space = float(st.session_state.parking_space)
    target_rear = 58.0
    target_side = 90.0

    for _ in range(36):
        result = controller.calculate(rear, side, space)
        parking_progress = 1 - min(1.0, max(0.0, (rear - target_rear) / (300 - target_rear)))
        with placeholder.container():
            st.pyplot(draw_parking_simulation(rear, side, space, result), use_container_width=True)
            st.progress(parking_progress, text=f"Otomatik park ilerlemesi - {result['risk']}")

        if rear <= target_rear and abs(side - target_side) <= 18:
            st.success("Park tamamlandı. Araç park alanı içinde güvenli konuma yerleşti.")
            break

        if space < 4.2 or side < 32:
            st.warning("Kritik durum algılandı. Araç güvenlik nedeniyle durduruldu.")
            break

        speed_factor = max(0.25, min(1.0, result["value"] / 100))
        rear = max(target_rear, rear - 12 * speed_factor)
        if side > target_side + 2:
            side -= min(4.0, side - target_side)
        elif side < target_side - 2:
            side += min(4.0, target_side - side)
        time.sleep(0.12)

    return int(round(rear)), int(round(side)), float(space)


def main() -> None:
    init_state()
    controller = load_controller()

    st.sidebar.title("Sensör Girişleri")
    st.sidebar.caption("Slider değerleri değiştikçe fuzzy sistem anlık yeniden hesaplanır.")
    selected_preset = st.sidebar.selectbox("Test Senaryosu Preseti", list(TEST_PRESETS.keys()))
    apply_test_preset(selected_preset)
    rear = st.sidebar.slider("Arka Mesafe (cm)", 0, 300, key="rear_distance", step=1)
    side = st.sidebar.slider("Yan Mesafe (cm)", 0, 200, key="side_distance", step=1)
    space = st.sidebar.slider("Park Alanı Boyutu (m)", 3.0, 7.0, key="parking_space", step=0.1)
    calculate_clicked = st.sidebar.button("Hesapla", use_container_width=True)
    park_clicked = st.sidebar.button("▶ Park Et", use_container_width=True)

    st.title("Bulanık Mantık Tabanlı Akıllı Araç Park Asistanı")
    st.caption("Mamdani çıkarım, minimum AND operatörü ve centroid durulaştırma ile gerçek zamanlı park kararı.")

    if park_clicked:
        rear, side, space = run_auto_parking(controller)

    result = controller.calculate(rear, side, space)
    color = risk_color(str(result["risk"]))

    if calculate_clicked:
        st.success("Hesaplama güncellendi. Sonuçlar aşağıdaki panellerde gösteriliyor.")

    st.subheader("1. 2D Park Simülasyonu")
    st.pyplot(draw_parking_simulation(rear, side, space, result), use_container_width=True)

    st.subheader("4. Sonuç Paneli")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Manevra Komutu", str(result["label"]))
    c2.metric("Sayısal Çıkış", f"{result['value']:.2f} / 100")
    c3.metric("Risk Seviyesi", str(result["risk"]))
    c4.metric("Centroid Sonucu", f"{result['centroid']:.2f}")

    st.markdown(
        f"""
        <div class="result-panel">
            <h3><span class="status-dot" style="background:{color}"></span>{result['label']}</h3>
            <p><b>Risk:</b> {result['risk']} &nbsp; | &nbsp; <b>Centroid:</b> {result['centroid']:.2f}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    progress_value = int(min(100, max(0, result["value"])))
    st.progress(progress_value / 100, text=f"Manevra güven/ilerleme göstergesi: {progress_value}%")
    if result["risk"] == "Kritik":
        st.error("Kritik risk: Aracı durdurun ve çevre kontrolü yapın.")
    elif result["risk"] == "Riskli":
        st.warning("Riskli durum: Yavaş ve kontrollü manevra önerilir.")
    else:
        st.success("Güvenli durum: Normal ilerleme yapılabilir.")

    st.subheader("2. Membership Function Grafikleri")
    current_values = {
        "Arka Mesafe Sensörü": rear,
        "Yan Mesafe Sensörü": side,
        "Park Alanı Uzunluğu": space,
        "Manevra Komutu": result["value"],
    }
    st.pyplot(plot_membership_functions(controller, current_values), use_container_width=True)

    st.subheader("Durulaştırma Grafiği")
    st.pyplot(plot_defuzzification(controller, result), use_container_width=True)

    st.subheader("3. Aktif Kurallar")
    active_rules = result["active_rules"]
    if active_rules:
        for rule in active_rules:
            st.markdown(
                f"""
                <div class="rule-card">
                    <div class="rule-title">Kural {rule['no']}<span class="rule-badge">%{rule['activation'] * 100:.1f} aktivasyon</span></div>
                    <div class="rule-text">{rule['text']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("Bu girişler için aktif kural bulunamadı.")

    with st.expander("Tüm Kural Tabanı"):
        for info in controller.rule_infos:
            st.write(f"Kural {info.no}: {info.text}")

    st.subheader("Test Senaryoları")
    scenarios = pd.DataFrame(get_test_scenarios(controller))
    st.dataframe(scenarios, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()

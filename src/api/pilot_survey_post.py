"""Çalışma sonu anketi ve teşekkür sayfası.

SUS (System Usability Scale), memnuniyet ölçeği, NPS ve
açık metin sorularını içerir. Tüm yanıtlar Supabase'e kaydedilir.
"""

from __future__ import annotations

import streamlit as st

# ---------------------------------------------------------------------------
# Çalışma Sonu Anket Verileri
# ---------------------------------------------------------------------------

SUS_ITEMS = [
    "Bu sistemi sık sık kullanmak isterim.",
    "Sistemi gereksiz yere karmaşık buldum.",
    "Sistemi kullanmanın kolay olduğunu düşünüyorum.",
    "Sistemi kullanmak için teknik destek gerekir.",
    "Sistemin işlevleri iyi entegre edilmiş.",
    "Sistemde çok fazla tutarsızlık var.",
    "Çoğu insanın bu sistemi hızla öğrenebileceğini düşünüyorum.",
    "Sistemi kullanmak çok zahmetli.",
    "Sistemi kullanırken kendime güveniyordum.",
    "Sistemi kullanmadan önce çok şey öğrenmem gerekti.",
]

CUSTOM_ITEMS = [
    "Rota önerileri benim için anlamlıydı.",
    "Kişilik profilim doğru tanımlanmış.",
    "Bu uygulamayı her gün kullanırdım.",
    "Kampüs ulaşımım iyileşti.",
    "Başkalarına da tavsiye ederim.",
]

# ---------------------------------------------------------------------------
# Sayfa: Çalışma Sonu Anketi
# ---------------------------------------------------------------------------


def page_post_survey() -> None:
    """Çalışma sonu anketi: SUS + memnuniyet + NPS + açık metin."""
    st.title("📝 Çalışma Sonu Anketi")
    st.markdown("Deneyiminizi değerlendirin. **~2 dakika.**")

    responses: dict = {}

    st.markdown("### Sistem Kullanılabilirlik Ölçeği")
    for i, item in enumerate(SUS_ITEMS):
        val = st.slider(
            f"S{i + 1}. {item}",
            min_value=1, max_value=5, value=3,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    st.markdown("### Memnuniyet")
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.slider(
            f"M{i + 1}. {item}",
            min_value=1, max_value=7, value=4,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    st.markdown("### Net Promoter Score")
    nps = st.slider(
        "Bu uygulamayı bir arkadaşınıza önerme olasılığınız nedir?",
        min_value=0, max_value=10, value=7,
    )
    responses["nps"] = nps

    frustration = st.text_area(
        "Kampüs ulaşımındaki en büyük sorununuz nedir?",
        placeholder="Ör: Merdivenler çok dik, kalabalık yollar...",
    )
    responses["open_text"] = frustration

    if st.button("Anketi Gönder", type="primary", use_container_width=True):
        sus_score = _compute_sus(responses)
        custom_mean = _compute_custom_mean(responses)

        st.session_state["post_survey_complete"] = True
        st.session_state["sus_score"] = sus_score

        _save_post_survey(responses, sus_score, custom_mean)

        st.session_state["page"] = "thank_you"
        st.rerun()


def _save_post_survey(
    responses: dict, sus_score: float, custom_mean: float
) -> None:
    """Çalışma sonu anketini Supabase'e kaydet."""
    pid = st.session_state.get("participant_id")
    if not pid:
        return
    try:
        from src.api.supabase_client import (
            mark_post_survey_complete,
            save_post_survey,
        )

        sus_resp = [responses[f"sus_{i + 1}"] for i in range(10)]
        custom_resp = [responses[f"custom_{i + 1}"] for i in range(5)]

        save_post_survey(
            participant_id=pid,
            sus_responses=sus_resp,
            sus_score=sus_score,
            custom_responses=custom_resp,
            custom_mean=custom_mean,
            nps_score=responses["nps"],
            open_text=responses.get("open_text", ""),
        )
        mark_post_survey_complete(pid)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Sayfa: Teşekkürler
# ---------------------------------------------------------------------------


def page_thank_you() -> None:
    """Teşekkür sayfası — özet bilgilerle."""
    st.title("🎉 Teşekkürler!")
    st.balloons()

    sus = st.session_state.get("sus_score", 0)
    st.metric("SUS Puanı", f"{sus:.0f}/100")

    n_routes = len(st.session_state.get("route_choices", []))
    st.metric("Seçilen Rota", str(n_routes))

    st.markdown("""
    Katılımınız için teşekkür ederiz!

    **Sonraki adımlar:**
    - Verileriniz anonim olarak analiz edilecek
    - Sonuçlar tez çalışmasında raporlanacak
    - Bireysel veriler hiçbir zaman paylaşılmayacak (KVKK)
    """)


# ---------------------------------------------------------------------------
# Yardımcı Fonksiyonlar
# ---------------------------------------------------------------------------


def _compute_sus(responses: dict) -> float:
    """SUS puanı hesapla (0-100)."""
    total = 0
    for i in range(10):
        val = responses[f"sus_{i + 1}"]
        if i % 2 == 0:
            total += val - 1
        else:
            total += 5 - val
    return total * 2.5


def _compute_custom_mean(responses: dict) -> float:
    """5 memnuniyet maddesinin ortalamasını hesapla."""
    vals = [responses[f"custom_{i + 1}"] for i in range(5)]
    return sum(vals) / len(vals)

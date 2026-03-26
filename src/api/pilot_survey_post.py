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

    st.markdown("### Sistem Kullanilabilirlik Olcegi")
    _sus_options = list(range(1, 6))
    for i, item in enumerate(SUS_ITEMS):
        val = st.select_slider(
            f"S{i + 1}. {item}",
            options=_sus_options,
            value=3,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    st.markdown("### Memnuniyet")
    _custom_options = list(range(1, 8))
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.select_slider(
            f"M{i + 1}. {item}",
            options=_custom_options,
            value=4,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    st.markdown("### Net Promoter Score")
    _nps_options = list(range(0, 11))
    nps = st.select_slider(
        "Bu uygulamayi bir arkadasiniza onerme olasiligininiz nedir?",
        options=_nps_options,
        value=7,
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
    """Tesekkur sayfasi — ozet bilgilerle."""
    st.title("Tesekkurler!")
    st.balloons()

    sus = st.session_state.get("sus_score", 0)
    st.metric("SUS Puani", f"{sus:.0f}/100")

    n_routes = len(st.session_state.get("route_choices", []))
    st.metric("Secilen Rota", str(n_routes))

    st.markdown("""
    Katiliminiz icin tesekkur ederiz!

    **Sonraki adimlar:**
    - Verileriniz anonim olarak analiz edilecek
    - Sonuclar tez calismasinda raporlanacak
    - Bireysel veriler hicbir zaman paylasilmayacak (KVKK)
    """)

    st.divider()
    _render_data_deletion_section()


# ---------------------------------------------------------------------------
# Veri silme (KVKK)
# ---------------------------------------------------------------------------


def _render_data_deletion_section() -> None:
    """KVKK uyumlu veri silme butonu ve onay akisi."""
    st.markdown("#### Verilerimi Sil")
    st.caption("KVKK kapsaminda verilerinizin silinmesini talep edebilirsiniz.")

    if st.button("Verilerimi Sil", key="delete_data"):
        st.session_state["confirm_delete"] = True

    if st.session_state.get("confirm_delete"):
        st.warning("Bu islem geri alinamaz. Onayliyor musunuz?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Evet, Sil", key="confirm_yes"):
                pid = st.session_state.get("participant_id")
                if pid:
                    from src.api.supabase_client import (
                        delete_participant_data,
                    )

                    ok = delete_participant_data(pid)
                    if ok:
                        st.success("Verileriniz silindi.")
                    else:
                        st.error("Silme islemi basarisiz.")
                st.session_state["confirm_delete"] = False
        with col2:
            if st.button("Iptal", key="confirm_no"):
                st.session_state["confirm_delete"] = False
                st.rerun()


# ---------------------------------------------------------------------------
# Yardimci Fonksiyonlar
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

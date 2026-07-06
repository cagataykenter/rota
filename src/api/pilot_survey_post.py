"""Çalışma sonu anketi ve teşekkür sayfası.

SUS (System Usability Scale), memnuniyet ölçeği, NPS ve
açık metin sorularını içerir. Tüm yanıtlar Supabase'e kaydedilir.
"""

from __future__ import annotations

import logging

import streamlit as st

logger = logging.getLogger(__name__)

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
    """Çalışma sonu anketi: SUS + memnuniyet + NPS + açık metin.

    SUS and satisfaction items use ``st.segmented_control`` with no
    default to force explicit interaction; submit is gated on all 15
    rating items being answered. NPS keeps a slider (default 5/10) to
    avoid the awkward 11-segment layout on small screens — it's a
    single, well-known item where mid-default is conventional.
    """
    st.title("📝 Çalışma Sonu Anketi")
    st.markdown("Deneyiminizi değerlendirin. **~2 dakika.**")

    if not st.session_state.get("post_survey_started"):
        st.session_state["post_survey_started"] = True
        _emit_event("post_survey_started")

    responses: dict = {}

    st.markdown("### Sistem Kullanılabilirlik Ölçeği")
    st.caption("1 = Hiç katılmıyorum, 5 = Tamamen katılıyorum.")
    _sus_options = [1, 2, 3, 4, 5]
    for i, item in enumerate(SUS_ITEMS):
        val = st.segmented_control(
            f"S{i + 1}. {item}",
            options=_sus_options,
            default=None,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    st.markdown("### Memnuniyet")
    st.caption("1 = Hiç katılmıyorum, 7 = Tamamen katılıyorum.")
    _custom_options = [1, 2, 3, 4, 5, 6, 7]
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.segmented_control(
            f"M{i + 1}. {item}",
            options=_custom_options,
            default=None,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    st.markdown("### Net Promoter Score")
    nps = st.slider(
        "Bu uygulamayı bir arkadaşınıza önerme olasılığınız nedir? (0 = hiç, 10 = kesinlikle)",
        min_value=0,
        max_value=10,
        value=5,
        step=1,
    )
    responses["nps"] = nps

    frustration = st.text_area(
        "Kampüs ulaşımındaki en büyük sorununuz nedir?",
        placeholder="Ör: Merdivenler çok dik, kalabalık yollar...",
    )
    responses["open_text"] = frustration

    rating_keys = [f"sus_{i + 1}" for i in range(10)] + [f"custom_{i + 1}" for i in range(5)]
    answered = sum(1 for k in rating_keys if responses.get(k) is not None)
    total = len(rating_keys)
    st.progress(answered / total)
    st.caption(f"{answered} / {total} soru yanıtlandı")

    if st.button("Anketi Gönder", type="primary", use_container_width=True):
        if answered < total:
            st.error(
                f"Lütfen tüm değerlendirme sorularını yanıtlayın ({answered}/{total} tamamlandı)."
            )
            return

        sus_score = _compute_sus(responses)
        custom_mean = _compute_custom_mean(responses)

        st.session_state["post_survey_complete"] = True
        st.session_state["sus_score"] = sus_score

        _save_post_survey(responses, sus_score, custom_mean)
        _emit_event(
            "post_survey_completed",
            {
                "sus_score": round(sus_score, 1),
                "custom_mean": round(custom_mean, 2),
                "nps": int(nps),
            },
        )

        st.session_state["page"] = "thank_you"
        st.rerun()


def _emit_event(event_type: str, metadata: dict | None = None) -> None:
    """Best-effort event emit to session_events. Logs failures."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event

        log_session_event(pid, sid, event_type, "post_survey", metadata)
    except Exception as e:
        logger.warning("emit %s failed: %s", event_type, e)


def _save_post_survey(responses: dict, sus_score: float, custom_mean: float) -> None:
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
    except Exception as e:
        logger.warning("save_post_survey failed for %s: %s", pid, e)


# ---------------------------------------------------------------------------
# Sayfa: Teşekkürler
# ---------------------------------------------------------------------------


def page_thank_you() -> None:
    """Teşekkür sayfası — özet bilgilerle."""
    st.title("Teşekkürler!")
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

    st.divider()
    _render_data_deletion_section()


# ---------------------------------------------------------------------------
# Veri silme (KVKK)
# ---------------------------------------------------------------------------


def _render_data_deletion_section() -> None:
    """KVKK uyumlu veri silme butonu ve onay akışı."""
    st.markdown("#### Verilerimi Sil")
    st.caption("KVKK kapsamında verilerinizin silinmesini talep edebilirsiniz.")

    if st.button("Verilerimi Sil", key="delete_data"):
        st.session_state["confirm_delete"] = True

    if st.session_state.get("confirm_delete"):
        st.warning("Bu işlem geri alınamaz. Onaylıyor musunuz?")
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
                        st.error("Silme işlemi başarısız.")
                st.session_state["confirm_delete"] = False
        with col2:
            if st.button("İptal", key="confirm_no"):
                st.session_state["confirm_delete"] = False
                st.rerun()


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

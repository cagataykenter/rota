"""BFI-2-XS anket sayfası — yakınsak geçerlilik için ikinci kişilik ölçeği.

Tekrar ziyaretlerde (TIPI-TR tamamlandıktan sonra) gösterilir.
15 kişilik maddesi + 5 mobilite maddesi, 5'li Likert ölçeği.
Tüm yanıtlar Supabase'e kaydedilir.
"""

from __future__ import annotations

import time

import streamlit as st

from src.core.bfi2xs import (
    BFI2XS_ITEMS,
    BFI2XS_MOBILITY_ITEMS,
    BFI2XSResponse,
    bfi2xs_to_persona,
    score_bfi2xs,
)

# ---------------------------------------------------------------------------
# Sabitler
# ---------------------------------------------------------------------------

BFI_LIKERT_LABELS = {
    1: "1 — Hiç katılmıyorum",
    2: "2 — Katılmıyorum",
    3: "3 — Kararsızım",
    4: "4 — Katılıyorum",
    5: "5 — Tamamen katılıyorum",
}

_TOTAL_ITEMS = len(BFI2XS_ITEMS) + len(BFI2XS_MOBILITY_ITEMS)  # 20


# ---------------------------------------------------------------------------
# Sayfa: BFI-2-XS Kişilik Anketi
# ---------------------------------------------------------------------------


def page_bfi2xs_survey() -> None:
    """BFI-2-XS kişilik anketi sayfası (tekrar ziyaret)."""
    st.title("📋 Ek Kişilik Anketi (BFI-2-XS)")

    st.markdown(
        "Lütfen aşağıdaki ifadeleri **1** (Hiç katılmıyorum) ile "
        "**5** (Tamamen katılıyorum) arasında değerlendirin."
    )
    st.caption(
        "Bu anket, ilk anketteki profilinizin doğruluğunu kontrol etmek içindir. ~2 dakika sürer."
    )

    if not st.session_state.get("bfi_survey_start_time"):
        st.session_state["bfi_survey_start_time"] = time.time()

    progress = st.progress(0)
    responses: list[int] = []

    # --- BFI-2-XS kişilik maddeleri (15 soru) ---
    st.markdown("### Kişilik Özellikleri (15 soru)")

    sorted_items = sorted(BFI2XS_ITEMS, key=lambda x: x.number)
    for idx, item in enumerate(sorted_items):
        val = st.select_slider(
            f"{idx + 1}. {item.text_tr}",
            options=list(BFI_LIKERT_LABELS.keys()),
            format_func=lambda x: BFI_LIKERT_LABELS[x],
            value=3,
            key=f"bfi_{item.number}",
        )
        responses.append(val)
        progress.progress((idx + 1) / _TOTAL_ITEMS)

    # --- Mobilite maddeleri (5 soru) ---
    st.markdown("### Mobilite Tercihleri (5 soru)")

    for idx, item in enumerate(BFI2XS_MOBILITY_ITEMS):
        val = st.select_slider(
            f"{16 + idx}. {item.text_tr}",
            options=list(BFI_LIKERT_LABELS.keys()),
            format_func=lambda x: BFI_LIKERT_LABELS[x],
            value=3,
            key=f"bfi_mob_{item.number}",
        )
        responses.append(val)
        progress.progress((15 + idx + 1) / _TOTAL_ITEMS)

    if st.button("Tamamla", type="primary", use_container_width=True):
        _submit_bfi2xs(responses)


def _submit_bfi2xs(responses: list[int]) -> None:
    """BFI-2-XS yanıtlarını puanla, kaydet ve durumu güncelle."""
    survey = BFI2XSResponse(responses=tuple(responses))
    result = bfi2xs_to_persona(survey)
    ocean = score_bfi2xs(tuple(responses[:15]))

    # Oturum durumunu güncelle
    st.session_state["bfi2xs_complete"] = True
    st.session_state["bfi2xs_ocean"] = ocean
    st.session_state["bfi2xs_persona"] = result.persona

    # Tamamlanma süresi
    start = st.session_state.get("bfi_survey_start_time", time.time())
    completion_s = time.time() - start

    # Supabase'e kaydet
    _save_bfi2xs_to_supabase(responses, ocean, completion_s)

    st.session_state["page"] = "bfi2xs_result"
    st.rerun()


def _save_bfi2xs_to_supabase(
    responses: list[int],
    ocean_scores: dict[str, float],
    completion_s: float,
) -> None:
    """BFI-2-XS yanıtını Supabase'e kaydet."""
    pid = st.session_state.get("participant_id")
    if not pid:
        return
    try:
        from src.api.supabase_client import save_bfi2xs_response

        save_bfi2xs_response(
            participant_id=pid,
            bfi2xs_responses=responses[:15],
            mobility_responses=responses[15:],
            ocean_scores=ocean_scores,
            completion_time_s=completion_s,
        )
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Sayfa: BFI-2-XS Sonuç
# ---------------------------------------------------------------------------


def page_bfi2xs_result() -> None:
    """BFI-2-XS sonuçlarını TIPI-TR ile karşılaştırmalı gösterir."""
    st.title("🔬 Yakınsak Geçerlilik Sonucu")

    bfi_ocean = st.session_state.get("bfi2xs_ocean", {})
    tipi_persona = st.session_state.get("persona")

    trait_labels = {
        "openness": "Açıklık",
        "conscientiousness": "Sorumluluk",
        "extraversion": "Dışadönüklük",
        "agreeableness": "Uyumluluk",
        "neuroticism": "Nevrotiklik",
    }

    st.markdown("### TIPI-TR ve BFI-2-XS Karşılaştırması")

    col1, col2, col3 = st.columns(3)
    col1.markdown("**Özellik**")
    col2.markdown("**TIPI-TR**")
    col3.markdown("**BFI-2-XS**")

    for trait_key, label in trait_labels.items():
        c1, c2, c3 = st.columns(3)
        c1.write(label)
        tipi_val = getattr(tipi_persona, trait_key, 0) if tipi_persona else 0
        bfi_val = bfi_ocean.get(trait_key, 0)
        c2.write(f"{tipi_val:.0%}")
        c3.write(f"{bfi_val:.0%}")

    st.caption("İki ölçek arasındaki tutarlılık, kişilik profilinizin güvenilirliğini doğrular.")

    st.divider()

    if st.button(
        "🗺️ Devam Et",
        type="primary",
        use_container_width=True,
    ):
        st.session_state["page"] = "route_suggest"
        st.rerun()

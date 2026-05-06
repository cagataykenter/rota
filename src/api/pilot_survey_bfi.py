"""BFI-2-XS anket sayfası — yakınsak geçerlilik için ikinci kişilik ölçeği.

Tekrar ziyaretlerde (TIPI-TR tamamlandıktan sonra) gösterilir.
15 kişilik maddesi + 5 mobilite maddesi, 5'li Likert ölçeği.
Tüm yanıtlar Supabase'e kaydedilir.
"""

from __future__ import annotations

import logging
import time

import streamlit as st

from src.core.bfi2xs import (
    BFI2XS_ITEMS,
    BFI2XS_MOBILITY_ITEMS,
    BFI2XSResponse,
    bfi2xs_to_persona,
    score_bfi2xs,
)

logger = logging.getLogger(__name__)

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
    """BFI-2-XS kişilik anketi sayfası (tekrar ziyaret).

    No-default segmented control + completion gate, matching the TIPI
    page. Default-to-3 was producing flat profiles in dry-runs.
    """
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
        _emit_event("survey_started", {"instrument": "bfi2xs"})

    likert_options = [1, 2, 3, 4, 5]
    responses: list[int | None] = []

    st.markdown("### Kişilik Özellikleri (15 soru)")
    sorted_items = sorted(BFI2XS_ITEMS, key=lambda x: x.number)
    for idx, item in enumerate(sorted_items):
        val = st.segmented_control(
            f"{idx + 1}. {item.text_tr}",
            options=likert_options,
            default=None,
            key=f"bfi_{item.number}",
        )
        responses.append(val)

    st.markdown("### Mobilite Tercihleri (5 soru)")
    for idx, item in enumerate(BFI2XS_MOBILITY_ITEMS):
        val = st.segmented_control(
            f"{16 + idx}. {item.text_tr}",
            options=likert_options,
            default=None,
            key=f"bfi_mob_{item.number}",
        )
        responses.append(val)

    answered = sum(1 for r in responses if r is not None)
    total = len(responses)
    st.progress(answered / total)
    st.caption(f"{answered} / {total} soru yanıtlandı")

    if st.button("Tamamla", type="primary", use_container_width=True):
        if answered < total:
            missing = [str(i + 1) for i, r in enumerate(responses) if r is None]
            st.error(
                f"Lütfen tüm soruları yanıtlayın. "
                f"Eksik: {', '.join(missing)}"
            )
            return
        _submit_bfi2xs([int(r) for r in responses])  # type: ignore[arg-type]


def _submit_bfi2xs(responses: list[int]) -> None:
    """BFI-2-XS yanıtlarını puanla, kaydet ve durumu güncelle."""
    survey = BFI2XSResponse(responses=tuple(responses))
    result = bfi2xs_to_persona(survey)
    ocean = score_bfi2xs(tuple(responses[:15]))

    st.session_state["bfi2xs_complete"] = True
    st.session_state["bfi2xs_ocean"] = ocean
    st.session_state["bfi2xs_persona"] = result.persona

    start = st.session_state.get("bfi_survey_start_time", time.time())
    completion_s = time.time() - start

    _save_bfi2xs_to_supabase(responses, ocean, completion_s)
    _emit_event("survey_completed", {
        "instrument": "bfi2xs",
        "completion_s": round(completion_s, 1),
    })

    st.session_state["page"] = "bfi2xs_result"
    st.rerun()


def _emit_event(event_type: str, metadata: dict | None = None) -> None:
    """Best-effort event emit to session_events. Logs failures."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event
        log_session_event(pid, sid, event_type, "bfi2xs_survey", metadata)
    except Exception as e:
        logger.warning("emit %s failed: %s", event_type, e)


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
    except Exception as e:
        logger.warning("save_bfi2xs_response failed for %s: %s", pid, e)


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

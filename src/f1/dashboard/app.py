"""Ponto de entrada (composition root) da aplicação Streamlit."""

from __future__ import annotations

import streamlit as st

from f1.dashboard.charts import fastest_laps_bar
from f1.domain.services import F1DashboardService
from f1.ingestion.http_client import HttpClient, OpenF1ApiError
from f1.ingestion.openf1_repositories import (
    OpenF1DriverRepository,
    OpenF1LapRepository,
    OpenF1MeetingRepository,
    OpenF1PitRepository,
    OpenF1SessionRepository,
    OpenF1StintRepository,
    OpenF1WeatherRepository,
)
from f1.processing.formatting import format_lap_time
from f1.utils.config import load_settings
from f1.utils.logger import configurar_logging, get_logger

st.set_page_config(
    page_title="F1 Dashboard",
    page_icon="🏎️",
    layout="wide",
)

logger = get_logger(__name__)


@st.cache_resource
def get_service() -> F1DashboardService:
    """Instancia clientes e repositórios uma única vez."""
    settings = load_settings()
    configurar_logging(settings.log_level)
    client = HttpClient(base_url=settings.base_url, timeout=settings.timeout)

    return F1DashboardService(
        meetings=OpenF1MeetingRepository(client),
        sessions=OpenF1SessionRepository(client),
        drivers=OpenF1DriverRepository(client),
        laps=OpenF1LapRepository(client),
        stints=OpenF1StintRepository(client),
        pits=OpenF1PitRepository(client),
        weather=OpenF1WeatherRepository(client),
    )


def main() -> None:
    """Função principal que renderiza a aplicação."""
    service = get_service()

    st.sidebar.title("Filtros")
    year = st.sidebar.selectbox("Temporada", options=[2024, 2023], index=0)

    try:
        meetings = service.list_meetings(year)
    except OpenF1ApiError as e:
        logger.error("Erro ao listar GPs: %s", e)
        st.error(f"Não foi possível conectar à OpenF1 API: {e}")
        return

    if not meetings:
        st.warning(f"Nenhum GP encontrado para o ano {year}.")
        return

    meeting_map = {
        f"{m.meeting_name} ({m.circuit_short_name or ''})": m for m in meetings
    }
    selected_meeting_name = st.sidebar.selectbox(
        "Grande Prêmio", list(meeting_map.keys())
    )
    selected_meeting = meeting_map[selected_meeting_name]

    sessions = service.list_sessions(selected_meeting.meeting_key)
    if not sessions:
        st.warning("Nenhuma sessão encontrada para este GP.")
        return

    session_map = {f"{s.session_name} ({s.session_type or ''})": s for s in sessions}
    selected_session_name = st.sidebar.selectbox("Sessão", list(session_map.keys()))
    selected_session = session_map[selected_session_name]

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Dados fornecidos gratuitamente por [OpenF1](https://openf1.org)."
    )

    # Cabeçalho Principal
    st.title("🏎️ F1 — 5 Voltas Mais Rápidas por Circuito")
    st.caption(
        f"Circuito: {selected_meeting.circuit_short_name} | "
        f"{selected_session.session_name} ({selected_meeting.year})"
    )

    with st.spinner("Carregando telemetria e dados da sessão..."):
        try:
            overview = service.get_session_overview(
                selected_session.session_key, top_n=5
            )
        except OpenF1ApiError as e:
            logger.error("Erro ao carregar sessão: %s", e)
            st.error(f"Erro ao processar dados da sessão: {e}")
            return

    st.subheader("Top 5 Voltas Mais Rápidas")
    if overview.fastest_laps:
        laps_table = [
            {
                "#": idx,
                "Piloto": e.driver_name,
                "Nº": e.driver_number,
                "Equipe": e.team_name,
                "Melhor Volta": format_lap_time(e.lap_duration),
                "Setor 1": f"{e.sector_1:.3f}s" if e.sector_1 else "-",
                "Setor 2": f"{e.sector_2:.3f}s" if e.sector_2 else "-",
                "Setor 3": f"{e.sector_3:.3f}s" if e.sector_3 else "-",
            }
            for idx, e in enumerate(overview.fastest_laps, start=1)
        ]
        st.dataframe(laps_table, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhuma volta válida encontrada para esta sessão.")

    st.subheader("Tempo de Volta — Melhores Pilotos")
    st.plotly_chart(fastest_laps_bar(overview.fastest_laps), use_container_width=True)


if __name__ == "__main__":
    main()

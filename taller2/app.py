import time
from html import escape

import streamlit as st

from services.bootstrap_service import create_simulation
from utils.constants import (
    LOG_LEVEL_OPTIONS,
    LOG_STATUS_OPTIONS,
    MAX_VISIBLE_LOGS,
    PRIORITY_OPTIONS,
)
from utils.formatters import (
    format_datetime,
    level_badge,
    priority_badge,
    safe_text,
    status_badge,
)


st.set_page_config(
    page_title="Simulador CI/CD",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            html, body, [class*="css"] {
                font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
            }

            .block-container {
                max-width: 1450px;
                padding-top: 1.2rem;
                padding-bottom: 1.8rem;
            }

            [data-testid="stMetric"] {
                background: linear-gradient(180deg, #f8fbff 0%, #eef4fb 100%);
                border: 1px solid #d6e0ea;
                border-radius: 16px;
                padding: 10px 14px;
            }

            .panel-card {
                background: linear-gradient(180deg, #fbfdff 0%, #eef4fb 100%);
                border: 1px solid #d0dbe8;
                border-radius: 18px;
                padding: 16px;
                box-shadow: 0 10px 30px rgba(15, 23, 42, 0.05);
                margin-bottom: 10px;
            }

            .panel-title {
                margin: 0 0 14px 0;
                font-size: 1.04rem;
                font-weight: 700;
                color: #102033;
            }

            .small-muted {
                color: #58708a;
                font-size: 0.9rem;
            }

            .agent-job {
                margin: 10px 0 8px 0;
                color: #21364b;
                font-size: 0.95rem;
            }

            .data-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 0.94rem;
            }

            .data-table th {
                text-align: left;
                font-size: 0.78rem;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: #58708a;
                padding: 10px 8px;
                border-bottom: 1px solid #dbe5ef;
            }

            .data-table td {
                padding: 10px 8px;
                border-bottom: 1px solid #e7edf5;
                color: #21364b;
                vertical-align: top;
            }

            .stack-item {
                padding: 12px 14px;
                border-radius: 14px;
                background: #f5f9fd;
                border: 1px solid #d7e3ef;
                margin-bottom: 10px;
            }

            .pipeline-row {
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                gap: 10px;
                margin: 12px 0 8px 0;
            }

            .pipeline-box {
                min-width: 170px;
                border-radius: 16px;
                border: 1px solid #d0dbe8;
                background: #edf3fa;
                padding: 14px 16px;
                text-align: center;
                font-weight: 700;
                color: #203145;
            }

            .pipeline-pending {
                background: #edf3fa;
                border-color: #d0dbe8;
            }

            .pipeline-active {
                background: #fff1c9;
                border-color: #ffbf3c;
            }

            .pipeline-success {
                background: #e2f6ec;
                border-color: #7fc6a6;
            }

            .pipeline-failed {
                background: #fde2e4;
                border-color: #ef476f;
            }

            .pipeline-arrow {
                font-size: 1.4rem;
                font-weight: 700;
                color: #607d9b;
            }

            .console-wrapper {
                background: #08131f;
                border: 1px solid #16314d;
                border-radius: 18px;
                padding: 14px 16px;
                min-height: 360px;
                color: #d8e8fa;
                font-family: "IBM Plex Mono", "Consolas", monospace;
            }

            .log-line {
                padding: 7px 0;
                border-bottom: 1px solid rgba(111, 145, 181, 0.14);
                line-height: 1.5;
            }

            .log-line:last-child {
                border-bottom: none;
            }

            .section-caption {
                color: #58708a;
                margin-top: -8px;
                margin-bottom: 10px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_simulator():
    if "simulator" not in st.session_state:
        st.session_state.simulator = create_simulation()
    return st.session_state.simulator


def render_table(headers: list[str], rows: list[list[str]], empty_message: str) -> None:
    if not rows:
        st.info(empty_message)
        return

    header_html = "".join(f"<th>{escape(header)}</th>" for header in headers)
    body_html = ""
    for row in rows:
        body_html += "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"

    st.markdown(
        f"""
        <div class="panel-card">
            <table class="data-table">
                <thead>
                    <tr>{header_html}</tr>
                </thead>
                <tbody>
                    {body_html}
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_agent_card(agent, job) -> None:
    current_stage = safe_text(job.current_stage if job else None)
    current_job_label = (
        f"{safe_text(job.id)} · {safe_text(job.name)}" if job else "Sin job asignado"
    )
    job_priority = priority_badge(job.priority) if job else ""

    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">{safe_text(agent.name)}</div>
            <div style="margin-bottom: 10px;">{status_badge(agent.status)}</div>
            <div class="agent-job"><strong>Job actual:</strong> {current_job_label}</div>
            <div class="agent-job"><strong>Stage:</strong> {current_stage}</div>
            <div class="agent-job"><strong>Prioridad visual:</strong> {job_priority or "-"}</div>
            <div class="small-muted">Procesados: {agent.metrics.processed_jobs}</div>
            <div class="small-muted">Exitosos: {agent.metrics.successful_jobs}</div>
            <div class="small-muted">Fallidos: {agent.metrics.failed_jobs}</div>
            <div class="small-muted">Ticks consumidos: {agent.metrics.total_ticks}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_pipeline_flow(stage_names: list[str], job) -> None:
    boxes: list[str] = []
    for stage_name in stage_names:
        state_class = "pipeline-pending"
        footer = "Pendiente"

        if job is not None:
            if stage_name in job.completed_stages:
                state_class = "pipeline-success"
                footer = "Completado"
            elif job.failed_stage == stage_name:
                state_class = "pipeline-failed"
                footer = "Falló aquí"
            elif job.current_stage == stage_name and job.status == "En ejecución":
                state_class = "pipeline-active"
                footer = f"Activo · {job.stage_ticks_remaining} ticks"
            elif job.status == "Desplegado":
                footer = "Completado"

        boxes.append(
            f"""
            <div class="pipeline-box {state_class}">
                <div>{safe_text(stage_name)}</div>
                <div class="small-muted" style="margin-top: 6px;">{safe_text(footer)}</div>
            </div>
            """
        )

    pipeline_html = '<div class="pipeline-row">' + '<div class="pipeline-arrow">→</div>'.join(boxes) + "</div>"
    st.markdown(pipeline_html, unsafe_allow_html=True)


def render_logs(entries) -> None:
    if not entries:
        st.info("No hay logs que coincidan con los filtros actuales.")
        return

    rendered_lines = []
    for entry in entries[-MAX_VISIBLE_LOGS:]:
        job_label = f"<strong>{safe_text(entry.related_job_id, '')}</strong> " if entry.related_job_id else ""
        rendered_lines.append(
            f"""
            <div class="log-line">
                <span class="small-muted">{format_datetime(entry.created_at)}</span>
                {level_badge(entry.level)}
                {status_badge(entry.status)}
                <strong>{safe_text(entry.source)}</strong>
                {job_label}{safe_text(entry.message)}
            </div>
            """
        )

    st.markdown(
        f"""
        <div class="console-wrapper">
            {''.join(rendered_lines)}
        </div>
        """,
        unsafe_allow_html=True,
    )


inject_styles()
simulator = get_simulator()

st.title("Simulador de Pipeline CI/CD")
st.caption(
    "Aplicación educativa para Estructuras de Datos: arreglo fijo de agentes, cola FIFO de jobs, "
    "stack de despliegues, lista dinámica de logs y pipeline enlazado."
)

with st.sidebar:
    st.header("Control")

    if simulator.running:
        if st.button("Pausar simulación", use_container_width=True):
            simulator.set_running(False)
    else:
        if st.button("Iniciar simulación", type="primary", use_container_width=True):
            simulator.set_running(True)

    if st.button("Avanzar 1 tick", use_container_width=True):
        simulator.process_tick()

    if st.button("Reiniciar escenario demo", use_container_width=True):
        st.session_state.simulator = create_simulation()
        st.rerun()

    if st.button("Limpiar logs", use_container_width=True):
        simulator.logs.clear()
        simulator.logs.add(
            level="INFO",
            source="Sistema",
            message="La consola de logs fue reiniciada manualmente.",
            status="Sistema",
        )

    stability_factor = st.slider(
        "Factor de estabilidad",
        min_value=0.60,
        max_value=1.20,
        value=float(simulator.pipeline_service.global_stability_factor),
        step=0.05,
        help="Ajusta la probabilidad general de éxito de los stages del pipeline.",
    )
    simulator.set_stability_factor(stability_factor)

    st.markdown("---")
    st.markdown(
        """
        **Reglas visibles**

        - La prioridad es visual y no altera el orden FIFO.
        - Cada tick intenta asignar jobs a agentes libres.
        - Un stage solo avanza al siguiente si termina con éxito.
        - El rollback desapila la versión actual y restaura la anterior.
        """
    )

with st.form("create_job_form", clear_on_submit=True):
    st.subheader("Crear Nuevo Job")
    st.markdown(
        '<div class="section-caption">El job entra a la cola FIFO y será tomado por el primer agente libre.</div>',
        unsafe_allow_html=True,
    )
    form_col_1, form_col_2, form_col_3, form_col_4 = st.columns(4)
    with form_col_1:
        job_name = st.text_input("Nombre del job", placeholder="Backend release")
    with form_col_2:
        branch = st.text_input("Rama", placeholder="feature/api-caching")
    with form_col_3:
        version = st.text_input("Versión", placeholder="v1.3.0")
    with form_col_4:
        priority = st.selectbox("Prioridad visual", PRIORITY_OPTIONS, index=1)

    developer = st.text_input("Solicitado por", placeholder="Camila")
    create_job = st.form_submit_button("Agregar job a la cola")
    if create_job:
        if all([job_name.strip(), branch.strip(), version.strip(), developer.strip()]):
            simulator.add_job(
                name=job_name.strip(),
                branch=branch.strip(),
                version=version.strip(),
                priority=priority,
                requested_by=developer.strip(),
            )
            st.success("El job fue agregado correctamente a la cola.")
        else:
            st.warning("Completa todos los campos para crear el job.")

current_deployment = simulator.get_current_deployment()

metric_col_1, metric_col_2, metric_col_3, metric_col_4 = st.columns(4)
metric_col_1.metric("Tick actual", simulator.tick_count)
metric_col_2.metric("Jobs en cola", len(simulator.job_queue))
metric_col_3.metric("Agentes ocupados", len(simulator.agents.busy_agents()))
metric_col_4.metric(
    "Producción actual",
    current_deployment.version if current_deployment else "Sin despliegue",
)

st.subheader("Agentes de Ejecución")
st.markdown(
    '<div class="section-caption">Arreglo fijo de 4 servidores virtuales con estado, job actual y métricas.</div>',
    unsafe_allow_html=True,
)
agent_columns = st.columns(4)
for column, agent in zip(agent_columns, simulator.agents):
    with column:
        render_agent_card(agent, simulator.get_job(agent.current_job_id))

queue_column, running_column = st.columns([1.1, 0.9])
with queue_column:
    st.subheader("Cola FIFO de Jobs")
    st.markdown(
        '<div class="section-caption">Los jobs esperan en orden de llegada hasta que un agente quede libre.</div>',
        unsafe_allow_html=True,
    )
    queue_rows = []
    for index, queued_job in enumerate(simulator.get_queue_jobs(), start=1):
        queue_rows.append(
            [
                str(index),
                safe_text(queued_job.id),
                safe_text(queued_job.name),
                safe_text(queued_job.branch),
                safe_text(queued_job.version),
                priority_badge(queued_job.priority),
                safe_text(queued_job.requested_by),
            ]
        )
    render_table(
        headers=["Orden", "Job", "Nombre", "Rama", "Versión", "Prioridad", "Solicitado por"],
        rows=queue_rows,
        empty_message="La cola está vacía en este momento.",
    )

with running_column:
    st.subheader("Jobs en Ejecución")
    st.markdown(
        '<div class="section-caption">Cada agente ocupado avanza un stage por tick hasta completar o fallar.</div>',
        unsafe_allow_html=True,
    )
    running_rows = []
    for running_job in simulator.get_running_jobs():
        running_rows.append(
            [
                safe_text(running_job.id),
                safe_text(running_job.assigned_agent),
                safe_text(running_job.current_stage),
                str(running_job.stage_ticks_remaining),
                safe_text(running_job.branch),
                safe_text(running_job.version),
            ]
        )
    render_table(
        headers=["Job", "Agente", "Stage actual", "Ticks restantes", "Rama", "Versión"],
        rows=running_rows,
        empty_message="No hay jobs ejecutándose ahora mismo.",
    )

st.subheader("Flujo de Stages del Pipeline")
st.markdown(
    '<div class="section-caption">Los stages están modelados como una lista simplemente enlazada y cada nodo solo avanza al siguiente si termina bien.</div>',
    unsafe_allow_html=True,
)

jobs_for_pipeline = simulator.get_running_jobs() or simulator.get_all_jobs()
selected_job = None
if jobs_for_pipeline:
    selected_job_id = st.selectbox(
        "Job a inspeccionar",
        options=[job.id for job in jobs_for_pipeline],
        format_func=lambda job_id: (
            f"{job_id} | {simulator.get_job(job_id).name} "
            f"({simulator.get_job(job_id).status})"
        ),
    )
    selected_job = simulator.get_job(selected_job_id)

render_pipeline_flow(simulator.pipeline_service.get_stage_names(), selected_job)

if selected_job:
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">Resumen del job seleccionado</div>
            <div><strong>ID:</strong> {safe_text(selected_job.id)}</div>
            <div><strong>Estado:</strong> {status_badge(selected_job.status)}</div>
            <div><strong>Branch:</strong> {safe_text(selected_job.branch)}</div>
            <div><strong>Versión:</strong> {safe_text(selected_job.version)}</div>
            <div><strong>Stages completados:</strong> {safe_text(', '.join(selected_job.completed_stages), 'Ninguno')}</div>
            <div><strong>Ticks totales:</strong> {selected_job.total_ticks}</div>
            <div><strong>Motivo de fallo:</strong> {safe_text(selected_job.failure_reason)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

deployment_column, action_column = st.columns([1.15, 0.85])
with deployment_column:
    st.subheader("Historial de Despliegues")
    st.markdown(
        '<div class="section-caption">La producción se representa con una stack LIFO; el tope es la versión activa.</div>',
        unsafe_allow_html=True,
    )
    deployments = simulator.get_deployments()
    if deployments:
        deployment_html = []
        for index, deployment in enumerate(deployments, start=1):
            deployment_html.append(
                f"""
                <div class="stack-item">
                    <div><strong>Tope #{index}</strong> · {safe_text(deployment.version)} · {safe_text(deployment.branch)}</div>
                    <div class="small-muted">Job origen: {safe_text(deployment.deployed_by_job_id)}</div>
                    <div class="small-muted">Fecha: {format_datetime(deployment.deployed_at)}</div>
                </div>
                """
            )
        st.markdown("".join(deployment_html), unsafe_allow_html=True)
    else:
        st.info("Todavía no hay versiones desplegadas en producción.")

with action_column:
    st.subheader("Acciones de Producción")
    st.markdown(
        '<div class="section-caption">Rollback inmediato de la versión activa a la versión anterior.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">Producción activa</div>
            <div style="margin-bottom: 8px;">
                {safe_text(current_deployment.version if current_deployment else 'Sin versión')}
            </div>
            <div class="small-muted">La acción elimina el tope actual de la stack y restaura el siguiente nodo.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(
        "Rollback de Emergencia",
        type="primary",
        use_container_width=True,
        disabled=len(simulator.deployment_stack) < 2,
    ):
        simulator.rollback_emergency()
        st.rerun()

    if simulator.rollback_history:
        last_rollback = simulator.rollback_history[-1]
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">Última versión revertida</div>
                <div>{safe_text(last_rollback.version)}</div>
                <div class="small-muted">{format_datetime(last_rollback.deployed_at)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.subheader("Consola de Logs")
st.markdown(
    '<div class="section-caption">Lista dinámica con búsqueda y filtros por texto, nivel y estado.</div>',
    unsafe_allow_html=True,
)

filter_col_1, filter_col_2, filter_col_3 = st.columns([1.2, 0.7, 0.8])
with filter_col_1:
    search_text = st.text_input("Buscar en logs", placeholder="JOB-001, rollback, despliegue...")
with filter_col_2:
    selected_level = st.selectbox("Nivel", LOG_LEVEL_OPTIONS)
with filter_col_3:
    selected_status = st.selectbox("Estado", LOG_STATUS_OPTIONS)

filtered_logs = simulator.logs.filter_entries(
    text=search_text,
    level=selected_level,
    status=selected_status,
)
render_logs(filtered_logs)

with st.expander("Ver historial resumido de jobs"):
    history_rows = []
    for historical_job in simulator.get_all_jobs():
        history_rows.append(
            [
                safe_text(historical_job.id),
                safe_text(historical_job.name),
                status_badge(historical_job.status),
                safe_text(historical_job.branch),
                safe_text(historical_job.version),
                safe_text(historical_job.assigned_agent),
                format_datetime(historical_job.finished_at),
            ]
        )
    render_table(
        headers=["Job", "Nombre", "Estado", "Rama", "Versión", "Agente", "Fin"],
        rows=history_rows,
        empty_message="Aún no hay historial de jobs.",
    )

if simulator.running and simulator.has_pending_work():
    time.sleep(0.8)
    simulator.process_tick()
    st.rerun()

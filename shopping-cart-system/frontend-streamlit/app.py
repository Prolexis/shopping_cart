import os
from datetime import date, datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://backend:8000")
REQUEST_TIMEOUT = 10

st.set_page_config(
    page_title="Dashboard - Carrito de Compras",
    page_icon="🛒",
    layout="wide",
)

st.markdown("""
<style>
[data-testid="stMetricValue"] { font-size: 1.8rem; font-weight: 700; }
.stButton > button { border-radius: 8px; font-weight: 500; }
div[data-testid="stSidebarContent"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
}
div[data-testid="stSidebarContent"] * { color: white !important; }
div[data-testid="stSidebarContent"] .stButton > button {
    background: rgba(255,255,255,0.1) !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 8px !important;
}
div[data-testid="stSidebarContent"] .stButton > button[kind="primary"] {
    background: #2E75B6 !important;
    border: none !important;
}
</style>
""", unsafe_allow_html=True)

def api_get(endpoint, params=None):
    try:
        headers = {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
        r = requests.get(f"{API_URL}{endpoint}", headers=headers, params=params, timeout=REQUEST_TIMEOUT)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None

def api_post(endpoint, data):
    try:
        headers = {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
        r = requests.post(f"{API_URL}{endpoint}", headers=headers, json=data, timeout=REQUEST_TIMEOUT)
        return r
    except Exception:
        return None

def api_put(endpoint, data):
    try:
        headers = {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
        r = requests.put(f"{API_URL}{endpoint}", headers=headers, json=data, timeout=REQUEST_TIMEOUT)
        return r
    except Exception:
        return None

def api_delete(endpoint):
    try:
        headers = {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
        r = requests.delete(f"{API_URL}{endpoint}", headers=headers, timeout=REQUEST_TIMEOUT)
        return r
    except Exception:
        return None

def api_get_pdf(endpoint, params=None):
    try:
        headers = {"Authorization": f"Bearer {st.session_state.get('token', '')}"}
        r = requests.get(f"{API_URL}{endpoint}", headers=headers, params=params, timeout=30)
        if r.status_code == 200:
            return r.content
        return None
    except Exception:
        return None

def login_page():
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center; padding: 40px 0 20px;">
            <h1 style="font-size:2.5rem; color:#1F4E79; margin-bottom:4px;">🛒 Mi Tienda</h1>
            <p style="color:#666; font-size:1rem;">Panel de Administracion</p>
        </div>
        """, unsafe_allow_html=True)
        email = st.text_input("Email", placeholder="admin@tienda.com", label_visibility="collapsed")
        password = st.text_input("Contrasena", type="password", placeholder="Contrasena", label_visibility="collapsed")
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Iniciar sesion", use_container_width=True, type="primary"):
            if not email or not password:
                st.warning("Por favor ingresa email y contrasena.")
                return
            try:
                r = requests.post(f"{API_URL}/auth/login", data={"username": email, "password": password}, timeout=REQUEST_TIMEOUT)
                if r.status_code == 200:
                    data = r.json()
                    if data.get("rol") != "admin":
                        st.error("Acceso denegado. Solo administradores pueden entrar.")
                        return
                    st.session_state["token"] = data["access_token"]
                    st.session_state["user"] = email
                    st.session_state["rol"] = data["rol"]
                    st.session_state["nombre"] = data.get("nombre", email)
                    st.session_state.setdefault("page", "Dashboard")
                    st.rerun()
                elif r.status_code == 401:
                    st.error("Credenciales incorrectas.")
                else:
                    st.error(f"Error del servidor ({r.status_code}).")
            except Exception as e:
                st.error(f"No se pudo conectar: {e}")

def render_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style="padding: 20px 0 10px;">
            <div style="font-size:1.3rem; font-weight:700; margin-bottom:4px;">🛒 Panel Admin</div>
            <div style="font-size:0.85rem; opacity:0.8;">{st.session_state.get('nombre', '')}</div>
            <div style="font-size:0.75rem; opacity:0.6;">{st.session_state.get('user', '')}</div>
        </div>
        """, unsafe_allow_html=True)
        st.divider()
        st.markdown("**Navegacion**")
        pages = [("Dashboard", "📊"), ("Productos", "📦"), ("Pedidos", "🧾"), ("Reportes", "📄")]
        for label, icon in pages:
            active = st.session_state.get("page") == label
            if st.button(f"{icon}  {label}", use_container_width=True,
                         type="primary" if active else "secondary", key=f"nav_{label}"):
                st.session_state["page"] = label
                st.rerun()
        st.divider()
        metricas = api_get("/dashboard/metricas")
        if metricas:
            st.markdown("**Resumen rapido**")
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.1); border-radius:8px; padding:10px; margin-bottom:8px;">
                <div style="font-size:0.75rem; opacity:0.7;">Ventas hoy</div>
                <div style="font-size:1.2rem; font-weight:700;">${metricas.get('ventas_hoy', 0):,.0f}</div>
            </div>
            <div style="background:rgba(255,255,255,0.1); border-radius:8px; padding:10px; margin-bottom:8px;">
                <div style="font-size:0.75rem; opacity:0.7;">Ingresos totales</div>
                <div style="font-size:1.2rem; font-weight:700;">${metricas.get('ingresos_totales', 0):,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        st.divider()
        if st.button("Cerrar sesion", use_container_width=True):
            for k in ["token", "user", "rol", "nombre", "page"]:
                st.session_state.pop(k, None)
            st.rerun()

def page_dashboard():
    st.markdown("## 🛒 Tablero - Carrito de Compras")
    st.markdown(f"<p style='color:#888; margin-top:-10px;'>Bienvenido, {st.session_state.get('nombre', '')} | {date.today().strftime('%d/%m/%Y')}</p>", unsafe_allow_html=True)
    metricas = api_get("/dashboard/metricas")
    if not metricas:
        st.error("No se pudieron cargar las metricas.")
        return
    c1, c2, c3 = st.columns(3)
    c1.metric("💰 Ventas hoy", f"${metricas.get('ventas_hoy', 0):,.2f}")
    mas_vendido = metricas.get("producto_mas_vendido") or "N/A"
    c2.metric("🏆 Mas vendido", mas_vendido[:22] + "..." if len(str(mas_vendido)) > 22 else mas_vendido)
    c3.metric("📈 Ingresos totales", f"${metricas.get('ingresos_totales', 0):,.2f}")
    c4, c5, c6 = st.columns(3)
    c4.metric("📦 Total pedidos", metricas.get("total_pedidos", 0))
    c5.metric("👥 Clientes", metricas.get("total_clientes", 0))
    c6.metric("🛍️ Productos activos", metricas.get("total_productos_activos", 0))
    st.markdown("---")
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("### 📉 Evolucion de Ventas (ultimos 30 dias)")
        ventas = api_get("/dashboard/ventas/evolucion", {"dias": 30})
        if ventas:
            df = pd.DataFrame(ventas)
            df["dia"] = pd.to_datetime(df["dia"])
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["dia"], y=df["total"], mode="lines+markers",
                fill="tozeroy", line=dict(color="#2E75B6", width=2.5),
                marker=dict(size=6), name="Ventas diarias"))
            fig.update_layout(xaxis_title="Fecha", yaxis_title="Total ($)", height=320,
                margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="#FAFAFA", paper_bgcolor="white",
                hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sin datos de ventas aun.")
    with col_right:
        st.markdown("### 📊 Estadisticas")
        stats = api_get("/dashboard/estadisticas")
        if stats:
            promedio = stats.get("promedio_compra_por_usuario", 0)
            st.metric("Promedio por usuario", f"${promedio:,.2f}")
            st.markdown("**Distribucion por categoria:**")
            dist = stats.get("distribucion_categorias", {})
            if dist:
                df_cat = pd.DataFrame(list(dist.items()), columns=["Categoria", "Cantidad"])
                fig_pie = px.pie(df_cat, values="Cantidad", names="Categoria",
                    color_discrete_sequence=["#2E75B6","#107C10","#C55A11","#7030A0",
                                             "#C00000","#0070C0","#375623","#833C00"], hole=0.4)
                fig_pie.update_traces(textposition="inside", textinfo="percent+label")
                fig_pie.update_layout(height=280, margin=dict(l=0, r=0, t=0, b=0),
                    showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.4))
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("Sin ventas por categoria aun.")
    st.markdown("---")
    st.markdown("### 📅 Frecuencia de compras por dia")
    stats2 = api_get("/dashboard/estadisticas")
    if stats2:
        freq = stats2.get("frecuencia_compras", {})
        if freq:
            df_freq = pd.DataFrame(list(freq.items()), columns=["Dia", "Pedidos"])
            orden = ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"]
            df_freq["Dia"] = pd.Categorical(df_freq["Dia"], categories=orden, ordered=True)
            df_freq = df_freq.sort_values("Dia")
            fig_bar = px.bar(df_freq, x="Dia", y="Pedidos", color="Pedidos",
                color_continuous_scale=[[0,"#D6E4F0"],[1,"#1F4E79"]], text="Pedidos")
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0),
                showlegend=False, coloraxis_showscale=False, plot_bgcolor="#FAFAFA", paper_bgcolor="white")
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Sin datos de frecuencia aun.")

def page_productos():
    st.markdown("## 📦 Gestion de Productos")
    col_btn, _ = st.columns([1, 4])
    with col_btn:
        if st.button("+ Nuevo Producto", type="primary", use_container_width=True):
            st.session_state["edit_producto"] = {}
            st.session_state["show_form"] = True
    if st.session_state.get("show_form"):
        _render_form_producto()
        st.markdown("---")
    prods = api_get("/productos/", {"limit": 100})
    if not prods:
        st.info("No hay productos.")
        return
    categorias_reales = sorted(list(set(p.get("categoria", "") for p in prods if p.get("categoria"))))
    col_f1, col_f2, col_f3 = st.columns([3, 2, 1])
    with col_f1:
        buscar = st.text_input("🔍 Buscar producto...", "", placeholder="Nombre o descripcion...")
    with col_f2:
        cat_opciones = ["Todas las categorias"] + categorias_reales
        cat_sel = st.selectbox("Filtrar por categoria", cat_opciones)
    with col_f3:
        solo_stock = st.checkbox("Con stock", value=False)
    prods_filtrados = prods.copy()
    if buscar:
        prods_filtrados = [p for p in prods_filtrados if buscar.lower() in p["nombre"].lower() or buscar.lower() in (p.get("descripcion") or "").lower()]
    if cat_sel != "Todas las categorias":
        prods_filtrados = [p for p in prods_filtrados if p.get("categoria") == cat_sel]
    if solo_stock:
        prods_filtrados = [p for p in prods_filtrados if p.get("stock", 0) > 0]
    st.markdown(f"**{len(prods_filtrados)}** productos encontrados")
    st.markdown("---")
    for p in prods_filtrados:
        with st.container():
            c1, c2, c3, c4 = st.columns([1, 3, 1.5, 1])
            with c1:
                img = p.get("imagen_url") or f"https://placehold.co/100x80/1F4E79/FFFFFF?text={p['nombre'][:3]}"
                st.image(img, width=90)
            with c2:
                st.markdown(f"**{p['nombre']}**")
                st.caption((p.get("descripcion") or "")[:90])
                st.markdown(f"`{p.get('categoria', '-')}`")
            with c3:
                st.markdown(f"### ${p['precio']:,.2f}")
                stock = p.get("stock", 0)
                if stock > 10:
                    st.success(f"Stock: {stock}")
                elif stock > 0:
                    st.warning(f"Stock bajo: {stock}")
                else:
                    st.error("Sin stock")
            with c4:
                if st.button("✏️ Editar", key=f"edit_{p['id']}", use_container_width=True):
                    st.session_state["edit_producto"] = p
                    st.session_state["show_form"] = True
                    st.rerun()
                if st.button("🗑️ Eliminar", key=f"del_{p['id']}", use_container_width=True):
                    r = api_delete(f"/productos/{p['id']}")
                    if r and r.status_code == 200:
                        st.success("Eliminado")
                        st.rerun()
            st.markdown("---")

def _render_form_producto():
    p = st.session_state.get("edit_producto", {})
    is_edit = bool(p.get("id"))
    with st.expander(f"{'Editar' if is_edit else 'Nuevo'} Producto", expanded=True):
        with st.form("form_prod"):
            col1, col2 = st.columns(2)
            with col1:
                nombre = st.text_input("Nombre", value=p.get("nombre", ""))
                precio = st.number_input("Precio ($)", min_value=0.01, value=float(p.get("precio", 1.0)), format="%.2f")
                categoria = st.text_input("Categoria", value=p.get("categoria", ""))
            with col2:
                stock = st.number_input("Stock", min_value=0, value=int(p.get("stock", 0)))
                imagen_url = st.text_input("URL de imagen", value=p.get("imagen_url") or "")
                descripcion = st.text_area("Descripcion", value=p.get("descripcion") or "", height=100)
            if imagen_url:
                st.image(imagen_url, width=180, caption="Vista previa")
            col_s, col_c = st.columns(2)
            with col_s:
                submitted = st.form_submit_button("Guardar", use_container_width=True, type="primary")
            with col_c:
                cancelled = st.form_submit_button("Cancelar", use_container_width=True)
            if submitted:
                data = {"nombre": nombre, "descripcion": descripcion, "precio": precio,
                        "stock": stock, "categoria": categoria, "imagen_url": imagen_url or None}
                r = api_put(f"/productos/{p['id']}", data) if is_edit else api_post("/productos/", data)
                if r and r.status_code in (200, 201):
                    st.success("Guardado correctamente")
                    st.session_state["show_form"] = False
                    st.rerun()
                else:
                    st.error(f"Error: {r.text if r else 'Sin respuesta'}")
            if cancelled:
                st.session_state["show_form"] = False
                st.rerun()

def page_pedidos():
    st.markdown("## 🧾 Gestion de Pedidos")
    pedidos = api_get("/pedidos/")
    if not pedidos:
        st.info("No hay pedidos registrados.")
        return
    col1, col2, col3 = st.columns(3)
    with col1:
        estado_filtro = st.selectbox("Estado", ["Todos","completado","pendiente","confirmado","enviado","entregado","cancelado"])
    with col2:
        fecha_desde = st.date_input("Desde", value=date.today().replace(day=1))
    with col3:
        fecha_hasta = st.date_input("Hasta", value=date.today())
    if estado_filtro != "Todos":
        pedidos = [p for p in pedidos if p.get("estado") == estado_filtro]
    pedidos = [p for p in pedidos if pd.to_datetime(p["creado_en"]).date() >= fecha_desde and pd.to_datetime(p["creado_en"]).date() <= fecha_hasta]
    total = sum(p["total"] for p in pedidos)
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Total pedidos", len(pedidos))
    col_m2.metric("Monto total", f"${total:,.2f}")
    col_m3.metric("Promedio", f"${(total/len(pedidos)):,.2f}" if pedidos else "$0.00")
    st.markdown("---")
    COLORES = {"completado":("🟢","#D4EDDA"),"pendiente":("🟡","#FFF3CD"),
               "confirmado":("🔵","#D1ECF1"),"enviado":("🟠","#FFE8CC"),
               "entregado":("✅","#D4EDDA"),"cancelado":("🔴","#F8D7DA")}
    for p in pedidos:
        estado = p.get("estado", "-")
        icono, bg = COLORES.get(estado, ("⚪","#F8F9FA"))
        fecha_str = datetime.fromisoformat(p["creado_en"].replace("Z","+00:00")).strftime("%d/%m/%Y %H:%M") if p.get("creado_en") else "-"
        st.markdown(f"""
        <div style="background:{bg}; border-radius:10px; padding:12px 16px; margin-bottom:8px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight:700;">Pedido #{p['id']}</span>
                <span>{icono} {estado.capitalize()}</span>
                <span style="font-weight:700;">${p['total']:,.2f}</span>
                <span style="color:#666; font-size:0.85rem;">{fecha_str}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        with st.expander(f"Ver detalle #{p['id']}"):
            for item in p.get("items", []):
                nombre_prod = item.get("producto", {}).get("nombre", "-")
                st.markdown(f"- **{nombre_prod}** x{item['cantidad']} — ${item['precio_unitario']:.2f} = **${item['subtotal']:.2f}**")
            nuevos = [e for e in ["pendiente","confirmado","enviado","entregado","cancelado"] if e != estado]
            sc1, sc2 = st.columns([2, 1])
            with sc1:
                nuevo = st.selectbox("Cambiar estado", nuevos, key=f"est_{p['id']}")
            with sc2:
                st.write("")
                if st.button("Actualizar", key=f"upd_{p['id']}", use_container_width=True, type="primary"):
                    r = api_put(f"/pedidos/{p['id']}", {"estado": nuevo})
                    if r and r.status_code == 200:
                        st.success(f"Estado: {nuevo}")
                        st.rerun()
                    else:
                        st.error("Error al actualizar")

def page_reportes():
    st.markdown("## 📄 Reportes PDF")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""<div style="background:#EBF3FB; border-radius:12px; padding:20px; margin-bottom:16px;">
            <h3 style="color:#1F4E79; margin:0 0 8px;">📋 Reporte Operacional</h3>
            <p style="color:#555; font-size:0.85rem; margin:0;">Listado de pedidos con detalle de productos en un rango de fechas.</p>
        </div>""", unsafe_allow_html=True)
        hoy = date.today()
        fi = st.date_input("Fecha inicio", value=hoy.replace(day=1), key="fi")
        ff = st.date_input("Fecha fin", value=hoy, key="ff")
        if st.button("📥 Generar Reporte Operacional", use_container_width=True, type="primary"):
            with st.spinner("Generando PDF..."):
                pdf = api_get_pdf("/reportes/operacional", {"fecha_inicio": str(fi), "fecha_fin": str(ff)})
            if pdf:
                st.success("Reporte generado")
                st.download_button("⬇️ Descargar PDF", data=pdf,
                    file_name=f"reporte_operacional_{fi}_{ff}.pdf", mime="application/pdf", use_container_width=True)
            else:
                st.error("Error al generar el reporte")
    with col2:
        st.markdown("""<div style="background:#E8F5E9; border-radius:12px; padding:20px; margin-bottom:16px;">
            <h3 style="color:#1B5E20; margin:0 0 8px;">📊 Reporte de Gestion (KPIs)</h3>
            <p style="color:#555; font-size:0.85rem; margin:0;">Metricas clave: ingresos, promedio, productos top y distribucion por categoria.</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("📥 Generar Reporte de Gestion", use_container_width=True, type="primary"):
            with st.spinner("Generando PDF..."):
                pdf = api_get_pdf("/reportes/gestion")
            if pdf:
                st.success("Reporte generado")
                st.download_button("⬇️ Descargar PDF", data=pdf,
                    file_name=f"reporte_gestion_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf", mime="application/pdf", use_container_width=True)
            else:
                st.error("Error al generar el reporte")

def main():
    if "token" not in st.session_state:
        login_page()
        return
    render_sidebar()
    page = st.session_state.get("page", "Dashboard")
    if page == "Dashboard":
        page_dashboard()
    elif page == "Productos":
        page_productos()
    elif page == "Pedidos":
        page_pedidos()
    elif page == "Reportes":
        page_reportes()

if __name__ == "__main__":
    main()
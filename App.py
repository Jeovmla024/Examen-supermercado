import streamlit as st
import pandas as pd
from datetime import datetime, date
import locale

# Configuración de la página
st.set_page_config(
    page_title="ElectroHonduras - Tienda de Electrodomésticos",
    page_icon="🛒",
    layout="wide"
)

# Intentar configurar locale para formato de moneda (opcional)
try:
    locale.setlocale(locale.LC_ALL, 'es_HN.UTF-8')
except:
    pass

# Título principal
st.title("🛒 ElectroHonduras - Tienda de Electrodomésticos")
st.markdown("**Examen I Parcial - App de Simulación de Tienda**")
st.divider()

# Datos del catálogo de productos
productos_data = {
    "Nombre": ["Refrigeradora", "Lavadora", "Microondas", "Licuadora", 
               "Aire acondicionado", "Plancha", "Televisor", "Cafetera"],
    "Precio": [12500, 8500, 2200, 1800, 32000, 900, 15000, 2500],
    "Categoría": ["Cocina", "Lavandería", "Cocina", "Cocina", 
                  "Climatización", "Lavandería", "Entretenimiento", "Cocina"],
    "Marca": ["Samsung", "LG", "Panasonic", "Oster", "Trane", "Philips", "Sony", "Hamilton"]
}

# Crear DataFrame de productos
df_productos = pd.DataFrame(productos_data)

# Inicializar session_state para el carrito si no existe
if 'carrito' not in st.session_state:
    st.session_state.carrito = []
if 'total_general' not in st.session_state:
    st.session_state.total_general = 0.0

# Sidebar para navegación y filtros
with st.sidebar:
    st.header("⚙️ Configuración y Navegación")
    
    st.subheader("Filtros de Productos")
    
    # Filtro por categoría
    categorias = ["Todos"] + list(df_productos["Categoría"].unique())
    categoria_seleccionada = st.selectbox("Filtrar por categoría:", categorias)
    
    # Filtro por precio
    st.subheader("Rango de Precios (Lempiras)")
    precio_min = int(df_productos["Precio"].min())
    precio_max = int(df_productos["Precio"].max())
    rango_precios = st.slider(
        "Seleccione rango de precios:",
        min_value=precio_min,
        max_value=precio_max,
        value=(precio_min, precio_max),
        step=500
    )
    
    st.divider()
    st.markdown("### Información")
    st.info("Esta es una app de simulación para el examen del I parcial.")
    st.markdown("---")
    st.markdown("**Instrucciones:**")
    st.markdown("1. Selecciona un producto")
    st.markdown("2. Especifica la cantidad")
    st.markdown("3. Agrega al carrito")
    st.markdown("4. Completa datos del cliente")
    st.markdown("5. Genera tu factura")

# Aplicar filtros
df_filtrado = df_productos.copy()

if categoria_seleccionada != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Categoría"] == categoria_seleccionada]

df_filtrado = df_filtrado[
    (df_filtrado["Precio"] >= rango_precios[0]) & 
    (df_filtrado["Precio"] <= rango_precios[1])
]

# Layout principal con dos columnas
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📦 Catálogo de Productos")
    
    # Mostrar productos disponibles en una tabla
    st.subheader("Productos Disponibles")
    
    # Formatear precios para mostrar
    df_display = df_filtrado.copy()
    df_display["Precio (L)"] = df_display["Precio"].apply(lambda x: f"L {x:,.2f}")
    
    st.dataframe(
        df_display[["Nombre", "Categoría", "Marca", "Precio (L)"]],
        use_container_width=True,
        hide_index=True
    )
    
    # Selectbox para seleccionar producto
    st.subheader("Selección de Producto")
    
    # Crear lista de productos para el selectbox con precios
    opciones_productos = [f"{row['Nombre']} - L {row['Precio']:,.2f} ({row['Categoría']})" 
                         for _, row in df_productos.iterrows()]
    
    producto_seleccionado_str = st.selectbox(
        "Selecciona un producto del catálogo:",
        opciones_productos,
        key="producto_select"
    )
    
    # Extraer nombre del producto seleccionado
    producto_seleccionado_nombre = producto_seleccionado_str.split(" - ")[0]
    
    # Obtener detalles del producto seleccionado
    producto_info = df_productos[df_productos["Nombre"] == producto_seleccionado_nombre].iloc[0]
    
    # Mostrar detalles del producto seleccionado
    st.markdown(f"**Producto seleccionado:** {producto_info['Nombre']}")
    st.markdown(f"**Categoría:** {producto_info['Categoría']}")
    st.markdown(f"**Marca:** {producto_info['Marca']}")
    st.markdown(f"**Precio unitario:** L {producto_info['Precio']:,.2f}")
    
    # Cantidad del producto
    cantidad = st.number_input(
        "Cantidad:",
        min_value=1,
        max_value=100,
        value=1,
        step=1,
        key="cantidad_input"
    )
    
    # Calcular subtotal del producto
    subtotal_producto = cantidad * producto_info['Precio']
    
    st.markdown(f"**Subtotal para este producto:** L {subtotal_producto:,.2f}")
    
    # Botón para agregar al carrito
    col_btn1, col_btn2 = st.columns(2)
    
    with col_btn1:
        if st.button("🛒 Agregar al Carrito", type="primary", use_container_width=True):
            # Agregar producto al carrito
            item_carrito = {
                "producto": producto_info['Nombre'],
                "cantidad": cantidad,
                "precio_unitario": producto_info['Precio'],
                "subtotal": subtotal_producto
            }
            st.session_state.carrito.append(item_carrito)
            
            # Recalcular total general
            st.session_state.total_general = sum(item["subtotal"] for item in st.session_state.carrito)
            
            st.success(f"¡{cantidad} {producto_info['Nombre']}(s) agregado(s) al carrito!")
    
    with col_btn2:
        if st.button("🗑️ Vaciar Carrito", use_container_width=True):
            st.session_state.carrito = []
            st.session_state.total_general = 0.0
            st.warning("Carrito vaciado.")

with col2:
    st.header("🛍️ Resumen de Compra")
    
    if st.session_state.carrito:
        st.subheader("Productos en el Carrito")
        
        # Crear DataFrame del carrito para mostrar
        carrito_df = pd.DataFrame(st.session_state.carrito)
        
        # Formatear columnas para mostrar
        carrito_display = carrito_df.copy()
        carrito_display["precio_unitario"] = carrito_display["precio_unitario"].apply(lambda x: f"L {x:,.2f}")
        carrito_display["subtotal"] = carrito_display["subtotal"].apply(lambda x: f"L {x:,.2f}")
        
        # Renombrar columnas para mostrar
        carrito_display = carrito_display.rename(columns={
            "producto": "Producto",
            "cantidad": "Cantidad",
            "precio_unitario": "Precio Unitario",
            "subtotal": "Subtotal"
        })
        
        st.dataframe(carrito_display, use_container_width=True, hide_index=True)
        
        # Mostrar total provisional
        st.markdown(f"### Total provisional: L {st.session_state.total_general:,.2f}")
    else:
        st.info("El carrito está vacío. Agrega productos para continuar.")

# Sección de datos del cliente
st.divider()
st.header("👤 Datos del Cliente")

col_cliente1, col_cliente2 = st.columns(2)

with col_cliente1:
    nombre_cliente = st.text_input("Nombre completo del cliente:")
    rtn_cliente = st.text_input("RTN / Identidad:")

with col_cliente2:
    # Fecha actual por defecto, con opción de cambiar
    fecha_compra = st.date_input(
        "Fecha de compra:",
        value=date.today(),
        max_value=date.today()
    )
    
    # Opcional: Método de pago
    metodo_pago = st.selectbox(
        "Método de pago:",
        ["Efectivo", "Tarjeta de crédito", "Tarjeta de débito", "Transferencia bancaria"]
    )

# Sección de facturación
st.divider()
st.header("🧾 Resumen de Facturación")

if st.button("📄 Generar Factura", type="primary", use_container_width=True):
    if not nombre_cliente or not rtn_cliente:
        st.error("Por favor, completa todos los datos del cliente antes de generar la factura.")
    elif not st.session_state.carrito:
        st.error("El carrito está vacío. Agrega productos antes de generar la factura.")
    else:
        # Calcular valores de facturación
        subtotal = st.session_state.total_general
        isv = subtotal * 0.15  # 15% de ISV
        total_pagar = subtotal + isv
        
        # Crear DataFrame para detalle de compra
        detalle_factura = pd.DataFrame(st.session_state.carrito)
        
        # Mostrar factura en un contenedor
        with st.container():
            st.subheader("ELECTROHONDURAS S.A. de C.V.")
            st.markdown("**Teléfono:** +504 2222-2222")
            st.markdown("**Dirección:** Tegucigalpa, Honduras")
            st.markdown("---")
            
            col_fact1, col_fact2 = st.columns(2)
            
            with col_fact1:
                st.markdown("**INFORMACIÓN DEL CLIENTE**")
                st.markdown(f"**Nombre:** {nombre_cliente}")
                st.markdown(f"**RTN/Identidad:** {rtn_cliente}")
            
            with col_fact2:
                st.markdown("**INFORMACIÓN DE LA FACTURA**")
                st.markdown(f"**Fecha:** {fecha_compra.strftime('%d/%m/%Y')}")
                st.markdown(f"**Método de pago:** {metodo_pago}")
                st.markdown(f"**Nº de productos:** {len(st.session_state.carrito)}")
            
            st.markdown("---")
            st.subheader("DETALLE DE COMPRA")
            
            # Mostrar detalle de compra
            detalle_display = detalle_factura.copy()
            detalle_display["precio_unitario"] = detalle_display["precio_unitario"].apply(lambda x: f"L {x:,.2f}")
            detalle_display["subtotal"] = detalle_display["subtotal"].apply(lambda x: f"L {x:,.2f}")
            
            detalle_display = detalle_display.rename(columns={
                "producto": "Producto",
                "cantidad": "Cantidad",
                "precio_unitario": "Precio Unitario",
                "subtotal": "Subtotal"
            })
            
            st.dataframe(detalle_display, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            st.subheader("TOTALES")
            
            col_total1, col_total2, col_total3 = st.columns(3)
            
            with col_total1:
                st.metric("Subtotal General", f"L {subtotal:,.2f}")
            
            with col_total2:
                st.metric("ISV (15%)", f"L {isv:,.2f}")
            
            with col_total3:
                st.metric("Total a Pagar", f"L {total_pagar:,.2f}", delta="Total final")
            
            st.markdown("---")
            st.success("✅ Factura generada exitosamente. ¡Gracias por su compra!")
            
            # Botón para imprimir o descargar (simulado)
            col_btn_fact1, col_btn_fact2, col_btn_fact3 = st.columns(3)
            with col_btn_fact1:
                if st.button("🖨️ Imprimir Factura", use_container_width=True):
                    st.info("Función de impresión simulada. En una app real, esto generaría un PDF.")
            with col_btn_fact2:
                if st.button("💾 Guardar Factura", use_container_width=True):
                    st.info("Función de guardado simulada. En una app real, esto guardaría la factura.")
            with col_btn_fact3:
                if st.button("🔄 Nueva Compra", use_container_width=True):
                    # Limpiar carrito para nueva compra
                    st.session_state.carrito = []
                    st.session_state.total_general = 0.0
                    st.rerun()
        
        # Información adicional sobre cálculos
        with st.expander("📊 Ver detalles de cálculos"):
            st.markdown("**Detalle de cálculos:**")
            st.markdown(f"- Subtotal General: Suma de todos los subtotales de productos")
            st.markdown(f"- ISV (15%): Calculado como 15% del subtotal general = L {subtotal:,.2f} × 0.15")
            st.markdown(f"- Total a Pagar: Subtotal + ISV = L {subtotal:,.2f} + L {isv:,.2f}")
            
            st.markdown("**Ejemplo de cálculo por producto:**")
            ejemplo = st.session_state.carrito[0]
            st.markdown(f"- Producto: {ejemplo['producto']}")
            st.markdown(f"- Cantidad: {ejemplo['cantidad']}")
            st.markdown(f"- Precio unitario: L {ejemplo['precio_unitario']:,.2f}")
            st.markdown(f"- Subtotal: {ejemplo['cantidad']} × L {ejemplo['precio_unitario']:,.2f} = L {ejemplo['subtotal']:,.2f}")

# Pie de página
st.divider()
st.markdown("---")
st.markdown("**Josue Garay 202320010057 - Examen I Parcial** • Aplicación desarrollada con Streamlit")
st.markdown("*Simulación de tienda de electrodomésticos*")
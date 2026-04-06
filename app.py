import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Налаштування сторінки
st.set_page_config(page_title="E-commerce Analytics", layout="wide")

st.title("📊 Аналітика продажів e-commerce")

# --- ГЕНЕРАЦІЯ ТА ЗАВАНТАЖЕННЯ ДАНИХ ---
@st.cache_data
def load_data(uploaded_file=None):
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        # Генерація тестових даних, якщо файл не завантажено
        np.random.seed(42)
        regions = ['Київ', 'Захід', 'Південь', 'Схід', 'Центр']
        products = [f'Товар {chr(65+i)}' for i in range(20)]
        dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
        
        data = {
            'товар': np.random.choice(products, 1000),
            'кількість': np.random.randint(1, 10, 1000),
            'ціна': np.random.uniform(100, 5000, 1000),
            'дата': np.random.choice(dates, 1000),
            'регіон': np.random.choice(regions, 1000)
        }
        df = pd.DataFrame(data)
        df['сума'] = df['кількість'] * df['ціна']
    
    df['дата'] = pd.to_datetime(df['дата'])
    df['місяць'] = df['дата'].dt.to_period('M').astype(str)
    return df

# Бокова панель для завантаження
st.sidebar.header("Налаштування")
uploaded_file = st.sidebar.file_uploader("Завантажте ваш CSV файл", type=["csv"])
df = load_data(uploaded_file)

# --- КЛЮЧОВІ МЕТРИКИ ---
col1, col2, col3 = st.columns(3)
total_revenue = df['сума'].sum()
total_orders = len(df)
avg_check = total_revenue / total_orders

col1.metric("Загальний дохід", f"{total_revenue:,.2f} грн")
col2.metric("Кількість замовлень", total_orders)
col3.metric("Середній чек (AOV)", f"{avg_check:,.2f} грн")

# --- PARETO ANALYIS (80/20) ---
st.subheader("🎯 Парето-аналіз товарів (80/20)")
# Групуємо продажі по товарах
pareto_df = df.groupby('товар')['сума'].sum().reset_index().sort_values(by='сума', ascending=False)
pareto_df['cum_sum'] = pareto_df['сума'].cumsum()
pareto_df['cum_perc'] = 100 * pareto_df['cum_sum'] / pareto_df['сума'].sum()

fig_pareto = go.Figure()
fig_pareto.add_trace(go.Bar(x=pareto_df['товар'], y=pareto_df['сума'], name='Дохід'))
fig_pareto.add_trace(go.Scatter(x=pareto_df['товар'], y=pareto_df['cum_perc'], name='% Кумулятивно', yaxis='y2', line=dict(color='red')))

fig_pareto.update_layout(
    yaxis=dict(title='Дохід (грн)'),
    yaxis2=dict(title='Кумулятивний %', overlaying='y', side='right', range=[0, 105]),
    showlegend=False
)
# Лінія 80%
fig_pareto.add_hline(y=80, line_dash="dash", line_color="green", yref="y2")
st.plotly_chart(fig_pareto, use_container_width=True)

# Опис результатів Парето
vital_few = pareto_df[pareto_df['cum_perc'] <= 80]['товар'].count()
st.info(f"💡 Висновок: {vital_few} товарів генерують 80% вашого доходу.")

# --- АНАЛІЗ ПО РЕГІОНАХ ТА МІСЯЦЯХ ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("🌍 Продажі по регіонах")
    region_sales = df.groupby('регіон')['сума'].sum().reset_index().sort_values(by='сума', ascending=False)
    fig_region = px.bar(region_sales, x='регіон', y='сума', color='сума', color_continuous_scale='Viridis')
    st.plotly_chart(fig_region, use_container_width=True)

with col_right:
    st.subheader("📅 Динаміка по місяцях (Сезонність)")
    monthly_sales = df.groupby('місяць')['сума'].sum().reset_index()
    fig_monthly = px.line(monthly_sales, x='місяць', y='сума', markers=True)
    st.plotly_chart(fig_monthly, use_container_width=True)

# --- АНАЛІЗ СЕЗОННОСТІ ---
st.subheader("📈 Аналіз сезонності")
peak_month = monthly_sales.loc[monthly_sales['сума'].idxmax(), 'місяць']
low_month = monthly_sales.loc[monthly_sales['сума'].idxmin(), 'місяць']

st.write(f"- Пік продажів: {peak_month}")
st.write(f"- Найнижчі продажі: {low_month}")

# Показ сирих даних
if st.checkbox("Показати таблицю даних"):
    st.dataframe(df)
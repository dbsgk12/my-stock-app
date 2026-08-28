import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

# --------------------------------------------------

# 페이지 기본 설정

# --------------------------------------------------

st.set_page_config(
page_title="주식 비교 차트",
page_icon="📈",
layout="wide"
)

# --------------------------------------------------

# 따뜻한 느낌의 화면 스타일

# --------------------------------------------------

st.markdown("""

<style>
    .stApp {
        background-color: #fffaf0;
    }

    h1, h2, h3 {
        color: #8a5a2b;
    }

    .stMetric {
        background-color: #fff3d6;
        border-radius: 15px;
        padding: 15px;
        border: 1px solid #f0d9a7;
    }
</style>

""", unsafe_allow_html=True)

# --------------------------------------------------

# 제목과 설명

# --------------------------------------------------

st.title("📈 내 주식 비교하기")

st.write(
"최대 2개의 주식 종목을 입력하고, 원하는 기간의 "
"주가 흐름을 한눈에 비교해보세요."
)

st.caption(
"예시: 005930.KS (삼성전자), AAPL (애플), TSLA (테슬라)"
)

# --------------------------------------------------

# 종목 코드 입력창 2개

# --------------------------------------------------

st.subheader("🔎 비교할 종목 입력")

col_input1, col_input2 = st.columns(2)

with col_input1:
ticker1 = st.text_input(
"첫 번째 종목",
value="005930.KS",
placeholder="예: 005930.KS"
).strip().upper()

with col_input2:
ticker2 = st.text_input(
"두 번째 종목 (선택)",
value="AAPL",
placeholder="예: AAPL"
).strip().upper()

# --------------------------------------------------

# 기간 선택

# Streamlit의 버튼처럼 보이지만 하나만 선택할 수 있는

# segmented_control을 사용합니다.

# --------------------------------------------------

st.subheader("📅 기간 선택")

period_label = st.segmented_control(
"조회 기간",
options=["1개월", "6개월", "1년", "5년"],
default="1년",
label_visibility="collapsed"
)

# 화면에 표시되는 기간을 yfinance 형식으로 변환합니다.

period_map = {
"1개월": "1mo",
"6개월": "6mo",
"1년": "1y",
"5년": "5y"
}

period = period_map[period_label]

# --------------------------------------------------

# 주가 데이터를 불러오는 함수

# 같은 데이터를 반복해서 불러오는 것을 줄이기 위해

# 5분 동안 캐시합니다.

# --------------------------------------------------

@st.cache_data(ttl=300)
def get_stock_data(symbol, selected_period):
ticker = yf.Ticker(symbol)
data = ticker.history(period=selected_period)

```
return data
```

# --------------------------------------------------

# 입력된 종목들을 리스트로 만듭니다.

# 두 번째 종목을 비워두면 첫 번째 종목만 표시됩니다.

# --------------------------------------------------

symbols = []

if ticker1:
symbols.append(ticker1)

if ticker2 and ticker2 != ticker1:
symbols.append(ticker2)

# --------------------------------------------------

# 주가 데이터 불러오기

# --------------------------------------------------

if not symbols:
st.warning("👆 최소 1개의 종목 코드를 입력해주세요.")
st.stop()

stock_data_dict = {}
errors = []

with st.spinner("📡 주가 데이터를 불러오는 중입니다..."):

```
for symbol in symbols:
    try:
        data = get_stock_data(symbol, period)

        if data.empty:
            errors.append(
                f"{symbol}: 데이터를 찾을 수 없습니다."
            )
        else:
            stock_data_dict[symbol] = data

    except Exception:
        errors.append(
            f"{symbol}: 데이터를 불러오는 중 문제가 발생했습니다."
        )
```

# --------------------------------------------------

# 오류 메시지 표시

# --------------------------------------------------

for error in errors:
st.error(f"❗ {error}")

# 정상적으로 불러온 데이터가 없으면 종료합니다.

if not stock_data_dict:
st.stop()

# ==================================================

# 1. 현재가와 기간 등락률 카드

# ==================================================

st.subheader("💡 한눈에 보기")

# 종목 개수에 따라 컬럼을 만듭니다.

metric_columns = st.columns(len(stock_data_dict))

for column, (symbol, data) in zip(
metric_columns,
stock_data_dict.items()
):

```
# 가장 최근 종가
current_price = float(data["Close"].iloc[-1])

# 선택 기간의 첫 번째 종가
first_price = float(data["Close"].iloc[0])

# 기간 등락률 계산
change_percent = (
    (current_price - first_price) / first_price
) * 100

with column:
    st.markdown(f"### 📌 {symbol}")

    st.metric(
        label="💰 현재가",
        value=f"{current_price:,.2f}"
    )

    st.metric(
        label=f"📊 {period_label} 등락률",
        value=f"{change_percent:+.2f}%",
        delta=f"{change_percent:+.2f}%"
    )
```

# ==================================================

# 2. 주가 비교 그래프

# ==================================================

st.subheader(f"📈 최근 {period_label} 주가 비교")

fig = go.Figure()

# 각 종목의 종가를 같은 그래프에 추가합니다.

for symbol, data in stock_data_dict.items():

```
fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["Close"],
        mode="lines",
        name=symbol,
        line=dict(width=3)
    )
)
```

# 그래프 디자인 설정

fig.update_layout(
title=f"📊 {period_label} 주가 흐름 비교",
xaxis_title="날짜",
yaxis_title="주가",
template="plotly_white",
hovermode="x unified",
height=550,
margin=dict(l=30, r=30, t=60, b=30),
paper_bgcolor="#fffaf0",
plot_bgcolor="#fffdf7",
legend=dict(
title="종목"
)
)

# 그래프를 화면 전체 너비에 맞춰 표시합니다.

st.plotly_chart(
fig,
use_container_width=True
)

# ==================================================

# 3. 최고가 · 최저가 · 평균가 카드

# ==================================================

st.subheader("📊 선택 기간의 가격 정보")

# 종목이 1개라면 3개의 카드를 한 줄에 표시합니다.

# 종목이 2개라면 각 종목별로 정보를 나누어 표시합니다.

for symbol, data in stock_data_dict.items():

```
st.markdown(f"### 🏷️ {symbol}")

# 선택 기간 동안의 최고가
highest_price = float(data["High"].max())

# 선택 기간 동안의 최저가
lowest_price = float(data["Low"].min())

# 선택 기간 동안 종가의 평균
average_price = float(data["Close"].mean())

col_high, col_low, col_avg = st.columns(3)

with col_high:
    st.metric(
        label="🔺 최고가",
        value=f"{highest_price:,.2f}"
    )

with col_low:
    st.metric(
        label="🔻 최저가",
        value=f"{lowest_price:,.2f}"
    )

with col_avg:
    st.metric(
        label="📌 평균 종가",
        value=f"{average_price:,.2f}"
    )
```

# ==================================================

# 초보자를 위한 안내

# ==================================================

st.divider()

with st.expander("📖 종목 코드 입력 방법"):
st.write("""
### 🇰🇷 한국 주식

```
- 삼성전자: `005930.KS`
- SK하이닉스: `000660.KS`

### 🇺🇸 미국 주식

- 애플: `AAPL`
- 테슬라: `TSLA`
- 엔비디아: `NVDA`

💡 종목 코드는 Yahoo Finance에서 사용하는 형식을 따라야 합니다.
""")
```

# --------------------------------------------------

# 투자 관련 안내

# --------------------------------------------------

st.info(
"ℹ️ 표시되는 데이터는 Yahoo Finance를 통해 제공됩니다. "
"데이터에 오류나 지연이 있을 수 있으며, 투자 판단의 유일한 근거로 "
"사용하지 마세요."
)

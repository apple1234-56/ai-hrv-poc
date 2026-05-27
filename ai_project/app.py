import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time

# 페이지 설정
st.set_page_config(page_title="AI 활용 HRV 대시보드 (POC)", layout="wide")

st.title("📱 멘탈헬스 및 행동 변화 대시보드 (POC)")
st.caption("※ 본 시스템은 프로토타입이며, 표시된 데이터는 모두 [가상 데이터]입니다.")

# ==========================================
# 사이드 메뉴 (화면 전환)
# ==========================================
st.sidebar.header("메뉴 선택")
page = st.sidebar.radio(
    "보실 화면을 선택해 주세요",
    ["화면 1 — 실시간 상태", "화면 2 — 시간대별 분석", "화면 3 — 넛지 시연", "화면 4 — 개인 인사이트"]
)

# ==========================================
# 공통 가상 데이터 생성 (Mock Data)
# ==========================================
@st.cache_data
def get_mock_data():
    # 24시간 데이터 생성
    times = pd.date_range(start="2026-05-27 00:00", end="2026-05-27 23:59", freq="1H")
    np.random.seed(42)
    
    # 시간대별 시나리오 적용 (야간에 스트레스가 높아지는 시나리오)
    hrv = []
    stress = []
    apps = []
    
    for t in times:
        hour = t.hour
        if 21 <= hour <= 23: # 야간(21:00~23:00)은 스트레스 고, HRV 저
            hrv.append(np.random.randint(15, 35))
            stress.append(np.random.randint(70, 95))
            apps.append("TikTok / Instagram (숏폼 앱)")
        elif 9 <= hour <= 18: # 낮 시간은 업무/학업 (중간 스트레스)
            hrv.append(np.random.randint(40, 60))
            stress.append(np.random.randint(40, 65))
            apps.append("Slack / 카카오톡")
        else: # 휴식 및 수면
            hrv.append(np.random.randint(60, 85))
            stress.append(np.random.randint(10, 30))
            apps.append("없음 (수면/휴식)")
            
    df = pd.DataFrame({
        "시간": times,
        "HRV(RMSSD)": hrv,
        "스트레스 레벨": stress,
        "사용 앱": apps
    })
    return df

df_mock = get_mock_data()

# ==========================================
# 화면 1 — 실시간 상태
# ==========================================
if page == "화면 1 — 실시간 상태":
    st.header("📊 실시간 상태 모니터링")
    st.write("스마트워치에서 수신된 것으로 가정된 현재 생체 데이터입니다.")
    
    # 간단한 룰베이스 기반 충동 지수 로직
    # (HRV가 낮고 스트레스가 높으면 충동 지수 상승)
    current_hrv = 22  # 스트레스 시 가상값
    current_hr = 88
    current_stress = 82
    
    # 충동 지수 계산 (룰베이스)
    impulse_index = int((current_stress * 0.7) + (100 - current_hrv) * 0.3)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="현재 HRV (RMSSD)", value=f"{current_hrv} ms", delta="-15ms (저하 상태)", delta_color="inverse")
    with col2:
        st.metric(label="현재 심박수", value=f"{current_hr} bpm", delta="+10 bpm", delta_color="inverse")
    with col3:
        st.metric(label="스트레스 레벨", value=f"{current_stress} / 100", delta="고스트레스 상태", delta_color="inverse")

    st.subheader("🚨 충동 지수 게이지")
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = impulse_index,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "현재 스마트폰 개봉 · 충동 사용 위험도"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkred"},
            'steps': [
                {'range': [0, 40], 'color': "lightgreen"},
                {'range': [40, 70], 'color': "orange"},
                {'range': [70, 100], 'color': "red"}],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': 75}
        }
    ))
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 화면 2 — 시간대별 분석
# ==========================================
elif page == "화면 2 — 시간대별 분석":
    st.header("📈 시간대별 상관관계 분석 그래프")
    st.write("하루 동안의 '스트레스·HRV 변화'와 '그때 사용한 앱'을 시각화합니다.")
    
    df_chart = df_mock.copy()
    df_chart['시간(시)'] = df_chart['시간'].dt.hour
    
    # 그래프 생성
    fig = px.line(df_chart, x="시간(시)", y=["HRV(RMSSD)", "스트레스 레벨"], 
                  title="24시간 생체 리듬과 심리 상태 변화",
                  labels={"value": "수치", "variable": "지표"},
                  markers=True)
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("📋 시간대별 상세 데이터 및 행동 로그")
    st.dataframe(df_mock.style.highlight_max(axis=0, subset=["스트레스 레벨"], color="#ffcccc"))

# ==========================================
# 화면 3 — 넛지 시연
# ==========================================
elif page == "화면 3 — 넛지 시연":
    st.header("🎯 넛지(Nudge) UI 개입 시뮬레이션")
    st.write("시스템이 '충동 지수 상승'을 감지했을 때의 자동 개입 흐름을 체험할 수 있습니다.")
    
    if st.button("🔥 충동 지수 급상승 시뮬레이션 시작 (테스트 소스)"):
        # 1. 알림 경고
        st.error("🚨 알림: 충동 지수 상승 감지! (고스트레스 상태에서 빠른 스와이프 패턴 감지)")
        time.sleep(1)
        
        # 2. 넛지: 호흡 가이드
        st.info("🧘 화면에 맞춰 '4-7-8 호흡법'을 1회 실시하며 마음을 진정시켜 보세요.")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # 4초 숨 들이마시기
        status_text.text("💨 [1] 숨을 깊게 들이마세요... (4초)")
        for i in range(4):
            progress_bar.progress((i + 1) * 8)
            time.sleep(1)
            
        # 7초 멈추기
        status_text.text("🛑 [2] 숨을 잠시 멈추세요... (7초)")
        for i in range(7):
            progress_bar.progress(32 + (i + 1) * 5)
            time.sleep(1)
            
        # 8秒 내쉬기
        status_text.text("🍃 [3] 가늘고 길게 숨을 내쉬세요... (8초)")
        for i in range(8):
            progress_bar.progress(67 + (i + 1) * 4)
            time.sleep(1)
            
        progress_bar.progress(100)
        status_text.text("✨ 호흡 완료. 스트레스가 일부 완화되었습니다.")
        
        # 3. 사용자 선택 화면
        st.subheader("💡 이제 어떤 행동을 하시겠습니까?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📱 그래도 앱 열기"):
                st.warning("앱을 실행합니다. 15분 후에 다시 리마인드 알림을 보냅니다.")
        with col2:
            if st.button("🚶 스마트폰을 내려놓고 5분간 휴식하기"):
                st.success("훌륭한 선택입니다! 셀프 컨트롤 달성도 +10pt")

# ==========================================
# 화면 4 — 개인 인사이트
# ==========================================
elif page == "화면 4 — 개인 인사이트":
    st.header("💡 개인 인사이트 (자기인식)")
    st.write("누적된 데이터를 바탕으로 AI가 분석한 사용자 본인의 행동 경향입니다.")
    
    st.info(
        "📢 **AI 분석 메시지**\n\n"
        "「당신은 **평일 오후 9시~11시**, **피로도(스트레스 레벨)가 높을 때** "
        "숏폼 앱(TikTok/Instagram 등) 사용이 **67% 증가**하는 경향이 있습니다.」"
    )
    
    st.subheader("🎯 이번 주 행동 개선 액션 플랜")
    st.markdown("""
    - 🕒 **오후 9시가 되면:** 스마트폰을 자동으로 '방해금지 모드'로 전환하는 것을 권장합니다.
    - 🧘 **피로를 느낄 때:** 앱을 켜는 대신, 화면 3에서 연습한 '4-7-8 호흡 가이드'를 시도해 보세요.
    """)
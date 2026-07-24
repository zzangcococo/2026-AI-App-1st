import streamlit as st

# --- 페이지 설정 ---
st.set_page_config(page_title="생존 식비 계산기 v3", page_icon="🍚", layout="centered")

# --- 데이터: 가전제품별 평균 월간 소비전력 (kWh) ---
APPLIANCES = {
    "냉장고 (24시간)": 50,
    "에어컨 (여름철 일 5시간)": 150,
    "세탁기 (주 3회)": 15,
    "데스크탑 PC (일 5시간)": 45,
    "노트북 (일 8시간)": 12,
    "TV (일 5시간)": 25,
    "전자레인지 (일 15분)": 10,
    "에어프라이어 (주 3회)": 15,
    "기본 전등 및 충전기": 30
}

# --- 계산 함수 ---
def calculate_bmr_tdee(gender, age, height, weight, activity_level):
    if gender == "남성":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
    
    act_map = {"거의 없음": 1.2, "가벼운 활동": 1.375, "보통": 1.55, "적극적 활동": 1.725, "매우 활동적": 1.9}
    return bmr, bmr * act_map[activity_level]

def calculate_electricity_bill(usage_kwh):
    if usage_kwh <= 200:
        base, energy = 910, usage_kwh * 120.0
    elif usage_kwh <= 400:
        base, energy = 1600, (200 * 120.0) + ((usage_kwh - 200) * 214.6)
    else:
        base, energy = 7300, (200 * 120.0) + (200 * 214.6) + ((usage_kwh - 400) * 307.3)
    
    return (base + energy + (usage_kwh * 9.0)) * 1.137

# --- 메인 UI 시작 ---
st.title("🍚 생존 식비 계산기")
st.markdown("##### 과도한 지출은 줄이고, 내 몸에 필요한 만큼만 소비하세요.")
st.write("---")

# 1. 신체 정보 섹션
st.header("1. 신체 정보 입력")
col1, col2 = st.columns(2)

with col1:
    gender = st.radio("성별", ["남성", "여성"], horizontal=True)
    age = st.number_input("나이 (세)", 1, 120, 25)

with col2:
    height = st.number_input("키 (cm)", 100, 250, 175)
    weight = st.number_input("몸무게 (kg)", 30, 200, 70)

activity = st.select_slider(
    "활동량 선택",
    options=["거의 없음", "가벼운 활동", "보통", "적극적 활동", "매우 활동적"],
    value="보통"
)

st.write("")
st.write("---")

# 2. 가전 및 에너지 섹션
st.header("2. 생활 환경 및 가전 선택")
selected_apps = st.multiselect(
    "우리 집에서 사용하는 가전을 모두 선택하세요",
    list(APPLIANCES.keys()),
    default=["냉장고 (24시간)", "기본 전등 및 충전기", "노트북 (일 8시간)"]
)

# 총 전력량 계산
total_kwh = sum([APPLIANCES[app] for app in selected_apps])
st.info(f"선택한 가전 기준 예상 월 전력 사용량: **{total_kwh} kWh**")

cooking_method = st.radio("주요 조리 방식", ["인덕션 (전기)", "가스레인지 (가스)"], horizontal=True)

st.write("")
st.write("---")

# 3. 지출 비교 섹션
st.header("3. 현재 지출 정보")
current_food_spend = st.number_input("현재 한 달 식비 (배달비 포함, 원)", 0, 3000000, 600000, step=10000)

# --- 계산 실행 및 결과 출력 ---
if st.button("💰 생존 식비 계산하기", use_container_width=True):
    bmr, tdee = calculate_bmr_tdee(gender, age, height, weight, activity)
    
    # 식재료비 계산
    monthly_food = (tdee / 1000) * 2200 * 30.5
    
    # 조리비 계산
    if "인덕션" in cooking_method:
        bill_before = calculate_electricity_bill(total_kwh)
        bill_after = calculate_electricity_bill(total_kwh + 91.5) # 인덕션 91.5kWh 추가
        cooking_cost = bill_after - bill_before
    else:
        cooking_cost = 15000
    
    total_survival = monthly_food + cooking_cost
    savings = current_food_spend - total_survival

    # 결과 리포트 디자인
    st.write("")
    st.subheader("📋 생존 분석 결과")
    
    res_col1, res_col2, res_col3 = st.columns(3)
    res_col1.metric("권장 칼로리", f"{int(tdee)} kcal")
    res_col2.metric("생존 식비", f"{int(total_survival):,d} 원")
    res_col3.metric("절감 가능액", f"{int(savings):,d} 원")

    with st.expander("🔍 상세 내역 보기"):
        st.write(f"- **순수 식재료비**: {int(monthly_food):,d}원")
        st.write(f"- **조리 에너지비**: {int(cooking_cost):,d}원")
        st.write(f"- **누진세 영향**: {'높음' if total_kwh > 200 else '낮음'} ({total_kwh}kWh 기준)")
        st.caption("※ 식재료비는 쌀, 냉동육, 계란, 기본 채소 등 대용량 구매를 가정합니다.")

    if savings > 0:
        st.success(f"축하합니다! 직접 조리해 먹으면 한 달에 **{int(savings):,d}원**을 아낄 수 있습니다.")
        st.balloons()
    else:
        st.warning("이미 상당히 효율적인 식생활을 하고 계십니다!")

    # 에너지 절약 팁
    st.write("")
    st.subheader("💡 에너지 절약 팁")
    st.info("""
    - **밥솥**: 보온 모드는 '전기 먹는 하마'입니다. 밥을 한 뒤 바로 냉동 보관하세요.
    - **전자레인지**: 인덕션보다 효율적일 때가 많습니다. 간단한 데우기는 렌지를 활용하세요.
    - **냉장고**: 내용물을 70%만 채워야 냉기 순환이 잘 되어 전기가 절약됩니다.
    """)
else:
    st.write("👆 위 정보를 입력하고 버튼을 눌러주세요.")
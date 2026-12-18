import streamlit as st
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 페이지 기본 설정
st.set_page_config(page_title="의류 사이즈 추천 시스템", layout="wide")

st.title("👕 머신러닝 기반 의류 사이즈 추천 앱")
st.markdown("키, 몸무게, 나이를 입력하면 가장 적합한 의류 사이즈(S, M, L, XL)를 예측해 줍니다.")

# 1. 데이터 로드 및 전처리 함수 (캐싱 적용)
@st.cache_data
def load_data():
    try:
        # 전처리가 완료된 파일 로드 (파일명 확인 완료)
        df = pd.read_csv('final_test_filtered.csv')
        return df
    except FileNotFoundError:
        return None

df_filtered = load_data()

if df_filtered is not None:
    # ---------------------------------------------------------
    # 사이드바: 사용자 데이터 입력 (신체 정보)
    # ---------------------------------------------------------
    st.sidebar.header("💁‍♂️ 내 신체 정보 입력")
    user_height = st.sidebar.slider("키 (cm)", 130.0, 200.0, 165.0, 0.1)
    user_weight = st.sidebar.slider("몸무게 (kg)", 30.0, 130.0, 60.0, 0.1)
    user_age = st.sidebar.slider("나이", 10, 90, 30, 1)

    # ---------------------------------------------------------
    # 메인 화면: 데이터 분석 및 예측
    # ---------------------------------------------------------
    tab1, tab2 = st.tabs(["🎯 사이즈 예측", "📊 데이터 분석 (EDA)"])
    
    with tab1:
        st.subheader("머신러닝 사이즈 예측 결과")
        
        # 데이터 분할
        X = df_filtered[['weight', 'age', 'height']]
        y = df_filtered['size']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 알고리즘 학습 (랜덤 포레스트)
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # 모델 평가
        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        
        # 예측 수행
        user_data = pd.DataFrame({'weight': [user_weight], 'age': [user_age], 'height': [user_height]})
        predicted_size = model.predict(user_data)[0]
        
        st.success(f"회원님에게 가장 적합한 추천 사이즈는 **{predicted_size}** 입니다!")
        st.info(f"💡 현재 AI 모델의 예측 정확도: {acc:.2%}")

    with tab2:
        st.subheader("탐색적 데이터 분석 및 전처리 요약")
        st.write("**사용 중인 필터링된 데이터 크기:**", df_filtered.shape)
        st.write("---")
        st.write("✅ **사이즈별 평균 체형 (S, M, L, XL)**")
        
        # 사이즈별 평균 계산
        summary = df_filtered.groupby('size')[['height', 'weight']].mean().reset_index()
        size_order = ['S', 'M', 'L', 'XL']
        summary['size'] = pd.Categorical(summary['size'], categories=size_order, ordered=True)
        summary = summary.sort_values('size')
        
        # 소수점 첫째 자리까지 서식 지정
        summary['height'] = summary['height'].round(1)
        summary['weight'] = summary['weight'].round(1)
        summary.columns = ['사이즈', '평균 키(cm)', '평균 몸무게(kg)']
        
        st.dataframe(summary, use_container_width=True)
        
else:
    st.error("⚠️ 'final_test_filtered.csv' 파일을 찾을 수 없습니다. GitHub 저장소 메인 화면에 해당 파일을 업로드해 주세요.")

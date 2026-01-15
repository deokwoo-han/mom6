import streamlit as st
import pandas as pd
import datetime
import google.generativeai as genai
from PIL import Image

# --------------------------------------------------------------------------
# [설정 및 초기화]
# --------------------------------------------------------------------------

# 페이지 기본 설정
st.set_page_config(
    page_title="LAMP Master Pro: 전국민 마음투자 표준 상담",
    page_icon="🕯️",
    layout="wide"
)

# 세션 상태 초기화 (기존 데이터 보존 + 새로운 상담 데이터 추가)
if 'history' not in st.session_state:
    st.session_state['history'] = []  # 기존 LAMP 기록
if 'intake_data' not in st.session_state:
    st.session_state['intake_data'] = {}  # 신규: 초기 접수 데이터
if 'safety_plan' not in st.session_state:
    st.session_state['safety_plan'] = {}  # 신규: 안전 계획

# --------------------------------------------------------------------------
# [사이드바] API 키 및 메뉴 설정
# --------------------------------------------------------------------------

with st.sidebar:
    st.title("🕯️ LAMP Master Pro")
    st.caption("기반: 전국민 마음투자 지원사업 심리상담 표준매뉴얼")
    
    # API Key 입력
    api_key = st.text_input("Google Gemini API Key", type="password")
    
    # 모델 선택
    model_name = st.selectbox(
        "AI 모델 선택",
        ["gemini-1.5-flash", "gemini-1.5-pro"],
        index=0
    )
    
    st.markdown("---")
    
    # 메뉴 확장 (표준 매뉴얼의 흐름 반영)
    menu_options = [
        "0. 초기 접수 및 평가 (Intake)",  # [New] 표준 매뉴얼: 접수 면접
        "1. 걱정 이름표 (Labeling)",      # [Existing] LAMP 1단계
        "2. 분석과 처방 (Analysis)",      # [Existing] LAMP 2단계 + [New] 사례 개념화
        "3. 인지 재구조화 (CBT)",         # [New] 표준 매뉴얼: 인지행동치료 심화
        "4. 대화의 기술 (Communication)", # [Existing] LAMP 3단계
        "5. 문제 해결 (Problem Solving)", # [New] 표준 매뉴얼: 대처 방안 모색
        "6. 이완과 멈춤 (SOS)",           # [Existing] LAMP 4단계 + [New] 안전 계획
    ]
    
    choice = st.radio("상담 단계 선택", menu_options)
    
    st.markdown("---")
    st.info("이 앱은 '걱정이 많은 사람을 위한 심리학 수업'과 '전국민 마음투자 지원사업 표준매뉴얼'을 기반으로 제작되었습니다.")

# Gemini 설정 함수
def get_gemini_response(prompt):
    if not api_key:
        return "⚠️ API 키를 먼저 입력해주세요."
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"에러 발생: {str(e)}"

# --------------------------------------------------------------------------
# [메인 콘텐츠]
# --------------------------------------------------------------------------

st.title("🛡️ 통합 심리 케어 시스템")

# ==========================================================================
# [STEP 0] 초기 접수 및 평가 (Intake) - [NEW Feature based on PDF]
# ==========================================================================
if choice == "0. 초기 접수 및 평가 (Intake)":
    st.header("📋 초기 접수 면접 (Intake Interview)")
    st.markdown("""
    > **안내:** 심리상담 표준매뉴얼에 의거하여, 현재 귀하의 전반적인 생활 기능과 호소 문제를 파악합니다.
    이 정보는 보다 정확한 AI 상담을 위해 활용됩니다.
    """)

    with st.form("intake_form"):
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("1. 기본 호소 문제")
            main_complaint = st.text_area("현재 가장 해결하고 싶은 심리적 어려움은 무엇인가요?", height=100)
            duration = st.selectbox("이 문제가 지속된 기간은?", ["1개월 미만", "1~6개월", "6개월~1년", "1년 이상"])
        
        with col2:
            st.subheader("2. 생활 기능 평가")
            sleep_status = st.slider("최근 수면의 질 (0: 매우 나쁨 ~ 10: 매우 좋음)", 0, 10, 5)
            appetite_status = st.slider("최근 식욕 상태 (0: 매우 나쁨 ~ 10: 매우 좋음)", 0, 10, 5)
            support_system = st.text_input("힘들 때 도움을 요청할 수 있는 사람(지지 자원)이 있나요?")

        st.subheader("3. 위험성 평가 (Screening)")
        risk_check = st.checkbox("최근 2주 내에 죽고 싶다는 생각을 구체적으로 한 적이 있나요?")
        
        submitted = st.form_submit_button("접수 정보 저장")
        
        if submitted:
            st.session_state['intake_data'] = {
                "complaint": main_complaint,
                "duration": duration,
                "sleep": sleep_status,
                "support": support_system,
                "risk": risk_check
            }
            st.success("✅ 초기 평가 정보가 저장되었습니다. 다음 단계로 이동하여 상담을 진행하세요.")
            
            if risk_check:
                st.error("⚠️ [긴급] 자살 사고가 보고되었습니다. '6. 이완과 멈춤(SOS)' 탭의 안전 계획을 먼저 수립하시거나, 전문가의 도움을 즉시 받으시기 바랍니다.")

# ==========================================================================
# [STEP 1] 걱정 이름표 (Labeling) - [Existing Logic Preserved]
# ==========================================================================
elif choice == "1. 걱정 이름표 (Labeling)":
    st.header("1단계: 걱정의 실체 파악하기 (Labeling)")
    st.markdown("막연한 불안을 구체적인 언어로 정의하여 뇌의 편도체를 진정시킵니다.")

    with st.form("worry_form"):
        col1, col2 = st.columns(2)
        with col1:
            situation = st.text_area("상황 (Situation): 어떤 일이 있었나요?", placeholder="예: 내일 중요한 발표가 있다.")
            thought = st.text_area("생각 (Thought): 그 상황에서 어떤 생각이 들었나요?", placeholder="예: 실수를 해서 망신을 당할 것이다.")
        with col2:
            emotion = st.text_input("감정 (Emotion): 그때 기분은 어떤가요?", placeholder="예: 불안함, 두려움")
            body = st.text_input("신체 감각 (Body): 몸에서는 어떤 반응이 있나요?", placeholder="예: 심장이 빨리 뛰고 손이 떨림")
        
        # [PDF 반영 추가] 표준 매뉴얼의 '촉발 요인' 분석
        trigger = st.text_input("[심화] 이 걱정을 유발한 구체적인 단서(Triggers)가 있나요?", placeholder="예: 상사의 표정, 특정 장소 등")

        worry_level = st.slider("현재 불안/걱정의 농도 (0~100)", 0, 100, 50)
        
        submit_btn = st.form_submit_button("걱정 객관화하기 (AI 분석)")

    if submit_btn and api_key:
        # 프롬프트 강화: 단순 객관화를 넘어 임상적 관찰자 시점 반영
        prompt = f"""
        당신은 숙련된 심리상담사입니다. 내담자의 다음 기록을 분석해주세요.
        
        [내담자 보고]
        - 상황: {situation}
        - 촉발요인: {trigger}
        - 생각: {thought}
        - 감정: {emotion}
        - 신체반응: {body}
        
        [요청사항]
        1. '제3자의 관찰자 시점'에서 이 상황을 아주 건조하고 객관적인 사실(Fact)만 남겨서 한 문장으로 요약해주세요.
        2. 내담자가 겪고 있는 감정과 신체 반응의 연결고리를 설명하고, 이것이 자연스러운 반응임을 타당화(Validation)해주세요.
        3. 이것이 '실제적인 걱정(해결 가능)'인지 '가상의 걱정(해결 불가능)'인지 분류해주세요.
        """
        
        with st.spinner("AI가 당신의 걱정을 분석하고 있습니다..."):
            result = get_gemini_response(prompt)
            st.markdown("### 🤖 AI 상담사의 객관화 리포트")
            st.write(result)
            
            # 세션에 저장
            record = {
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "situation": situation,
                "thought": thought,
                "level": worry_level,
                "analysis": result
            }
            st.session_state['history'].append(record)

# ==========================================================================
# [STEP 2] 분석과 처방 (Analysis) - [Existing + Case Formulation]
# ==========================================================================
elif choice == "2. 분석과 처방 (Analysis)":
    st.header("2단계: 패턴 분석 및 심층 진단")
    
    if len(st.session_state['history']) > 0:
        # 1. 시각화 (기존 유지)
        st.subheader("📉 불안 농도 변화 그래프")
        df = pd.DataFrame(st.session_state['history'])
        st.line_chart(df.set_index("date")['level'])
        
        # 2. 기록 보기 (기존 유지)
        st.subheader("🗂️ 지난 기록")
        st.dataframe(df[['date', 'situation', 'thought', 'level']])
        
        # 3. [New] AI 사례 개념화 (Case Formulation)
        st.markdown("---")
        st.subheader("🧠 AI 사례 개념화 (Case Formulation)")
        st.caption("표준 상담 매뉴얼에 기반하여 당신의 심리적 패턴을 구조화합니다.")
        
        if st.button("내 걱정 패턴 종합 분석하기"):
            history_text = ""
            for idx, item in enumerate(st.session_state['history'][-5:]): # 최근 5개만
                history_text += f"사례 {idx+1}: {item['situation']} -> {item['thought']} (불안도: {item['level']})\n"
            
            prompt = f"""
            다음은 내담자의 최근 걱정 기록들입니다. 
            '전국민 마음투자 지원사업 심리상담 표준매뉴얼'의 사례 개념화 양식에 따라 분석해주세요.
            
            [기록 데이터]
            {history_text}
            
            [분석 요청]
            1. **핵심 믿음(Core Belief):** 내담자의 생각 저변에 깔려 있는 자신, 타인, 세상에 대한 핵심적인 믿음이 무엇인지 추론하세요.
            2. **인지적 오류(Cognitive Errors):** 주로 범하고 있는 인지적 오류(예: 흑백논리, 재앙화, 독심술 등)를 지적하세요.
            3. **유지 요인:** 이 불안이 사라지지 않고 유지되게 만드는 행동(회피, 안전행동 등)을 분석하세요.
            4. **처방:** 인지행동치료(CBT) 기반의 구체적인 행동 과제를 1가지 제안하세요.
            """
            
            with st.spinner("패턴을 분석 중입니다..."):
                analysis_result = get_gemini_response(prompt)
                st.write(analysis_result)
    else:
        st.info("아직 기록된 걱정이 없습니다. '1단계: 걱정 이름표'에서 기록을 먼저 남겨주세요.")

# ==========================================================================
# [STEP 3] 인지 재구조화 (CBT) - [NEW Feature based on PDF]
# ==========================================================================
elif choice == "3. 인지 재구조화 (CBT)":
    st.header("🧠 인지 재구조화 (Cognitive Restructuring)")
    st.markdown("""
    > **소크라테스식 문답법:** 내 생각을 법정의 증거처럼 검토하여, 편향된 생각을 유연하고 현실적인 생각으로 바꿉니다.
    """)
    
    cbt_thought = st.text_input("가장 괴로운 부정적 생각(자동적 사고) 하나를 적어주세요.", placeholder="예: 나는 이번 프로젝트를 망칠 것이고, 해고당할 것이다.")
    
    if cbt_thought:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("지지는 증거 (Evidence For)")
            evidence_for = st.text_area("그 생각이 사실이라는 객관적 증거는 무엇인가요?", height=150, placeholder="사실(Fact)만 적으세요. 감정이나 추측은 증거가 아닙니다.")
        with col2:
            st.subheader("반대 증거 (Evidence Against)")
            evidence_against = st.text_area("그 생각이 100% 사실은 아니라는 증거는 무엇인가요?", height=150, placeholder="과거의 성공 경험, 다른 가능성, 내가 간과하고 있는 정보 등")
            
        if st.button("대안적 사고 도출하기 (AI 코칭)"):
            prompt = f"""
            [인지 재구조화 훈련]
            내담자의 부정적 사고: "{cbt_thought}"
            
            - 지지 증거: {evidence_for}
            - 반대 증거: {evidence_against}
            
            당신은 유능한 CBT 치료사입니다. 위 증거들을 종합하여 판단할 때, 
            1. 내담자의 생각이 얼마나 현실적인지 평가해주세요.
            2. 한쪽으로 치우치지 않은, '균형 잡힌 대안적 사고(Alternative Thought)'를 문장으로 만들어주세요.
            3. 대안적 사고를 가졌을 때 예상되는 감정의 변화를 서술해주세요.
            """
            with st.spinner("균형 잡힌 생각을 찾는 중..."):
                st.success(get_gemini_response(prompt))

# ==========================================================================
# [STEP 4] 대화의 기술 (Communication) - [Existing Logic Preserved]
# ==========================================================================
elif choice == "4. 대화의 기술 (Communication)":
    st.header("3단계: 관계를 치유하는 대화 (Communication)")
    st.markdown("갈등 상황에서 상처주지 않고 내 마음을 전하는 **나 전달법(I-Message)** 연습입니다.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📝 나의 초안")
        who = st.text_input("대화 상대", placeholder="예: 배우자, 직장 동료")
        conflict_situation = st.text_area("갈등 상황 (Fact)", placeholder="상대가 약속 시간에 30분 늦음")
        my_feeling = st.text_input("나의 감정 (Emotion)", placeholder="무시당하는 것 같아 화가 남")
        want = st.text_input("원하는 것 (Request)", placeholder="늦으면 미리 연락해주길 바람")
        
        draft = f"{who}님, {conflict_situation} 상황에서 저는 {my_feeling}을 느꼈습니다. 앞으로는 {want} 해주셨으면 합니다."
        st.code(draft, language="text")

    with col2:
        st.markdown("### 🤖 AI 코칭 리라이팅")
        style = st.selectbox("변환 스타일", ["단호하지만 정중하게 (DEAR MAN 기법)", "부드럽고 감성적으로", "직장 생활용 (비즈니스 화법)"])
        
        if st.button("세련된 표현으로 바꾸기"):
            prompt = f"""
            다음은 사용자가 작성한 I-Message 초안입니다.
            초안: "{draft}"
            
            요청사항:
            1. 이 내용을 '{style}' 스타일로 다듬어주세요.
            2. 상대방의 방어기제를 낮추면서도 핵심 메시지(요청사항)가 명확히 전달되도록 수정해주세요.
            3. 대화 시 주의할 점(비언어적 요소 등)을 팁으로 알려주세요.
            """
            with st.spinner("AI가 문장을 다듬고 있습니다..."):
                st.write(get_gemini_response(prompt))

# ==========================================================================
# [STEP 5] 문제 해결 (Problem Solving) - [NEW Feature based on PDF]
# ==========================================================================
elif choice == "5. 문제 해결 (Problem Solving)":
    st.header("🧩 문제 해결 요법 (Problem Solving Therapy)")
    st.markdown("막연한 걱정을 구체적인 '해결 과제'로 바꾸어 실행력을 높입니다.")
    
    problem_def = st.text_input("해결하고 싶은 구체적인 문제는 무엇인가요?", placeholder="예: 카드값 연체를 막아야 한다.")
    
    if problem_def:
        st.subheader("💡 브레인스토밍")
        st.caption("가능한 모든 해결책을 비판 없이 나열해보세요.")
        solutions = st.text_area("해결책 목록 (쉼표로 구분)", placeholder="예: 적금 해지, 친구에게 차용, 단기 아르바이트, 카드사 리볼빙 신청")
        
        if st.button("최적의 해결책 분석 (AI)"):
            prompt = f"""
            [문제 해결 훈련]
            문제: {problem_def}
            제안된 해결책들: {solutions}
            
            당신은 문제 해결 코치입니다.
            1. 각 해결책의 장점과 단점(Pros & Cons)을 분석해주세요.
            2. 실행 가능성과 효과성을 고려하여 가장 추천하는 해결책 1순위와 그 이유를 설명해주세요.
            3. 그 해결책을 실행하기 위한 첫 번째 작은 발걸음(First Step)을 제시해주세요.
            """
            with st.spinner("해결책을 분석 중입니다..."):
                st.write(get_gemini_response(prompt))

# ==========================================================================
# [STEP 6] 이완과 멈춤 (SOS) - [Existing + Safety Plan]
# ==========================================================================
elif choice == "6. 이완과 멈춤 (SOS)":
    st.header("4단계: 이완과 멈춤 (SOS & Safety Plan)")
    
    tab1, tab2, tab3 = st.tabs(["🌬️ 호흡과 이완", "🛡️ 안전 계획 (Safety Plan)", "📞 긴급 연락처"])
    
    with tab1:
        st.subheader("4-7-8 호흡법")
        st.markdown("""
        1. **4초** 동안 코로 숨을 깊게 들이마십니다.
        2. **7초** 동안 숨을 참습니다.
        3. **8초** 동안 입으로 '후~' 소리를 내며 천천히 내뱉습니다.
        """)
        st.progress(0.5, text="호흡 리듬에 맞춰보세요 (가이드 바)")
        
        st.markdown("---")
        st.subheader("점진적 근육 이완법")
        st.write("주먹을 꽉 쥐어 5초간 긴장시켰다가, 확 힘을 빼며 이완감을 느껴보세요. 어깨, 목, 다리 순으로 진행합니다.")

    with tab2:
        st.subheader("🛡️ 자살 및 위기 예방 안전 계획")
        st.caption("심리적 위기 상황(죽고 싶거나 자해 충동 등)이 왔을 때 나를 지키기 위한 매뉴얼입니다.")
        
        sp_sign = st.text_input("1. 경고 신호 (내가 위험하다는 내면의 신호)", placeholder="예: 하루 종일 방에서 나오지 않음, 술을 마심")
        sp_coping = st.text_input("2. 혼자 할 수 있는 대처 활동", placeholder="예: 찬물 샤워, 좋아하는 음악 듣기, 산책")
        sp_people = st.text_input("3. 주의를 환기시켜줄 사람", placeholder="예: 친구 A, 가족 B")
        sp_pro = st.text_input("4. 도움을 요청할 전문가/기관", placeholder="예: 주치의 선생님, 상담센터")
        
        if st.button("안전 계획 카드 생성"):
            st.success("✅ 안전 계획이 생성되었습니다. 캡처해서 휴대폰에 저장하세요!")
            st.info(f"""
            **[나의 안전 계획]**
            🚨 경고 신호: {sp_sign}
            🧘 대처 활동: {sp_coping}
            🤝 연락할 사람: {sp_people}
            🏥 전문 도움: {sp_pro}
            
            *나는 나를 지킬 힘이 있습니다.*
            """)

    with tab3:
        st.error("""
        **🆘 긴급 도움 요청**
        
        * **자살예방상담전화:** 109
        * **정신건강상담전화:** 1577-0199
        * **한국생명의전화:** 1588-9191
        * **경찰청:** 112 / **소방청:** 119
        """)
        st.write("당신은 혼자가 아닙니다. 지금 바로 도움을 요청하세요.")
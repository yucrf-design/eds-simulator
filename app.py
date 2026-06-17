import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

# 1. 페이지 설정 (넓은 화면 모드 및 세련된 타이틀 설정)
st.set_page_config(
    layout="wide", 
    page_title="EDS Interaction Volume Simulator",
    page_icon="🔬"
)

# 실제 원자량(A)과 물리적 스펙을 정밀하게 반영한 재료 데이터베이스
materials = {
    "PET (고분자)": {
        "rho": 1.38, 
        "Z": 3.5, 
        "A": 6.1,    # 평균 원자량 (C10H8O4 구성 비율 고려)
        "color": "#2ecc71" # limegreen 계열
    },
    "ZrO2 (세라믹)": {
        "rho": 5.83, 
        "Z": 40.0, 
        "A": 41.07,  # 평균 원자량 (Zr:91.2 + O2:32)/3
        "color": "#e67e22" # orange 계열
    },
    "Fe (금속)": {
        "rho": 7.87, 
        "Z": 26.0, 
        "A": 55.85,  # 철 원자량
        "color": "#3498db" # royalblue 계열
    }
}

def get_simulation_data(voltage, mat_name, num_electrons=150):
    mat = materials[mat_name]
    rho = mat["rho"]
    Z = mat["Z"]
    A = mat["A"]
    
    # Kanaya-Okayama 최대 침투 깊이 (um) 수식 계산
    max_depth = (0.0276 * A * (voltage**1.67)) / ((Z**0.889) * rho)
    
    paths = []
    # 시뮬레이션의 일관성을 위해 시드 고정
    np.random.seed(42)
    
    for _ in range(num_electrons):
        steps = 40
        # 깊이가 깊어질수록 산란이 심해지는 pear-shape(물방울형) 구현
        z = np.linspace(0, max_depth, steps)
        
        # 산란 확산 (원자 번호 Z와 에너지에 비례하여 횡방향 확산 변화)
        spread_factor = (max_depth * 0.35) * (1 + (Z / 40))
        spread = (np.sin(np.pi * z / max_depth)**0.85) * spread_factor
        
        # 누적 랜덤 워크 효과를 모사한 제어된 노이즈 생성
        x = np.cumsum(np.random.normal(0, spread / np.sqrt(steps), steps))
        y = np.cumsum(np.random.normal(0, spread / np.sqrt(steps), steps))
        
        # 끝 단이 부드럽게 수렴하도록 스케일링 보정
        x = x * (spread / (np.max(np.abs(x)) + 1e-9))
        y = y * (spread / (np.max(np.abs(y)) + 1e-9))
        
        paths.append((x, y, z))
    
    return paths, max_depth

# UI 구성
st.title("🔬 EDS Interaction Volume: Comparative Analysis")
st.markdown(
    "본 시뮬레이터는 전자현미경(SEM) 내에서 가속 전압($E_0$), 시료의 밀도($\\rho$), "
    "그리고 원자번호($Z$)가 **전자-시료 상호작용 부피(Interaction Volume)**에 미치는 영향을 "
    "실시간 3D 몬테카를로 모델 기반으로 시뮬레이션하고 비교 분석합니다."
)
st.markdown("---")

# 레이아웃 분할 (3개의 균등한 컬럼 생성)
col1, col2, col3 = st.columns([1, 1, 1])

# 전체 축 범위 고정을 위한 설정 (가장 가벼운 PET의 최대 전압 조건 고려하여 20um로 설정)
MAX_AXIS = 20.0

# --- CONDITION A (첫 번째 컬럼) ---
with col1:
    st.subheader("🔴 Condition A")
    mat_a = st.selectbox("재료 선택 A", list(materials.keys()), index=0, key="mat_select_a")
    vol_a = st.slider("가속 전압 A (kV)", 5, 30, 10, key="vol_slider_a")
    paths_a, depth_a = get_simulation_data(vol_a, mat_a)
    
    fig_a = go.Figure()
    for x, y, z in paths_a:
        fig_a.add_trace(go.Scatter3d(
            x=x, y=y, z=z, mode='lines', 
            line=dict(width=1.5, color=materials[mat_a]["color"]), 
            opacity=0.15
        ))
    
    fig_a.update_layout(
        scene=dict(
            xaxis=dict(range=[-MAX_AXIS/2, MAX_AXIS/2], title="X (μm)"),
            yaxis=dict(range=[-MAX_AXIS/2, MAX_AXIS/2], title="Y (μm)"),
            zaxis=dict(range=[0, MAX_AXIS], title="Depth (μm)", autorange="reversed"),
            aspectmode='cube'
        ),
        margin=dict(l=0, r=0, b=0, t=0), 
        height=500, 
        showlegend=False
    )
    st.plotly_chart(fig_a, use_container_width=True)
    st.metric("최대 침투 깊이 (Condition A)", f"{depth_a:.3f} μm")


# --- CONDITION B (두 번째 컬럼) ---
with col2:
    st.subheader("🔵 Condition B")
    mat_b = st.selectbox("재료 선택 B", list(materials.keys()), index=1, key="mat_select_b") # 기본 ZrO2 선택
    vol_b = st.slider("가속 전압 B (kV)", 5, 30, 20, key="vol_slider_b")
    paths_b, depth_b = get_simulation_data(vol_b, mat_b)
    
    fig_b = go.Figure()
    for x, y, z in paths_b:
        fig_b.add_trace(go.Scatter3d(
            x=x, y=y, z=z, mode='lines', 
            line=dict(width=1.5, color=materials[mat_b]["color"]), 
            opacity=0.15
        ))
    
    fig_b.update_layout(
        scene=dict(
            xaxis=dict(range=[-MAX_AXIS/2, MAX_AXIS/2], title="X (μm)"),
            yaxis=dict(range=[-MAX_AXIS/2, MAX_AXIS/2], title="Y (μm)"),
            zaxis=dict(range=[0, MAX_AXIS], title="Depth (μm)", autorange="reversed"),
            aspectmode='cube'
        ),
        margin=dict(l=0, r=0, b=0, t=0), 
        height=500, 
        showlegend=False
    )
    st.plotly_chart(fig_b, use_container_width=True)
    st.metric("최대 침투 깊이 (Condition B)", f"{depth_b:.3f} μm")


# --- COMPARATIVE ANALYSIS & STATS (세 번째 컬럼) ---
with col3:
    st.subheader("📊 Comparative Summary")
    st.markdown("두 실험 조건의 물리적 매개변수와 분석 영역의 분해능 특징을 비교합니다.")
    
    # 침투 깊이 비율 계산
    if depth_b > 0:
        ratio = depth_a / depth_b
        if ratio > 1:
            comparison_text = f"Condition A의 침투 깊이가 B보다 **{ratio:.1f}배** 더 깊습니다."
        else:
            comparison_text = f"Condition B의 침투 깊이가 A보다 **{1/ratio:.1f}배** 더 깊습니다."
    else:
        comparison_text = ""
        
    st.info(comparison_text)
    
    # 비교를 위한 데이터프레임 시각화
    compare_data = {
        "물성 및 조건": ["선택 재료", "밀도 (g/cm³)", "평균 원자번호 (Z)", "가속전압 (kV)", "예상 침투깊이 (R)"],
        "Condition A": [mat_a, f"{materials[mat_a]['rho']}", f"{materials[mat_a]['Z']}", f"{vol_a} kV", f"{depth_a:.3f} μm"],
        "Condition B": [mat_b, f"{materials[mat_b]['rho']}", f"{materials[mat_b]['Z']}", f"{vol_b} kV", f"{depth_b:.3f} μm"]
    }
    df_compare = pd.DataFrame(compare_data)
    st.table(df_compare.set_index("물성 및 조건"))
    
    # 분석 인사이트 가이드 제공
    st.markdown("##### 💡 EDS 분석을 위한 핵심 가이드")
    if max(depth_a, depth_b) > 10:
        st.warning("⚠️ **주의**: 상호작용 부피가 과도하게 넓어 복합소재나 미세 패턴 분석 시 주변 기판 신호가 섞여 EDS 해상도가 저하될 수 있습니다. 가속전압을 낮추는 것을 권장합니다.")
    else:
        st.success("✅ **적정**: 비교적 좁은 영역 내에 상호작용이 가두어져 나노 구조물 또는 얇은 박막의 원소 분석 성능(공간 해상도)이 극대화됩니다.")

st.markdown("---")

# 학술적 물리 설명 섹션
with st.expander("🎓 Physics Background: Kanaya-Okayama Equation"):
    st.latex(r"R_{KO} = \frac{0.0276 \cdot A \cdot E_0^{1.67}}{Z^{0.89} \cdot \rho} \quad [\mu m]")
    
    st.markdown(
        """
        - **$R_{KO}$ (최대 침투 깊이)**: 빔 전자가 재료 내에서 완전히 정지하기 전까지 도달할 수 있는 최대 반경 범위를 정의합니다.
        - **가속 전압 ($E_0$)**: 전자의 운동 에너지를 결정하며, 침투 깊이는 에너지의 약 $1.67$승에 비례하여 기하급수적으로 증가합니다.
        - **원자 번호 ($Z$)**: 원자 번호가 높을수록 후방산란(Backscattering) 확률이 비약적으로 증가하여, 전자가 깊이 파고들지 못하고 표면에 머무르거나 밖으로 방출됩니다.
        - **밀도 ($\rho$)**: 재료 내부의 원자 집적도에 비례해 충돌 빈도가 늘어나므로 침투 깊이 및 상호작용 부피가 급격하게 수축합니다.
        
        *본 시뮬레이터는 실제 물리 상수를 기반으로 공간 내 3D 확산 궤적을 몬테카를로 방법론에 기초하여 시각적으로 모사한 교육용 도구입니다.*
        """
    )

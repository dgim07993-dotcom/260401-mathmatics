from decimal import Decimal, InvalidOperation

import streamlit as st


st.set_page_config(
    page_title="소수 나눗셈 탐구 교실",
    page_icon="🧮",
    layout="centered",
)


def parse_amount(value: str, label: str) -> Decimal:
    """Validate a non-negative decimal with up to three decimal places."""
    try:
        amount = Decimal(value.strip())
    except InvalidOperation as error:
        raise ValueError(f"{label}에 숫자를 입력해 주세요.") from error

    if not amount.is_finite():
        raise ValueError(f"{label}에는 유한한 숫자를 입력해 주세요.")
    if amount < 0:
        raise ValueError(f"{label}에는 0 이상의 수를 입력해 주세요.")
    if max(0, -amount.as_tuple().exponent) > 3:
        raise ValueError(f"{label}은 소수 셋째 자리까지 입력할 수 있어요.")
    if amount > 1000:
        raise ValueError(f"{label}은 1000 이하로 입력해 주세요.")
    return amount


def format_amount(amount: Decimal) -> str:
    """Format a decimal without unnecessary trailing zeroes."""
    formatted = f"{amount:,.4f}".rstrip("0").rstrip(".")
    return formatted or "0"


def solve_division(dividend: Decimal, divisor: Decimal) -> tuple[int, int, int, Decimal]:
    """Return the common multiplier, whole-number division, and quotient."""
    decimal_places = max(
        0,
        -dividend.as_tuple().exponent,
        -divisor.as_tuple().exponent,
    )
    multiplier = 10**decimal_places
    whole_dividend = int(dividend * multiplier)
    whole_divisor = int(divisor * multiplier)
    quotient = dividend / divisor
    return multiplier, whole_dividend, whole_divisor, quotient


st.title("🧮 소수 나눗셈 탐구 교실")
st.caption("생활 속 상황을 살펴보고, 두 수를 함께 바꾸어 나눗셈의 원리를 찾아봐요.")

st.subheader("1. 문제 이해하기")
situation = st.radio(
    "어떤 상황으로 탐구할까요?",
    ["리본 자르기", "주스 나누기", "직접 문제 만들기"],
    horizontal=True,
)

if situation == "리본 자르기":
    st.info("리본 전체 길이를 같은 길이의 조각으로 자르면 몇 조각이 될까요?")
    dividend_label, divisor_label = "리본 전체 길이", "한 조각의 길이"
    unit, group_name = "m", "조각"
elif situation == "주스 나누기":
    st.info("주스 전체 양을 컵마다 똑같이 따르면 몇 컵을 채울 수 있을까요?")
    dividend_label, divisor_label = "주스 전체 양", "한 컵에 담을 양"
    unit, group_name = "L", "컵"
else:
    st.info("나누어지는 수와 나누는 수를 정해 나만의 문제를 만들어 보세요.")
    dividend_label, divisor_label = "나누어지는 수", "나누는 수"
    unit, group_name = "", "묶음"

st.subheader("2. 문제 입력하기")
left, right = st.columns(2)
with left:
    dividend_text = st.text_input(
        f"{dividend_label} ({unit})" if unit else dividend_label,
        value="3.6",
        help="0 이상, 소수 셋째 자리까지 입력할 수 있어요.",
        key="dividend",
    )
with right:
    divisor_text = st.text_input(
        f"{divisor_label} ({unit})" if unit else divisor_label,
        value="0.4",
        help="나누는 수는 0보다 커야 해요.",
        key="divisor",
    )

guess = st.text_input(
    "3. 결과를 먼저 예상해 보기",
    placeholder="예: 9",
    help="계산하기 전에 몇 조각(컵)이 나올지 예상해 보세요.",
)

try:
    dividend = parse_amount(dividend_text, dividend_label)
    divisor = parse_amount(divisor_text, divisor_label)
    if divisor == 0:
        raise ValueError("나누는 수는 0보다 커야 해요.")
except ValueError as error:
    st.error(str(error))
else:
    multiplier, whole_dividend, whole_divisor, quotient = solve_division(
        dividend, divisor
    )
    whole_groups = int(quotient)
    remainder = dividend - divisor * whole_groups

    st.subheader("4. 그림으로 원리 탐구하기")
    st.markdown(
        f"**{format_amount(dividend)}{unit}** 안에 "
        f"**{format_amount(divisor)}{unit}**가 몇 번 들어가는지 살펴봐요."
    )

    visible_groups = min(whole_groups, 12)
    if visible_groups:
        st.markdown(
            " ".join(["🟦"] * visible_groups)
            + (f"  … (모두 {whole_groups}개)" if whole_groups > 12 else "")
        )
        st.caption(f"파란 네모 하나가 {format_amount(divisor)}{unit}인 한 {group_name}예요.")
    else:
        st.caption("아직 나누는 수만큼 모이지 않았어요. 전체 양과 한 묶음의 크기를 비교해 봐요.")

    if remainder:
        st.caption(f"남는 양: {format_amount(remainder)}{unit}")
    else:
        st.caption("남는 양 없이 딱 나누어져요.")

    st.markdown("#### 두 수에 같은 수를 곱해도 몫은 같아요")
    st.write(
        f"{format_amount(dividend)} ÷ {format_amount(divisor)}"
        f" = ({format_amount(dividend)} × {multiplier})"
        f" ÷ ({format_amount(divisor)} × {multiplier})"
    )
    st.write(f"= {whole_dividend} ÷ {whole_divisor}")
    st.info(
        f"나누어지는 수와 나누는 수에 모두 **{multiplier}**를 곱했어요. "
        "나누는 수가 자연수가 되어 계산하기 쉬워졌고, 두 수를 같은 수만큼 "
        "바꾸었기 때문에 몫은 그대로예요."
    )

    st.subheader("5. 계산 결과 확인하기")
    result_text = format_amount(quotient)
    is_approximate = Decimal(result_text.replace(",", "")) != quotient
    if is_approximate:
        result_text = f"약 {result_text}"
    st.metric("나눗셈의 몫", f"{result_text} {group_name}")
    result_operator = r"\approx" if is_approximate else "="
    st.latex(
        rf"{format_amount(dividend)} \div {format_amount(divisor)}"
        rf" {result_operator} {format_amount(quotient)}"
    )

    if guess.strip():
        st.write(f"내 예상: **{guess.strip()}** → 계산 결과: **{result_text}**")
        st.caption("처음 예상과 비교하고, 왜 그런 결과가 나왔는지 설명해 보세요.")

    st.subheader("6. 새로운 문제에 적용하기")
    mission = st.selectbox(
        "도전 미션을 골라 보세요.",
        ["5.4 ÷ 0.6", "2.4 ÷ 0.3", "4.8 ÷ 1.2"],
    )
    mission_dividend_text, mission_divisor_text = mission.split(" ÷ ")
    mission_dividend = Decimal(mission_dividend_text)
    mission_divisor = Decimal(mission_divisor_text)
    st.write(f"**미션:** {mission}의 몫은 얼마일까요?")
    if st.button("미션 정답과 풀이 보기"):
        mission_multiplier, mission_whole_dividend, mission_whole_divisor, mission_quotient = (
            solve_division(mission_dividend, mission_divisor)
        )
        st.success(f"정답: {format_amount(mission_quotient)}")
        st.write(
            f"{mission_dividend_text} ÷ {mission_divisor_text}"
            f" = {mission_whole_dividend} ÷ {mission_whole_divisor}"
            f" (두 수에 모두 {mission_multiplier}를 곱했어요.)"
        )

st.divider()
st.caption("오늘의 흐름: 문제 이해하기 → 입력하기 → 예상하기 → 원리 탐구하기 → 확인하고 적용하기")

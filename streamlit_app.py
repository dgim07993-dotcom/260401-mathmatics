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


def parse_student_answer(value: str, label: str) -> Decimal:
    """Parse a finite decimal answer entered by a student."""
    try:
        answer = Decimal(value.strip())
    except InvalidOperation as error:
        raise ValueError(f"{label} 답을 숫자로 입력해 주세요.") from error
    if not answer.is_finite():
        raise ValueError(f"{label} 답에는 유한한 숫자를 입력해 주세요.")
    return answer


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

try:
    dividend = parse_amount(dividend_text, dividend_label)
    divisor = parse_amount(divisor_text, divisor_label)
    if divisor == 0:
        raise ValueError("나누는 수는 0보다 커야 해요.")
except ValueError as error:
    st.session_state.pop("division_attempt", None)
    st.error(str(error))
else:
    multiplier, whole_dividend, whole_divisor, quotient = solve_division(
        dividend, divisor
    )
    current_problem = (situation, dividend, divisor)
    previous_attempt = st.session_state.get("division_attempt")
    if previous_attempt and previous_attempt["problem"] != current_problem:
        st.session_state.pop("division_attempt")

    st.subheader("3. 직접 풀어 보기")
    st.markdown(
        f"**{format_amount(dividend)}{unit} ÷ {format_amount(divisor)}{unit}** "
        "을(를) 계산해 보세요. 먼저 어림하고, 소수점을 옮기는 방법을 생각해 봐요."
    )

    with st.form("division_exercise"):
        estimate_text = st.text_input("먼저 어림한 몫", placeholder="예: 9")
        student_multiplier_text = st.text_input(
            "두 수에 각각 곱할 수", placeholder="예: 10"
        )
        student_dividend_text = st.text_input(
            "바뀐 나누어지는 수", placeholder="예: 36"
        )
        student_divisor_text = st.text_input(
            "바뀐 나누는 수", placeholder="예: 4"
        )
        student_quotient_text = st.text_input("계산한 몫", placeholder="예: 9")
        submitted = st.form_submit_button("내 풀이 확인하기")

    if submitted:
        st.session_state.pop("division_attempt", None)
        try:
            student_answers = {
                "estimate": parse_student_answer(estimate_text, "어림한 몫"),
                "multiplier": parse_student_answer(
                    student_multiplier_text, "곱할 수"
                ),
                "dividend": parse_student_answer(
                    student_dividend_text, "바뀐 나누어지는 수"
                ),
                "divisor": parse_student_answer(
                    student_divisor_text, "바뀐 나누는 수"
                ),
                "quotient": parse_student_answer(
                    student_quotient_text, "계산한 몫"
                ),
            }
            if student_answers["multiplier"] <= 0:
                raise ValueError("두 수에 곱할 수는 0보다 커야 해요.")
            st.session_state["division_attempt"] = {
                "problem": current_problem,
                "answers": student_answers,
            }
        except ValueError as error:
            st.error(str(error))

    attempt = st.session_state.get("division_attempt")
    if attempt and attempt["problem"] == current_problem:
        answers = attempt["answers"]
        checks = {
            "곱할 수": answers["multiplier"] == multiplier,
            "바뀐 나누어지는 수": answers["dividend"] == whole_dividend,
            "바뀐 나누는 수": answers["divisor"] == whole_divisor,
            "몫": answers["quotient"] == quotient,
        }

        st.subheader("4. 풀이 확인")
        if all(checks.values()):
            st.success("잘 풀었어요! 두 수를 같은 수만큼 바꾸어 몫을 구했네요.")
        else:
            st.info("입력한 풀이를 정답과 비교해 봐요. 틀린 단계는 다시 살펴보세요.")
        st.write(f"내가 어림한 몫: **{format_amount(answers['estimate'])}**")
        for label, is_correct in checks.items():
            status = "맞았어요" if is_correct else "다시 생각해 봐요"
            st.write(f"{'✅' if is_correct else '🔎'} {label}: {status}")

        st.markdown("#### 풀이와 답")
        st.write(
            f"{format_amount(dividend)} ÷ {format_amount(divisor)}"
            f" = ({format_amount(dividend)} × {multiplier})"
            f" ÷ ({format_amount(divisor)} × {multiplier})"
        )
        st.write(f"= {whole_dividend} ÷ {whole_divisor} = {format_amount(quotient)}")
        st.caption(
            f"두 수에 모두 {multiplier}를 곱해도 몫은 같아요. "
            f"정답은 {format_amount(quotient)} {group_name}입니다."
        )

        st.subheader("5. 그림으로 확인하기")
        st.markdown(
            f"**{format_amount(dividend)}{unit}** 안에 "
            f"**{format_amount(divisor)}{unit}**가 몇 번 들어가는지 확인해요."
        )
        whole_groups = int(quotient)
        visible_groups = min(whole_groups, 12)
        if visible_groups:
            st.markdown(
                " ".join(["🟦"] * visible_groups)
                + (f"  … (모두 {whole_groups}개)" if whole_groups > 12 else "")
            )
        remainder = dividend - divisor * whole_groups
        if remainder:
            st.caption(f"다 채우고 남는 양: {format_amount(remainder)}{unit}")
        else:
            st.caption("남는 양 없이 딱 나누어져요.")

st.divider()
st.caption("오늘의 흐름: 문제 이해하기 → 직접 풀기 → 풀이 확인하기 → 그림으로 살펴보기")

from decimal import Decimal, InvalidOperation

import streamlit as st


st.set_page_config(
    page_title="소수 나눗셈 탐구 교실",
    page_icon="🧮",
    layout="centered",
)

st.session_state.setdefault("game_score", 0)
st.session_state.setdefault("solved_problems", set())
st.session_state.setdefault("partial_score_problems", set())
st.session_state.setdefault("correct_streak", 0)

ANSWER_FIELD_KEYS = (
    "student_estimate",
    "student_multiplier",
    "student_dividend",
    "student_divisor",
    "student_quotient",
)
if st.session_state.pop("clear_student_answers", False):
    for key in ANSWER_FIELD_KEYS:
        st.session_state[key] = ""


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


def show_ribbon_visualization(
    whole_groups: int, remainder: Decimal, divisor: Decimal
) -> None:
    """Draw equal ribbon pieces and any leftover piece."""
    visible_groups = min(whole_groups, 12)
    piece_width = 64
    leftover_width = 0
    if remainder:
        fraction_left = float(remainder / divisor)
        leftover_width = max(4, round(piece_width * fraction_left))
    svg_width = max(1, visible_groups * piece_width + leftover_width)
    pieces = []
    for index in range(visible_groups):
        x = index * piece_width
        pieces.append(
            f'<rect x="{x}" y="8" width="{piece_width}" height="38" '
            f'fill="{ "#ff6b81" if index % 2 == 0 else "#ff8fa3" }" '
            'stroke="#9f1239" stroke-width="2"/>'
        )
    if leftover_width:
        x = visible_groups * piece_width
        pieces.append(
            f'<rect x="{x}" y="8" width="{leftover_width}" height="38" '
            'fill="#ffe4e9" stroke="#9f1239" stroke-width="2" '
            'stroke-dasharray="4 3"/>'
        )
    st.markdown(
        f'<svg viewBox="0 0 {svg_width} 54" role="img" '
        f'aria-label="리본을 같은 길이의 조각으로 나눈 그림" '
        f'style="width:100%;max-width:760px;height:auto">{ "".join(pieces) }</svg>',
        unsafe_allow_html=True,
    )
    if whole_groups > visible_groups:
        st.caption(f"전체 조각은 {whole_groups}개예요. 그림에는 앞의 12개만 표시했어요.")
    if remainder:
        st.caption("분홍색 점선 조각은 한 조각보다 짧게 남은 리본이에요.")
    else:
        st.caption("리본을 같은 길이의 조각으로 잘랐어요.")


def show_juice_visualization(whole_groups: int, remainder: Decimal, divisor: Decimal) -> None:
    """Draw full glasses and a partly filled glass for any leftover juice."""
    visible_groups = min(whole_groups, 10)
    cup_count = visible_groups + (1 if remainder else 0)
    cups = []
    for index in range(cup_count):
        fill_fraction = 1.0 if index < visible_groups else float(remainder / divisor)
        fill_height = round(54 * fill_fraction)
        fill_y = 12 + 54 - fill_height
        clip_id = f"cup-shape-{index}"
        cups.append(
            f'<div style="text-align:center">'
            f'<svg viewBox="0 0 64 82" role="img" '
            f'aria-label="주스 컵 {index + 1}, {round(fill_fraction * 100)}퍼센트 참" '
            f'style="width:52px;height:68px">'
            f'<defs><clipPath id="{clip_id}">'
            '<path d="M8 8h48l-7 58q-17 12-34 0z"/></clipPath></defs>'
            f'<rect x="10" y="{fill_y}" width="44" height="{fill_height}" '
            f'fill="#fbbf24" clip-path="url(#{clip_id})"/>'
            '<path d="M8 8h48l-7 58q-17 12-34 0z" fill="none" '
            'stroke="#2563eb" stroke-width="3"/>'
            '<path d="M20 24h24M19 36h26M18 48h28" stroke="#93c5fd" '
            'stroke-width="1.5" stroke-dasharray="3 3"/>'
            '</svg>'
            f'<div style="font-size:0.8rem">{index + 1}번째</div></div>'
        )
    if cups:
        st.markdown(
            '<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end">'
            f'{"".join(cups)}</div>',
            unsafe_allow_html=True,
        )
    if whole_groups > visible_groups:
        st.caption(f"전체 컵은 {whole_groups}개예요. 그림에는 앞의 10개만 표시했어요.")
    if remainder:
        st.caption("마지막 컵은 남은 주스만큼만 채워져 있어요.")
    else:
        st.caption("모든 컵에 같은 양의 주스가 담겨요.")


st.title("🧮 소수 나눗셈 탐구 교실")
st.caption("생활 속 상황을 살펴보고, 두 수를 함께 바꾸어 나눗셈의 원리를 찾아봐요.")

score = st.session_state["game_score"]
solved_count = len(st.session_state["solved_problems"])
st.subheader("🏆 나의 탐험 현황")
score_col, solved_col, streak_col = st.columns(3)
score_col.metric("점수", f"{score}점")
solved_col.metric("완벽히 푼 문제", f"{solved_count}개")
streak_col.metric("연속 정답", f"{st.session_state['correct_streak']}회")

if score >= 30:
    badge = "🏅 소수 나눗셈 마스터"
elif score >= 10:
    badge = "🥈 소수 탐험가"
else:
    badge = "🌱 첫 탐험 중"
st.write(f"현재 배지: **{badge}**")
st.progress(min(score / 30, 1.0), text="소수 나눗셈 마스터까지 30점!")
if st.button("점수 초기화하고 새 게임 시작", key="reset_game"):
    st.session_state["game_score"] = 0
    st.session_state["solved_problems"] = set()
    st.session_state["partial_score_problems"] = set()
    st.session_state["correct_streak"] = 0
    st.session_state.pop("division_attempt", None)
    st.rerun()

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
    st.info("나누어지는 수와 나누는 수를 정하고, 상황에 맞는 그림으로 확인해 봐요.")
    visualization = st.radio(
        "어떤 그림으로 확인할까요?",
        ["리본 자르기", "주스 나누기"],
        horizontal=True,
        key="custom_visualization",
    )
    if visualization == "리본 자르기":
        dividend_label, divisor_label = "리본 전체 길이", "자를 길이"
        unit, group_name = "m", "조각"
    else:
        dividend_label, divisor_label = "주스 전체 양", "한 컵에 담을 양"
        unit, group_name = "L", "컵"

if situation != "직접 문제 만들기":
    visualization = situation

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
    for key in ANSWER_FIELD_KEYS:
        st.session_state[key] = ""
    st.session_state.pop("answer_problem", None)
    st.error(str(error))
else:
    multiplier, whole_dividend, whole_divisor, quotient = solve_division(
        dividend, divisor
    )
    current_problem = (situation, dividend, divisor)
    problem_id = (situation, str(dividend.normalize()), str(divisor.normalize()))
    if st.session_state.get("answer_problem") != problem_id:
        if st.session_state.get("answer_problem") is not None:
            for key in ANSWER_FIELD_KEYS:
                st.session_state[key] = ""
        st.session_state["answer_problem"] = problem_id
    previous_attempt = st.session_state.get("division_attempt")
    if previous_attempt and previous_attempt["problem"] != current_problem:
        st.session_state.pop("division_attempt")

    st.subheader("3. 직접 풀어 보기")
    st.markdown(
        f"**{format_amount(dividend)}{unit} ÷ {format_amount(divisor)}{unit}** "
        "을(를) 계산해 보세요. 먼저 어림하고, 소수점을 옮기는 방법을 생각해 봐요."
    )

    with st.form("division_exercise"):
        estimate_text = st.text_input(
            "먼저 어림한 몫", placeholder="예: 9", key="student_estimate"
        )
        student_multiplier_text = st.text_input(
            "두 수에 각각 곱할 수", placeholder="예: 10", key="student_multiplier"
        )
        student_dividend_text = st.text_input(
            "바뀐 나누어지는 수", placeholder="예: 36", key="student_dividend"
        )
        student_divisor_text = st.text_input(
            "바뀐 나누는 수", placeholder="예: 4", key="student_divisor"
        )
        student_quotient_text = st.text_input(
            "계산한 몫", placeholder="예: 9", key="student_quotient"
        )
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
            checks = {
                "곱할 수": student_answers["multiplier"] == multiplier,
                "바뀐 나누어지는 수": student_answers["dividend"] == whole_dividend,
                "바뀐 나누는 수": student_answers["divisor"] == whole_divisor,
                "몫": student_answers["quotient"] == quotient,
            }
            solved_problems = st.session_state["solved_problems"]
            partial_score_problems = st.session_state["partial_score_problems"]
            reward_message = ""
            if all(checks.values()):
                if problem_id in solved_problems:
                    reward_message = "이 문제는 이미 완벽히 풀었어요. 다른 문제에 도전해 보세요!"
                else:
                    points = 1 if problem_id in partial_score_problems else 2
                    st.session_state["game_score"] += points
                    st.session_state["solved_problems"] = solved_problems | {problem_id}
                    st.session_state["partial_score_problems"] = (
                        partial_score_problems - {problem_id}
                    )
                    st.session_state["correct_streak"] += 1
                    reward_message = f"모든 과정을 맞혔어요! {points}점을 얻었습니다. 🎉"
            elif checks["몫"]:
                if problem_id not in solved_problems and problem_id not in partial_score_problems:
                    st.session_state["game_score"] += 1
                    st.session_state["partial_score_problems"] = (
                        partial_score_problems | {problem_id}
                    )
                    reward_message = "몫을 맞혔어요! 부분 점수 1점을 얻었습니다. 풀이 과정도 확인해 보세요."
                else:
                    reward_message = "몫은 맞았어요. 풀이 과정을 다시 살펴보세요!"
                if problem_id not in solved_problems:
                    st.session_state["correct_streak"] = 0
            else:
                reward_message = "아직 정답이 아니에요. 힌트를 보고 다시 도전해 보세요!"
                if problem_id not in solved_problems:
                    st.session_state["correct_streak"] = 0
            st.session_state["division_attempt"] = {
                "problem": current_problem,
                "answers": student_answers,
                "checks": checks,
                "reward": reward_message,
            }
            if all(checks.values()):
                st.session_state["clear_student_answers"] = True
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    attempt = st.session_state.get("division_attempt")
    if attempt and attempt["problem"] == current_problem:
        answers = attempt["answers"]
        checks = attempt["checks"]

        st.subheader("4. 풀이 확인")
        if all(checks.values()):
            st.success("잘 풀었어요! 두 수를 같은 수만큼 바꾸어 몫을 구했네요.")
        else:
            if checks["몫"]:
                st.info("몫은 맞았어요. 계산 과정을 다시 살펴보세요!")
            st.warning("다시 생각해 보세요! 답을 고쳐서 다시 제출할 수 있어요.")
        st.write(f"🎮 {attempt['reward']}")
        for label, is_correct in checks.items():
            status = "맞았어요" if is_correct else "다시 생각해 봐요"
            st.write(f"{'✅' if is_correct else '🔎'} {label}: {status}")

        if all(checks.values()):
            st.write(f"내가 어림한 몫: **{format_amount(answers['estimate'])}**")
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
            whole_groups = int(quotient)
            remainder = dividend - divisor * whole_groups
            if visualization == "리본 자르기":
                st.markdown(
                    f"**{format_amount(dividend)}m** 리본을 "
                    f"**{format_amount(divisor)}m**씩 잘라 봐요."
                )
                show_ribbon_visualization(whole_groups, remainder, divisor)
            else:
                st.markdown(
                    f"**{format_amount(dividend)}L**의 주스를 "
                    f"**{format_amount(divisor)}L**씩 컵에 따라 봐요."
                )
                show_juice_visualization(whole_groups, remainder, divisor)

st.divider()
st.caption("오늘의 흐름: 문제 이해하기 → 직접 풀기 → 풀이 확인하기 → 그림으로 살펴보기")

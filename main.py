import streamlit as st

GRID_SIZE = 5

st.set_page_config(page_title="5x5 순환 4목", page_icon="🎮", layout="centered")

# 버튼을 정사각형에 가깝게 크게 보이도록 스타일 조정
st.markdown(
    """
    <style>
    div[data-testid="stButton"] button {
        height: 68px;
        font-size: 22px;
        font-weight: 700;
        border-radius: 12px;
        padding: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_game():
    st.session_state.board = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    st.session_state.positions = {1: {}, 2: {}}
    st.session_state.placed_count = {1: 0, 2: 0}
    st.session_state.next_stone = {1: 1, 2: 1}
    st.session_state.current_player = 1  # 1: 흑, 2: 백
    st.session_state.winner = None
    st.session_state.winning_cells = set()


def check_win(board, player):
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            for dr, dc in directions:
                cells = []
                for k in range(4):
                    nr, nc = r + k * dr, c + k * dc
                    if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                        cell = board[nr][nc]
                        if cell is not None and cell[0] == player:
                            cells.append((nr, nc))
                        else:
                            break
                    else:
                        break
                if len(cells) == 4:
                    return set(cells)
    return set()


def handle_click(row, col):
    if st.session_state.winner is not None:
        return
    if st.session_state.board[row][col] is not None:
        return

    player = st.session_state.current_player
    num = st.session_state.next_stone[player]

    if st.session_state.placed_count[player] < 5:
        # 1단계: 새 돌 배치
        st.session_state.board[row][col] = (player, num)
        st.session_state.positions[player][num] = (row, col)
        st.session_state.placed_count[player] += 1
    else:
        # 2단계: 기존 돌을 순서대로 이동
        old_r, old_c = st.session_state.positions[player][num]
        st.session_state.board[old_r][old_c] = None
        st.session_state.board[row][col] = (player, num)
        st.session_state.positions[player][num] = (row, col)

    # 다음 돌 번호 순환 (1 -> 2 -> 3 -> 4 -> 5 -> 1)
    st.session_state.next_stone[player] = (num % 5) + 1

    # 승리 판정
    win_cells = check_win(st.session_state.board, player)
    if win_cells:
        st.session_state.winner = player
        st.session_state.winning_cells = win_cells
    else:
        st.session_state.current_player = 2 if player == 1 else 1


if "board" not in st.session_state:
    init_game()

st.title("🎮 5×5 순환 4목")

# 상단 상태 안내
if st.session_state.winner is not None:
    winner_name = "플레이어 1 (⚫ 흑)" if st.session_state.winner == 1 else "플레이어 2 (⚪ 백)"
    st.success(f"🏆 **{winner_name} 승리!**")
else:
    p = st.session_state.current_player
    p_name = "플레이어 1 (⚫ 흑)" if p == 1 else "플레이어 2 (⚪ 백)"
    num = st.session_state.next_stone[p]
    if st.session_state.placed_count[p] < 5:
        st.info(f"**{p_name}** 차례 — **{num}번 돌**을 빈 칸에 놓으세요.")
    else:
        st.warning(f"**{p_name}** 차례 — **강조된 {num}번 돌**을 빈 칸으로 옮기세요.")

# 이번에 옮겨야 할 돌 위치 계산
move_target = None
if st.session_state.winner is None:
    p = st.session_state.current_player
    if st.session_state.placed_count[p] == 5:
        move_target = st.session_state.positions[p][st.session_state.next_stone[p]]

# 5x5 게임판 렌더링
for r in range(GRID_SIZE):
    cols = st.columns(GRID_SIZE)
    for c in range(GRID_SIZE):
        cell = st.session_state.board[r][c]
        btn_type = "secondary"

        if cell is None:
            label = " "
        else:
            player, num = cell
            stone_icon = "⚫" if player == 1 else "⚪"
            if (r, c) in st.session_state.winning_cells:
                label = f"🏆{num}"
                btn_type = "primary"
            elif move_target == (r, c):
                label = f"🔄{stone_icon}{num}"
                btn_type = "primary"
            else:
                label = f"{stone_icon}{num}"

        disabled = (cell is not None) or (st.session_state.winner is not None)
        cols[c].button(
            label,
            key=f"cell_{r}_{c}",
            type=btn_type,
            disabled=disabled,
            use_container_width=True,
            on_click=handle_click,
            args=(r, c),
        )

st.divider()

if st.button("🔄 다시 시작", use_container_width=True):
    init_game()
    st.rerun()

with st.expander("게임 규칙 보기"):
    st.markdown(
        """
        - 두 플레이어가 번갈아 **1번부터 5번 돌**을 빈 칸에 놓습니다.
        - 5개를 모두 놓은 뒤에는 **1 → 2 → 3 → 4 → 5 → 1** 순서로 기존 돌을 빈 칸으로 옮깁니다. (이번에 옮길 돌은 `🔄`로 강조됩니다.)
        - 가로, 세로, 대각선으로 **자기 돌 4개를 연속**으로 만들면 승리합니다!
        """
    )

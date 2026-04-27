import streamlit as st
import yfinance as yf

st.set_page_config(page_title="The 5-Minute Finance Fix", layout="wide")

st.title("💡 The 5-Minute Finance Fix")
st.write("Answer a few questions → Get a personalized AI financial plan")

# ---------------- SESSION ----------------
if "step" not in st.session_state:
    st.session_state.step = 0
if "answers" not in st.session_state:
    st.session_state.answers = []
if "portfolio" not in st.session_state:
    st.session_state.portfolio = []
if "selected_value" not in st.session_state:
    st.session_state.selected_value = None

# ---------------- QUESTIONS ----------------
questions = [
    "What is your age?",
    "What type of account are you using? (Roth IRA, Brokerage, 401k)",
    "What is your annual income ($)?",
    "How much cash do you have ready to invest ($)?",
    "Investment timeline",
    "Risk tolerance",
    "Emotional reaction to market drops",
    "How actively you want to manage investments",
    "Focus: short-term vs long-term wealth",
    "Investment experience"
]

scales = [
    "",
    "",
    "",
    "",
    "1 = very short-term (trading) | 10 = 30+ year investing horizon",
    "1 = avoid all risk | 10 = comfortable with high volatility",
    "1 = panic sell | 10 = buy more during crashes",
    "1 = passive (set & forget ETFs) | 10 = active trading",
    "1 = short-term gains | 10 = long-term wealth building",
    "1 = beginner | 10 = very experienced"
]

# ---------------- QUESTION FLOW ----------------
if st.session_state.step < len(questions):

    q = questions[st.session_state.step]
    st.header(f"Question {st.session_state.step + 1} of {len(questions)}")

    answer = None

    if st.session_state.step == 0:
        answer = st.number_input(q, min_value=0, step=1)

    elif st.session_state.step in [2, 3]:
        answer = st.number_input(q, min_value=0.0)

    elif st.session_state.step == 1:
        answer = st.text_input(q)

    else:
        st.write(q)
        st.caption(scales[st.session_state.step])

        cols = st.columns(10)
        for i in range(10):
            if cols[i].button(str(i+1)):
                st.session_state.selected_value = i+1

        if st.session_state.selected_value:
            st.write(f"Selected: {st.session_state.selected_value}")
            answer = st.session_state.selected_value

    if st.button("Next"):
        if answer is not None and answer != "":
            st.session_state.answers.append(answer)
            st.session_state.step += 1
            st.session_state.selected_value = None
            st.rerun()

# ---------------- PORTFOLIO ----------------
else:
    st.success("Questionnaire Complete")

    st.header("📊 Enter Your Portfolio")

    ticker = st.text_input("Ticker (ex: AAPL)")
    qty = st.number_input("Shares", min_value=1, step=1)

    if st.button("Add Stock"):
        if ticker.strip():
            st.session_state.portfolio.append((ticker.upper(), qty))

    st.write("### Your Holdings")

    if st.session_state.portfolio:
        for t, q in st.session_state.portfolio:
            st.write(f"{t} — {q} shares")
    else:
        st.write("No holdings yet")

    # ---------------- ANALYSIS ----------------
    if st.button("Generate Plan"):

        a = st.session_state.answers

        age = int(a[0])
        account = a[1]
        income = float(a[2])
        cash = float(a[3])
        timeline = a[4]
        risk = a[5]

        st.header("📋 Profile Summary")
        st.write(f"Age: {age}")
        st.write(f"Account: {account}")
        st.write(f"Income: ${income:,.0f}")
        st.write(f"Cash: ${cash:,.0f}")

        # ---------------- PORTFOLIO ANALYSIS (FIXED) ----------------
        st.header("📈 Portfolio Breakdown")

        total_value = 0
        values = {}

        for t, q in st.session_state.portfolio:
            try:
                ticker_obj = yf.Ticker(t)
                data = ticker_obj.history(period="5d")

                if not data.empty:
                    price = data["Close"].dropna().iloc[-1]
                else:
                    price = ticker_obj.info.get("regularMarketPrice", None)

                if price:
                    val = price * q
                    values[t] = val
                    total_value += val
                else:
                    st.warning(f"Could not retrieve price for {t}")

            except:
                st.warning(f"Error loading {t}")

        if total_value > 0:
            for t, v in values.items():
                pct = (v / total_value) * 100
                st.write(f"{t}: ${v:,.0f} ({pct:.1f}%)")

        # ---------------- SMART INSIGHTS ----------------
        st.header("🧠 AI Insights")

        if values:
            biggest = max(values, key=values.get)
            pct = values[biggest] / total_value * 100

            if pct > 50:
                st.warning(f"Overconcentrated in {biggest} ({pct:.1f}%)")
            else:
                st.success("Decent diversification")

        if len(values) < 3:
            st.warning("You may be under-diversified (consider more assets)")

        # ---------------- SCORE ----------------
        st.header("🏆 Portfolio Score")

        current_score = (risk * 5 + timeline * 5) / 2
        potential_score = min(current_score + 20, 100)

        def grade(x):
            if x > 85: return "A"
            elif x > 70: return "B"
            elif x > 55: return "C"
            elif x > 40: return "D"
            else: return "F"

        st.write(f"Current Score: {current_score:.0f}/100 ({grade(current_score)})")
        st.write(f"Potential Score: {potential_score:.0f}/100 ({grade(potential_score)})")

        st.write("""
Your current score reflects your investment mindset and portfolio structure.

Improving your score involves:
• Increasing diversification  
• Aligning with long-term investing  
• Managing risk more effectively  

Following the recommended plan would significantly improve your financial trajectory.
""")

        # ---------------- PLAN ----------------
        st.header("💰 Recommended Plan")

        st.write("Suggested allocation of your cash:")

        st.write(f"VOO: ${cash*0.5:,.0f}")
        st.write(f"QQQ: ${cash*0.3:,.0f}")
        st.write(f"Bonds: ${cash*0.2:,.0f}")

        # ---------------- FUTURE ----------------
        st.header("🔮 Future Projection")

        future20 = cash * (1.08 ** 20)
        future45 = cash * (1.08 ** 45)

        st.write(f"20 Years: ${future20:,.0f}")
        st.write(f"45 Years: ${future45:,.0f}")
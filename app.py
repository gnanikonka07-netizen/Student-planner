
import streamlit as st
from datetime import date, time
import uuid

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Student Planner",
    page_icon="📚",
    layout="wide"
)

# ----------------------------------
# INITIALIZE STORAGE
# ----------------------------------

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "timetable" not in st.session_state:
    st.session_state.timetable = []

if "profile" not in st.session_state:
    st.session_state.profile = {
        "name": "",
        "college": "",
        "course": "",
        "semester": "",
        "email": ""
    }

if "background_color" not in st.session_state:
    st.session_state.background_color = "#111827"

if "accent_color" not in st.session_state:
    st.session_state.accent_color = "#8B5CF6"

# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.markdown("""
<div class="sidebar-brand">
    <div class="brand-icon">SP</div>
    <div>
        <h2>StudySpace</h2>
        <p>Your personal planner</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

page = st.sidebar.radio(
    "YOUR WORKSPACE",
    ["Dashboard", "Tasks", "Timetable", "Profile"]
)

st.sidebar.divider()

with st.sidebar.expander("⚙️ Customize Theme"):

    st.session_state.background_color = st.color_picker(
        "Background Colour",
        st.session_state.background_color
    )

    st.session_state.accent_color = st.color_picker(
        "Accent Colour",
        st.session_state.accent_color
    )

st.sidebar.caption("Made for your productivity ✨")

# ----------------------------------
# MODERN DARK THEME
# ----------------------------------

st.markdown(
    f"""
    <style>

    /* Main background */

    .stApp {{
        background: linear-gradient(
            135deg,
            {st.session_state.background_color},
            #151526,
            #101827
        );
        color: #f1f1f7;
    }}

    /* Sidebar */

    [data-testid="stSidebar"] {{
        background: #111321;
        border-right: 1px solid #292b40;
    }}

    .sidebar-brand {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 15px 5px;
    }}

    .brand-icon {{
        background: {st.session_state.accent_color};
        color: white;
        padding: 13px;
        border-radius: 13px;
        font-weight: bold;
        font-size: 18px;
    }}

    .sidebar-brand h2 {{
        font-size: 21px;
        margin: 0;
        color: white;
    }}

    .sidebar-brand p {{
        font-size: 12px;
        color: #999bb5;
        margin: 3px 0 0 0;
    }}

    /* Headings */

    h1, h2, h3 {{
        color: #f5f3ff !important;
        font-weight: 700 !important;
    }}

    /* Welcome card */

    .welcome-card {{
        background: linear-gradient(
            120deg,
            #252044,
            #30265c
        );
        padding: 32px;
        border-radius: 20px;
        border: 1px solid #514080;
        margin-bottom: 25px;
        animation: fadeIn 0.7s ease;
    }}

    .welcome-card h1 {{
        color: white !important;
        font-size: 32px;
        margin-bottom: 8px;
    }}

    .welcome-card p {{
        color: #c4b5fd;
        margin-bottom: 0;
    }}

    .welcome-small {{
        font-size: 12px;
        letter-spacing: 2px;
        font-weight: bold;
    }}

    /* Metric cards */

    [data-testid="stMetric"] {{
        background: #1b1d30;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #30324a;
        transition: transform 0.25s ease,
                    border-color 0.25s ease;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-5px);
        border-color: {st.session_state.accent_color};
    }}

    [data-testid="stMetricValue"] {{
        color: white;
    }}

    [data-testid="stMetricLabel"] {{
        color: #b8b8d0;
    }}

    /* Buttons */

    .stButton > button,
    .stFormSubmitButton > button {{
        background: {st.session_state.accent_color};
        color: white;
        border: none;
        border-radius: 10px;
        padding: 8px 18px;
        transition: all 0.25s ease;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        transform: translateY(-2px);
        filter: brightness(1.15);
        box-shadow: 0 5px 15px #00000040;
    }}

    /* Input fields */

    .stTextInput input,
    .stTextArea textarea,
    .stDateInput input,
    .stTimeInput input {{
        background: #202237;
        color: white;
        border-radius: 10px;
    }}

    /* Progress bar */

    .stProgress > div > div > div {{
        background-color: {st.session_state.accent_color};
    }}

    /* Containers */

    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: #191b2d;
        border-color: #30324a;
        border-radius: 15px;
    }}

    /* Dividers */

    hr {{
        border-color: #30324a;
    }}

    /* Smooth entrance */

    .block-container {{
        animation: fadeIn 0.5s ease-in-out;
        padding-top: 2rem;
    }}

    @keyframes fadeIn {{
        from {{
            opacity: 0;
            transform: translateY(10px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# ----------------------------------
# TASK STATISTICS
# ----------------------------------

total = len(st.session_state.tasks)

completed = sum(
    1 for task in st.session_state.tasks
    if task["completed"]
)

pending = total - completed

# ----------------------------------
# DASHBOARD
# ----------------------------------

if page == "Dashboard":

    st.markdown("""
    <div class="welcome-card">
        <p class="welcome-small">YOUR PERSONAL WORKSPACE</p>
        <h1>Welcome back! 👋</h1>
        <p>Let's make today productive.</p>
    </div>
    """, unsafe_allow_html=True)

    st.caption(date.today().strftime("%A, %d %B %Y"))

    st.write("")

    # Statistics

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("📚 Total Tasks", total)

    with col2:
        st.metric("✅ Completed", completed)

    with col3:
        st.metric("⏳ Pending", pending)

    st.write("")

    # Progress

    with st.container(border=True):

        st.subheader("Your Progress")

        progress = completed / total if total > 0 else 0

        st.progress(progress)

        st.caption(
            f"{completed} of {total} tasks completed"
        )

    st.write("")

    # Dashboard widgets

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            st.subheader("🎯 Productivity")
            st.metric("Tasks remaining", pending)
            st.caption("Keep working towards your goals!")

    with right:
        with st.container(border=True):
            st.subheader("🌟 Daily Motivation")
            st.write(
                "Small steps every day lead to big achievements."
            )
            st.caption("Stay consistent. You've got this!")

# ----------------------------------
# TASK MANAGER
# ----------------------------------

elif page == "Tasks":

    st.title("✅ My Tasks")
    st.caption("Organize your work and track your progress.")

    with st.container(border=True):

        st.subheader("➕ Add a New Task")

        with st.form("task_form"):

            task_name = st.text_input(
                "Task Name",
                placeholder="Example: Complete Python assignment"
            )

            deadline = st.date_input(
                "Deadline",
                value=date.today()
            )

            submitted = st.form_submit_button("Add Task")

            if submitted:

                if task_name.strip():

                    st.session_state.tasks.append({
                        "id": str(uuid.uuid4()),
                        "name": task_name.strip(),
                        "deadline": deadline,
                        "completed": False
                    })

                    st.success("Task added successfully!")
                    st.rerun()

                else:
                    st.warning("Please enter a task name.")

    st.write("")

    st.subheader("Your Task List")

    if not st.session_state.tasks:

        st.info("No tasks yet. Add your first task above!")

    else:

        for task in st.session_state.tasks:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    checked = st.checkbox(
                        task["name"],
                        value=task["completed"],
                        key=task["id"]
                    )

                    task["completed"] = checked

                    if checked:
                        st.caption("Completed")
                    else:
                        st.caption(
                            f"Due: {task['deadline']}"
                        )

                with col2:

                    if st.button(
                        "🗑️ Delete",
                        key="delete_" + task["id"]
                    ):

                        st.session_state.tasks = [
                            item for item in st.session_state.tasks
                            if item["id"] != task["id"]
                        ]

                        st.rerun()

# ----------------------------------
# TIMETABLE
# ----------------------------------

elif page == "Timetable":

    st.title("📅 My Timetable")
    st.caption("Plan your weekly classes.")

    with st.container(border=True):

        st.subheader("➕ Add a New Class")

        with st.form("timetable_form"):

            subject = st.text_input(
                "Subject Name",
                placeholder="Example: Python"
            )

            day = st.selectbox(
                "Select Day",
                [
                    "Monday", "Tuesday", "Wednesday",
                    "Thursday", "Friday", "Saturday", "Sunday"
                ]
            )

            col1, col2 = st.columns(2)

            with col1:
                start_time = st.time_input(
                    "Start Time",
                    value=time(9, 0)
                )

            with col2:
                end_time = st.time_input(
                    "End Time",
                    value=time(10, 0)
                )

            submitted = st.form_submit_button("Add to Timetable")

            if submitted:

                if not subject.strip():
                    st.warning("Please enter a subject name.")

                elif end_time <= start_time:
                    st.warning("End time must be after start time.")

                else:

                    st.session_state.timetable.append({
                        "id": str(uuid.uuid4()),
                        "subject": subject.strip(),
                        "day": day,
                        "start": start_time,
                        "end": end_time
                    })

                    st.success("Class added successfully!")
                    st.rerun()

    st.write("")

    st.subheader("📚 Your Weekly Classes")

    days = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    if not st.session_state.timetable:

        st.info("No classes added yet!")

    else:

        for current_day in days:

            day_classes = [
                item for item in st.session_state.timetable
                if item["day"] == current_day
            ]

            day_classes.sort(key=lambda item: item["start"])

            if day_classes:

                st.markdown(f"### 📅 {current_day}")

                for class_item in day_classes:

                    with st.container(border=True):

                        col1, col2 = st.columns([4, 1])

                        with col1:

                            st.write(
                                f"📖 **{class_item['subject']}**"
                            )

                            st.caption(
                                f"{class_item['start'].strftime('%I:%M %p')} - "
                                f"{class_item['end'].strftime('%I:%M %p')}"
                            )

                        with col2:

                            if st.button(
                                "🗑️ Delete",
                                key="delete_class_" + class_item["id"]
                            ):

                                st.session_state.timetable = [
                                    item for item in st.session_state.timetable
                                    if item["id"] != class_item["id"]
                                ]

                                st.rerun()

# ----------------------------------
# PROFILE
# ----------------------------------

elif page == "Profile":

    st.title("👤 My Profile")
    st.caption("Your personal student information.")

    with st.container(border=True):

        st.subheader("Student Information")

        with st.form("profile_form"):

            name = st.text_input(
                "Your Name",
                value=st.session_state.profile["name"]
            )

            college = st.text_input(
                "College Name",
                value=st.session_state.profile["college"]
            )

            course = st.text_input(
                "Course",
                value=st.session_state.profile["course"]
            )

            semester = st.text_input(
                "Semester",
                value=st.session_state.profile["semester"]
            )

            email = st.text_input(
                "Email",
                value=st.session_state.profile["email"]
            )

            submitted = st.form_submit_button("Save Profile")

            if submitted:

                st.session_state.profile = {
                    "name": name,
                    "college": college,
                    "course": course,
                    "semester": semester,
                    "email": email
                }

                st.success("Profile saved successfully!")
                st.rerun()

    if st.session_state.profile["name"]:

        st.write("")

        with st.container(border=True):

            st.subheader("Your Profile Preview")

            st.markdown(
                f"### Hello, {st.session_state.profile['name']}! 👋"
            )

            st.write(
                f"**College:** {st.session_state.profile['college']}"
            )

            st.write(
                f"**Course:** {st.session_state.profile['course']}"
            )

            st.write(
                f"**Semester:** {st.session_state.profile['semester']}"
            )

            st.write(
                f"**Email:** {st.session_state.profile['email']}"
            )

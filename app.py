import streamlit as st
from html import escape
from datetime import date, time
from supabase import create_client, Client

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------
st.set_page_config(page_title="Student Planner", page_icon="📚", layout="wide")

# ----------------------------------
# SUPABASE CONNECTION
# ----------------------------------
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

if "supabase" not in st.session_state:
    try:
        st.session_state.supabase = get_supabase()
    except Exception:
        st.error(
            "Supabase connection settings were not found. Add SUPABASE_URL and "
            "SUPABASE_KEY in Streamlit Community Cloud → App settings → Secrets."
        )
        st.stop()

supabase: Client = st.session_state.supabase

# ----------------------------------
# AUTHENTICATION
# ----------------------------------
if "user" not in st.session_state:
    st.session_state.user = None

def show_auth_screen():
    st.markdown(
        """
        <style>
        .stApp {background: linear-gradient(135deg, #111827, #151526, #101827);}
        .auth-card {max-width: 560px; margin: 35px auto 0 auto; padding: 28px;
                    background: #191b2d; border: 1px solid #30324a; border-radius: 20px;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
    st.title("📚 Student Planner")
    st.caption("Your personal space to plan, learn and stay organised.")
    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        with st.form("login_form"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_clicked = st.form_submit_button("Login", use_container_width=True)
        if login_clicked:
            if not login_email.strip() or not login_password:
                st.warning("Enter your email and password.")
            else:
                try:
                    response = supabase.auth.sign_in_with_password(
                        {"email": login_email.strip(), "password": login_password}
                    )
                    st.session_state.user = response.user
                    st.session_state.access_token = response.session.access_token
                    st.success("Login successful!")
                    st.rerun()
                except Exception:
                    st.error("Login failed. Check your email and password. If you just signed up, verify your email first.")

    with signup_tab:
        with st.form("signup_form"):
            signup_name = st.text_input("Your name", key="signup_name")
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input("Create password", type="password", key="signup_password")
            signup_confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
            signup_clicked = st.form_submit_button("Create account", use_container_width=True)
        if signup_clicked:
            if not signup_name.strip() or not signup_email.strip() or not signup_password:
                st.warning("Please complete all fields.")
            elif signup_password != signup_confirm:
                st.warning("The passwords do not match.")
            elif len(signup_password) < 8:
                st.warning("Use a password with at least 8 characters.")
            else:
                try:
                    result = supabase.auth.sign_up(
                        {"email": signup_email.strip(), "password": signup_password,
                         "options": {"data": {"name": signup_name.strip()}}}
                    )
                    if result.session:
                        st.session_state.user = result.user
                        st.session_state.access_token = result.session.access_token
                        st.success("Your account has been created!")
                        st.rerun()
                    else:
                        st.success("Account created! Check your email and click the verification link. Then return here and log in.")
                except Exception:
                    st.error("Sign up failed. The email may already be registered, or the password may not meet the requirements.")

    st.markdown("</div>", unsafe_allow_html=True)

if st.session_state.user is None:
    show_auth_screen()
    st.stop()

# Restore the authenticated user's access token for database requests.
try:
    supabase.postgrest.auth(st.session_state.access_token)
except Exception:
    pass

user_id = st.session_state.user.id
user_email = st.session_state.user.email or ""

# ----------------------------------
# DATA HELPERS
# ----------------------------------
def load_user_data():
    profile_result = supabase.table("profiles").select("*").eq("id", user_id).maybe_single().execute()
    profile = profile_result.data or {
        "id": user_id, "name": "", "college": "", "course": "", "semester": "", "email": user_email
    }
    tasks_result = supabase.table("tasks").select("*").eq("user_id", user_id).order("created_at").execute()
    timetable_result = supabase.table("timetable").select("*").eq("user_id", user_id).order("day").execute()

    tasks = []
    for item in (tasks_result.data or []):
        tasks.append({
            "id": item["id"],
            "name": item["title"],
            "deadline": date.fromisoformat(item["deadline"]) if item.get("deadline") else None,
            "completed": bool(item.get("completed", False)),
        })

    classes = []
    for item in (timetable_result.data or []):
        classes.append({
            "id": item["id"],
            "subject": item["subject"],
            "day": item["day"],
            "start": time.fromisoformat(item["start_time"]),
            "end": time.fromisoformat(item["end_time"]),
        })
    return profile, tasks, classes

if "data_loaded" not in st.session_state or st.session_state.get("loaded_user_id") != user_id:
    try:
        profile, tasks, classes = load_user_data()
        st.session_state.profile = profile
        st.session_state.tasks = tasks
        st.session_state.timetable = classes
        st.session_state.data_loaded = True
        st.session_state.loaded_user_id = user_id
    except Exception as error:
        st.error("Couldn't load your student data from Supabase.")
        st.caption("Check that the tables and Row Level Security policies were created successfully.")
        st.code(str(error))
        st.stop()

# ----------------------------------
# INITIALIZE THEME
# ----------------------------------
if "background_color" not in st.session_state:
    st.session_state.background_color = "#111827"
if "accent_color" not in st.session_state:
    st.session_state.accent_color = "#8B5CF6"

# ----------------------------------
# SIDEBAR
# ----------------------------------
st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="brand-icon">SP</div>
        <div><h2>StudySpace</h2><p>Your personal planner</p></div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.caption(f"Signed in as {user_email}")
page = st.sidebar.radio("YOUR WORKSPACE", ["Dashboard", "Tasks", "Timetable", "Profile"])

with st.sidebar.expander("⚙️ Customize Theme"):
    st.session_state.background_color = st.color_picker("Background Colour", st.session_state.background_color)
    st.session_state.accent_color = st.color_picker("Accent Colour", st.session_state.accent_color)

if st.sidebar.button("Log out", use_container_width=True):
    try:
        supabase.auth.sign_out()
    finally:
        for key in ["user", "access_token", "data_loaded", "loaded_user_id", "profile", "tasks", "timetable"]:
            st.session_state.pop(key, None)
        st.rerun()

st.sidebar.divider()
st.sidebar.caption("Made for your productivity ✨")

# ----------------------------------
# MODERN DARK THEME
# ----------------------------------
st.markdown(
    f"""
    <style>
    .stApp {{
        background: linear-gradient(135deg, {st.session_state.background_color}, #151526, #101827);
        color: #f1f1f7;
    }}
    [data-testid="stSidebar"] {{background: #111321; border-right: 1px solid #292b40;}}
    .sidebar-brand {{display:flex; align-items:center; gap:12px; padding:15px 5px;}}
    .brand-icon {{background:{st.session_state.accent_color}; color:white; padding:13px; border-radius:13px; font-weight:bold; font-size:18px;}}
    .sidebar-brand h2 {{font-size:21px; margin:0; color:white;}}
    .sidebar-brand p {{font-size:12px; color:#999bb5; margin:3px 0 0 0;}}
    h1,h2,h3 {{color:#f5f3ff !important; font-weight:700 !important;}}
    .welcome-card {{background:linear-gradient(120deg,#252044,#30265c); padding:32px; border-radius:20px; border:1px solid #514080; margin-bottom:25px; animation:fadeIn .7s ease;}}
    .welcome-card h1 {{color:white !important; font-size:32px; margin-bottom:8px;}}
    .welcome-card p {{color:#c4b5fd; margin-bottom:0;}}
    .welcome-small {{font-size:12px; letter-spacing:2px; font-weight:bold;}}
    [data-testid="stMetric"] {{background:#1b1d30; padding:22px; border-radius:16px; border:1px solid #30324a; transition:transform .25s ease,border-color .25s ease;}}
    [data-testid="stMetric"]:hover {{transform:translateY(-5px); border-color:{st.session_state.accent_color};}}
    [data-testid="stMetricValue"] {{color:white;}}
    [data-testid="stMetricLabel"] {{color:#b8b8d0;}}
    .stButton>button,.stFormSubmitButton>button {{background:{st.session_state.accent_color}; color:white; border:none; border-radius:10px; padding:8px 18px; transition:all .25s ease;}}
    .stButton>button:hover,.stFormSubmitButton>button:hover {{transform:translateY(-2px); filter:brightness(1.15); box-shadow:0 5px 15px #00000040;}}
    .stTextInput input,.stTextArea textarea,.stDateInput input,.stTimeInput input {{background:#202237; color:white; border-radius:10px;}}
    .stProgress>div>div>div {{background-color:{st.session_state.accent_color};}}
    [data-testid="stVerticalBlockBorderWrapper"] {{background:#191b2d; border-color:#30324a; border-radius:15px;}}
    hr {{border-color:#30324a;}}
    .block-container {{animation:fadeIn .5s ease-in-out; padding-top:2rem;}}
    @keyframes fadeIn {{from {{opacity:0; transform:translateY(10px);}} to {{opacity:1; transform:translateY(0);}}}}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------
# TASK STATISTICS
# ----------------------------------
total = len(st.session_state.tasks)
completed = sum(1 for task in st.session_state.tasks if task["completed"])
pending = total - completed

# ----------------------------------
# DASHBOARD
# ----------------------------------
if page == "Dashboard":
    display_name = escape(st.session_state.profile.get("name") or "there")
    st.markdown(
        f"""
        <div class="welcome-card">
            <p class="welcome-small">YOUR PERSONAL WORKSPACE</p>
            <h1>Welcome back, {display_name}! 👋</h1>
            <p>Let's make today productive.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(date.today().strftime("%A, %d %B %Y"))
    col1, col2, col3 = st.columns(3)
    col1.metric("📚 Total Tasks", total)
    col2.metric("✅ Completed", completed)
    col3.metric("⏳ Pending", pending)
    with st.container(border=True):
        st.subheader("Your Progress")
        st.progress(completed / total if total else 0)
        st.caption(f"{completed} of {total} tasks completed")
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("🎯 Productivity")
            st.metric("Tasks remaining", pending)
            st.caption("Keep working towards your goals!")
    with right:
        with st.container(border=True):
            st.subheader("🌟 Daily Motivation")
            st.write("Small steps every day lead to big achievements.")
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
            task_name = st.text_input("Task Name", placeholder="Example: Complete Python assignment")
            deadline = st.date_input("Deadline", value=date.today())
            submitted = st.form_submit_button("Add Task")
        if submitted:
            if task_name.strip():
                try:
                    result = supabase.table("tasks").insert({
                        "user_id": user_id, "title": task_name.strip(),
                        "deadline": deadline.isoformat(), "completed": False
                    }).execute()
                    if result.data:
                        item = result.data[0]
                        st.session_state.tasks.append({
                            "id": item["id"], "name": item["title"],
                            "deadline": date.fromisoformat(item["deadline"]),
                            "completed": item["completed"]
                        })
                    st.success("Task added successfully!")
                    st.rerun()
                except Exception as error:
                    st.error("Couldn't save the task.")
                    st.caption(str(error))
            else:
                st.warning("Please enter a task name.")

    st.subheader("Your Task List")
    if not st.session_state.tasks:
        st.info("No tasks yet. Add your first task above!")
    else:
        for task in st.session_state.tasks:
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])
                with col1:
                    checked = st.checkbox(task["name"], value=task["completed"], key="task_" + task["id"])
                    if checked != task["completed"]:
                        try:
                            supabase.table("tasks").update({"completed": checked}).eq("id", task["id"]).eq("user_id", user_id).execute()
                            task["completed"] = checked
                            st.rerun()
                        except Exception as error:
                            st.error("Couldn't update this task.")
                            st.caption(str(error))
                    st.caption("Completed" if task["completed"] else f"Due: {task['deadline']}")
                with col2:
                    if st.button("🗑️ Delete", key="delete_" + task["id"]):
                        try:
                            supabase.table("tasks").delete().eq("id", task["id"]).eq("user_id", user_id).execute()
                            st.session_state.tasks = [item for item in st.session_state.tasks if item["id"] != task["id"]]
                            st.rerun()
                        except Exception as error:
                            st.error("Couldn't delete this task.")
                            st.caption(str(error))

# ----------------------------------
# TIMETABLE
# ----------------------------------
elif page == "Timetable":
    st.title("📅 My Timetable")
    st.caption("Plan your weekly classes.")
    with st.container(border=True):
        st.subheader("➕ Add a New Class")
        with st.form("timetable_form"):
            subject = st.text_input("Subject Name", placeholder="Example: Python")
            day = st.selectbox("Select Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
            col1, col2 = st.columns(2)
            with col1:
                start_time = st.time_input("Start Time", value=time(9, 0))
            with col2:
                end_time = st.time_input("End Time", value=time(10, 0))
            submitted = st.form_submit_button("Add to Timetable")
        if submitted:
            if not subject.strip():
                st.warning("Please enter a subject name.")
            elif end_time <= start_time:
                st.warning("End time must be after start time.")
            else:
                try:
                    result = supabase.table("timetable").insert({
                        "user_id": user_id, "subject": subject.strip(), "day": day,
                        "start_time": start_time.isoformat(), "end_time": end_time.isoformat()
                    }).execute()
                    if result.data:
                        item = result.data[0]
                        st.session_state.timetable.append({
                            "id": item["id"], "subject": item["subject"], "day": item["day"],
                            "start": time.fromisoformat(item["start_time"]),
                            "end": time.fromisoformat(item["end_time"])
                        })
                    st.success("Class added successfully!")
                    st.rerun()
                except Exception as error:
                    st.error("Couldn't save the class.")
                    st.caption(str(error))

    st.subheader("📚 Your Weekly Classes")
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    if not st.session_state.timetable:
        st.info("No classes added yet!")
    else:
        for current_day in days:
            day_classes = sorted(
                [item for item in st.session_state.timetable if item["day"] == current_day],
                key=lambda item: item["start"]
            )
            if day_classes:
                st.markdown(f"### 📅 {current_day}")
                for class_item in day_classes:
                    with st.container(border=True):
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            st.write(f"📖 **{class_item['subject']}**")
                            st.caption(f"{class_item['start'].strftime('%I:%M %p')} - {class_item['end'].strftime('%I:%M %p')}")
                        with col2:
                            if st.button("🗑️ Delete", key="delete_class_" + class_item["id"]):
                                try:
                                    supabase.table("timetable").delete().eq("id", class_item["id"]).eq("user_id", user_id).execute()
                                    st.session_state.timetable = [item for item in st.session_state.timetable if item["id"] != class_item["id"]]
                                    st.rerun()
                                except Exception as error:
                                    st.error("Couldn't delete this class.")
                                    st.caption(str(error))

# ----------------------------------
# PROFILE
# ----------------------------------
elif page == "Profile":
    st.title("👤 My Profile")
    st.caption("Your personal student information.")
    with st.container(border=True):
        st.subheader("Student Information")
        with st.form("profile_form"):
            name = st.text_input("Your Name", value=st.session_state.profile.get("name", ""))
            college = st.text_input("College Name", value=st.session_state.profile.get("college", ""))
            course = st.text_input("Course", value=st.session_state.profile.get("course", ""))
            semester = st.text_input("Semester", value=st.session_state.profile.get("semester", ""))
            email = st.text_input("Email", value=user_email, disabled=True)
            submitted = st.form_submit_button("Save Profile")
        if submitted:
            try:
                profile_data = {
                    "id": user_id, "name": name, "college": college,
                    "course": course, "semester": semester, "email": user_email
                }
                supabase.table("profiles").upsert(profile_data).execute()
                st.session_state.profile = profile_data
                st.success("Profile saved successfully!")
                st.rerun()
            except Exception as error:
                st.error("Couldn't save your profile.")
                st.caption(str(error))

    if st.session_state.profile.get("name"):
        with st.container(border=True):
            st.subheader("Your Profile Preview")
            st.markdown(f"### Hello, {st.session_state.profile['name']}! 👋")
            st.write(f"**College:** {st.session_state.profile.get('college', '')}")
            st.write(f"**Course:** {st.session_state.profile.get('course', '')}")
            st.write(f"**Semester:** {st.session_state.profile.get('semester', '')}")
            st.write(f"**Email:** {user_email}")

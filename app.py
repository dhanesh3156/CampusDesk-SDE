import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="CampusDesk | Student Management", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")
DB = Path(__file__).with_name('students.db')

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def setup():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS students (roll INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL, course TEXT NOT NULL, marks INTEGER NOT NULL CHECK(marks BETWEEN 0 AND 100))''')

def load():
    with connect() as con:
        return pd.read_sql_query('SELECT roll AS "Roll No", name AS Name, age AS Age, course AS Course, marks AS Marks FROM students ORDER BY roll', con)

setup()
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"],.stApp{font-family:Inter,sans-serif}
.stApp{background:linear-gradient(145deg,#0b1220 0%,#111c32 60%,#101b30 100%);color:#f1f5f9}
[data-testid="stSidebar"]{background:#0a1324;border-right:1px solid #25344c}
.block-container{padding-top:2rem;max-width:1250px}
h1,h2,h3{letter-spacing:-.04em}
.hero{padding:30px 34px;border-radius:22px;background:linear-gradient(110deg,#2563eb,#6d28d9);margin-bottom:26px;box-shadow:0 15px 50px #03071250}
.hero h1{font-size:2.35rem;color:white;margin:0}.hero p{color:#dbeafe;margin:8px 0 0}
.kicker{font-size:.8rem;font-weight:800;letter-spacing:.14em;color:#93c5fd}
[data-testid="stMetric"]{background:#18263d;border:1px solid #2a3c58;border-radius:17px;padding:20px}
[data-testid="stMetricLabel"]{color:#a8bed9}
[data-testid="stMetricValue"]{color:white}
div[data-testid="stForm"]{border:1px solid #30415d;border-radius:18px;background:#152238;padding:24px}
.stButton>button[kind="primary"],.stFormSubmitButton>button{background:linear-gradient(90deg,#2563eb,#7c3aed);border:none;color:white;border-radius:10px}
[data-testid="stDataFrame"]{border-radius:12px;overflow:hidden}
</style>''', unsafe_allow_html=True)

with st.sidebar:
    st.markdown('## 🎓 CampusDesk')
    st.caption('STUDENT MANAGEMENT PORTAL')
    st.divider()
    page = st.radio('Navigation', ['🏠 Dashboard', '➕ Add Student', '📋 All Students', '✏️ Update Student', '🗑️ Delete Student', '📊 Analytics'], label_visibility='collapsed')
    st.divider()
    st.caption('SDE PROJECT • STREAMLIT + PANDAS + SQLITE')

df = load()
st.markdown('<div class="hero"><div class="kicker">STUDENT INFORMATION SYSTEM</div><h1>CampusDesk 🎓</h1><p>One beautiful place to manage students, track marks, and explore performance.</p></div>', unsafe_allow_html=True)

if page == '🏠 Dashboard':
    st.subheader('Overview')
    a,b,c,d = st.columns(4)
    a.metric('Total Students', len(df))
    b.metric('Average Marks', f'{df["Marks"].mean():.1f}' if len(df) else '—')
    c.metric('Highest Marks', int(df['Marks'].max()) if len(df) else '—')
    d.metric('Courses', df['Course'].nunique() if len(df) else 0)
    st.write('')
    left,right = st.columns([1.7,1])
    with left:
        st.subheader('Recent Student Records')
        st.dataframe(df.tail(8), use_container_width=True, hide_index=True)
    with right:
        st.subheader('Quick Insights')
        if len(df):
            st.write(f'**Top performer:** {df.loc[df["Marks"].idxmax(), "Name"]}')
            st.write(f'**Students scoring 75+:** {int((df["Marks"] >= 75).sum())}')
            st.write(f'**Courses represented:** {df["Course"].nunique()}')
        else:
            st.info('Add a student to see insights.')

elif page == '➕ Add Student':
    st.subheader('Add a New Student')
    with st.form('add', clear_on_submit=True):
        x,y = st.columns(2)
        with x:
            roll = st.number_input('Roll Number', min_value=1, step=1)
            name = st.text_input('Full Name', placeholder='e.g. Rahul Sharma')
            age = st.number_input('Age', min_value=1, max_value=100, value=20)
        with y:
            course = st.text_input('Course', placeholder='e.g. BTech CSE')
            marks = st.number_input('Marks (out of 100)', min_value=0, max_value=100, value=75)
        submitted = st.form_submit_button('➕ Add Student', type='primary', use_container_width=True)
    if submitted:
        if not name.strip() or not course.strip():
            st.warning('Please fill in name and course.')
        else:
            try:
                with connect() as con:
                    con.execute('INSERT INTO students VALUES (?, ?, ?, ?, ?)', (int(roll),name.strip(),int(age),course.strip(),int(marks)))
                st.success('Student added successfully!')
            except sqlite3.IntegrityError:
                st.error('This roll number already exists.')

elif page == '📋 All Students':
    st.subheader('Student Directory')
    search = st.text_input('🔎 Search by name, course or roll number', placeholder='Type to filter records...')
    filtered = df[df.astype(str).apply(lambda col: col.str.contains(search, case=False, regex=False)).any(axis=1)] if search else df
    st.caption(f'Showing {len(filtered)} of {len(df)} students')
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button('⬇️ Download CSV', df.to_csv(index=False).encode('utf-8'), file_name='student_records.csv', mime='text/csv')

elif page == '✏️ Update Student':
    st.subheader('Edit Student Details')
    if df.empty:
        st.info('No students yet. Add one first.')
    else:
        roll = st.selectbox('Select Roll Number', df['Roll No'].astype(int).tolist())
        record = df.loc[df['Roll No']==roll].iloc[0]
        with st.form(f'edit-{roll}'):
            name = st.text_input('Full Name', value=str(record['Name']))
            age = st.number_input('Age', min_value=1, max_value=100, value=int(record['Age']))
            course = st.text_input('Course', value=str(record['Course']))
            marks = st.number_input('Marks', min_value=0, max_value=100, value=int(record['Marks']))
            submitted = st.form_submit_button('💾 Save Changes', type='primary')
        if submitted:
            if not name.strip() or not course.strip():
                st.warning('Name and course cannot be blank.')
            else:
                with connect() as con:
                    con.execute('UPDATE students SET name=?,age=?,course=?,marks=? WHERE roll=?', (name.strip(),int(age),course.strip(),int(marks),int(roll)))
                st.success('Student updated!')
                st.rerun()

elif page == '🗑️ Delete Student':
    st.subheader('Remove a Student')
    if df.empty:
        st.info('No students to delete.')
    else:
        roll = st.selectbox('Select Roll Number to Delete', df['Roll No'].astype(int).tolist())
        record = df.loc[df['Roll No']==roll].iloc[0]
        st.warning(f'You are about to delete {record["Name"]} (Roll No {roll}).')
        confirm = st.checkbox('I understand this record will be removed')
        if st.button('🗑️ Delete Record', disabled=not confirm):
            with connect() as con:
                con.execute('DELETE FROM students WHERE roll=?', (int(roll),))
            st.success('Student deleted.')
            st.rerun()

elif page == '📊 Analytics':
    st.subheader('Performance Analytics')
    if df.empty:
        st.info('Add student records to see charts.')
    else:
        a,b,c = st.columns(3)
        a.metric('Mean',f'{df["Marks"].mean():.2f}')
        b.metric('Median',f'{df["Marks"].median():.2f}')
        c.metric('Std. Deviation',f'{df["Marks"].std(ddof=0):.2f}')
        st.subheader('Marks by Student')
        st.bar_chart(df.set_index('Name')['Marks'], color='#818cf8')
        st.subheader('Average Marks by Course')
        st.bar_chart(df.groupby('Course')['Marks'].mean(), color='#34d399')
        q1,q3 = df['Marks'].quantile([.25,.75]); iqr=q3-q1
        st.caption(f'IQR = {iqr:.2f} • Q1 = {q1:.2f} • Q3 = {q3:.2f}')

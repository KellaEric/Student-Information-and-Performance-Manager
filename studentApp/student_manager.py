import streamlit as st
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Student Performance Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .stat-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .success-msg {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .error-msg {
        padding: 1rem;
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        border-radius: 5px;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'students' not in st.session_state:
    st.session_state.students = []

if 'current_courses' not in st.session_state:
    st.session_state.current_courses = []


def validate_name(name):
    """Validate student name"""
    if not name or not name.strip():
        return False, "Name cannot be empty"
    if not all(char.isalpha() or char.isspace() for char in name):
        return False, "Name should contain only letters and spaces"
    return True, ""


def validate_id(student_id):
    """Validate student ID"""
    if not student_id or not student_id.strip():
        return False, "ID cannot be empty"
    if not student_id.isalnum():
        return False, "ID should be alphanumeric"
    # Check for duplicate ID
    for student in st.session_state.students:
        if student['id'] == student_id:
            return False, "This ID already exists"
    return True, ""


def validate_level(level):
    """Validate student level"""
    if level <= 0:
        return False, "Level must be positive"
    return True, ""


def validate_score(score):
    """Validate score"""
    if score < 0 or score > 100:
        return False, "Score must be between 0 and 100"
    return True, ""


def calculate_grade(score):
    """Calculate grade based on score"""
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def calculate_performance(courses):
    """Calculate student performance metrics"""
    if not courses:
        return {
            "total_score": 0,
            "average_score": 0,
            "status": "No courses",
            "grade": "N/A",
            "num_courses": 0
        }
    
    total_score = sum(course["score"] for course in courses)
    num_courses = len(courses)
    average_score = total_score / num_courses
    
    grade = calculate_grade(average_score)
    status = "PASS" if average_score >= 60 else "FAIL"
    
    return {
        "total_score": total_score,
        "average_score": average_score,
        "status": status,
        "grade": grade,
        "num_courses": num_courses
    }


def display_header():
    """Display application header"""
    st.markdown('<div class="main-header">🎓 Student Information and Performance Manager</div>', 
                unsafe_allow_html=True)


def add_student_page():
    """Page for adding new student"""
    st.header("➕ Add New Student")
    
    with st.form("student_form", clear_on_submit=True):
        st.subheader("📋 Student Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Student Name*", placeholder="Enter full name")
            student_id = st.text_input("Student ID*", placeholder="Enter unique ID")
        
        with col2:
            level = st.number_input("Student Level*", min_value=1, max_value=10, value=1)
        
        st.divider()
        st.subheader("📚 Course Information")
        
        num_courses = st.number_input("Number of Courses", min_value=1, max_value=20, value=3)
        
        courses = []
        for i in range(num_courses):
            st.write(f"Course {i+1}")
            col1, col2 = st.columns(2)
            
            with col1:
                course_name = st.text_input(f"Course Name", key=f"course_name_{i}", 
                                           placeholder=f"e.g., Mathematics")
            with col2:
                score = st.number_input(f"Score (0-100)", min_value=0.0, max_value=100.0, 
                                       value=0.0, step=0.5, key=f"score_{i}")
            
            if course_name:
                courses.append({"name": course_name, "score": score})
        
        submitted = st.form_submit_button("💾 Save Student Record", use_container_width=True)
        
        if submitted:
            # Validate inputs
            valid_name, name_error = validate_name(name)
            valid_id, id_error = validate_id(student_id)
            valid_level, level_error = validate_level(level)
            
            errors = []
            if not valid_name:
                errors.append(name_error)
            if not valid_id:
                errors.append(id_error)
            if not valid_level:
                errors.append(level_error)
            if not courses:
                errors.append("Please add at least one course")
            
            if errors:
                for error in errors:
                    st.error(f"❌ {error}")
            else:
                # Calculate performance
                performance = calculate_performance(courses)
                
                # Create student record
                student = {
                    "name": name,
                    "id": student_id,
                    "level": level,
                    "courses": courses,
                    "performance": performance,
                    "date_added": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # Save to session state
                st.session_state.students.append(student)
                
                st.success(f"✅ Student record for {name} saved successfully!")
                st.balloons()
                
                # Display summary
                display_student_card(student)


def display_student_card(student):
    """Display student information card"""
    st.divider()
    st.subheader("📊 Student Performance Summary")
    
    # Performance metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Score", f"{student['performance']['average_score']:.2f}")
    with col2:
        st.metric("Overall Grade", student['performance']['grade'])
    with col3:
        st.metric("Status", student['performance']['status'])
    with col4:
        st.metric("Total Courses", student['performance']['num_courses'])
    
    # Course details table
    st.write("Course Details:")
    course_data = []
    for course in student['courses']:
        course_data.append({
            "Course Name": course['name'],
            "Score": f"{course['score']:.2f}",
            "Grade": calculate_grade(course['score'])
        })
    
    df = pd.DataFrame(course_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Performance message
    if student['performance']['status'] == "PASS":
        if student['performance']['grade'] in ['A', 'B']:
            st.success("🎉 Excellent performance! Keep up the great work!")
        elif student['performance']['grade'] == 'C':
            st.info("👍 Good job! There's room for improvement.")
        else:
            st.info("✅ You passed! Consider studying more to improve your grades.")
    else:
        st.warning("⚠️ You need to improve your performance. Consider seeking help.")


def view_all_students_page():
    """Page for viewing all students"""
    st.header("👥 All Students")
    
    if not st.session_state.students:
        st.info("📝 No students registered yet. Add your first student!")
        return
    
    st.write(f"Total Students: {len(st.session_state.students)}")
    
    # Create summary dataframe
    summary_data = []
    for student in st.session_state.students:
        summary_data.append({
            "Name": student['name'],
            "ID": student['id'],
            "Level": student['level'],
            "Courses": student['performance']['num_courses'],
            "Average": f"{student['performance']['average_score']:.2f}",
            "Grade": student['performance']['grade'],
            "Status": student['performance']['status'],
            "Date Added": student['date_added']
        })
    
    df = pd.DataFrame(summary_data)
    
    # Add filters
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All", "PASS", "FAIL"])
    with col2:
        grade_filter = st.selectbox("Filter by Grade", ["All", "A", "B", "C", "D", "F"])
    with col3:
        level_filter = st.selectbox("Filter by Level", 
                                    ["All"] + sorted(list(set(s['level'] for s in st.session_state.students))))
    
    # Apply filters
    filtered_df = df.copy()
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df['Status'] == status_filter]
    if grade_filter != "All":
        filtered_df = filtered_df[filtered_df['Grade'] == grade_filter]
    if level_filter != "All":
        filtered_df = filtered_df[filtered_df['Level'] == int(level_filter)]
    
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    
    # Statistics
    st.divider()
    st.subheader("📈 Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        pass_count = sum(1 for s in st.session_state.students if s['performance']['status'] == 'PASS')
        st.metric("Total Pass", pass_count)
    
    with col2:
        fail_count = len(st.session_state.students) - pass_count
        st.metric("Total Fail", fail_count)
    
    with col3:
        avg_score = sum(s['performance']['average_score'] for s in st.session_state.students) / len(st.session_state.students)
        st.metric("Overall Average", f"{avg_score:.2f}")
    
    with col4:
        total_courses = sum(s['performance']['num_courses'] for s in st.session_state.students)
        st.metric("Total Courses", total_courses)


def search_student_page():
    """Page for searching students"""
    st.header("🔍 Search Student")
    
    if not st.session_state.students:
        st.info("📝 No students registered yet.")
        return
    
    search_type = st.radio("Search by:", ["Name", "ID"], horizontal=True)
    
    if search_type == "Name":
        search_term = st.text_input("Enter student name:", placeholder="Search by name")
    else:
        search_term = st.text_input("Enter student ID:", placeholder="Search by ID")
    
    if search_term:
        search_term = search_term.lower().strip()
        found_students = []
        
        for student in st.session_state.students:
            if search_type == "Name":
                if search_term in student['name'].lower():
                    found_students.append(student)
            else:
                if search_term in student['id'].lower():
                    found_students.append(student)
        
        if not found_students:
            st.warning(f"❌ No student found with {search_type.lower()}: '{search_term}'")
        else:
            st.success(f"✅ Found {len(found_students)} student(s)")
            
            for student in found_students:
                with st.expander(f"📋 {student['name']} - {student['id']}", expanded=True):
                    display_student_card(student)


def statistics_page():
    """Page for displaying statistics and analytics"""
    st.header("📊 Statistics & Analytics")
    
    if not st.session_state.students:
        st.info("📝 No students registered yet.")
        return
    
    # Overall statistics
    col1, col2, col3, col4 = st.columns(4)
    
    total_students = len(st.session_state.students)
    pass_count = sum(1 for s in st.session_state.students if s['performance']['status'] == 'PASS')
    fail_count = total_students - pass_count
    avg_score = sum(s['performance']['average_score'] for s in st.session_state.students) / total_students
    
    with col1:
        st.metric("Total Students", total_students)
    with col2:
        st.metric("Pass Rate", f"{(pass_count/total_students)*100:.1f}%")
    with col3:
        st.metric("Fail Rate", f"{(fail_count/total_students)*100:.1f}%")
    with col4:
        st.metric("Average Score", f"{avg_score:.2f}")
    
    st.divider()
    
    # Grade distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Grade Distribution")
        grade_counts = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        for student in st.session_state.students:
            grade = student['performance']['grade']
            if grade in grade_counts:
                grade_counts[grade] += 1
        
        grade_df = pd.DataFrame(list(grade_counts.items()), columns=['Grade', 'Count'])
        st.bar_chart(grade_df.set_index('Grade'))
    
    with col2:
        st.subheader("Performance Status")
        status_data = pd.DataFrame({
            'Status': ['PASS', 'FAIL'],
            'Count': [pass_count, fail_count]
        })
        st.bar_chart(status_data.set_index('Status'))
    
    # Top performers
    st.divider()
    st.subheader("🏆 Top 5 Performers")
    
    sorted_students = sorted(st.session_state.students, 
                            key=lambda x: x['performance']['average_score'], 
                            reverse=True)[:5]
    
    top_data = []
    for i, student in enumerate(sorted_students, 1):
        top_data.append({
            "Rank": i,
            "Name": student['name'],
            "ID": student['id'],
            "Average Score": f"{student['performance']['average_score']:.2f}",
            "Grade": student['performance']['grade']
        })
    
    if top_data:
        st.dataframe(pd.DataFrame(top_data), use_container_width=True, hide_index=True)


def delete_student_page():
    """Page for deleting student records"""
    st.header("🗑️ Delete Student Record")
    
    if not st.session_state.students:
        st.info("📝 No students registered yet.")
        return
    
    st.warning("⚠️ Warning: This action cannot be undone!")
    
    # Create list of students for selection
    student_options = [f"{s['name']} - {s['id']}" for s in st.session_state.students]
    
    selected = st.selectbox("Select student to delete:", student_options)
    
    if selected:
        # Find the student
        student_id = selected.split(" - ")[1]
        student = next((s for s in st.session_state.students if s['id'] == student_id), None)
        
        if student:
            # Display student info
            with st.expander("View Student Details", expanded=True):
                st.write(f"Name: {student['name']}")
                st.write(f"ID: {student['id']}")
                st.write(f"Level: {student['level']}")
                st.write(f"Average Score: {student['performance']['average_score']:.2f}")
                st.write(f"Grade: {student['performance']['grade']}")
            
            col1, col2, col3 = st.columns([1, 1, 2])
            with col1:
                if st.button("❌ Delete Student", type="primary", use_container_width=True):
                    st.session_state.students = [s for s in st.session_state.students if s['id'] != student_id]
                    st.success(f"✅ Student {student['name']} deleted successfully!")
                    st.rerun()
            with col2:
                if st.button("Cancel", use_container_width=True):
                    st.info("Deletion cancelled.")


def main():
    """Main application function"""
    display_header()
    
    # Sidebar navigation
    st.sidebar.title("📌 Navigation")
    
    page = st.sidebar.radio(
        "Select a page:",
        ["➕ Add Student", "👥 View All Students", "🔍 Search Student", 
         "📊 Statistics", "🗑️ Delete Student"],
        label_visibility="collapsed"
    )
    
    # Display student count in sidebar
    st.sidebar.divider()
    st.sidebar.metric("Total Students", len(st.session_state.students))
    
    if st.session_state.students:
        pass_count = sum(1 for s in st.session_state.students if s['performance']['status'] == 'PASS')
        st.sidebar.metric("Students Passing", pass_count)
    
    st.sidebar.divider()
    
    # Clear all data button
    if st.sidebar.button("🗑️ Clear All Data", use_container_width=True):
        if st.session_state.students:
            st.session_state.students = []
            st.sidebar.success("All data cleared!")
            st.rerun()
    
    st.sidebar.divider()
    st.sidebar.info("💡 Tip: Use the navigation menu to access different features.")
    
    # Route to appropriate page
    if page == "➕ Add Student":
        add_student_page()
    elif page == "👥 View All Students":
        view_all_students_page()
    elif page == "🔍 Search Student":
        search_student_page()
    elif page == "📊 Statistics":
        statistics_page()
    elif page == "🗑️ Delete Student":
        delete_student_page()


if __name__ == "__main__":
    main()
import streamlit as st
import os
from datetime import datetime

from database import Database
from auth import Auth
from storage import ImageStorage, LocalImageStorage

# Page configuration
st.set_page_config(
    page_title="Campus Lost & Found",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize services
db = Database()
auth = Auth()

# Use local storage if no API key is set
if hasattr(st.secrets, "IMGBB_API_KEY"):
    storage = ImageStorage()
    storage.api_key = st.secrets.IMGBB_API_KEY
else:
    storage = LocalImageStorage()

def init_session_state():
    """Initialize session state variables"""
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'page' not in st.session_state:
        st.session_state.page = "login"

def apply_custom_css():
    """Apply custom CSS styling"""
    st.markdown("""
    <style>
        /* Hide Streamlit deploy button and other UI elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .stDeployButton {display: none;}
        button[kind="header"] {display: none;}
        
        /* Main app styling - clean white background */
        .stApp {
            background: #ffffff;
        }
        
        /* Content area */
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        
        /* Style the form container to have purple background */
        div[data-testid="stForm"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 16px;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
        }
        
        /* Form labels to be white on purple background */
        div[data-testid="stForm"] label {
            color: white !important;
            font-weight: 500;
        }
        
        /* Form inputs on purple background */
        div[data-testid="stForm"] input {
            background: rgba(255, 255, 255, 0.95) !important;
            border: 2px solid rgba(255, 255, 255, 0.3) !important;
        }
        
        div[data-testid="stForm"] input:focus {
            border-color: white !important;
            box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.3) !important;
        }
        
        /* Form buttons on purple card */
        div[data-testid="stForm"] button[kind="primary"] {
            background: white !important;
            color: #667eea !important;
            font-weight: 600;
            width: 100%;
            border: none !important;
        }
        
        div[data-testid="stForm"] button[kind="primary"]:hover {
            background: rgba(255, 255, 255, 0.9) !important;
            transform: translateY(-2px);
        }
        
        /* AGGRESSIVE hiding of all form helper text */
        div[data-testid="stForm"] small,
        div[data-testid="stForm"] .row-widget.stButton small,
        div[data-testid="stForm"] .stMarkdown small,
        .stForm small,
        form small,
        [data-testid="stForm"] p[class*="caption"],
        [data-testid="stFormSubmitContent"] small,
        .element-container small {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            overflow: hidden !important;
        }
        
        /* Hide instruction text from text inputs */
        .stTextInput small {
            display: none !important;
        }
        
        /* Headers */
        h1 {
            color: #1e293b;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        
        h2 {
            color: #334155;
            font-weight: 600;
            margin-top: 1.5rem;
        }
        
        h3 {
            color: #475569;
            font-weight: 600;
        }
        
        /* Buttons - subtle purple accent */
        .stButton > button {
            background: #667eea;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
            font-weight: 500;
            transition: all 0.2s;
        }
        
        .stButton > button:hover {
            background: #5568d3;
            transform: translateY(-1px);
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        }
        
        /* Form inputs */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stSelectbox > div > div > select {
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            transition: border-color 0.3s;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus,
        .stSelectbox > div > div > select:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        /* Sidebar - clean dark theme */
        section[data-testid="stSidebar"] {
            background: #1e293b;
        }
        
        section[data-testid="stSidebar"] * {
            color: white !important;
        }
        
        /* Tabs - minimal styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #f8fafc;
            border-radius: 10px;
            padding: 4px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 500;
            color: #64748b;
        }
        
        .stTabs [aria-selected="true"] {
            background: #667eea;
            color: white;
        }
        
        /* Cards/Containers */
        div[data-testid="stExpander"] {
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            background: #f8fafc;
        }
        
        /* Metrics - subtle purple */
        div[data-testid="stMetricValue"] {
            color: #667eea;
            font-weight: 700;
        }
        
        /* Info, Success, Error boxes */
        .stAlert {
            border-radius: 10px;
            border-left: 4px solid;
        }
        
        /* File uploader */
        section[data-testid="stFileUploadDropzone"] {
            border-radius: 10px;
            border: 2px dashed #cbd5e1;
            background: #f8fafc;
        }
    </style>
    """, unsafe_allow_html=True)

def login_page():
    """Login page UI"""
    # Simple centered header
    st.markdown("""
    <div style='text-align: center; padding: 3rem 0 2rem 0;'>
        <h1 style='font-size: 2.8rem; margin-bottom: 0.5rem; color: #1e293b;'>🔍 Campus Lost & Found</h1>
        <p style='color: #64748b; font-size: 1.1rem; font-weight: 400;'>Connect items with their owners</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Center the form
    col1, col2, col3 = st.columns([1, 2.5, 1])
    
    with col2:
        # Add a container with purple background
        st.markdown('<div class="login-form-card">', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_btn = st.form_submit_button("Login")
            
            if login_btn:
                if username and password:
                    success, message, user = auth.login_user(username, password)
                    if success:
                        st.session_state.user = user
                        st.session_state.page = "dashboard"
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error("Please enter both username and password")
    
    with tab2:
        with st.form("register_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            email = st.text_input("Email (optional)")
            register_btn = st.form_submit_button("Register")
            
            if register_btn:
                if new_username and new_password and confirm_password:
                    if new_password != confirm_password:
                        st.error("Passwords do not match")
                    else:
                        # Force role to be 'student' for public registration
                        success, message = auth.register_user(new_username, new_password, 'student', email)
                        if success:
                            st.success(message)
                            # Auto-login after successful registration
                            login_success, login_message, user = auth.login_user(new_username, new_password)
                            if login_success:
                                st.session_state.user = user
                                st.session_state.page = "dashboard"
                                st.rerun()
                        else:
                            st.error(message)
                else:
                    st.error("Please fill all required fields")
        
        st.markdown('</div>', unsafe_allow_html=True)  # Close login-form-card

def dashboard_page():
    """Main dashboard after login"""
    st.title(f"Welcome, {st.session_state.user['username']}!")
    st.sidebar.title("Navigation")
    
    # Sidebar navigation - different for students and admins
    if st.session_state.user['role'] == 'admin':
        pages = ["Browse Items", "Admin Panel"]
    else:
        pages = ["Browse Items", "My Items", "Report Item", "Messages"]
    
    selected_page = st.sidebar.radio("Go to", pages)
    
    # Logout button
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.page = "login"
        st.rerun()
    
    # Page routing
    if selected_page == "Browse Items":
        browse_items_page()
    elif selected_page == "My Items":
        my_items_page()
    elif selected_page == "Report Item":
        report_item_page()
    elif selected_page == "Messages":
        messages_page()
    elif selected_page == "Admin Panel" and st.session_state.user['role'] == 'admin':
        admin_panel_page()

def browse_items_page():
    """Browse all lost and found items"""
    st.header("Browse Lost & Found Items")
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    with col1:
        search_query = st.text_input("Search by keyword", placeholder="e.g., phone, wallet, keys...", key="search_input")
    with col2:
        item_type = st.selectbox("Filter", ["All", "Lost", "Found"])
    
    # Get items based on filters
    item_type_filter = None if item_type == "All" else item_type.lower()
    items = db.get_all_items(item_type_filter, 'active')
    
    # Filter by search query
    if search_query:
        search_lower = search_query.lower()
        items = [item for item in items if 
                search_lower in item['title'].lower() or 
                search_lower in item['description'].lower()]
    
    if not items:
        st.info("No items found matching your criteria.")
        return
    
    # Display items in a grid
    cols = st.columns(2)
    for idx, item in enumerate(items):
        with cols[idx % 2]:
            with st.container():
                # Item card styling
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); 
                            padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;
                            border-left: 4px solid {"#ef4444" if item["item_type"] == "lost" else "#10b981"};'>
                    <h3 style='margin: 0; color: #1e293b;'>{item['item_type'].upper()}: {item['title']}</h3>
                </div>
                """, unsafe_allow_html=True)
                
                if item['image_url']:
                    st.image(item['image_url'], width=300, use_container_width=True)
                
                st.write(f"**Description:** {item['description']}")
                st.write(f"**Posted by:** {item['username']}")
                st.write(f"**Date:** {item['created_at'][:10]}")
                
                # Message button - only for students, not admins
                if st.session_state.user['role'] == 'student' and st.session_state.user['id'] != item['user_id']:
                    with st.expander("💬 Contact Owner"):
                        message = st.text_area(f"Message about {item['title']}", key=f"msg_{item['id']}")
                        if st.button("Send Message", key=f"send_{item['id']}"):
                            if message:
                                db.create_message(
                                    st.session_state.user['id'],
                                    item['user_id'],
                                    item['id'],
                                    message
                                )
                                st.success("Message sent!")
                
                st.markdown("---")

def my_items_page():
    """User's own items"""
    st.header("My Items")
    
    st.markdown("""
    **Status Guide:**
    - 🟢 **Active** - Item is still lost/found and looking for owner/claimer
    - 🟡 **Claimed** - Someone claimed it, but not yet confirmed as resolved
    - ✅ **Resolved** - Item successfully returned to owner (case closed)
    """)
    
    items = db.get_user_items(st.session_state.user['id'])
    
    if not items:
        st.info("You haven't posted any items yet. Click 'Report Item' in the sidebar to add one.")
        return
    
    for item in items:
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                status_emoji = {"active": "🟢", "claimed": "🟡", "resolved": "✅"}
                st.subheader(f"{item['item_type'].title()}: {item['title']}")
                if item['image_url']:
                    st.image(item['image_url'], width=200)
                st.write(f"**Description:** {item['description']}")
                st.write(f"**Status:** {status_emoji.get(item['status'], '')} {item['status'].title()}")
                st.write(f"**Date:** {item['created_at'][:10]}")
            
            with col2:
                with st.form(key=f"edit_{item['id']}"):
                    new_status = st.selectbox(
                        "Update Status",
                        ["active", "claimed", "resolved"],
                        index=["active", "claimed", "resolved"].index(item['status']),
                        key=f"status_{item['id']}"
                    )
                    
                    if st.form_submit_button("Update"):
                        success = db.update_item(
                            item['id'],
                            item['title'],
                            item['description'],
                            new_status,
                            st.session_state.user['id']
                        )
                        if success:
                            st.success("Item updated!")
                            st.rerun()
                        else:
                            st.error("Failed to update item")
                
                if st.button("Delete", key=f"delete_{item['id']}"):
                    success = db.delete_item(item['id'], st.session_state.user['id'])
                    if success:
                        st.success("Item deleted!")
                        st.rerun()
                    else:
                        st.error("Failed to delete item")
            
            st.markdown("---")

def report_item_page():
    """Report a new lost or found item"""
    st.header("Report Lost or Found Item")
    
    with st.form("item_form"):
        title = st.text_input("Item Title*")
        description = st.text_area("Description*")
        item_type = st.selectbox("Type*", ["lost", "found"])
        image_file = st.file_uploader("Upload Image", type=['jpg', 'jpeg', 'png', 'gif'])
        
        submitted = st.form_submit_button("Submit Item")
        
        if submitted:
            if not title or not description:
                st.error("Please fill in all required fields (*)")
            else:
                image_url = None
                if image_file:
                    valid, msg = storage.validate_image(image_file)
                    if valid:
                        image_url = storage.upload_image(image_file)
                        if not image_url:
                            st.error("Failed to upload image")
                    else:
                        st.error(msg)
                
                item_id = db.create_item(
                    title, 
                    description, 
                    item_type, 
                    image_url, 
                    st.session_state.user['id']
                )
                
                if item_id:
                    st.success(f"✅ Item '{title}' reported successfully!")
                    st.info("Redirecting to My Items...")
                    # Small delay to show success message
                    import time
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Failed to create item")

def messages_page():
    """User messages interface"""
    st.header("Messages")
    
    messages = db.get_user_messages(st.session_state.user['id'])
    
    if not messages:
        st.info("No messages yet. Browse items and send a message to connect with item owners!")
        return
    
    for msg in messages:
        with st.container():
            # Style based on read status and sender
            is_sent = msg['sender_id'] == st.session_state.user['id']
            bg_color = "#f0f2f6" if msg['is_read'] else "#e6f3ff"
            border_color = "#3366cc" if not msg['is_read'] else "#cccccc"
            
            st.markdown(f"""
            <div style="
                background-color: {bg_color};
                border-left: 4px solid {border_color};
                padding: 10px;
                margin: 5px 0;
                border-radius: 4px;
            ">
            """, unsafe_allow_html=True)
            
            if is_sent:
                st.write(f"**To:** {msg['receiver_username']} 📤")
            else:
                st.write(f"**From:** {msg['sender_username']} 📥")
                
            if msg['item_title']:
                st.write(f"**Regarding:** {msg['item_title']}")
            
            st.write(msg['message'])
            st.write(f"*{msg['created_at'][:16]}*")
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Mark as read button for received messages
            if not is_sent and not msg['is_read']:
                col_a, col_b = st.columns([1, 4])
                with col_a:
                    if st.button("Mark as read", key=f"read_{msg['id']}"):
                        db.mark_message_read(msg['id'])
                        st.rerun()
            
            # Reply functionality
            if not is_sent:  # Can only reply to messages you received
                with st.expander("💬 Reply"):
                    reply_text = st.text_area("Your reply", key=f"reply_{msg['id']}")
                    if st.button("Send Reply", key=f"send_reply_{msg['id']}"):
                        if reply_text:
                            db.create_message(
                                st.session_state.user['id'],
                                msg['sender_id'],
                                msg['item_id'],
                                reply_text
                            )
                            st.success("Reply sent!")
                            st.rerun()
            
            st.markdown("---")

def admin_panel_page():
    """Admin-only functionality"""
    st.header("Admin Panel")
    
    # Track which tab should be active
    if 'admin_tab' not in st.session_state:
        st.session_state.admin_tab = 0
    
    tab1, tab2, tab3, tab4 = st.tabs(["All Items", "User Management", "Create Admin", "Statistics"])
    
    with tab1:
        st.subheader("Manage All Items")
        items = db.get_all_items()
        
        for item in items:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.write(f"**{item['item_type'].title()}:** {item['title']}")
                    st.write(f"By: {item['username']} | Status: {item['status']}")
                
                with col2:
                    if st.button("Edit", key=f"admin_edit_{item['id']}"):
                        st.session_state.editing_item = item['id']
                
                with col3:
                    if st.button("Delete", key=f"admin_delete_{item['id']}"):
                        success = db.delete_item(item['id'])
                        if success:
                            st.success("Item deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete item")
                
                # Edit form
                if hasattr(st.session_state, 'editing_item') and st.session_state.editing_item == item['id']:
                    with st.form(key=f"admin_edit_form_{item['id']}"):
                        new_title = st.text_input("Title", value=item['title'])
                        new_description = st.text_area("Description", value=item['description'])
                        new_status = st.selectbox(
                            "Status",
                            ["active", "claimed", "resolved"],
                            index=["active", "claimed", "resolved"].index(item['status'])
                        )
                        
                        if st.form_submit_button("Save"):
                            success = db.update_item(
                                item['id'], 
                                new_title, 
                                new_description, 
                                new_status
                            )
                            if success:
                                st.success("Item updated!")
                                del st.session_state.editing_item
                                st.rerun()
                            else:
                                st.error("Failed to update item")
                        
                        if st.form_submit_button("Cancel"):
                            del st.session_state.editing_item
                            st.rerun()
                
                st.markdown("---")
    
    with tab2:
        st.subheader("All Users")
        users = db.get_all_users()
        
        if users:
            for user in users:
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"**{user['username']}** - {user['role'].title()}")
                    if user['email']:
                        st.write(f"Email: {user['email']}")
                with col2:
                    role_badge = "🔑 Admin" if user['role'] == 'admin' else "👤 Student"
                    st.write(role_badge)
                with col3:
                    if user['username'] != 'admin':  # Prevent deleting default admin
                        if st.button("Delete", key=f"delete_user_{user['id']}"):
                            if db.delete_user(user['id']):
                                st.success(f"User {user['username']} deleted!")
                                st.rerun()
                            else:
                                st.error("Failed to delete user")
                st.markdown("---")
        else:
            st.info("No users found")
    
    with tab3:
        st.subheader("Create Admin Account")
        
        with st.form("create_admin_form"):
            admin_username = st.text_input("Admin Username")
            admin_password = st.text_input("Admin Password", type="password")
            admin_confirm_password = st.text_input("Confirm Password", type="password")
            admin_email = st.text_input("Admin Email (optional)")
            create_admin_btn = st.form_submit_button("Create Admin")
            
            if create_admin_btn:
                if admin_username and admin_password and admin_confirm_password:
                    if admin_password != admin_confirm_password:
                        st.error("Passwords do not match")
                    else:
                        success, message = auth.register_user(admin_username, admin_password, 'admin', admin_email)
                        if success:
                            st.success(f"✅ Admin account '{admin_username}' created successfully!")
                            st.info("Redirecting to User Management...")
                            # Note: Streamlit tabs don't support programmatic switching
                            # User will need to manually click User Management tab to see new admin
                        else:
                            st.error(message)
                else:
                    st.error("Please fill all required fields")
    
    with tab4:
        st.subheader("Statistics")
        items = db.get_all_items()
        users = db.get_all_users()
        
        total_items = len(items)
        lost_items = len([i for i in items if i['item_type'] == 'lost'])
        found_items = len([i for i in items if i['item_type'] == 'found'])
        total_users = len(users)
        admin_users = len([u for u in users if u['role'] == 'admin'])
        student_users = len([u for u in users if u['role'] == 'student'])
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Items", total_items)
        col2.metric("Lost Items", lost_items)
        col3.metric("Found Items", found_items)
        
        st.markdown("---")
        
        col4, col5, col6 = st.columns(3)
        col4.metric("Total Users", total_users)
        col5.metric("Students", student_users)
        col6.metric("Admins", admin_users)

def main():
    """Main application controller"""
    init_session_state()
    apply_custom_css()
    
    if st.session_state.user is None:
        login_page()
    else:
        dashboard_page()

if __name__ == "__main__":
    main()
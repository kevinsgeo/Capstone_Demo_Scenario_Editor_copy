"""
Multi-Scenario Editor - A Streamlit app for editing demo scenarios.
"""
import streamlit as st
import json
import copy
from typing import Dict, Any, List
import sys
import os

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))
from editor_helpers import EditorConfigManager, validate_scenario, get_preview_variables, substitute_variables
from adf_converter import adf_to_markdown, markdown_to_adf, adf_to_preview_html
from templates import get_jira_templates, get_slack_templates, get_freshdesk_templates, apply_jira_template, apply_slack_template, apply_freshdesk_template

# Page configuration
st.set_page_config(
    page_title="Multi-Scenario Editor",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'config_manager' not in st.session_state:
    st.session_state.config_manager = EditorConfigManager()
if 'current_scenario_id' not in st.session_state:
    st.session_state.current_scenario_id = None
if 'unsaved_changes' not in st.session_state:
    st.session_state.unsaved_changes = False

def main():
    """Main application function."""
    st.title("📝 Multi-Scenario Editor")
    st.markdown("Edit demo scenarios with live preview")
    
    # Sidebar for scenario management
    with st.sidebar:
        st.header("Scenario Management")
        manage_scenarios()
    
    # Main content area
    if st.session_state.current_scenario_id:
        edit_scenario()
    else:
        show_welcome_screen()

def manage_scenarios():
    """Sidebar for scenario selection and management."""
    scenarios = st.session_state.config_manager.get_scenarios()
    
    # Scenario selection
    scenario_options = {f"{sid}: {data.get('name', 'Unnamed')}" for sid, data in scenarios.items()}
    scenario_options = ["Select a scenario..."] + list(scenario_options)
    
    selected = st.selectbox("Choose Scenario", options=scenario_options)
    
    if selected != "Select a scenario...":
        scenario_id = selected.split(":")[0]
        if scenario_id != st.session_state.current_scenario_id:
            if st.session_state.unsaved_changes:
                if st.button("⚠️ You have unsaved changes! Click to continue anyway"):
                    st.session_state.current_scenario_id = scenario_id
                    st.session_state.unsaved_changes = False
                    st.rerun()
            else:
                st.session_state.current_scenario_id = scenario_id
                st.rerun()
    
    st.divider()
    
    # New scenario creation
    st.subheader("Create New Scenario")
    with st.form("new_scenario"):
        new_id = st.text_input("Scenario ID", placeholder="e.g., 6")
        new_name = st.text_input("Name", placeholder="e.g., Platform - Feature")
        new_desc = st.text_area("Description", placeholder="Brief description")
        
        if st.form_submit_button("Create Scenario"):
            if new_id and new_name and new_desc:
                if new_id not in scenarios:
                    new_scenario = st.session_state.config_manager.create_new_scenario(new_id, new_name, new_desc)
                    if st.session_state.config_manager.save_scenario(new_id, new_scenario):
                        st.success(f"Created scenario {new_id}")
                        st.session_state.current_scenario_id = new_id
                        st.rerun()
                    else:
                        st.error("Failed to save scenario")
                else:
                    st.error(f"Scenario ID {new_id} already exists")
            else:
                st.error("Please fill in all fields")
    
    # Scenario actions
    if st.session_state.current_scenario_id:
        st.divider()
        st.subheader("Scenario Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Delete", type="secondary"):
                if st.session_state.config_manager.delete_scenario(st.session_state.current_scenario_id):
                    st.success("Scenario deleted")
                    st.session_state.current_scenario_id = None
                    st.rerun()
        
        with col2:
            if st.button("📋 Clone"):
                st.session_state.show_clone_dialog = True

def show_welcome_screen():
    """Show welcome screen when no scenario is selected."""
    st.markdown("""
    ## Welcome to the Multi-Scenario Editor! 👋
    
    This editor allows you to create and modify demo scenarios with live preview capabilities.
    
    ### Features:
    - 📝 **Visual Editing**: Edit content with rich text and form controls
    - 👁️ **Live Preview**: See how content renders in FreshDesk, Jira, and Slack
    - 📋 **Templates**: Use predefined templates for common content types
    - ✅ **Validation**: Real-time content validation and error checking
    - 🔄 **Auto-save**: Changes are preserved as you work
    
    ### Getting Started:
    1. Select an existing scenario from the sidebar, or
    2. Create a new scenario using the form in the sidebar
    3. Edit content using the tabs and see live previews
    4. Save your changes when complete
    
    ### Content Types Supported:
    - **FreshDesk**: Customer support tickets with HTML content
    - **Jira**: Bug reports and tasks with ADF (rich text) content
    - **Slack**: Message blocks with rich formatting
    - **Strudel**: AI response templates
    """)

def edit_scenario():
    """Main scenario editing interface."""
    scenario_id = st.session_state.current_scenario_id
    scenario = st.session_state.config_manager.get_scenario(scenario_id)
    
    if not scenario:
        st.error(f"Scenario {scenario_id} not found")
        return
    
    # Header with scenario info
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.header(f"Editing Scenario {scenario_id}: {scenario.get('name', 'Unnamed')}")
    with col2:
        if st.button("💾 Save Changes", type="primary"):
            save_current_scenario()
    with col3:
        if st.button("🔄 Reload"):
            st.session_state.config_manager.load_config()
            st.session_state.unsaved_changes = False
            st.rerun()
    
    # Validation status
    errors = validate_scenario(scenario)
    if errors:
        st.error(f"⚠️ Validation errors: {', '.join(errors)}")
    else:
        st.success("✅ Scenario is valid")
    
    # Editing tabs
    tabs = st.tabs(["📋 Basic Info", "📧 FreshDesk", "🐛 Jira", "💬 Slack", "🤖 Strudel", "👁️ Preview"])
    
    with tabs[0]:
        edit_basic_info(scenario)
    
    with tabs[1]:
        edit_freshdesk(scenario)
    
    with tabs[2]:
        edit_jira(scenario)
    
    with tabs[3]:
        edit_slack(scenario)
    
    with tabs[4]:
        edit_strudel(scenario)
    
    with tabs[5]:
        show_preview(scenario)

def edit_basic_info(scenario: Dict):
    """Edit basic scenario information."""
    st.subheader("Basic Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Name", value=scenario.get('name', ''), key="basic_name")
        if name != scenario.get('name', ''):
            scenario['name'] = name
            st.session_state.unsaved_changes = True
    
    with col2:
        scenario_id = st.text_input("ID", value=scenario.get('id', st.session_state.current_scenario_id), key="basic_id")
        if scenario_id != scenario.get('id', ''):
            scenario['id'] = scenario_id
            st.session_state.unsaved_changes = True
    
    description = st.text_area("Description", value=scenario.get('description', ''), key="basic_desc")
    if description != scenario.get('description', ''):
        scenario['description'] = description
        st.session_state.unsaved_changes = True

def edit_freshdesk(scenario: Dict):
    """Edit FreshDesk content."""
    st.subheader("FreshDesk Configuration")
    
    if 'freshdesk' not in scenario:
        scenario['freshdesk'] = {}
    
    freshdesk = scenario['freshdesk']
    
    # Template selection
    col1, col2 = st.columns([1, 3])
    with col1:
        template_options = ["None"] + list(get_freshdesk_templates().keys())
        selected_template = st.selectbox("Use Template", options=template_options, key="fd_template")
        
        if selected_template != "None":
            if st.button("Apply Template", key="fd_apply"):
                template_data = apply_freshdesk_template(selected_template)
                freshdesk.update(template_data)
                st.session_state.unsaved_changes = True
                st.rerun()
    
    with col2:
        st.info("Templates provide starting content that you can customize")
    
    # Content editing
    summary = st.text_input("Summary", value=freshdesk.get('summary', ''), key="fd_summary")
    if summary != freshdesk.get('summary', ''):
        freshdesk['summary'] = summary
        st.session_state.unsaved_changes = True
    
    # HTML description with preview
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Description (HTML)**")
        description = st.text_area("", value=freshdesk.get('description', ''), height=200, key="fd_desc")
        if description != freshdesk.get('description', ''):
            freshdesk['description'] = description
            st.session_state.unsaved_changes = True
    
    with col2:
        st.markdown("**Preview**")
        if description:
            # Make the preview expandable and scrollable
            with st.expander("📧 FreshDesk Preview", expanded=True):
                st.components.v1.html(f"""
                <div style="font-family: Arial, sans-serif; padding: 15px; border: 1px solid #ddd; border-radius: 6px; background: white; max-height: 400px; overflow-y: auto;">
                    {description}
                </div>
                """, height=300, scrolling=True)
    
    # Random summaries
    st.markdown("**Random Summaries**")
    if 'random_summaries' not in freshdesk:
        freshdesk['random_summaries'] = []
    
    summaries = freshdesk['random_summaries']
    
    # Display existing summaries
    for i, summary in enumerate(summaries):
        col1, col2 = st.columns([8, 1])
        with col1:
            new_summary = st.text_input(f"Summary {i+1}", value=summary, key=f"fd_summary_{i}")
            if new_summary != summary:
                summaries[i] = new_summary
                st.session_state.unsaved_changes = True
        with col2:
            if st.button("🗑️", key=f"fd_del_{i}"):
                summaries.pop(i)
                st.session_state.unsaved_changes = True
                st.rerun()
    
    # Add new summary
    if st.button("➕ Add Summary", key="fd_add"):
        summaries.append("")
        st.session_state.unsaved_changes = True
        st.rerun()
    
    # Remove agent_response from freshdesk if it exists (migrating to strudel section)
    if 'agent_response' in freshdesk:
        del freshdesk['agent_response']
        st.session_state.unsaved_changes = True

def edit_jira(scenario: Dict):
    """Edit Jira content."""
    st.subheader("Jira Configuration")
    
    # Add note about images in ADF
    st.info("💡 **Note:** In order to add images to Jira content, request an update to the ADF by LLM.")
    
    if 'jira' not in scenario:
        scenario['jira'] = {}
    
    jira = scenario['jira']
    
    # Template selection
    col1, col2 = st.columns([1, 3])
    with col1:
        template_options = ["None"] + list(get_jira_templates().keys())
        selected_template = st.selectbox("Use Template", options=template_options, key="jira_template")
        
        if selected_template != "None":
            if st.button("Apply Template", key="jira_apply"):
                template_data = apply_jira_template(selected_template)
                jira.update(template_data)
                st.session_state.unsaved_changes = True
                st.rerun()
    
    with col2:
        st.info("Templates provide pre-structured content for different types of Jira tickets")
    
    # Title
    title = st.text_input("Title", value=jira.get('title', ''), key="jira_title")
    if title != jira.get('title', ''):
        jira['title'] = title
        st.session_state.unsaved_changes = True
    
    # Description editing
    st.markdown("**Description**")
    
    # Choose editing mode
    edit_mode = st.radio("Editing Mode", ["Markdown", "Raw ADF"], key="jira_edit_mode")
    
    if edit_mode == "Markdown":
        # Convert ADF to Markdown for editing
        current_desc = jira.get('description', {})
        if current_desc and isinstance(current_desc, dict):
            markdown_content = adf_to_markdown(current_desc)
        else:
            markdown_content = ""
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Markdown Editor**")
            new_markdown = st.text_area("", value=markdown_content, height=300, key="jira_markdown")
            
            # Auto-convert to ADF when markdown content changes
            if new_markdown != markdown_content and new_markdown.strip():
                try:
                    from adf_converter import markdown_to_adf
                    adf_content = markdown_to_adf(new_markdown)
                    jira['description'] = adf_content
                    st.session_state.unsaved_changes = True
                    st.success("✅ Auto-converted to ADF", icon="🔄")
                except Exception as e:
                    st.error(f"❌ Conversion error: {str(e)}")
            elif new_markdown != markdown_content and not new_markdown.strip():
                # Clear description if markdown is empty
                jira['description'] = {}
                st.session_state.unsaved_changes = True
            
            if st.button("🔄 Manual Convert to ADF", key="jira_convert", help="Force conversion (auto-converts when you type)"):
                from adf_converter import markdown_to_adf
                adf_content = markdown_to_adf(new_markdown)
                jira['description'] = adf_content
                st.session_state.unsaved_changes = True
                st.rerun()
        
        with col2:
            st.markdown("**Preview**")
            if new_markdown:
                # Make the Jira preview expandable and scrollable
                with st.expander("🐛 Jira Markdown Preview", expanded=True):
                    # Convert markdown to ADF and then to HTML for proper preview
                    try:
                        from adf_converter import markdown_to_adf, adf_to_preview_html
                        adf_preview = markdown_to_adf(new_markdown)
                        html_preview = adf_to_preview_html(adf_preview)
                        
                        st.components.v1.html(f"""
                        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto; padding: 15px; border: 1px solid #ddd; border-radius: 6px; background: #f4f5f7; max-height: 500px; overflow-y: auto;">
                            {html_preview}
                        </div>
                        """, height=400, scrolling=True)
                    except Exception as e:
                        st.error(f"Preview error: {e}")
                        # Fallback to simple text display
                        st.text(new_markdown)
    
    else:  # Raw ADF
        current_desc = jira.get('description', {})
        
        # Handle case where description might be stored as string instead of ADF
        if isinstance(current_desc, str):
            st.warning("⚠️ Description is stored as text, not ADF. Converting to ADF format...")
            # Try to convert string to ADF
            try:
                adf_content = markdown_to_adf(current_desc)
                jira['description'] = adf_content
                current_desc = adf_content
                st.session_state.unsaved_changes = True
            except:
                # If conversion fails, create basic ADF with the text
                adf_content = {
                    "version": 1,
                    "type": "doc",
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": current_desc
                                }
                            ]
                        }
                    ]
                }
                jira['description'] = adf_content
                current_desc = adf_content
                st.session_state.unsaved_changes = True
        
        adf_json = st.text_area("ADF JSON", value=json.dumps(current_desc, indent=2), height=300, key="jira_adf")
        try:
            adf_data = json.loads(adf_json)
            jira['description'] = adf_data
            st.session_state.unsaved_changes = True
        except json.JSONDecodeError:
            st.error("Invalid JSON format")
    
    # Sub-tasks
    st.markdown("**Sub-tasks Configuration**")
    if 'sub_tasks' not in jira:
        jira['sub_tasks'] = {"creates_subtasks": True, "title": "", "description": "", "tasks": []}
    
    sub_tasks = jira['sub_tasks']
    
    creates_subtasks = st.checkbox("Creates Sub-tasks", value=sub_tasks.get('creates_subtasks', True), key="jira_creates_subtasks")
    if creates_subtasks != sub_tasks.get('creates_subtasks', True):
        sub_tasks['creates_subtasks'] = creates_subtasks
        st.session_state.unsaved_changes = True
    
    if creates_subtasks:
        sub_title = st.text_input("Sub-task Title", value=sub_tasks.get('title', ''), key="jira_sub_title")
        if sub_title != sub_tasks.get('title', ''):
            sub_tasks['title'] = sub_title
            st.session_state.unsaved_changes = True
        
        sub_desc = st.text_area("Sub-task Description", value=sub_tasks.get('description', ''), key="jira_sub_desc")
        if sub_desc != sub_tasks.get('description', ''):
            sub_tasks['description'] = sub_desc
            st.session_state.unsaved_changes = True
        
        # Individual tasks
        if 'tasks' not in sub_tasks:
            sub_tasks['tasks'] = []
        
        tasks = sub_tasks['tasks']
        st.markdown("**Individual Tasks**")
        
        for i, task in enumerate(tasks):
            with st.expander(f"Task {i+1}: {task.get('title', 'Untitled')}"):
                task_title = st.text_input("Title", value=task.get('title', ''), key=f"task_title_{i}")
                task_desc = st.text_area("Description", value=task.get('description', ''), key=f"task_desc_{i}")
                
                if task_title != task.get('title', ''):
                    task['title'] = task_title
                    st.session_state.unsaved_changes = True
                if task_desc != task.get('description', ''):
                    task['description'] = task_desc
                    st.session_state.unsaved_changes = True
                
                if st.button("Remove Task", key=f"task_remove_{i}"):
                    tasks.pop(i)
                    st.session_state.unsaved_changes = True
                    st.rerun()
        
        if st.button("➕ Add Task", key="jira_add_task"):
            tasks.append({"title": "", "description": ""})
            st.session_state.unsaved_changes = True
            st.rerun()

def edit_slack(scenario: Dict):
    """Edit Slack content."""
    st.subheader("Slack Configuration")
    
    if 'slack' not in scenario:
        scenario['slack'] = {}
    
    slack = scenario['slack']
    
    # Template selection
    col1, col2 = st.columns([1, 3])
    with col1:
        template_options = ["None"] + list(get_slack_templates().keys())
        selected_template = st.selectbox("Use Template", options=template_options, key="slack_template")
        
        if selected_template != "None":
            if st.button("Apply Template", key="slack_apply"):
                template_data = apply_slack_template(selected_template)
                slack.update(template_data)
                st.session_state.unsaved_changes = True
                st.rerun()
    
    with col2:
        st.info("Choose between simple deployment messages or complex block-based messages")
    
    # Message type selection - default based on existing data
    has_blocks = 'blocks' in slack and slack['blocks']
    has_simple = 'deployment_message' in slack
    
    # Set default based on existing data
    if has_blocks and not has_simple:
        default_index = 1  # Block-based Message
    else:
        default_index = 0  # Simple Message
        
    message_type = st.radio(
        "Message Type", 
        ["Simple Message", "Block-based Message"], 
        index=default_index,
        key=f"slack_type_{st.session_state.current_scenario_id}"
    )
    
    if message_type == "Simple Message":
        deployment_message = st.text_input(
            "Deployment Message", 
            value=slack.get('deployment_message', 'Bug {jira_bug_id} has been deployed to production.'),
            key=f"slack_simple_{st.session_state.current_scenario_id}"
        )
        if deployment_message != slack.get('deployment_message', ''):
            slack['deployment_message'] = deployment_message
            # Remove blocks if switching to simple
            if 'blocks' in slack:
                del slack['blocks']
            st.session_state.unsaved_changes = True
    
    else:  # Block-based
        st.markdown("**Slack Blocks (JSON)**")
        current_blocks = slack.get('blocks', [])
        blocks_json = st.text_area(
            "Blocks JSON", 
            value=json.dumps(current_blocks, indent=2), 
            height=400,
            key=f"slack_blocks_{st.session_state.current_scenario_id}"
        )
        
        try:
            blocks_data = json.loads(blocks_json)
            
            # Validate that blocks_data is a list
            if not isinstance(blocks_data, list):
                st.error("Slack blocks must be a JSON array (list)")
                return
            
            # Validate that each block is a dictionary
            for i, block in enumerate(blocks_data):
                if not isinstance(block, dict):
                    st.error(f"Block {i} must be a JSON object (dictionary), got {type(block).__name__}")
                    return
            
            slack['blocks'] = blocks_data
            # Remove simple message if switching to blocks
            if 'deployment_message' in slack:
                del slack['deployment_message']
            st.session_state.unsaved_changes = True
            
            # Show preview - make it expandable and scrollable
            with st.expander("💬 Slack Message Preview", expanded=True):
                slack_preview_html = render_slack_preview(blocks_data)
                st.components.v1.html(slack_preview_html, height=500, scrolling=True)
            
        except json.JSONDecodeError as e:
            st.error(f"Invalid JSON format: {str(e)}")
        except Exception as e:
            st.error(f"Error processing Slack blocks: {str(e)}")

def render_slack_preview(blocks: List[Dict]) -> str:
    """Render Slack blocks as HTML preview."""
    import re
    
    html = """
    <div style="background: #f8f8f8; padding: 20px; border-radius: 8px; font-family: Slack-Lato, Slack-Fractions, appleLogo, sans-serif; max-width: 600px; font-size: 15px; line-height: 1.46668; color: #1d1c1d;">
    """
    
    # Ensure blocks is a list and handle edge cases
    if not isinstance(blocks, list):
        html += '<div style="color: red; padding: 10px;">Error: Invalid blocks format</div>'
        html += "</div>"
        return html
    
    for block in blocks:
        # Skip if block is not a dictionary
        if not isinstance(block, dict):
            continue
        if block.get('type') == 'section':
            # Check if this section has fields (grid layout) or just text
            if 'fields' in block:
                # Render fields in a grid layout
                html += '<div style="background: white; padding: 16px; border-radius: 6px; margin: 8px 0; border-left: 4px solid #2eb886; box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);">'
                html += '<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">'
                preview_vars = get_preview_variables()
                for field in block['fields']:
                    text = field.get('text', '')
                    text = substitute_variables(text, preview_vars)
                    # Convert markdown formatting to HTML (Slack uses font-weight: 700 for bold)
                    # Handle **bold** (double asterisk)
                    text = re.sub(r'\*\*(.*?)\*\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                    # Handle *bold* (single asterisk)
                    text = re.sub(r'\*(.*?)\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                    text = text.replace('\n', '<br>')
                    # Convert Slack links to HTML
                    text = re.sub(r'<([^|>]+)\|([^>]+)>', r'<a href="\1" style="color: #1264a3; text-decoration: none;">\2</a>', text)
                    # Convert emoji codes to actual emoji
                    text = convert_slack_emoji_to_unicode(text)
                    html += f'<div style="font-size: 14px; line-height: 1.46668; color: #1d1c1d; font-weight: 400;">{text}</div>'
                html += '</div></div>'
            else:
                # Regular section with text
                text = block.get('text', {}).get('text', '')
                preview_vars = get_preview_variables()
                text = substitute_variables(text, preview_vars)
                # Convert markdown formatting to HTML (Slack uses font-weight: 700 for bold)
                # Handle **bold** (double asterisk)
                text = re.sub(r'\*\*(.*?)\*\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                # Handle *bold* (single asterisk)
                text = re.sub(r'\*(.*?)\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                text = text.replace('\n', '<br>')
                # Convert emoji codes to actual emoji
                text = convert_slack_emoji_to_unicode(text)
                
                # Check if section has an accessory (button, etc.)
                accessory_html = ''
                if 'accessory' in block:
                    accessory = block['accessory']
                    if accessory.get('type') == 'button':
                        button_text = accessory.get('text', {}).get('text', 'Button')
                        button_url = accessory.get('url', '#')
                        button_style = accessory.get('style', 'default')
                        
                        # Set button color based on style
                        if button_style == 'danger':
                            button_color = '#e01e5a'
                        elif button_style == 'primary':
                            button_color = '#007a5a'
                        else:
                            button_color = '#4a4a4a'
                        
                        accessory_html = f"""
                        <div style="margin-top: 12px;">
                            <a href="{button_url}" style="background-color: {button_color}; color: white; padding: 8px 16px; border-radius: 4px; text-decoration: none; font-size: 14px; display: inline-block;">{button_text}</a>
                        </div>
                        """
                
                html += f"""
                <div style="margin: 8px 0; padding: 12px; background: white; border-radius: 6px; border-left: 4px solid #2eb886; box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24); font-size: 15px; line-height: 1.46668; color: #1d1c1d; font-weight: 400;">
                    {text}
                    {accessory_html}
                </div>
                """
        elif block.get('type') == 'divider':
            html += '<hr style="border: none; border-top: 1px solid #e8e8e8; margin: 16px 0; opacity: 0.7;">'
        elif block.get('type') == 'header':
            # Handle header blocks
            text = block.get('text', {}).get('text', '')
            preview_vars = get_preview_variables()
            text = substitute_variables(text, preview_vars)
            text = convert_slack_emoji_to_unicode(text)
            
            html += f"""
            <div style="margin: 8px 0; padding: 16px; background: white; border-radius: 6px; border-left: 4px solid #2eb886; box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);">
                <h1 style="font-size: 24px; font-weight: 700; margin: 0; color: #1d1c1d; line-height: 1.2;">{text}</h1>
            </div>
            """
        elif block.get('type') == 'context':
            # Handle context blocks
            elements = block.get('elements', [])
            if elements:
                html += '<div style="margin: 8px 0; padding: 8px 12px; background: white; border-radius: 6px; border-left: 4px solid #e8e8e8;">'
                for element in elements:
                    if isinstance(element, dict) and element.get('type') == 'mrkdwn':
                        text = element.get('text', '')
                        preview_vars = get_preview_variables()
                        text = substitute_variables(text, preview_vars)
                        text = convert_slack_emoji_to_unicode(text)
                        # Convert markdown formatting to HTML
                        text = re.sub(r'\*\*(.*?)\*\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                        text = re.sub(r'\*(.*?)\*', r'<strong style="font-weight: 700;">\1</strong>', text)
                        text = text.replace('\n', '<br>')
                        html += f'<div style="font-size: 12px; color: #616061; line-height: 1.46668;">{text}</div>'
                html += '</div>'
    
    html += "</div>"
    return html

def convert_slack_emoji_to_unicode(text: str) -> str:
    """Convert Slack emoji codes to Unicode emoji characters."""
    emoji_map = {
        ':white_check_mark:': '✅',
        ':computer:': '💻',
        ':bank:': '🏦',
        ':alarm_clock:': '⏰',
        ':clock3:': '🕒',
        ':page_facing_up:': '📄',
        ':link:': '🔗',
        ':rocket:': '🚀',
        ':bug:': '🐛',
        ':warning:': '⚠️',
        ':heavy_check_mark:': '✔️',
        ':x:': '❌',
        ':gear:': '⚙️',
        ':wrench:': '🔧',
        ':hammer:': '🔨',
        ':tool:': '🛠️',
        ':construction:': '🚧',
        ':fire:': '🔥',
        ':zap:': '⚡',
        ':bulb:': '💡',
        ':mag:': '🔍',
        ':chart_with_upwards_trend:': '📈',
        ':chart_with_downwards_trend:': '📉',
        ':bar_chart:': '📊',
        ':memo:': '📝',
        ':clipboard:': '📋',
        ':file_folder:': '📁',
        ':inbox_tray:': '📥',
        ':outbox_tray:': '📤',
        ':email:': '📧',
        ':telephone_receiver:': '📞',
        ':mobile_phone:': '📱',
        ':exclamation:': '❗',
        ':question:': '❓',
        ':information_source:': 'ℹ️',
        ':speech_balloon:': '💬',
        ':thought_balloon:': '💭',
        ':thumbsup:': '👍',
        ':thumbsdown:': '👎',
        ':clap:': '👏',
        ':raised_hand:': '✋',
        ':point_right:': '👉',
        ':point_left:': '👈',
        ':point_up:': '👆',
        ':point_down:': '👇',
        ':eyes:': '👀',
        ':heart:': '❤️',
        ':broken_heart:': '💔',
        ':green_heart:': '💚',
        ':yellow_heart:': '💛',
        ':blue_heart:': '💙',
        ':purple_heart:': '💜',
        ':black_heart:': '🖤',
        ':white_heart:': '🤍',
        ':orange_heart:': '🧡',
        ':star:': '⭐',
        ':star2:': '🌟',
        ':sparkles:': '✨',
        ':boom:': '💥',
        ':collision:': '💥',
        ':dizzy:': '💫',
        ':sweat_drops:': '💦',
        ':dash:': '💨',
        ':snowflake:': '❄️',
        ':cloud:': '☁️',
        ':sunny:': '☀️',
        ':partly_sunny:': '⛅',
        ':umbrella:': '☂️',
        ':lock:': '🔒',
        ':unlock:': '🔓',
        ':key:': '🔑',
        ':shield:': '🛡️'
    }
    
    # Replace emoji codes with Unicode emoji
    for code, emoji in emoji_map.items():
        text = text.replace(code, emoji)
    
    return text

def edit_strudel(scenario: Dict):
    """Edit Strudel content."""
    st.subheader("Strudel Configuration")
    
    if 'strudel' not in scenario:
        scenario['strudel'] = {}
    
    strudel = scenario['strudel']
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        template = st.text_input(
            "L1 Response Template", 
            value=strudel.get('l1_response_template', f"scenario_{st.session_state.current_scenario_id}_l1_response"),
            key=f"strudel_template_{st.session_state.current_scenario_id}"
        )
        if template != strudel.get('l1_response_template', ''):
            strudel['l1_response_template'] = template
            st.session_state.unsaved_changes = True
    
    with col2:
        st.info("💡 L1 responses are posted to FreshDesk tickets by Strudel")
    
    # L1 Response Content (rendered in FreshDesk)
    st.markdown("**Strudel L1 Response (HTML) - Rendered in FreshDesk**")
    l1_response = st.text_area(
        "L1 Response Content", 
        value=strudel.get('l1_response', ''), 
        height=300, 
        key=f"strudel_l1_{st.session_state.current_scenario_id}",
        help="This HTML content will be posted to the FreshDesk ticket as Strudel's automated L1 response"
    )
    if l1_response != strudel.get('l1_response', ''):
        strudel['l1_response'] = l1_response
        st.session_state.unsaved_changes = True
    
    # Preview of L1 response
    if l1_response:
        with st.expander("🔍 L1 Response Preview (as it appears in FreshDesk)", expanded=False):
            # Substitute variables for preview
            preview_vars = get_preview_variables()
            preview_content = substitute_variables(l1_response, preview_vars)
            st.components.v1.html(f"""
            <div style="font-family: Arial, sans-serif; padding: 20px; border: 1px solid #ddd; border-radius: 6px; background: #f8f9fa; max-height: 500px; overflow-y: auto;">
                {preview_content}
            </div>
            """, height=400, scrolling=True)

def show_preview(scenario: Dict):
    """Show comprehensive preview of the scenario."""
    st.subheader("Scenario Preview")
    
    preview_vars = get_preview_variables()
    
    # Preview tabs
    preview_tabs = st.tabs(["📧 FreshDesk", "🐛 Jira", "💬 Slack", "📋 JSON Export"])
    
    with preview_tabs[0]:
        st.markdown("### FreshDesk Ticket Preview")
        if 'freshdesk' in scenario:
            fd = scenario['freshdesk']
            st.markdown(f"**Summary:** {fd.get('summary', 'No summary')}")
            
            if fd.get('description'):
                with st.expander("📧 FreshDesk Description", expanded=True):
                    st.components.v1.html(f"""
                    <div style="font-family: Arial, sans-serif; padding: 20px; border: 1px solid #ddd; border-radius: 6px; background: white; max-height: 600px; overflow-y: auto;">
                        {fd['description']}
                    </div>
                    """, height=400, scrolling=True)
            
            if fd.get('random_summaries'):
                with st.expander("📝 Random Summaries", expanded=False):
                    for i, summary in enumerate(fd['random_summaries'][:10], 1):
                        st.write(f"{i}. {summary}")
                    if len(fd['random_summaries']) > 10:
                        st.write(f"... and {len(fd['random_summaries']) - 10} more")
            
            # Show Strudel L1 Response (from strudel section, but displayed here since it renders in FreshDesk)
            if 'strudel' in scenario and scenario['strudel'].get('l1_response'):
                with st.expander("🤖 Strudel L1 Response (Posted to FreshDesk)", expanded=True):
                    preview_vars = get_preview_variables()
                    l1_content = substitute_variables(scenario['strudel']['l1_response'], preview_vars)
                    st.components.v1.html(f"""
                    <div style="font-family: Arial, sans-serif; padding: 20px; border: 1px solid #ddd; border-radius: 6px; background: #f8f9fa; max-height: 500px; overflow-y: auto;">
                        {l1_content}
                    </div>
                    """, height=300, scrolling=True)
            else:
                with st.expander("🤖 Strudel L1 Response (Posted to FreshDesk)", expanded=False):
                    st.info("No Strudel L1 response configured for this scenario. You can add one in the Strudel editor tab.")
    
    with preview_tabs[1]:
        st.markdown("### Jira Ticket Preview")
        if 'jira' in scenario:
            jira = scenario['jira']
            st.markdown(f"**Title:** {jira.get('title', 'No title')}")
            
            if jira.get('description'):
                with st.expander("🐛 Jira Description (ADF)", expanded=True):
                    jira_html = adf_to_preview_html(jira['description'])
                    st.components.v1.html(f"""
                    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto; padding: 20px; background: #f4f5f7; border-radius: 6px; max-height: 700px; overflow-y: auto;">
                        <div style="background: white; padding: 20px; border-radius: 6px; border: 1px solid #dfe1e6;">
                            {jira_html}
                        </div>
                    </div>
                    """, height=500, scrolling=True)
    
    with preview_tabs[2]:
        st.markdown("### Slack Message Preview")
        if 'slack' in scenario:
            slack = scenario['slack']
            if 'blocks' in slack:
                with st.expander("💬 Slack Blocks Message", expanded=True):
                    slack_html = render_slack_preview(slack['blocks'])
                    st.components.v1.html(slack_html, height=500, scrolling=True)
            elif 'deployment_message' in slack:
                with st.expander("💬 Simple Slack Message", expanded=True):
                    message = substitute_variables(slack['deployment_message'], preview_vars)
                    st.code(message, language="text")
    
    with preview_tabs[3]:
        st.markdown("### JSON Export")
        
        with st.expander("📋 Scenario JSON Configuration", expanded=True):
            st.json(scenario)
        
        with st.expander("📄 Raw JSON for Copy/Paste", expanded=False):
            json_text = json.dumps(scenario, indent=2)
            st.code(json_text, language="json")
            
            # Copy instructions
            st.info("💡 **Tip:** Use Ctrl+A then Ctrl+C to copy the JSON above")

def save_current_scenario():
    """Save the current scenario."""
    scenario_id = st.session_state.current_scenario_id
    scenario = st.session_state.config_manager.get_scenario(scenario_id)
    
    if st.session_state.config_manager.save_scenario(scenario_id, scenario):
        st.success("✅ Scenario saved successfully!")
        st.session_state.unsaved_changes = False
    else:
        st.error("❌ Failed to save scenario")

if __name__ == "__main__":
    main()
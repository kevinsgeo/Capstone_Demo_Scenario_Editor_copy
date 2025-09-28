# Multi-Scenario Editor

A Streamlit-based WYSIWYG editor for managing demo scenarios.

## Features

- 📝 **Visual Editing**: Edit scenario content with live preview
- 🔍 **Multi-format Preview**: See how content renders in FreshDesk, Jira, and Slack
- 📋 **Template System**: Use predefined templates for common content types
- ✅ **Validation**: Real-time content validation and error checking
- 🔄 **Live Updates**: Changes appear instantly in preview panes
- 📤 **Export**: Save directly to scenarios_config.json format

## Installation

```bash
# From the multi_scenario folder
pip install -r editor/requirements.txt
```

## Usage

```bash
# Run the editor
streamlit run editor/scenario_editor.py
```

The editor will open in your browser at `http://localhost:8501`

## Features Overview

### Content Types Supported
- **FreshDesk**: HTML content with rich text editing
- **Jira**: ADF content with Markdown conversion
- **Slack**: Block-based messages with visual builder
- **Strudel**: Template-based responses

### Preview Modes
- **Side-by-side**: Edit and preview simultaneously
- **Full Preview**: See content exactly as it appears in target applications
- **Variable Substitution**: Preview with actual values filled in
- **Mobile/Desktop**: Responsive preview modes

### Templates
- **Jira Templates**: Bug reports, investigations, feature requests
- **Slack Templates**: Simple/complex deployment messages
- **FreshDesk Templates**: Common support scenarios

## File Structure

- `scenario_editor.py` - Main Streamlit application
- `utils/editor_helpers.py` - Core editing utilities
- `utils/adf_converter.py` - ADF ↔ Markdown conversion
- `utils/templates.py` - Template management system
- `requirements.txt` - Python dependencies

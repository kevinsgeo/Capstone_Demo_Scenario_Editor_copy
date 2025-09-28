"""
Conversion utilities between Atlassian Document Format (ADF) and Markdown/HTML.
"""
import json
import re
from typing import Dict, List, Any, Optional

# Mapping of 4-byte Unicode characters to safe 3-byte alternatives
# This prevents Jira API issues with 4-byte Unicode characters (JRASERVER-44069)
FOUR_BYTE_UNICODE_REPLACEMENTS = {
    # Checkmarks and status indicators
    '✅': '☑',  # White heavy check mark (U+2705) -> Ballot box with check (U+2611)
    '❌': '☒',  # Cross mark (U+274C) -> Ballot box with X (U+2612)
    '⭐': '★',  # Star (U+2B50) -> Black star (U+2605)
    '🔥': '[FIRE]',  # Fire (U+1F525) -> Text alternative
    '⚠️': '⚠',  # Warning (U+26A0 + U+FE0F) -> Warning (U+26A0)
    
    # Common emojis that cause issues
    '🚨': '[!]',    # Rotating light (U+1F6A8) -> Text alternative
    '📊': '[CHART]', # Bar chart (U+1F4CA) -> Text alternative  
    '📄': '[DOC]',   # Page facing up (U+1F4C4) -> Text alternative
    '🔄': '[SYNC]',  # Counterclockwise arrows (U+1F504) -> Text alternative
    '📋': '[LIST]',  # Clipboard (U+1F4CB) -> Text alternative
    '📸': '[IMG]',   # Camera with flash (U+1F4F8) -> Text alternative
    '🧪': '[TEST]', # Test tube (U+1F9EA) -> Text alternative
    '🎯': '[TARGET]', # Direct hit (U+1F3AF) -> Text alternative
    '🛠️': '[TOOL]', # Hammer and wrench (U+1F6E0 + U+FE0F) -> Text alternative
    '⏰': '[TIME]', # Alarm clock (U+23F0) -> Text alternative
    '💡': '[IDEA]', # Light bulb (U+1F4A1) -> Text alternative
    '🔍': '[SEARCH]', # Magnifying glass (U+1F50D) -> Text alternative
    '📝': '[NOTE]', # Memo (U+1F4DD) -> Text alternative
    '🔗': '[LINK]', # Link (U+1F517) -> Text alternative
    '📦': '[PKG]',  # Package (U+1F4E6) -> Text alternative
    '🚀': '[LAUNCH]', # Rocket (U+1F680) -> Text alternative
    '💻': '[COMP]', # Laptop (U+1F4BB) -> Text alternative
    '🖥️': '[DESK]', # Desktop computer (U+1F5A5 + U+FE0F) -> Text alternative
    '📱': '[PHONE]', # Mobile phone (U+1F4F1) -> Text alternative
    '🌐': '[WEB]',  # Globe with meridians (U+1F310) -> Text alternative
    '🔧': '[CONFIG]', # Wrench (U+1F527) -> Text alternative
    '⚙️': '[GEAR]', # Gear (U+2699 + U+FE0F) -> Text alternative
    '🔒': '[LOCK]', # Lock (U+1F512) -> Text alternative
    '🔓': '[UNLOCK]', # Unlock (U+1F513) -> Text alternative
    '🎉': '[PARTY]', # Party popper (U+1F389) -> Text alternative
    '🎊': '[CONFETTI]', # Confetti ball (U+1F38A) -> Text alternative
    '👍': '[+1]',   # Thumbs up (U+1F44D) -> Text alternative
    '👎': '[-1]',   # Thumbs down (U+1F44E) -> Text alternative
    '👀': '[EYES]', # Eyes (U+1F440) -> Text alternative
    '🤔': '[THINK]', # Thinking face (U+1F914) -> Text alternative
    '😀': ':)',     # Grinning face (U+1F600) -> ASCII emoticon
    '😍': '<3',     # Smiling face with heart-eyes (U+1F60D) -> ASCII heart
    '😢': ':(',     # Crying face (U+1F622) -> ASCII emoticon
    '🤖': '[BOT]',  # Robot (U+1F916) -> Text alternative
}

def sanitize_four_byte_unicode(text: str) -> str:
    """
    Replace 4-byte Unicode characters with safe 3-byte alternatives.
    
    This prevents Jira API issues with 4-byte Unicode characters (JRASERVER-44069).
    Many emojis use 4-byte encoding which can cause truncation in Jira.
    
    Args:
        text: Input text that may contain 4-byte Unicode characters
        
    Returns:
        Text with 4-byte Unicode characters replaced with safe alternatives
    """
    if not text:
        return text
    
    # First, apply known replacements from our mapping
    sanitized = text
    for four_byte_char, replacement in FOUR_BYTE_UNICODE_REPLACEMENTS.items():
        sanitized = sanitized.replace(four_byte_char, replacement)
    
    # Then, find and replace any remaining 4-byte characters
    result = []
    for char in sanitized:
        # Check if character requires 4 bytes in UTF-8
        if len(char.encode('utf-8')) > 3:
            # Replace with a safe generic placeholder
            result.append('[?]')
        else:
            result.append(char)
    
    return ''.join(result)

def is_four_byte_unicode(char: str) -> bool:
    """Check if a character requires 4 bytes in UTF-8 encoding."""
    return len(char.encode('utf-8')) > 3

def sanitize_adf_content(adf_content: Dict) -> Dict:
    """
    Recursively sanitize ADF content to remove 4-byte Unicode characters.
    
    This processes all text nodes in an ADF structure and replaces problematic
    Unicode characters with safe alternatives.
    
    Args:
        adf_content: ADF content dictionary
        
    Returns:
        Sanitized ADF content with 4-byte Unicode characters replaced
    """
    if not isinstance(adf_content, dict):
        return adf_content
    
    # Create a deep copy to avoid modifying the original
    import copy
    sanitized = copy.deepcopy(adf_content)
    
    # If this is a text node, sanitize its text content AND fix raw markdown
    if sanitized.get('type') == 'text' and 'text' in sanitized:
        original_text = sanitized['text']
        marks = sanitized.get('marks', [])
        
        # First, sanitize Unicode
        sanitized_text = sanitize_four_byte_unicode(original_text)
        
        # Just update the text with Unicode sanitization
        sanitized['text'] = sanitized_text
        
        # Log if Unicode changes were made
        if original_text != sanitized_text:
            print(f"🔧 Sanitized Unicode: '{original_text[:50]}...' -> '{sanitized_text[:50]}...'")
    
    # Recursively process content arrays
    if 'content' in sanitized and isinstance(sanitized['content'], list):
        sanitized['content'] = [sanitize_adf_content(item) for item in sanitized['content']]
    
    # Handle other nested structures
    for key, value in sanitized.items():
        if isinstance(value, dict):
            sanitized[key] = sanitize_adf_content(value)
        elif isinstance(value, list):
            sanitized[key] = [sanitize_adf_content(item) if isinstance(item, dict) else item for item in value]
    
    return sanitized

def sanitize_adf_for_jira(adf_content: Dict) -> Dict:
    """
    Public function to sanitize ADF content for Jira API compatibility.
    
    This is the main function to call when preparing ADF content for Jira.
    It removes all 4-byte Unicode characters that can cause API truncation.
    
    Args:
        adf_content: ADF content dictionary
        
    Returns:
        Sanitized ADF content safe for Jira API
    """
    return sanitize_adf_content(adf_content)

def adf_to_markdown(adf_content: Dict) -> str:
    """Convert ADF JSON to Markdown string."""
    if not adf_content or 'content' not in adf_content:
        return ""
    
    markdown_parts = []
    
    for content_block in adf_content.get('content', []):
        md_block = _convert_adf_block_to_markdown(content_block)
        if md_block:
            markdown_parts.append(md_block)
    
    return '\n\n'.join(markdown_parts)

def _convert_adf_block_to_markdown(block: Dict) -> str:
    """Convert a single ADF block to Markdown."""
    block_type = block.get('type')
    
    if block_type == 'paragraph':
        return _convert_paragraph_to_markdown(block)
    elif block_type == 'heading':
        level = block.get('attrs', {}).get('level', 1)
        text = _extract_text_from_content(block.get('content', []))
        return f"{'#' * level} {text}"
    elif block_type == 'bulletList':
        return _convert_bullet_list_to_markdown(block)
    elif block_type == 'orderedList':
        return _convert_ordered_list_to_markdown(block)
    elif block_type == 'codeBlock':
        language = block.get('attrs', {}).get('language', '')
        text = _extract_text_from_content(block.get('content', []))
        return f"```{language}\n{text}\n```"
    elif block_type == 'rule':
        return "---"
    else:
        # Fallback for unknown block types
        return _extract_text_from_content(block.get('content', []))

def _convert_paragraph_to_markdown(paragraph: Dict) -> str:
    """Convert ADF paragraph to Markdown."""
    md_parts = []
    
    for content in paragraph.get('content', []):
        if content.get('type') == 'text':
            text = content.get('text', '')
            marks = content.get('marks', [])
            
            # Apply formatting marks
            for mark in marks:
                if mark.get('type') == 'strong':
                    text = f"**{text}**"
                elif mark.get('type') == 'em':
                    text = f"*{text}*"
                elif mark.get('type') == 'code':
                    text = f"`{text}`"
                elif mark.get('type') == 'link':
                    href = mark.get('attrs', {}).get('href', '')
                    text = f"[{text}]({href})"
            
            md_parts.append(text)
        elif content.get('type') == 'hardBreak':
            md_parts.append('  \n')  # Markdown line break
    
    return ''.join(md_parts)

def _convert_bullet_list_to_markdown(bullet_list: Dict) -> str:
    """Convert ADF bullet list to Markdown."""
    items = []
    for item in bullet_list.get('content', []):
        item_text = _extract_text_from_content(item.get('content', []))
        items.append(f"- {item_text}")
    return '\n'.join(items)

def _convert_ordered_list_to_markdown(ordered_list: Dict) -> str:
    """Convert ADF ordered list to Markdown."""
    items = []
    start = ordered_list.get('attrs', {}).get('order', 1)
    
    for i, item in enumerate(ordered_list.get('content', []), start=start):
        item_text = _extract_text_from_content(item.get('content', []))
        items.append(f"{i}. {item_text}")
    return '\n'.join(items)

def _extract_text_from_content(content_list: List[Dict]) -> str:
    """Extract plain text from ADF content."""
    text_parts = []
    
    for content in content_list:
        if content.get('type') == 'text':
            text_parts.append(content.get('text', ''))
        elif content.get('type') == 'paragraph':
            text_parts.append(_extract_text_from_content(content.get('content', [])))
    
    return ''.join(text_parts)

def markdown_to_adf(markdown_text: str) -> Dict:
    """Convert Markdown string to ADF JSON."""
    # First, sanitize the input text to prevent 4-byte Unicode issues
    sanitized_markdown = sanitize_four_byte_unicode(markdown_text)
    
    lines = sanitized_markdown.split('\n')
    content_blocks = []
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            i += 1
            continue
        
        # Headers
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            text = line.lstrip('#').strip()
            header_content = _parse_inline_markdown(text)
            content_blocks.append({
                "type": "heading",
                "attrs": {"level": level},
                "content": header_content
            })
        
        # Horizontal rule
        elif line in ['---', '***', '___']:
            content_blocks.append({"type": "rule"})
        
        # Code blocks
        elif line.startswith('```'):
            language = line[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            content_blocks.append({
                "type": "codeBlock",
                "attrs": {"language": language},
                "content": [{"type": "text", "text": '\n'.join(code_lines)}]
            })
        
        # Bullet lists
        elif line.startswith('- ') or line.startswith('* '):
            list_items = []
            while i < len(lines) and (lines[i].startswith('- ') or lines[i].startswith('* ')):
                item_text = lines[i][2:].strip()
                list_items.append({
                    "type": "listItem",
                    "content": [{
                        "type": "paragraph",
                        "content": _parse_inline_markdown(item_text)
                    }]
                })
                i += 1
            i -= 1  # Back up one since we'll increment at end of loop
            content_blocks.append({
                "type": "bulletList",
                "content": list_items
            })
        
        # Regular paragraphs
        else:
            content_blocks.append({
                "type": "paragraph",
                "content": _parse_inline_markdown(line)
            })
        
        i += 1
    
    return {
        "version": 1,
        "type": "doc",
        "content": content_blocks
    }

def _parse_inline_markdown(text: str) -> List[Dict]:
    """Parse inline Markdown formatting including bold and italic."""
    import re
    
    # Use regex to parse markdown more reliably
    # Pattern matches: **bold**, *italic*, `code`, [link](url)
    markdown_pattern = re.compile(r'(\*\*.*?\*\*|\*.*?\*|`.*?`|\[.*?\]\(.*?\))')
    
    content = []
    last_end = 0
    
    for match in markdown_pattern.finditer(text):
        start_pos = match.start()
        end_pos = match.end()
        matched_text = match.group(1)
        
        # Add any text before this match
        if start_pos > last_end:
            plain_text = sanitize_four_byte_unicode(text[last_end:start_pos])
            if plain_text:
                content.append({"type": "text", "text": plain_text})
        
        # Process the matched formatting
        if matched_text.startswith('**') and matched_text.endswith('**'):
            # Bold formatting
            bold_text = sanitize_four_byte_unicode(matched_text[2:-2])
            content.append({
                "type": "text",
                "text": bold_text,
                "marks": [{"type": "strong"}]
            })
        elif matched_text.startswith('*') and matched_text.endswith('*') and not matched_text.startswith('**'):
            # Italic formatting (but not bold)
            italic_text = sanitize_four_byte_unicode(matched_text[1:-1])
            content.append({
                "type": "text",
                "text": italic_text,
                "marks": [{"type": "em"}]
            })
        elif matched_text.startswith('`') and matched_text.endswith('`'):
            # Code formatting
            code_text = sanitize_four_byte_unicode(matched_text[1:-1])
            content.append({
                "type": "text",
                "text": code_text,
                "marks": [{"type": "code"}]
            })
        elif matched_text.startswith('[') and '](' in matched_text and matched_text.endswith(')'):
            # Link formatting
            link_pattern = re.match(r'\[(.*?)\]\((.*?)\)', matched_text)
            if link_pattern:
                link_text = sanitize_four_byte_unicode(link_pattern.group(1))
                link_url = link_pattern.group(2)  # Don't sanitize URLs
                content.append({
                    "type": "text",
                    "text": link_text,
                    "marks": [{"type": "link", "attrs": {"href": link_url}}]
                })
            else:
                # Fallback if link parsing fails
                content.append({"type": "text", "text": sanitize_four_byte_unicode(matched_text)})
        else:
            # Fallback for unrecognized patterns
            content.append({"type": "text", "text": sanitize_four_byte_unicode(matched_text)})
        
        last_end = end_pos
    
    # Add any remaining text after the last match
    if last_end < len(text):
        remaining_text = sanitize_four_byte_unicode(text[last_end:])
        if remaining_text:
            content.append({"type": "text", "text": remaining_text})
    
    # If no content was processed, return the original text (sanitized)
    if not content:
        content = [{"type": "text", "text": sanitize_four_byte_unicode(text)}]
    
    return content

def adf_to_preview_html(adf_content: Dict) -> str:
    """Convert ADF to HTML for preview purposes."""
    if not adf_content or 'content' not in adf_content:
        return ""
    
    html_parts = []
    
    for content_block in adf_content.get('content', []):
        html_block = _convert_adf_block_to_html(content_block)
        if html_block:
            html_parts.append(html_block)
    
    return ''.join(html_parts)

def _convert_adf_block_to_html(block: Dict) -> str:
    """Convert a single ADF block to HTML."""
    block_type = block.get('type')
    
    if block_type == 'paragraph':
        content_html = _convert_content_to_html(block.get('content', []))
        return f'<p>{content_html}</p>'
    elif block_type == 'heading':
        level = block.get('attrs', {}).get('level', 1)
        content_html = _convert_content_to_html(block.get('content', []))
        return f'<h{level}>{content_html}</h{level}>'
    elif block_type == 'bulletList':
        items_html = []
        for item in block.get('content', []):
            item_content = _convert_content_to_html(item.get('content', [{}])[0].get('content', []))
            items_html.append(f'<li>{item_content}</li>')
        return f'<ul>{"".join(items_html)}</ul>'
    elif block_type == 'orderedList':
        items_html = []
        for item in block.get('content', []):
            item_content = _convert_content_to_html(item.get('content', [{}])[0].get('content', []))
            items_html.append(f'<li>{item_content}</li>')
        return f'<ol>{"".join(items_html)}</ol>'
    elif block_type == 'codeBlock':
        language = block.get('attrs', {}).get('language', '')
        text = _extract_text_from_content(block.get('content', []))
        return f'<pre><code class="language-{language}">{text}</code></pre>'
    elif block_type == 'rule':
        return '<hr>'
    else:
        return _convert_content_to_html(block.get('content', []))

def _convert_content_to_html(content_list: List[Dict]) -> str:
    """Convert ADF content list to HTML."""
    html_parts = []
    
    for content in content_list:
        if content.get('type') == 'text':
            text = content.get('text', '')
            marks = content.get('marks', [])
            
            # Apply formatting marks
            for mark in marks:
                if mark.get('type') == 'strong':
                    text = f"<strong>{text}</strong>"
                elif mark.get('type') == 'em':
                    text = f"<em>{text}</em>"
                elif mark.get('type') == 'code':
                    text = f"<code>{text}</code>"
                elif mark.get('type') == 'link':
                    href = mark.get('attrs', {}).get('href', '')
                    text = f'<a href="{href}">{text}</a>'
            
            # Post-process text to handle any remaining markdown syntax
            # This is needed for legacy content that wasn't properly converted to ADF marks
            if not marks:  # Only process if no ADF marks were applied
                import re
                # Convert **bold** to <strong>
                text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
                # Convert *italic* to <em> (but not **bold**)
                text = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', text)
                # Convert `code` to <code>
                text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
                # Convert [link](url) to <a>
                text = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', text)
            
            html_parts.append(text)
        elif content.get('type') == 'hardBreak':
            html_parts.append('<br>')
    
    return ''.join(html_parts)

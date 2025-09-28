import random
import os
import re

# Simplified demo data and answers for standalone operation
test_answer = {
    "answer_adf": {
        "version": 1,
        "type": "doc",
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": "this is valid adf"
                    }
                ]
            }
        ]
    }
}

# Simple fallback answers for each scenario
answers = {
    '1': {
        "meta": {"name": "answer1"},
        "answer_html": "<div><h3>Strudel Analysis Complete</h3><p>Based on the provided information, I've analyzed the issue and provided recommendations above.</p></div>"
    },
    '2': {
        "meta": {"name": "answer2"},
        "answer_html": "<div><h3>Strudel Analysis Complete</h3><p>Based on the provided information, I've analyzed the issue and provided recommendations above.</p></div>"
    },
    '3': {
        "meta": {"name": "answer3"},
        "answer_html": "<div><h3>Strudel Analysis Complete</h3><p>Based on the provided information, I've analyzed the issue and provided recommendations above.</p></div>"
    },
    '4': {
        "meta": {"name": "answer4"},
        "answer_html": "<div><h3>Strudel Analysis Complete</h3><p>Based on the provided information, I've analyzed the issue and provided recommendations above.</p></div>"
    },
    '5': {
        "meta": {"name": "answer5"},
        "answer_html": "<div><h3>Strudel Analysis Complete</h3><p>Based on the provided information, I've analyzed the issue and provided recommendations above.</p></div>"
    }
}

# Simplified demo issues
issues_for_demo = {
    "issues": [
        {
            "Client type": "Unknown",
            'summary': "Widget Price Update Issue - 'soft-cheese' widget not reflecting changes",
            "description": "Price updates for the 'soft-cheese' widget are not reflecting in the system.",
            "potential answers": [1, 2],
            "issue_id": 1
        },
        {
            "Client type": "Financial",
            "summary": "Identity Verification Timeout During Account Opening",
            "description": "Customers experiencing timeouts during identity verification step.",
            "potential answers": [2, 3],
            "issue_id": 2
        },
        {
            "Client type": "Drone",
            "summary": "Emergency Landing Due to Battery Critical Alert (4 minutes flight time)",
            "description": "Drone emergency landing after 4 minutes due to battery critical alert.",
            "potential answers": [3, 4],
            "issue_id": 3
        }
    ]
}

class StrudelAccessor():
    def __init__(self, ticketing_system_accessor):
        self.accessor = ticketing_system_accessor

    def generate_answer(self, all_fields, issue_key, attachments, answer={}, scenario_number=None):
        # print(f'generating answer to issue {issue_key}')
        attachment_id = None
        if answer == {}:
            answer = self._get_answer_for_fields(all_fields)
        
        # For scenarios 2 and 3, handle image attachments specially by embedding them inline
        if scenario_number == 2 and 'answer_html' in answer:
            # Upload images first and get their URLs, then embed in the HTML
            answer['answer_html'] = self._embed_images_inline_for_scenario_2(issue_key, answer['answer_html'])
        elif scenario_number == 3 and 'answer_html' in answer:
            # Upload images first and get their URLs, then embed in the HTML
            answer['answer_html'] = self._embed_images_inline_for_scenario_3(issue_key, answer['answer_html'])
        
        # Post the single comment with embedded images (no separate attachments)
        self.accessor.add_comment(issue_key, answer['answer_html'])
        return answer['meta']['name'], attachment_id

    def _embed_images_inline_for_scenario_3(self, issue_key, html_content):
        """Replace log samples with hosted image URLs - simple and reliable"""
        
        # Use hosted image URLs - much simpler!
        attachment_urls = {
            'current': 'https://i.imghippo.com/files/pwz8039RRA.png',      # NEW issue's log image
            'reference': 'https://i.imghippo.com/files/fuiS3386Cw.png'   # Legacy issue's log image
        }
        
        print("Using hosted image URLs for inline embedding")
        print(f"Current flight image: {attachment_urls['current']}")
        print(f"Reference flight image: {attachment_urls['reference']}")
        
        # Replace text log samples with inline images - single clean comment
        updated_html = self._replace_log_samples_with_inline_images(html_content, attachment_urls)
        print("Successfully embedded hosted images inline in HTML content")
        
        return updated_html

    def _embed_images_inline_for_scenario_2(self, issue_key, html_content):
        """Replace log samples with hosted image URLs for scenario 2 - simple and reliable"""
        
        # Use hosted image URL for scenario 2
        attachment_urls = {
            'identity_verification': 'https://i.imghippo.com/files/Cp1560PY.png'  # Identity verification log image
        }
        
        print("Using hosted image URLs for inline embedding (Scenario 2)")
        print(f"Identity verification image: {attachment_urls['identity_verification']}")
        
        # Replace text log samples with inline images - single clean comment
        updated_html = self._replace_log_samples_with_inline_images_scenario_2(html_content, attachment_urls)
        print("Successfully embedded hosted images inline in HTML content")
        
        return updated_html

    def _replace_log_samples_with_inline_images_scenario_2(self, html_content, attachment_urls):
        """Add embedded images alongside the existing <pre> log samples for scenario 2"""
        
        # Add image after the VALLEYCUIL log sample (keeping the original text)
        valleycuil_log_pattern = r'(<p>Client: VALLEYCUIL:</p>\s*<pre[^>]*>.*?\[2025-07-05 16:45:33\] ERROR IdentityVerificationService.*?</pre>)'
        if 'identity_verification' in attachment_urls:
            valleycuil_replacement = rf'''\1

<p><strong>Visual Analysis - Identity Verification Timeout Pattern:</strong></p>
<div style="text-align: center; margin: 10px 0;">
<img src="{attachment_urls['identity_verification']}" alt="Identity Verification Log Data" style="max-width: 800px; border: 1px solid #ccc; border-radius: 4px;">
</div>
<p><em>Chart visualization showing timeout failure pattern across multiple clients, confirming infrastructure-level issue with identity verification service.</em></p>'''
            
            html_content = re.sub(valleycuil_log_pattern, valleycuil_replacement, html_content, flags=re.DOTALL)
        
        return html_content

    def _replace_log_samples_with_inline_images(self, html_content, attachment_urls):
        """Replace the <pre> log samples with embedded images"""
        
        # Replace current flight log sample with embedded image
        current_log_pattern = r'<p>Current Flight \(2025-07-09\): </p>\s*<pre[^>]*>.*?\[255s\] SAFE_LANDING: Altitude=0m, Status=LANDED_SAFELY\s*</pre>'
        if 'current' in attachment_urls:
            current_replacement = f'''<p><strong>Current Flight (2025-07-09) - Battery Performance Visualization:</strong></p>
<div style="text-align: center; margin: 10px 0;">
<img src="{attachment_urls['current']}" alt="Current Flight Battery Data" style="max-width: 800px; border: 1px solid #ccc; border-radius: 4px;">
</div>
<p><em>Chart shows critical voltage drop from 16.8V to 9.6V within 240 seconds, triggering emergency landing protocol.</em></p>'''
            
            html_content = re.sub(current_log_pattern, current_replacement, html_content, flags=re.DOTALL)
        
        # Replace reference flight log sample with embedded image  
        reference_log_pattern = r'<p>Reference Flight \(Similar Pattern\):</p>\s*<pre[^>]*>.*?\[248s\] SAFE_LANDING: Altitude=0m, Status=LANDED_SAFELY\s*</pre>'
        if 'reference' in attachment_urls:
            reference_replacement = f'''<p><strong>Reference Flight (Similar Pattern) - Comparative Analysis:</strong></p>
<div style="text-align: center; margin: 10px 0;">
<img src="{attachment_urls['reference']}" alt="Reference Flight Battery Data" style="max-width: 800px; border: 1px solid #ccc; border-radius: 4px;">
</div>
<p><em>Similar voltage failure pattern from defective batch SKY-2024-BAT-001, confirming root cause analysis.</em></p>'''
            
            html_content = re.sub(reference_log_pattern, reference_replacement, html_content, flags=re.DOTALL)
        
        return html_content

    def _get_answer_for_fields(self, all_fields):
        answer = None
        summary_field = all_fields.get('summary', None)
        if summary_field is None:
            summary_field = all_fields.get('subject', None)
        
        # Try to match based on summary
        for issue in issues_for_demo['issues']:
            if summary_field and issue['summary'] in summary_field:
                answer = answers.get(str(random.choice(issue['potential answers'])), None)
                break
        
        # Fallback to a default answer if no match found
        if answer is None:
            answer = answers.get('1', test_answer)
        
        return answer

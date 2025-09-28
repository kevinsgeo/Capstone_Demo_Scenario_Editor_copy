from utils import _exit_demo
from accessors.strudel_accessor import StrudelAccessor

def _get_l1_response(scenario_config, jira_bug_url=None):
    """Get L1 response based on scenario configuration."""
    scenario_id = scenario_config['id']
    
    # First, try to get L1 response from the scenario config
    if 'strudel' in scenario_config and 'l1_response' in scenario_config['strudel']:
        l1_response = scenario_config['strudel']['l1_response']
        
        # Substitute variables if jira_bug_url is provided
        if jira_bug_url:
            # Extract bug ID from URL for display
            bug_id = jira_bug_url.split('/')[-1] if '/' in jira_bug_url else jira_bug_url
            l1_response = l1_response.replace('{jira_bug_url}', jira_bug_url)
            l1_response = l1_response.replace('{jira_bug_id}', bug_id)
        
        return l1_response
    
    # Fallback to hardcoded responses for backward compatibility
    if scenario_id == "1":
        l1_response = f"""
    <div style="font-family: Arial, sans-serif; font-size: 18px;">
    <h2><strong>Automated Diagnostic Summary:</strong></h2>

      <h3><strong>Log Analysis:</strong></h3>
    <ul>
    <li>
      The account AF765 is consistently 
      generating errors during price updates specifically when using the 'soft-cheese' widget.
    </li>
    <li>
    Another client, Account ID: BR432, is experiencing the same type of errors when 
    updating prices through the 'soft-cheese' widget, although they have not yet submitted a support ticket.
    </li>
    <li>
    Other pricing update operations using different widgets appear to be functioning correctly.
    </li>
    <li><p>Relevant Log Samples:</p>
<p>Client: AF765: </p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-06-14 10:42:17] ERROR PriceUpdateService - AccountID: AF765 - Widget: soft-cheese - Endpoint: /api/v2/pricing/update - Error: 404 Not Found - Message: Endpoint not recognized
</pre>

<p>Client: BR432:</p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-06-14 11:08:52] ERROR PriceUpdateService - AccountID: BR432 - Widget: soft-cheese - Endpoint: /api/v2/pricing/update - Error: 404 Not Found - Message: Endpoint not recognized
</pre>
</li>
</ul>

<h3><strong>Ralated Content:</strong></h3>
    <ul>
    <li>
    No other recent customer tickets have been submitted regarding pricing update failures.
    </li>
    <li>    
Engineering's Jira ticket from two weeks ago, titled 
<a href="{jira_bug_url}" target="_blank">"Redirect Endpoints – Including Pricing"</a>, 
may be related to this issue. However, the documentation provided in the ticket is not detailed 
enough to confirm whether the changes directly impact the 'soft-cheese' widget.
    </li>
    <li>
    Recent release notes mention "new endpoints to pricing", but the note lacks specificity 
    and does not clearly link to the issue observed.
    </li>
</ul>
<h3><strong>Recommendations:</strong></h3>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For the Client:
</div>
<ul>
  <li><strong>Acknowledge the issue immediately.</strong>. Here is a proposed response:
    <pre style="font-size: 14px; font-family: Arial, sans-serif;">
Dear [Client Name],
  
Thank you for reporting this issue. I fully understand  the impact on your business and want to assure you this has been given our highest priority.
We've confirmed the problem is specifically affecting price updates through the 'soft-cheese' widget. Other pricing functions are working as expected.

Our engineering team is actively investigating and this issue is being handled as urgent. I will keep you updated as soon as we have further progress.

Thank you for your patience, and please reach out if you have any immediate questions.

Kind regards,
Harish Make, 
Technical Support Engineer
Cheese-Online Support Team
    </pre>
</li>
</ul>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For Internal Follow-Up:
</div>
<ul>
  <li><strong>Escalate to Engineering immediately</strong> Here is a link to a proposed Jira bug with all the details: 
  <a href="{jira_bug_url}" target="_blank">Jira Ticket</a></li>
  <li> <strong>Post a Health Status Update:</strong>
Add an incident notice on the Cheese-Online Health page to proactively 
inform clients about the issue with the 'soft-cheese' widget price updates.

Suggested message:
  <pre style="font-size: 14px; font-family: Arial, sans-serif;">
  <strong>Status Update:</strong>
  We are experiencing an issue with the pricing update functionality. 
  We are actively investigating the issue and will provide an update as soon as possible.
  Thank you for your patience.
  
  Cheese-Online Support Team
  </pre>
  </li>
</ul>

  
</div>
"""
    elif scenario_id == "2":
        l1_response = f"""
<div style="font-family: Arial, sans-serif; font-size: 18px;">
<h2><strong>Automated Diagnostic Summary:</strong></h2>

  <h3><strong>Log Analysis:</strong></h3>
<ul>
<li>
  The account LAKEVIEWBANKWI is experiencing intermittent issues with online account opening process during identity verification step.
</li>
<li>
Another client, Account ID: VALLEYCUIL, is experiencing the same type of timeouts during identity verification, 
although they have not yet submitted a support ticket.
</li>
<li>
Other account opening operations bypassing identity verification appear to be functioning correctly.
</li>
<li><p>Relevant Log Samples:</p>
<p>Client: LAKEVIEWBANKWI: </p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-07-07 14:32:18] ERROR IdentityVerificationService - AccountID: LAKEVIEWBANKWI - API: Jumio - Endpoint: /verification/v1/verify - Error: Timeout after 30s - Message: No response from verification provider
</pre>

<p>Client: VALLEYCUIL:</p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-07-05 16:45:33] ERROR IdentityVerificationService - AccountID: VALLEYCUIL - API: Jumio - Endpoint: /verification/v1/verify - Error: Timeout after 30s - Message: No response from verification provider
</pre>
</li>
</ul>

<h3><strong>Related Content:</strong></h3>
<ul>
<li>
No other recent customer tickets have been submitted regarding identity verification failures.
</li>
<li>    
Engineering's Jira ticket from last month, titled 
<a href="{jira_bug_url}" target="_blank">"Timeout Configuration Review – Third Party APIs"</a>, 
may be related to this issue. However, the documentation provided in the ticket focuses on payment APIs 
rather than identity verification services.
</li>
<li>
Jumio status page shows no reported outages during incident timeframes, suggesting the issue may be 
related to our timeout configuration rather than their service availability.
</li>
</ul>
<h3><strong>Recommendations:</strong></h3>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For the Client:
</div>
<ul>
  <li><strong>Acknowledge the issue immediately.</strong> Here is a proposed response:
    <pre style="font-size: 14px; font-family: Arial, sans-serif;">
Dear Sarah,
  
Thank you for reporting this issue. I fully understand the impact on your new account acquisition goals and want to assure you this has been given our highest priority.

We've confirmed the problem is specifically affecting the identity verification step during account opening. Other account functions are working as expected.

Our engineering team is actively investigating and this issue is being handled as urgent. I will keep you updated as soon as we have further progress.

Thank you for your patience, and please reach out if you have any immediate questions.

Best regards,
Michael Chen
Technical Support Engineer
Midwest Financial Systems Support Team
    </pre>
</li>
</ul>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For Internal Follow-Up:
</div>
<ul>
  <li><strong>Escalate to Engineering immediately</strong> Here is a link to a proposed Jira bug with all the details: 
  <a href="{jira_bug_url}" target="_blank">Jira Ticket</a></li>
  <li> <strong>Post a Health Status Update:</strong>
Add an incident notice on the Midwest Financial Systems Status page to proactively 
inform clients about the intermittent identity verification issues.

Suggested message:
  <pre style="font-size: 14px; font-family: Arial, sans-serif;">
  <strong>Status Update:</strong>
  We are experiencing intermittent issues with the identity verification functionality during account opening. 
  We are actively investigating the issue and will provide an update as soon as possible.
  In the mean time, we recommend customers retry the account opening process in the unlikely event they experience this issue.
  Thank you for your patience.
  
  Midwest Financial Systems Support Team
  </pre>
  </li>
</ul>

  
</div>
"""
    elif scenario_id == "3":
        l1_response = f"""
<div style="font-family: Arial, sans-serif; font-size: 18px;">
<h2><strong>Automated Diagnostic Summary:</strong></h2>

  <h3><strong>Log Analysis:</strong></h3>
<ul>
<li>
  Customer Mike Chen (Chen Aerial Services) experienced a battery critical alert causing emergency landing on their SkyView R20 after 4 minutes of flight.
</li>
<li>
Battery serial number BAT-R20-240128-4471 matches the defective batch identified in our January 2025 recall program (Reference: SKY-2024-BAT-001).
</li>
<li>
Flight telemetry shows voltage drop from 16.8V to 9.6V within 240 seconds, consistent with 47 other resolved cases from the same batch.
</li>
<li><p>Relevant Log Samples:</p>
<p>Current Flight (2025-07-09): </p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[240s] BATTERY_CRITICAL: Voltage=9.6V, Current=35A, Temp=45C, Serial=BAT-R20-240128-4471
[241s] EMERGENCY_LANDING: Initiated due to battery critical threshold
[255s] SAFE_LANDING: Altitude=0m, Status=LANDED_SAFELY
</pre>

<p>Reference Flight (Similar Pattern):</p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[235s] BATTERY_CRITICAL: Voltage=9.8V, Current=33A, Temp=43C, Serial=BAT-R20-240128-3392
[236s] EMERGENCY_LANDING: Initiated due to battery critical threshold
[248s] SAFE_LANDING: Altitude=0m, Status=LANDED_SAFELY
</pre>
</li>
</ul>

<h3><strong>Related Content:</strong></h3>
<ul>
<li>
This is a known issue covered under our existing RMA program. No engineering escalation required.
</li>
<li>    
Engineering's Jira ticket 
<a href="{jira_bug_url}" target="_blank">"SKY-2024-BAT-001 - R20 Battery Recall (January 2025 Production Batch)"</a> 
contains the full resolution process and replacement procedures.
</li>
<li>
Customer records show Mike Chen did not respond to the original recall notification sent February 15, 2025. 
Contact information may need updating.
</li>
</ul>
<h3><strong>Recommendations:</strong></h3>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For the Customer:
</div>
<ul>
  <li><strong>Respond immediately with battery replacement offer.</strong> Here is a proposed response:
    <pre style="font-size: 14px; font-family: Arial, sans-serif;">
Hi Mike,

Thank you for reporting this incident. I'm glad to hear the emergency landing functioned correctly and there were no injuries.

I've analyzed your flight data and confirmed this is related to a known battery issue from our January 2025 production batch. Your battery (Serial: BAT-R20-240128-4471) is covered under our existing recall program.

We'll immediately ship you a replacement battery at no cost, along with a prepaid return label for the defective unit. Please do not use the current battery until the replacement arrives.

I'll also update your contact preferences to ensure you receive important safety notifications in the future.

Your replacement battery will ship within 24 hours. Tracking information will follow shortly.

Best regards,
Sarah Martinez
SkyView Technical Support
support@SkyView.com
    </pre>
</li>
</ul>
<div style="font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For Internal Follow-Up:
</div>
<ul>
  <li><strong>Process RMA immediately</strong> Using existing recall procedures. Here is the related Jira ticket: 
  <a href="{jira_bug_url}" target="_blank">SKY-2024-BAT-001</a></li>
  <li> <strong>Update Customer Records:</strong>
Verify and update Mike Chen's contact information to prevent missing future safety communications.

Also check if other customers from Chen Aerial Services need contact updates.
  </li>
  <li><strong>No Engineering Escalation Required:</strong> This is a resolved issue with established RMA process. Log incident for batch tracking purposes only.</li>
</ul>

  
</div>
"""
    elif scenario_id == "5":
        # Extract bug ID from Jira URL for display
        bug_id = jira_bug_url.split('selectedIssue=')[-1] if jira_bug_url and 'selectedIssue=' in jira_bug_url else 'DEV-410'
        l1_response = f"""
<div style="font-family: Arial, sans-serif; font-size: 14px;">
<h2><strong>Automated Diagnostic Summary:</strong></h2>

  <h3><strong>Log Analysis:</strong></h3>
<ul>
<li>
  LAKEVIEWBANK experienced critical PDF generation failures during overnight batch processing for ClearDecision Credit Letters, with 41 of 68 attempts failing (60% failure rate).
</li>
<li>
Analysis of customer-provided screenshot confirms the failure timeframe (12:01-12:06am) and validates the expected count, indicating a concentrated system-wide issue rather than isolated problems.
</li>
<li>
Similar concurrent processing errors detected for VALLEYCUIL during the same timeframe, suggesting a shared resource contention issue.
</li>
<li><p>Relevant Log Samples:</p>
<p>Client: LAKEVIEWBANK: </p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-07-15 12:03:42] FATAL AiLetterGenerationFatalError - AccountID: LAKEVIEWBANK - Operation: PDF Generation - Error: Expected null or instance of Config, got an instance of Config
[2025-07-15 12:04:15] FATAL AiLetterGenerationFatalError - AccountID: LAKEVIEWBANK - Operation: PDF Generation - Error: Expected null or instance of Config, got an instance of Config
</pre>

<p>Client: VALLEYCUIL (Concurrent):</p>
<pre style="font-family: 'Courier New', monospace; font-size: 13px; background-color: #f4f4f4; padding: 10px; border-radius: 4px;">
[2025-07-15 12:02:58] FATAL AiLetterGenerationFatalError - AccountID: VALLEYCUIL - Operation: PDF Generation - Error: Expected null or instance of Config, got an instance of Config
[2025-07-15 12:05:22] FATAL AiLetterGenerationFatalError - AccountID: VALLEYCUIL - Operation: PDF Generation - Error: Expected null or instance of Config, got an instance of Config
</pre>
</li>
</ul>

<h3><strong>Related Content:</strong></h3>
<ul>
<li>
This appears to be a known issue with the react-pdf library's Yoga layout engine during concurrent PDF generation operations.
</li>
<li>    
Strudel has generated an initial jira ticket for this issue:
<a href="{jira_bug_url}" target="_blank">"ClearDecision PDF Generation Failures During Batch Processing"</a> 
which identifies this as a library-level concurrency issue with established workarounds.
</li>
<li>
Manual retry operations succeed because they process sequentially rather than concurrently, avoiding the Yoga initialization race condition.
</li>
</ul>
<h3><strong>Recommendations:</strong></h3>
<div style="font-size: 16px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For the Customer:
</div>
<ul>
  <li><strong>Respond immediately with workaround and timeline.</strong> Here is a proposed response:
    <pre style="font-size: 12px; font-family: Arial, sans-serif;">
Hi Sarah,

Thank you for reporting this issue and providing the screenshot. Our team is investigating the issue and will provide an update as soon as possible.

IMMEDIATE WORKAROUND:
To minimize future failures, I recommend moving your batch processing to 12:30am. We are implementing a permanent fix to prevent this issue in the future.

CURRENT STATUS:
- Manual retries will continue to work as expected
- No data loss or corruption - this is purely a processing timing issue

I'll keep you updated on the permanent fix timeline and can assist with implementing the batch timing change.

Best regards,
Jennifer Torres
Technical Support Engineer
Midwest Financial Systems Support Team
    </pre>
</li>
</ul>
<div style="font-size: 16px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #333333;">
  For Internal Follow-Up:
</div>
<ul>
  <li><strong>Engineering escalation in progress</strong> Here is the detailed Jira investigation: 
  <a href="{jira_bug_url}" target="_blank">Jira Ticket</a></li>
  <li> <strong>Contact Other Affected Customers:</strong>
Proactively reach out to VALLEYCUIL and any other customers with batch processing schedules around midnight to offer the same timing workaround.

Suggested outreach message:
  <pre style="font-size: 12px; font-family: Arial, sans-serif;">
  <strong>Proactive Notice:</strong>
  We've identified a known issue that may have affected your ClearDecision batch processing during 
  overnight operations.
  
  If you've experienced any PDF generation failures during overnight batches, please contact our 
  support team immediately and reference Ticket ID: {bug_id} for priority handling.
  
  Our engineering team is actively working on a permanent solution. We apologize for any inconvenience 
  and will provide updates as they become available.
  
  Midwest Financial Systems Support Team
  </pre>
  </li>
  <li><strong>Implementation Timeline:</strong> Monitor engineering progress on PDF generation queue implementation. Expected resolution within 2-3 business days.</li>
</ul>

  
</div>
"""
    else:
        raise ValueError(f"Invalid scenario ID: {scenario_id}")
    
    return l1_response

def _generate_strudel_answer(strudel_issue_accessor, issue_details, files, scenario_config, jira_bug_url=None):
    """Generate Strudel answer using configuration."""
    strudel_answer = {'answer_html': _get_l1_response(scenario_config, jira_bug_url), 'meta': {'name': 'strudel_answer'}}
    strudel_accessor = StrudelAccessor(strudel_issue_accessor)
    all_fields = strudel_issue_accessor.get_issue_fields(issue_details['issue_id'])
    try:
        # Convert scenario_config['id'] to int for compatibility
        scenario_number = int(scenario_config['id'])
        answer, _ = strudel_accessor.generate_answer(all_fields, issue_details['issue_id'],
                                                    issue_details['files'], strudel_answer, scenario_number)
        return answer
    except Exception as e:
        print(f'Error generating new support case: {e}')
        _exit_demo(None)

def _generate_strudel_l1_response(freshdesk_accessor, issue_id, scenario_config, jira_bug_url):
    """Generate Strudel L1 response using configuration."""
    l1_response = input("Do you want to generate Strudel L1 response (y/n):")
    if l1_response.lower() == "y":
        _generate_strudel_answer(freshdesk_accessor, {'issue_id': issue_id, 'files': []}, [], scenario_config, jira_bug_url)
        print("Strudel L1 response generated")
        return
    elif l1_response.lower() == "n":
        print("No Strudel L1 response generated")
        _exit_demo(None)
    else:
        print("Invalid input")
        _exit_demo(None)
    print("Generating Strudel L1 response")

def _generate_strudel_open_bug_comment(freshdesk_accessor, issue_id, jira_bug_url, scenario_config):
    """Generate Strudel open bug comment using configuration."""
    bug_comment_map = {
        "1": "4",
        "2": "3",
    }
    scenario_id = scenario_config['id']
    sub_scenario_number = bug_comment_map.get(scenario_id, scenario_id)
    
    comment = input("Do you want to generate Strudel open bug comment (y/n):")
    if comment.lower() == "y":
        # Create a modified config for the sub-scenario
        sub_config = scenario_config.copy()
        sub_config['id'] = sub_scenario_number
        _generate_strudel_answer(freshdesk_accessor, 
                                 {'issue_id': issue_id, 'files': []}, [], sub_config, jira_bug_url)
        print("Strudel open bug comment generated")
        return
    elif comment.lower() == "n":
        print("No Strudel open bug comment generated")
        _exit_demo(None)
    else:
        print("Invalid input")
        _exit_demo(None)

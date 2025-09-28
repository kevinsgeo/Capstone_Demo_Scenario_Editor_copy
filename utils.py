def _exit_demo(issue_accessor):
    """Exit the demo gracefully."""
    print("Exiting support bot demo")
    if issue_accessor:
        _delete_old_cases(issue_accessor)
    exit(0)

def _delete_old_cases(issue_accessor):
    """Delete old test cases - placeholder for future implementation."""
    raise NotImplementedError("Not implemented")


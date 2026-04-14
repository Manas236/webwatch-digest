import datetime

def generate_report(changes, frequency="daily"):
    """
    Generates a digest report based on detected changes.

    Args:
        changes (list): A list of dictionaries, where each dictionary represents a change.
                        Each change dictionary should have at least 'timestamp', 'url',
                        'selector', and 'change_description' keys.
        frequency (str): The reporting frequency ('daily' or 'weekly'). Defaults to 'daily'.

    Returns:
        str: A formatted report string.
    """
    report_title = f"WebWatch Digest Report - {frequency.capitalize()} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    report_lines = [report_title, "=" * len(report_title)]

    if not changes:
        report_lines.append(f"No significant changes detected in the last {frequency}.")
        return "\n".join(report_lines)

    report_lines.append(f"Detected {len(changes)} changes in the last {frequency}:\n")

    # Sort changes by timestamp for better readability
    sorted_changes = sorted(changes, key=lambda x: x['timestamp'])

    for change in sorted_changes:
        timestamp_str = datetime.datetime.fromtimestamp(change['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        url = change.get('url', 'N/A')
        selector = change.get('selector', 'N/A')
        description = change.get('change_description', 'Content has changed.')

        report_lines.append(f"[{timestamp_str}]")
        report_lines.append(f"  URL: {url}")
        report_lines.append(f"  Selector: {selector}")
        report_lines.append(f"  Change: {description}")
        report_lines.append("-" * 20)

    return "\n".join(report_lines)

def format_email_body(changes, frequency="daily"):
    """
    Formats changes into a string suitable for email body.

    Args:
        changes (list): A list of dictionaries representing changes.
        frequency (str): The reporting frequency ('daily' or 'weekly').

    Returns:
        str: A formatted string for email body.
    """
    report_content = generate_report(changes, frequency)
    return f"Subject: WebWatch Digest - {frequency.capitalize()} Update\n\n{report_content}"

if __name__ == '__main__':
    # Example Usage
    sample_changes = [
        {
            'timestamp': datetime.datetime.now().timestamp() - 3600 * 2, # 2 hours ago
            'url': 'https://example.com/page1',
            'selector': '.product-price',
            'change_description': 'Price changed from $10.00 to $12.50.'
        },
        {
            'timestamp': datetime.datetime.now().timestamp() - 86400 * 1.5, # 1.5 days ago
            'url': 'https://example.com/blog/post1',
            'selector': 'h1',
            'change_description': 'Blog post title updated.'
        },
        {
            'timestamp': datetime.datetime.now().timestamp() - 3600 * 5, # 5 hours ago
            'url': 'https://example.com/page2',
            'selector': '#status',
            'change_description': 'Status updated to "In Stock".'
        }
    ]

    print("--- Daily Report ---")
    daily_report = generate_report(sample_changes, frequency="daily")
    print(daily_report)

    print("\n--- Weekly Report ---")
    weekly_report = generate_report(sample_changes, frequency="weekly")
    print(weekly_report)

    print("\n--- Email Body Format ---")
    email_body = format_email_body(sample_changes, frequency="daily")
    print(email_body)

    print("\n--- Empty Report ---")
    empty_report = generate_report([], frequency="daily")
    print(empty_report)
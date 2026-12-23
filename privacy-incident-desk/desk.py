"""Local incident triage. No network calls or persistent storage."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

PATTERNS = {
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
    'us_ssn_like': r'(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)',
}


def redact(text):
    counts = {}
    for name, pattern in PATTERNS.items():
        text, counts[name] = re.subn(pattern, '[' + name.upper() + ']', text)
    return text, counts


def parse_time(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Timestamp must include a UTC offset')
    return dt.astimezone(timezone.utc)


def assess(case, now=None):
    for key, allowed in {
        'gdpr_scope': ('yes', 'no', 'unknown'),
        'role': ('controller', 'processor', 'unknown'),
        'personal_data_breach': ('yes', 'no', 'unknown'),
        'individual_risk': ('unlikely', 'possible', 'high', 'unknown'),
        'contained': ('yes', 'no', 'unknown'),
    }.items():
        if case.get(key) not in allowed:
            raise ValueError(f'{key}: expected one of {allowed}')
    now = parse_time(now) if now else datetime.now(timezone.utc)
    awareness = parse_time(case['awareness_at']) if case.get('awareness_at') else None
    if awareness and awareness > now:
        raise ValueError('Awareness cannot be in the future')
    notes, counts = redact(case.get('notes', ''))
    actions = ['Preserve relevant evidence with restricted access; record decisions.',
               'Assign incident lead and legal/privacy reviewer.']
    if case['contained'] != 'yes':
        actions.append('Security: investigate scope and prioritize safe containment.')
    scope, breach, role, risk = (case[k] for k in ('gdpr_scope', 'personal_data_breach', 'role', 'individual_risk'))
    deadline = None
    status = 'No GDPR notification conclusion; review other laws and contracts.'
    if scope == 'unknown' or breach == 'unknown' or role == 'unknown':
        actions.append('Resolve uncertain jurisdiction, breach facts and organizational role.')
    if scope == 'yes' and breach == 'yes':
        if role == 'processor':
            status = 'Article 33(2): notify controller without undue delay.'
        elif role == 'controller':
            actions.append('Document breach facts, effects and remediation (Article 33(5)).')
            if risk == 'unlikely':
                status = 'Article 33(1): document rationale for unlikely risk; obtain review.'
            else:
                status = 'Article 33(1): urgent notification assessment; do not wait for the clock.'
                if awareness:
                    due = awareness + timedelta(hours=72)
                    deadline = {'utc': due.isoformat(), 'hours_remaining': round((due-now).total_seconds()/3600, 2), 'passed': now > due}
                    if now > due:
                        actions.append('Escalate immediately; document reasons for any notification delay.')
                else:
                    actions.append('Establish awareness time urgently; deadline cannot be calculated.')
                if risk == 'high':
                    actions.append('Article 34: assess communication to individuals without undue delay and applicable exceptions.')
    return {'gdpr_review': status, 'indicative_72h_marker': deadline, 'actions': actions,
            'pattern_counts': counts, 'redacted_notes': notes,
            'warning': 'Educational triage only. Redaction is incomplete; review before sharing.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    parser.add_argument('--now', help='ISO timestamp for reproducible tabletop exercises')
    args = parser.parse_args()
    try:
        result = assess(json.loads(args.case.read_text(encoding='utf-8')), args.now)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

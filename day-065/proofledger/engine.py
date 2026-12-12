"""Evidence mapping, exact-value checks, and abstention-first claim verification."""
import re
from collections import Counter

def normalize(value):
    return re.sub(r'\s+', ' ', str(value).strip()).casefold()

def audit(expected: list, extracted: list) -> dict:
    """Both arrays have rows {key,value,source}; expected source is optional."""
    expected_keys = [str(r['key']) for r in expected]
    if len(expected_keys) != len(set(expected_keys)):
        raise ValueError('Reference keys must be unique')
    counts = Counter(str(r.get('key', '')) for r in extracted)
    indexed = {}
    for row in extracted:
        indexed.setdefault(str(row.get('key', '')), []).append(row)
    findings = []
    for ref in expected:
        key = str(ref['key']); matches = indexed.get(key, [])
        if not matches:
            status = 'missing'; actual = None; source = None
        elif len(matches) > 1:
            status = 'duplicate'; actual = [m.get('value') for m in matches]; source = None
        else:
            actual = matches[0].get('value'); source = matches[0].get('source')
            if normalize(actual) != normalize(ref['value']): status = 'mismatch'
            elif not isinstance(source, str) or not source.strip(): status = 'uncited'
            else: status = 'verified'
        findings.append({'key': key, 'expected': ref['value'], 'actual': actual,
                         'source': source, 'status': status})
    extra = [key for key in indexed if key not in expected_keys]
    verified = sum(r['status'] == 'verified' for r in findings)
    return {'reference_fields': len(expected), 'verified_fields': verified,
            'verified_rate': round(verified / len(expected), 4) if expected else 1,
            'findings': findings, 'unexpected_keys': extra,
            'duplicate_keys': [k for k, n in counts.items() if n > 1]}

def claim_verdict(claim: dict, sources: list) -> dict:
    """Verifies exact proposed field against known source ledger; no semantic inference."""
    candidates = [s for s in sources if s.get('id') == claim.get('source_id')]
    if not candidates: return {'verdict': 'unsupported', 'reason': 'Source ID not found'}
    s = candidates[0]
    if normalize(claim.get('key')) != normalize(s.get('key')):
        return {'verdict': 'unsupported', 'reason': 'Source key differs'}
    if normalize(claim.get('value')) != normalize(s.get('value')):
        return {'verdict': 'contradicted', 'reason': 'Source value differs'}
    return {'verdict': 'verified', 'reason': 'Exact field and value match'}

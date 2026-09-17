"""Version-bound acceptance rules. Pure reduction is not an authorization grant."""
from __future__ import annotations

import copy

from .operation_context import OperationError, digest, shape
from .schema import _read_schema

POLICY_RULE = _read_schema('task-operation-authorization-v2.json')['properties']['grants']['items']['properties']['acceptance_policy']
TECHNICAL_RULE = _read_schema('task-operation-source-v2.json')['$defs']['technical_payload']


def base_requirements(package):
    return {key: copy.deepcopy(package[key]) for key in ('required_scopes', 'requires_review', 'input_refs')}


def validate_policy(policy, package):
    shape(policy, POLICY_RULE)
    binding = package['binding']
    if (policy['sha256'] != digest({k: v for k, v in policy.items() if k != 'sha256'})
            or policy['requirements_sha256'] != digest(base_requirements(package))
            or any(policy[k] != binding[k] for k in ('plan_id', 'package_id', 'plan_path', 'anchor'))
            or policy['plan_sha'] != binding['authority_sha']):
        raise OperationError('acceptance policy binding/hash mismatch')
    scopes = [row['scope_ref'] for row in policy['scopes']]
    if len(set(scopes)) != len(scopes) or set(scopes) != set(package['required_scopes']):
        raise OperationError('acceptance policy must cover every original scope exactly once')
    return policy


def assertion_key(row):
    return tuple(row[k] for k in ('delivery_ref', 'version', 'scope_ref', 'condition_id'))


def validate_assessment(payload, state, actor):
    shape(payload, TECHNICAL_RULE)
    policy = state.get('acceptance_policy')
    if (not policy or payload['binding_ref'] != state['binding_ref']
            or payload['acceptance_policy_sha256'] != policy['sha256']
            or payload['assessor_ref'] != actor):
        raise OperationError('technical acceptance policy/assessor mismatch')
    rules = {row['scope_ref']: row for row in policy['scopes']}
    keys = set()
    for assertion in payload['assertions']:
        key = assertion_key(assertion)
        if key in keys:
            raise OperationError('duplicate technical condition assertion')
        keys.add(key)
        delivery = state['deliveries'].get(assertion['delivery_ref'])
        rule = rules.get(assertion['scope_ref'], {}).get('technical')
        if (not rule or actor not in rule['assessor_refs']
                or assertion['condition_id'] not in rule['condition_ids']
                or assertion['evidence_mode'] not in rule['evidence_modes']
                or not delivery or not any(x['scope_ref'] == assertion['scope_ref']
                    and x['version'] == assertion['version'] for x in delivery['coverage'])):
            raise OperationError('technical assertion outside exact delivery or author conditions')
        for previous in assertion['supersedes']:
            prior = state.get('assessments', {}).get(previous['assessment_id'])
            if (not prior or prior['source_sha256'] != previous['source_sha256']
                    or prior['payload']['acceptance_policy_sha256'] != policy['sha256']
                    or not any(assertion_key(x) == key for x in prior['payload']['assertions'])):
                raise OperationError('technical supersession requires exact existing condition and source')
    return payload


def _technical(state, coverage, rule, invalid_sources):
    if rule is None:
        return dict(status='not-required', assessment_refs=[], evidence_refs=[], missing_condition_ids=[])
    policy = state['acceptance_policy']
    records = []
    retired = set()
    for identity, record in state.get('assessments', {}).items():
        payload = record['payload']
        if payload['acceptance_policy_sha256'] != policy['sha256']:
            continue
        for assertion in payload['assertions']:
            if any(assertion[k] != coverage[k] for k in ('delivery_ref', 'version', 'scope_ref')):
                continue
            key = assertion_key(assertion)
            retired.update((x['assessment_id'], x['source_sha256'], key) for x in assertion['supersedes'])
            records.append((identity, record, assertion))
    active = [(identity, record, assertion) for identity, record, assertion in records
              if (identity, record['source_sha256'], assertion_key(assertion)) not in retired]
    statuses, missing, refs, evidence = [], [], [], []
    for condition in rule['condition_ids']:
        rows = [(identity, record, assertion) for identity, record, assertion in active
                if assertion['condition_id'] == condition]
        decisions = {('revoked' if record['source_ref'] in invalid_sources else assertion['decision'])
                     for _, record, assertion in rows}
        status = ('pending' if not decisions else 'conflict' if len(decisions) > 1 else next(iter(decisions)))
        statuses.append(status)
        if status != 'passed':
            missing.append(condition)
        refs.extend(identity for identity, _, _ in rows)
        evidence.extend(x for _, _, assertion in rows for x in assertion['evidence_refs'])
    status = next((x for x in ('conflict', 'revoked', 'failed', 'pending') if x in statuses), 'passed')
    return dict(status=status, assessment_refs=sorted(set(refs)),
                evidence_refs=sorted({digest(x): x for x in evidence}.values(), key=lambda x: (x['ref'], x['sha256'])),
                missing_condition_ids=missing)


def acceptance_state(state, *, invalid_sources=()):
    from .task_operations import _coverage_key, _decision
    delivery = state['deliveries'].get(state['current_delivery'])
    policy = state.get('acceptance_policy')
    rows = []
    rules = {x['scope_ref']: x for x in policy['scopes']} if policy else {}
    for item in delivery['coverage'] if delivery else []:
        decision = _decision(state, item)
        if decision == 'conflicted':
            decision = 'conflict'
        user_refs = sorted({x['feedback_id'] for x in state['acceptance'].get(_coverage_key(item), []) if x['active']})
        rule = rules.get(item['scope_ref'])
        technical = (_technical(state, item, rule['technical'], invalid_sources) if rule else
                     dict(status='unconfigured', assessment_refs=[], evidence_refs=[], missing_condition_ids=[]))
        reasons = []
        if not policy:
            status = 'legacy-unconfigured'
        else:
            required = rule['responsibility']
            if decision in ('rejected', 'changes-requested', 'conflict'):
                reasons.append('negative-or-conflicting-user-feedback')
            if required in ('user', 'both') and decision != 'accepted':
                reasons.append('user-acceptance-missing')
            if required in ('technical', 'both') and technical['status'] != 'passed':
                reasons.append('technical-conditions-unsatisfied')
            status = ('conflict' if decision == 'conflict' or technical['status'] == 'conflict' else
                      'revoked' if technical['status'] == 'revoked' else 'pending' if reasons else 'satisfied')
        rows.append(dict(coverage=copy.deepcopy(item), policy=({k: policy[k] for k in ('policy_id', 'revision', 'sha256')}
            | {'authority_sha': policy['plan_sha']} if policy else None), responsibility=rule['responsibility'] if rule else None,
            technical=technical, user=dict(status=decision, feedback_refs=user_refs,
                source_classes=sorted({x['source'] for x in state['acceptance'].get(_coverage_key(item), []) if x['active']})),
            status=status, reasons=reasons))
    return rows


def close_eligibility(state, *, invalid_sources=()):
    from .task_operations import _coverage_key, _decision
    delivery = state['deliveries'].get(state['current_delivery'])
    policy = state.get('acceptance_policy')
    rows = acceptance_state(state, invalid_sources=invalid_sources)
    reasons = []
    if not policy:
        reasons.append('acceptance-responsibility-unconfigured')
    if (not delivery or delivery['completeness'] != 'complete' or delivery['remaining_scope']
            or {x['scope_ref'] for x in delivery['coverage']} != set(state['requirements']['required_scopes'])):
        reasons.append('delivery-incomplete')
    if any(x['status'] != 'satisfied' for x in rows):
        reasons.append('scope-acceptance-unsatisfied')
    reviewed = {_coverage_key(x) for review in state['reviews'].values() for x in review['coverage']}
    if delivery and state['requirements']['requires_review'] and any(_coverage_key(x) not in reviewed for x in delivery['coverage']):
        reasons.append('required-native-review-missing')
    for rework in state['rework']:
        if delivery and any(x in delivery['coverage'] and _decision(state, x) != 'accepted'
                            for x in rework['affected_coverage']):
            reasons.append('current-rework-unresolved')
    material = dict(acceptance_state=rows, reviews=state['reviews'], rework=state['rework'])
    return dict(eligible=not reasons, reasons=sorted(set(reasons)),
                policy_sha256=policy['sha256'] if policy else None,
                evidence_digest=digest(material) if policy else None)


def closure_current(state, *, invalid_sources=()):
    close = state['last_close']
    if not close or not state['closed']:
        return dict(status='none', close_operation_ref=None, reasons=[])
    if close['schema_version'] != 2:
        return dict(status='unknown', close_operation_ref=close['operation_id'], reasons=['legacy-close-responsibility-unconfigured'])
    result = close_eligibility(state, invalid_sources=invalid_sources)
    matched = (close['payload']['reason'] == 'completed' and result['eligible']
               and close['payload']['acceptance_policy_sha256'] == result['policy_sha256']
               and close['payload']['acceptance_evidence_digest'] == result['evidence_digest'])
    return dict(status='valid' if matched else 'invalidated', close_operation_ref=close['operation_id'],
                reasons=[] if matched else result['reasons'] or ['close-evidence-changed'])

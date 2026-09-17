"""Static resource gates only; these fixtures grant no execution authority."""
import copy
import json
from pathlib import Path
import unittest

try:
    from jsonschema import Draft202012Validator, ValidationError
except ImportError:
    Draft202012Validator = None
    ValidationError = ValueError


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / 'packages/project-orrery-core/src/project_orrery_core/schema'
NAMES = ('task-operation-authorization-v2', 'task-operation-v2',
         'task-operation-source-v2', 'read-subscription-slot-v1',
         'read-source-collection-v1', 'read-authority-continuation-v1')
HASH = 'a' * 64
IDENTITY = {key: [1, index] for index, key in enumerate(('root', 'common', 'store'), 1)}


def load(name):
    return json.loads((SCHEMA / (name + '.json')).read_text(encoding='utf-8'))


def validate(name, value):
    Draft202012Validator(load(name), format_checker=Draft202012Validator.FORMAT_CHECKER).validate(value)


@unittest.skipUnless(Draft202012Validator is not None, 'requires existing exclusive-fixture jsonschema dependency')
class AcceptanceReadResourceSchemaTests(unittest.TestCase):
    def collection(self):
        return dict(schema_version=1, format='read-source-collection-v1', collection_id='local',
                    revision=1, previous_sha256=None, enabled=True, project_ref='project',
                    identity=copy.deepcopy(IDENTITY), members=[dict(slot_id='legacy-default',
                    subscription_revision=3, subscription_sha256=HASH, binding_refs=['binding:old'])],
                    idempotency_key='fixture', created_at='2026-09-16T00:00:00Z',
                    issuer_key_id='fixture-only', signature=HASH)

    def event(self, kind, payload):
        return dict(schema_version=2, contract_type='task-operation-event', operation_id='fixture',
                    revision=1, previous_event_sha256=None, event_sha256=HASH,
                    idempotency_key='fixture', recorded_at='2026-09-16T00:00:00Z',
                    workstream_id='task', context_ref='fixture-only', binding_ref='binding:one',
                    kind=kind, payload=payload)

    def test_all_resources_are_valid_and_strict_at_top_level(self):
        for name in NAMES:
            with self.subTest(name=name):
                schema = load(name)
                Draft202012Validator.check_schema(schema)
                self.assertIs(schema['additionalProperties'], False)
                self.assertEqual(len(schema['required']), len(set(schema['required'])))

    def test_collection_identity_members_and_unknown_fields(self):
        value = self.collection()
        validate('read-source-collection-v1', value)
        value['write_permission'] = True
        with self.assertRaises(ValidationError):
            validate('read-source-collection-v1', value)

    def test_collection_limits_and_paths(self):
        for members in ([], [dict(slot_id=f's{i}', subscription_revision=1,
                subscription_sha256=HASH, binding_refs=[f'b:{i}']) for i in range(17)],
                [dict(slot_id='../escape', subscription_revision=1,
                      subscription_sha256=HASH, binding_refs=['b:1'])]):
            value = self.collection()
            value['members'] = members
            with self.assertRaises(ValidationError):
                validate('read-source-collection-v1', value)

    def test_collection_revision_requires_predecessor_hash(self):
        value = self.collection()
        value['revision'] = 2
        with self.assertRaises(ValidationError):
            validate('read-source-collection-v1', value)
        value['previous_sha256'] = HASH
        validate('read-source-collection-v1', value)

    def test_named_slot_cannot_override_legacy_default(self):
        schema = load('read-subscription-slot-v1')['properties']['slot_id']
        validator = Draft202012Validator(schema)
        validator.validate('demo')
        for name in ('default', 'legacy-default', '../other', '/absolute'):
            with self.assertRaises(ValidationError):
                validator.validate(name)

    def test_technical_scope_needs_assessor_conditions_and_mode(self):
        rule = load('task-operation-authorization-v2')['properties']['grants']['items'][
            'properties']['acceptance_policy']['properties']['scopes']['items']
        validator = Draft202012Validator(rule)
        value = dict(scope_ref='scope-a', responsibility='technical', technical=dict(
            assessor_refs=['local-owner'], condition_ids=['check-a'],
            evidence_modes=['author-verified-input']))
        validator.validate(value)
        for field in ('assessor_refs', 'condition_ids', 'evidence_modes'):
            broken = copy.deepcopy(value)
            broken['technical'][field] = []
            with self.assertRaises(ValidationError):
                validator.validate(broken)
        value['responsibility'] = 'user'
        with self.assertRaises(ValidationError):
            validator.validate(value)
        value['technical'] = None
        validator.validate(value)

    def test_new_event_is_not_readable_as_legacy_event(self):
        value = self.event('acceptance-policy', dict(previous_policy_sha256=None,
            policy_sha256=HASH, requirements_sha256=HASH, reason_ref='fixture:reason'))
        validate('task-operation-v2', value)
        with self.assertRaises(ValidationError):
            validate('task-operation-v1', value)
        value['payload']['rules'] = {'user': False}
        with self.assertRaises(ValidationError):
            validate('task-operation-v2', value)

    def test_completed_close_binds_policy_and_evidence_digest(self):
        coverage = [dict(plan_id='plan', package_id='package', scope_ref='scope-a',
                         delivery_ref='delivery:a', version='b' * 40)]
        payload = dict(coverage=coverage, reason='completed', evidence_refs=['fixture:proof'],
                       acceptance_policy_sha256=None, acceptance_evidence_digest=None)
        value = self.event('close', payload)
        with self.assertRaises(ValidationError):
            validate('task-operation-v2', value)
        payload.update(acceptance_policy_sha256=HASH, acceptance_evidence_digest=HASH)
        validate('task-operation-v2', value)
        payload['coverage'] = []
        with self.assertRaises(ValidationError):
            validate('task-operation-v2', value)
        # Complete coverage is a semantic writer check, not proof from this fixture.

    def test_technical_source_never_claims_user_transcription(self):
        properties = load('task-operation-source-v2')['properties']
        self.assertEqual(properties['source_type'], {'const': 'technical-acceptance'})
        self.assertEqual(properties['source_class'], {'const': 'verified-local-record'})
        self.assertEqual(properties['user_feedback_ref'], {'type': 'null'})
        assertion = load('task-operation-source-v2')['$defs']['technical_payload'][
            'properties']['assertions']['items']
        self.assertIs(assertion['additionalProperties'], False)
        self.assertIn('supersedes', assertion['required'])

    def historical_target(self):
        return dict(binding_ref='binding:old', binding_sha256=HASH,
            bind_operation_id='bind-old', bind_revision=1, bind_event_sha256=HASH,
            bind_receipt_sha256=HASH, source_context_ref='context:old', source_sha256=HASH,
            catalog_sha256=HASH, requirements_sha256=HASH,
            original_inputs=[dict(ref='fixture:original', sha256=HASH)],
            deliveries=[dict(operation_id='delivery-old', revision=2, event_sha256=HASH,
                receipt_sha256=HASH, delivery_ref='delivery:old', version='b'*40,
                coverage_sha256=HASH)])

    def grant_properties(self):
        return load('task-operation-authorization-v2')['properties']['grants']['items']['properties']

    def test_historical_target_requires_complete_bounded_material(self):
        validator = Draft202012Validator(self.grant_properties()['historical_binding_target'])
        value = self.historical_target()
        validator.validate(value)
        for key in ('binding_ref', 'bind_receipt_sha256', 'source_sha256', 'original_inputs', 'deliveries'):
            broken = copy.deepcopy(value); broken.pop(key)
            with self.assertRaises(ValidationError): validator.validate(broken)
        for deliveries in ([], value['deliveries'] * 65):
            broken = copy.deepcopy(value); broken['deliveries'] = deliveries
            with self.assertRaises(ValidationError): validator.validate(broken)
        value['restore_old_write_context'] = True
        with self.assertRaises(ValidationError): validator.validate(value)

    def test_central_and_solo_authority_is_explicit_not_a_title(self):
        rule = self.grant_properties()['acceptance_policy']['properties']['technical_authority']
        validator = Draft202012Validator(rule)
        value = dict(authority_id='authority:one', mode='central', assessor_ref='central-assessor',
            decision_host_ref='host', decision_session_ref='central-session',
            approval_ref='docs/decisions/0062-central-and-solo-technical-acceptance.md', approval_sha='b'*40)
        validator.validate(value)
        value['mode'] = 'solo'; validator.validate(value)
        for mode in ('worker', 'human', 'independent'):
            with self.assertRaises(ValidationError): validator.validate({**value, 'mode': mode})
        with self.assertRaises(ValidationError): validator.validate({**value, 'decision_session_ref': ''})
        with self.assertRaises(ValidationError): validator.validate({**value, 'title': 'central'})

    def test_review_migration_is_exact_and_task_close_only(self):
        rule = self.grant_properties()['acceptance_policy']['properties']['task_review_migration']
        validator = Draft202012Validator(rule)
        value = dict(migration_id='migration:one', historical_target_sha256=HASH,
            original_requirements_sha256=HASH, original_requires_review=True,
            replaces='generic-native-review-required', replacement='authorized-technical-acceptance',
            applies_to='completed-task-close', approval_ref='docs/decision.md', approval_sha='b'*40,
            coverage=[dict(plan_id='plan', package_id='package', scope_ref='scope',
                delivery_ref='delivery:old', version='b'*40)])
        validator.validate(value)
        for patch in ({'applies_to': 'source-integration'}, {'original_requires_review': False},
                      {'original_requires_review': 1}, {'coverage': []}, {'skip_all_reviews': True}):
            with self.assertRaises(ValidationError): validator.validate({**value, **patch})

    def test_technical_input_sources_remain_separate_and_bounded(self):
        properties = self.grant_properties()
        validator = Draft202012Validator(properties['technical_input_sources'])
        validator.validate([])
        validator.validate([dict(ref='fixture:decision', sha256=HASH)])
        with self.assertRaises(ValidationError): validator.validate([dict(ref='fixture:decision')])
        with self.assertRaises(ValidationError): validator.validate([dict(ref=str(i), sha256=HASH) for i in range(65)])
        self.assertEqual(properties['input_source_refs']['items']['type'], 'string')

    def test_decision_provenance_requires_source_and_real_timestamp_shape(self):
        rule = load('task-operation-source-v2')['$defs']['technical_payload']['properties']['decision_provenance']
        validator = Draft202012Validator(rule, format_checker=Draft202012Validator.FORMAT_CHECKER)
        value = dict(authority_id='authority:one', mode='central', decision_host_ref='host',
            decision_session_ref='session', decided_at='2026-09-17T12:00:00Z',
            decision_source=dict(ref='fixture:decision', sha256=HASH))
        validator.validate(value)
        for patch in ({'decided_at': 'yesterday'}, {'decision_source': {}}, {'mode': 'human'},
                      {'harness_verified': True}):
            with self.assertRaises(ValidationError): validator.validate({**value, **patch})

    def test_old_policy_and_payload_do_not_get_implicit_new_authority(self):
        grant = load('task-operation-authorization-v2')['properties']['grants']['items']
        policy = grant['properties']['acceptance_policy']
        payload = load('task-operation-source-v2')['$defs']['technical_payload']
        self.assertNotIn('historical_binding_target', grant['required'])
        self.assertNotIn('technical_authority', policy['required'])
        self.assertNotIn('task_review_migration', policy['required'])
        self.assertNotIn('decision_provenance', payload['required'])
        # Conditional authority/migration relationships and signatures are Core checks.

    def test_applicability_target_requires_exact_definitions_and_blob_pairs(self):
        rule = self.grant_properties()['acceptance_policy']['properties']['task_review_migration'][
            'properties']['scope_applicability_target']
        validator = Draft202012Validator(rule)
        value = dict(plan_id='plan', package_id='package', workstream_id='work', registry_path='docs/registry.md',
            registry_revision=12, registry_sha256=HASH, package_sha256=HASH,
            input_requirements_sha256=HASH, producer_mappings_sha256=HASH,
            plan=dict(path='docs/plan.md', anchor='package', bound_blob='b'*40, current_blob='b'*40),
            input_evidence=[dict(path='docs/evidence.md', bound_blob='b'*40, current_blob='c'*40)],
            reviewed_changes=[dict(path='docs/evidence.md', bound_blob='b'*40, current_blob='c'*40)])
        validator.validate(value)
        for key in ('package_sha256', 'producer_mappings_sha256', 'input_evidence', 'reviewed_changes'):
            broken=copy.deepcopy(value); broken.pop(key)
            with self.assertRaises(ValidationError): validator.validate(broken)
        with self.assertRaises(ValidationError): validator.validate({**value, 'ignore_other_changes': True})

    def test_applicability_decision_is_separate_and_explicitly_superseded(self):
        rule=load('task-operation-source-v2')['$defs']['technical_payload']['properties']['scope_applicability']
        validator=Draft202012Validator(rule)
        value=dict(target_sha256=HASH, decision='applicable', reason='Exact reviewed document change.',
            evidence_refs=[dict(ref='fixture:scope-review', sha256=HASH)], supersedes=[])
        for decision in ('applicable', 'not-applicable', 'revoked'):
            validator.validate({**value, 'decision': decision})
        for patch in ({'decision':'accepted'}, {'evidence_refs':[]}, {'supersedes':['old']}, {'reason':''}):
            with self.assertRaises(ValidationError): validator.validate({**value, **patch})

    def test_preservation_receipt_requires_source_and_author_binding(self):
        schema = load('read-authority-continuation-v1')
        for key in ('old_anchor_sha256', 'new_anchor_sha256', 'preserved_sources',
                    'author_sha', 'policy_sha256', 'identity', 'signature'):
            self.assertIn(key, schema['required'])
        source = schema['properties']['preserved_sources']['items']
        for key in ('source_sha256', 'catalog_sha256', 'grant_sha256',
                    'subscription_sha256', 'binding_refs'):
            self.assertIn(key, source['required'])


if __name__ == '__main__':
    unittest.main()

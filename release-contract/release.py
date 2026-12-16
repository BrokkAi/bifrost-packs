#!/usr/bin/env python3
"""Shared, offline-first pack release contract. No engine defaults are changed."""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

SCHEMA_PATH = Path(__file__).with_name('manifest.schema.json')
V1_SCHEMA_PATH = Path(__file__).with_name('manifest.v1.schema.json')
SCHEMA_KEYS = ('policy_document', 'rql', 'builtin_catalog', 'policy_bundle', 'semantic_model_read', 'semantic_model_write', 'semantic_spec', 'release_index', 'runtime')
HOST_SCHEMA_KEYS = ('policy_bundle',)
SUPPORTED_HOST_ROUTES = ('premium-policy-zip',)
ERROR_EXIT = {'no-compatible-release': 2, 'invalid-manifest': 3, 'unsupported-manifest-schema': 4, 'incompatible-schema': 5, 'unavailable-credentials/network': 6, 'integrity-error': 7}


class ReleaseError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def fail(code, message):
    raise ReleaseError(code, message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _schema_for_version(version):
    if version == 1:
        path = V1_SCHEMA_PATH
    elif version in (2, 3):
        path = SCHEMA_PATH
    else:
        fail('unsupported-manifest-schema', f'unsupported release manifest schema version: {version!r}')
    schema, _ = load_json(path)
    return schema


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                fail('invalid-manifest', f'duplicate JSON key: {key}')
            result[key] = value
        return result
    try:
        raw = Path(path).read_bytes()
        return json.loads(raw, object_pairs_hook=unique), raw
    except (OSError, ValueError) as error:
        fail('invalid-manifest', f'cannot read JSON {path}: {error}')


def _validate(value, schema, root, location='$'):
    """Validate the exact JSON Schema subset used by our canonical schema."""
    if '$ref' in schema:
        target = root
        for key in schema['$ref'].removeprefix('#/').split('/'):
            target = target[key]
        return _validate(value, target, root, location)
    if 'oneOf' in schema:
        valid = 0
        for branch in schema['oneOf']:
            try:
                _validate(value, branch, root, location)
                valid += 1
            except ReleaseError:
                pass
        if valid != 1:
            fail('invalid-manifest', f'{location}: expected one schema alternative')
        return
    if 'allOf' in schema:
        for branch in schema['allOf']:
            _validate(value, branch, root, location)
    if 'anyOf' in schema:
        if not any(_valid(value, branch, root, location) for branch in schema['anyOf']):
            fail('invalid-manifest', f'{location}: expected one schema alternative')
    if 'not' in schema and _valid(value, schema['not'], root, location):
        fail('invalid-manifest', f'{location}: schema alternative is forbidden')
    if 'if' in schema:
        if _valid(value, schema['if'], root, location):
            if 'then' in schema:
                _validate(value, schema['then'], root, location)
        elif 'else' in schema:
            _validate(value, schema['else'], root, location)
    types = {'object': dict, 'array': list, 'string': str, 'integer': int, 'boolean': bool, 'null': type(None)}
    kind = schema.get('type')
    if kind and (not isinstance(value, types[kind]) or kind == 'integer' and isinstance(value, bool)):
        fail('invalid-manifest', f'{location}: expected {kind}')
    if 'const' in schema and (value != schema['const'] or type(value) is not type(schema['const'])):
        fail('invalid-manifest', f'{location}: invalid constant')
    if 'enum' in schema and value not in schema['enum']:
        fail('invalid-manifest', f'{location}: unsupported value')
    if kind == 'object':
        missing = set(schema.get('required', [])) - set(value)
        if missing:
            fail('invalid-manifest', f'{location}: missing {sorted(missing)}')
        properties = schema.get('properties', {})
        if schema.get('additionalProperties') is False and set(value) - set(properties):
            fail('invalid-manifest', f'{location}: unknown fields {sorted(set(value)-set(properties))}')
        for key, child in value.items():
            if key in properties:
                _validate(child, properties[key], root, location + '.' + key)
    elif kind == 'array':
        if len(value) < schema.get('minItems', 0):
            fail('invalid-manifest', f'{location}: too few entries')
        if len(value) > schema.get('maxItems', len(value)):
            fail('invalid-manifest', f'{location}: too many entries')
        if schema.get('uniqueItems') and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            fail('invalid-manifest', f'{location}: duplicate entries')
        for index, child in enumerate(value):
            _validate(child, schema['items'], root, f'{location}[{index}]')
    elif kind == 'string':
        if len(value) < schema.get('minLength', 0) or 'pattern' in schema and not re.fullmatch(schema['pattern'], value):
            fail('invalid-manifest', f'{location}: invalid string')
        if schema.get('format') == 'uri' and not value.startswith('https://'):
            fail('invalid-manifest', f'{location}: HTTPS URI required')
    elif kind == 'integer' and value < schema.get('minimum', value):
        fail('invalid-manifest', f'{location}: below minimum')


def _valid(value, schema, root, location):
    try:
        _validate(value, schema, root, location)
    except ReleaseError:
        return False
    return True


def semver(version):
    schema, _ = load_json(SCHEMA_PATH)
    _validate(version, schema['$defs']['semver'], schema)
    main = version.split('+', 1)[0]
    base, separator, pre = main.partition('-')
    identifiers = tuple((0, int(v)) if v.isdigit() else (1, v) for v in pre.split('.')) if separator else ()
    return (*map(int, base.split('.')), 0 if separator else 1, identifiers)


def safe_path(value):
    if not isinstance(value, str) or not value or '\\' in value or ':' in value or any(p in ('', '.', '..') for p in value.split('/')):
        fail('invalid-manifest', f'unsafe relative path: {value!r}')
    return value


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        fail('invalid-manifest', 'manifest must be an object')
    schema_version = manifest.get('manifest_schema_version')
    if type(schema_version) is not int:
        fail('unsupported-manifest-schema', f'unsupported release manifest schema version: {schema_version!r}')
    schema = _schema_for_version(schema_version)
    _validate(manifest, schema, schema)
    if manifest['source']['repository'] != manifest['pack']['repository'] or manifest['source']['dirty']:
        fail('invalid-manifest', 'release source must be the clean pack repository commit')
    if schema_version == 1:
        engine = manifest['compatibility']['engine']
        if semver(engine['min_inclusive']) >= semver(engine['max_exclusive']):
            fail('invalid-manifest', 'engine range is empty')
    if schema_version == 2 and ('host_compatibility' in manifest or any('host_schemas' in item for item in manifest['contents'])):
        fail('invalid-manifest', 'manifest schema 2 has no host compatibility scope')
    if schema_version == 3:
        validate_host_compatibility(manifest['host_compatibility'])
    if 'provenance' in manifest and 'engine_version' in manifest['provenance']:
        semver(manifest['provenance']['engine_version'])
    required_caps = set(manifest['compatibility']['capabilities']['required'])
    declared_schemas = manifest['compatibility']['schemas']
    seen = set()
    for item in manifest['contents']:
        safe_path(item['path'])
        key = (item['kind'], item['identity'], item['path'])
        if key in seen:
            fail('invalid-manifest', 'duplicate content identity/path')
        seen.add(key)
        if not set(item['required_capabilities']) <= required_caps:
            fail('invalid-manifest', 'content capability missing from release requirements')
        if any(not set(values) <= set(declared_schemas[axis]) for axis, values in item['schemas'].items()):
            fail('invalid-manifest', 'content schema missing from release requirements')
        if schema_version == 3:
            host_schemas = item['host_schemas']
            if any(not set(values) <= set(manifest['host_compatibility']['schemas'][axis]) for axis, values in host_schemas.items()):
                fail('invalid-manifest', 'content host schema missing from release requirements')
    names = []
    for artifact in manifest['artifacts']:
        safe_path(artifact['name'])
        if '/' in artifact['name']:
            fail('invalid-manifest', 'artifact name must be a filename')
        names.append(artifact['name'])
    if len(set(names)) != len(names):
        fail('invalid-manifest', 'duplicate artifact filename')
    if schema_version == 1 and manifest['qualification']['status'] == 'qualified' and not manifest['qualification']['evidence']:
        fail('invalid-manifest', 'qualified content requires evidence')
    if schema_version == 2:
        dependencies = manifest['release_dependencies']
        identities = set()
        versions_by_repository = {}
        for dependency in dependencies:
            identity = (dependency['pack_id'], dependency['release_version'], dependency['repository'])
            if identity in identities:
                fail('invalid-manifest', 'duplicate exact release dependency')
            identities.add(identity)
            key = (dependency['pack_id'], dependency['repository'])
            if key in versions_by_repository and versions_by_repository[key] != dependency['release_version']:
                fail('invalid-manifest', f'conflicting exact release dependencies for {dependency["pack_id"]} from {dependency["repository"]}')
            versions_by_repository[key] = dependency['release_version']
        for axis in ('integrity', 'behavior'):
            state = manifest['qualification'][axis]
            if state['status'] != 'pending' and not any(evidence.strip() for evidence in state['evidence']):
                fail('invalid-manifest', f'{axis} qualification status {state["status"]} requires meaningful evidence')
    if schema_version == 3:
        host_union = empty_host_schemas()
        for item in manifest['contents']:
            for axis, values in item['host_schemas'].items():
                host_union[axis] = sorted(set(host_union[axis]) | set(values))
        if any(set(host_union[axis]) != set(values) for axis, values in manifest['host_compatibility']['schemas'].items()):
            fail('invalid-manifest', 'host compatibility schemas must equal the content host schema union')
    return manifest


def validate_profile(profile):
    required = {'engine_version', 'build_identity', 'model_set_sha256', 'capability_contract_version', 'schemas', 'capabilities'}
    if not isinstance(profile, dict) or not required <= profile.keys():
        fail('invalid-manifest', 'engine profile requires exact build/model identity, schemas and capabilities')
    semver(profile['engine_version'])
    schema, _ = load_json(SCHEMA_PATH)
    _validate(profile['schemas'], schema['$defs']['schema-set'], schema)
    _validate(profile['capabilities'], schema['$defs']['string-set'], schema)
    if not isinstance(profile['build_identity'], str) or not profile['build_identity'] or not re.fullmatch('[0-9a-f]{64}', profile['model_set_sha256']):
        fail('invalid-manifest', 'engine build/model identity invalid')
    if type(profile['capability_contract_version']) is not int or profile['capability_contract_version'] != 1:
        fail('incompatible-schema', 'unsupported capability contract')
    return profile


def validate_host_compatibility(host_compatibility):
    if not isinstance(host_compatibility, dict) or set(host_compatibility) != {'contract_version', 'schemas', 'required_routes'}:
        fail('invalid-manifest', 'host compatibility requires exactly contract_version, schemas and required_routes')
    if host_compatibility['contract_version'] != 1:
        fail('incompatible-schema', 'unsupported host compatibility contract')
    if any(route not in SUPPORTED_HOST_ROUTES for route in host_compatibility['required_routes']):
        fail('invalid-manifest', 'unsupported host route')
    return host_compatibility


def validate_host_profile(host_profile):
    required = {'contract_version', 'schemas', 'provided_routes'}
    if not isinstance(host_profile, dict) or set(host_profile) != required:
        fail('invalid-manifest', 'host profile requires exactly contract_version, schemas and provided_routes')
    if type(host_profile['contract_version']) is not int or host_profile['contract_version'] != 1:
        fail('incompatible-schema', 'unsupported host profile contract')
    schema, _ = load_json(SCHEMA_PATH)
    _validate(host_profile['schemas'], schema['$defs']['host-schema-set'], schema)
    _validate(host_profile['provided_routes'], schema['$defs']['string-set'], schema)
    if any(route not in SUPPORTED_HOST_ROUTES for route in host_profile['provided_routes']):
        fail('invalid-manifest', 'unsupported host route')
    return host_profile


def verify_artifact(artifact, path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        fail('unavailable-credentials/network', f'artifact not available in verified cache: {artifact["name"]}')
    raw = path.read_bytes()
    if len(raw) != artifact['size_bytes'] or digest(raw) != artifact['sha256']:
        fail('integrity-error', f'artifact hash/size mismatch: {artifact["name"]}')
    return artifact


def _eligible_candidates(paths, profile, pack_id, channel, version, commit, allow_unqualified, repository=None, host_profile=None):
    """Return compatible candidates newest first; dependencies may reject a root candidate."""
    validate_profile(profile)
    if host_profile is not None:
        validate_host_profile(host_profile)
    if channel not in ('stable', 'prerelease'):
        fail('invalid-manifest', 'channel must be stable or prerelease')
    if version:
        semver(version)
    if commit and not re.fullmatch('[0-9a-f]{40}', commit):
        fail('invalid-manifest', 'commit pin must be a full SHA')
    eligible = []
    identities = {}
    blocked = {'engine': False, 'schemas': [], 'capabilities': [], 'capability_contract': None, 'host_schemas': [], 'host_routes': [], 'host_profile': False, 'qualification': False}
    for path in paths:
        manifest, raw = load_json(path)
        validate_manifest(manifest)
        if manifest['pack']['id'] != pack_id:
            continue
        if repository is not None and manifest['pack']['repository'] != repository:
            continue
        current_version = manifest['release_version']
        if version and current_version != version or commit and manifest['source']['commit'] != commit:
            continue
        key = semver(current_version)
        if (key[3] == 1) != (channel == 'stable'):
            continue
        if key in identities and identities[key] != digest(raw):
            fail('invalid-manifest', 'ambiguous release versions with equal SemVer precedence')
        identities[key] = digest(raw)
        compatibility = manifest['compatibility']
        if manifest['manifest_schema_version'] == 1:
            bounds = compatibility['engine']
            if not semver(bounds['min_inclusive']) <= semver(profile['engine_version']) < semver(bounds['max_exclusive']):
                blocked['engine'] = True
                continue
        caps = compatibility['capabilities']
        missing_capabilities = sorted(set(caps['required']) - set(profile['capabilities']))
        if caps['contract_version'] != profile['capability_contract_version'] or missing_capabilities:
            blocked['capabilities'].extend(missing_capabilities)
            if caps['contract_version'] != profile['capability_contract_version']:
                blocked['capability_contract'] = (caps['contract_version'], profile['capability_contract_version'])
            continue
        missing_schemas = [
            f'{axis}={value}'
            for axis, values in compatibility['schemas'].items()
            for value in sorted(set(values) - set(profile['schemas'][axis]))
        ]
        if missing_schemas:
            blocked['schemas'].extend(missing_schemas)
            continue
        if manifest['manifest_schema_version'] == 3:
            if host_profile is None:
                blocked['host_profile'] = True
                continue
            host_compatibility = manifest['host_compatibility']
            missing_host_schemas = [
                f'{axis}={value}'
                for axis, values in host_compatibility['schemas'].items()
                for value in sorted(set(values) - set(host_profile['schemas'][axis]))
            ]
            missing_host_routes = sorted(set(host_compatibility['required_routes']) - set(host_profile['provided_routes']))
            if missing_host_schemas or missing_host_routes:
                blocked['host_schemas'].extend(missing_host_schemas)
                blocked['host_routes'].extend(missing_host_routes)
                continue
        qualification = manifest['qualification']
        if manifest['manifest_schema_version'] == 1:
            qualified = qualification['status'] == 'qualified' and any(a['role'] in ('native', 'policy') for a in manifest['artifacts'])
            if not allow_unqualified and not qualified:
                blocked['qualification'] = True
                continue
        else:
            integrity = qualification['integrity']['status']
            behavior = qualification['behavior']['status']
            if integrity == 'failed' or behavior == 'failed' or (integrity != 'verified' and not allow_unqualified):
                blocked['qualification'] = True
                continue
        eligible.append((key, str(path), manifest, digest(raw)))
    if not eligible:
        details = []
        if blocked['engine']: details.append(f'legacy engine range (engine {profile["engine_version"]})')
        if blocked['schemas']: details.append('missing schema support: ' + ', '.join(sorted(set(blocked['schemas']))))
        if blocked['capabilities']: details.append('missing required semantic capabilities: ' + ', '.join(sorted(set(blocked['capabilities']))))
        if blocked['capability_contract']:
            expected, actual = blocked['capability_contract']
            details.append(f'capability contract version {expected} required, profile has {actual}')
        if blocked['host_profile']: details.append('v3 host profile is required')
        if blocked['host_schemas']: details.append('missing host schema support: ' + ', '.join(sorted(set(blocked['host_schemas']))))
        if blocked['host_routes']: details.append('missing host routes: ' + ', '.join(sorted(set(blocked['host_routes']))))
        if blocked['qualification']: details.append('integrity/behavior qualification does not permit default selection')
        if version or commit: details.append('requested pin')
        detail = ', '.join(details) or 'channel or release identity'
        code = 'incompatible-schema' if (blocked['schemas'] or blocked['host_schemas']) and not (blocked['engine'] or blocked['capabilities'] or blocked['capability_contract'] or blocked['host_profile'] or blocked['host_routes'] or blocked['qualification']) else 'no-compatible-release'
        fail(code, f'no {pack_id} release satisfies {detail}')
    return sorted(eligible, key=lambda item: (item[0], item[1]), reverse=True)


def resolve_candidate(paths, profile, pack_id, channel='stable', version=None, commit=None, allow_unqualified=False, host_profile=None):
    return _eligible_candidates(paths, profile, pack_id, channel, version, commit, allow_unqualified, host_profile=host_profile)[0]


def resolve_release_set(paths, profile, pack_id, channel='stable', version=None, commit=None, allow_unqualified=False, visiting=(), expected_repository=None, host_profile=None):
    try:
        candidates = _eligible_candidates(paths, profile, pack_id, channel, version, commit, allow_unqualified, expected_repository, host_profile)
    except ReleaseError as error:
        if expected_repository is not None and error.code == 'no-compatible-release':
            fail('no-compatible-release', f'no {pack_id} release from exact repository {expected_repository} satisfies the contract: {error}')
        raise
    if expected_repository is not None and not candidates:
        fail('no-compatible-release', f'no {pack_id} release from exact repository {expected_repository} satisfies the contract')
    rejected_dependencies = []
    for candidate in candidates:
        manifest = candidate[2]
        key = (manifest['pack']['repository'], pack_id, manifest['release_version'])
        if key in visiting:
            fail('invalid-manifest', 'cyclic release dependencies')
        result = [candidate]
        try:
            for dependency in manifest.get('release_dependencies', []):
                dependency_channel = 'stable' if semver(dependency['release_version'])[3] else 'prerelease'
                child = resolve_release_set(paths, profile, dependency['pack_id'], dependency_channel, dependency['release_version'], None, allow_unqualified, visiting + (key,), dependency['repository'], host_profile)
                result.extend(child)
            resolved = {}
            for row in result:
                selected = row[2]
                identity = (selected['pack']['repository'], selected['pack']['id'])
                exact = (selected['release_version'], row[3])
                if identity in resolved and resolved[identity] != exact:
                    fail('no-compatible-release', f'conflicting exact dependency set for {identity[1]} from {identity[0]}')
                resolved[identity] = exact
        except ReleaseError as error:
            if error.code not in ('no-compatible-release', 'incompatible-schema') or version or commit:
                raise
            rejected_dependencies.append(str(error))
            continue
        return result
    if rejected_dependencies:
        fail('no-compatible-release', f'no compatible {pack_id} release has a satisfiable exact dependency set: {rejected_dependencies[-1]}')
    fail('no-compatible-release', f'no compatible {pack_id} release dependency set')


def select_release(paths, profile, pack_id, channel='stable', version=None, commit=None, cache_dir=None, allow_unqualified=False, host_profile=None):
    candidates = resolve_release_set(paths, profile, pack_id, channel, version, commit, allow_unqualified, host_profile=host_profile)
    _, path, manifest, manifest_hash = candidates[0]
    dependencies = []
    for _, dependency_path, dependency_manifest, dependency_hash in candidates[1:]:
        for artifact in dependency_manifest['artifacts']:
            parent = Path(cache_dir) / artifact['sha256'] if cache_dir else Path(dependency_path).parent
            verify_artifact(artifact, parent / artifact['name'])
        dependencies.append(dict(pack_id=dependency_manifest['pack']['id'], repository=dependency_manifest['pack']['repository'], manifest_schema_version=dependency_manifest['manifest_schema_version'], qualification=dependency_manifest['qualification'], release_version=dependency_manifest['release_version'], source_commit=dependency_manifest['source']['commit'], manifest_sha256=dependency_hash, artifacts=dependency_manifest['artifacts']))
    artifacts = []
    for artifact in manifest['artifacts']:
        parent = Path(cache_dir) / artifact['sha256'] if cache_dir else Path(path).parent
        verify_artifact(artifact, parent / artifact['name'])
        artifacts.append(artifact)
    receipt = {'dependencies': dependencies, 'receipt_schema_version': 2, 'manifest_schema_version': manifest['manifest_schema_version'], 'pack_id': pack_id, 'release_version': manifest['release_version'], 'source_commit': manifest['source']['commit'], 'manifest_sha256': manifest_hash, 'engine_profile': profile, 'qualification': manifest['qualification'], 'artifacts': artifacts}
    if manifest['manifest_schema_version'] == 3:
        receipt['host_profile'] = host_profile
    return receipt


def empty_schemas():
    return {key: [] for key in SCHEMA_KEYS}


def empty_host_schemas():
    return {key: [] for key in HOST_SCHEMA_KEYS}


def expected_tag(manifest):
    prefix = {'bifrost.public.rules': 'rules/', 'bifrost.public.packs': 'packs/', 'bifrost.premium.packs': 'packs/'}.get(manifest['pack']['id'], '')
    return prefix + 'v' + manifest['release_version']


def load_content_lock(root):
    """Return the single-file content lock and its exact bytes.

    A sharded authoring lock (see content_lock.py) is joined into the archived
    single-file form, so its bytes and lock_sha256 match the unsharded lock.
    """
    lock, raw = load_json(root / 'content-lock.json')
    if 'files' in lock:
        return lock, raw
    spec = importlib.util.spec_from_file_location('_bifrost_content_lock', Path(__file__).with_name('content_lock.py'))
    content_lock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(content_lock)
    try:
        lock = content_lock.read_lock(root, 'content-lock.json')
    except content_lock.LockError as error:
        fail('invalid-manifest', str(error))
    return lock, content_lock.lock_bytes(lock)


POLICY_SCHEMA = re.compile(r'\(policy\s+:schema-version\s+(\d+)\b')


def policy_document_schema(path, name):
    """The policy document schema a policy declares; consumers must read it."""
    text = '\n'.join(line for line in path.read_text(encoding='utf-8').splitlines() if not line.lstrip().startswith(';'))
    match = POLICY_SCHEMA.search(text)
    if match is None:
        fail('invalid-manifest', f'policy has no top-level :schema-version: {name}')
    return int(match.group(1))


def public_contents(root, lock, component=None):
    entries = lock['files']
    expected = digest(''.join(f"{e['sha256']}  {e['path']}\n" for e in sorted(entries, key=lambda e: e['path'])).encode())
    if expected != lock['aggregate_sha256']:
        fail('integrity-error', 'content lock aggregate differs')
    locked = {}
    for entry in entries:
        path = safe_path(entry['path'])
        if path in locked:
            fail('invalid-manifest', 'duplicate locked path')
        if digest((root / path).read_bytes()) != entry['sha256']:
            fail('integrity-error', f'locked bytes differ: {path}')
        locked[path] = entry
    contents = []
    for path, entry in locked.items():
        if path.startswith('rules/') and path.endswith('/manifest.json'):
            native, _ = load_json(root / path)
            parent = path.rsplit('/', 1)[0]
            schemas = empty_schemas(); schemas['builtin_catalog'] = [native['schema_version']]
            contents.append(dict(kind='policy-pack', identity=native['id'], path=path, sha256=entry['sha256'], languages=sorted({v for p in native['policies'] for v in p['supported_languages']}), dependencies=[], schemas=schemas, required_capabilities=[]))
            for policy in native['policies']:
                policy_path = parent + '/' + safe_path(policy['path'])
                if policy_path not in locked:
                    fail('integrity-error', f'missing policy: {policy_path}')
                schemas = empty_schemas(); schemas['policy_document'] = [policy_document_schema(root / policy_path, policy_path)]; schemas['rql'] = [1]
                contents.append(dict(kind='policy', identity=policy['id'], path=policy_path, sha256=locked[policy_path]['sha256'], languages=policy['supported_languages'], dependencies=policy.get('dependencies', []), schemas=schemas, required_capabilities=policy['required_capabilities'], authored_hash=policy['authored_hash'], resolved_semantic_hash=policy.get('resolved_semantic_hash')))
        elif path.startswith('semantic-packs/') and path.endswith('.json'):
            native, _ = load_json(root / path)
            if isinstance(native, dict) and {'pack_id', 'producer', 'shards', 'language'} <= native.keys():
                schemas = empty_schemas(); schemas['semantic_model_read'] = [native['schema_version']]
                dependencies = [json.dumps(native[k], sort_keys=True, separators=(',', ':')) for k in ('compatibility', 'provenance') if k in native]
                contents.append(dict(kind='semantic-model', identity=native['pack_id'], path=path, sha256=entry['sha256'], languages=[native['language']], dependencies=dependencies, schemas=schemas, required_capabilities=[], license=native.get('license', entry['license'])))
            elif isinstance(native, dict) and {'pack_id', 'artifact', 'kind'} <= native.keys():
                schemas = empty_schemas(); schemas['semantic_spec'] = [native['schema_version']]
                contents.append(dict(kind='semantic-spec', identity=native['pack_id'], path=path, sha256=entry['sha256'], languages=[], dependencies=[json.dumps(native['artifact'], sort_keys=True, separators=(',', ':'))], schemas=schemas, required_capabilities=[], license=entry['license']))
    if component is not None:
        kinds = {'rules': {'policy', 'policy-pack'}, 'packs': {'semantic-model', 'semantic-spec'}}
        if component not in kinds: fail('invalid-manifest', 'unknown release component')
        contents = [item for item in contents if item['kind'] in kinds[component]]
    return sorted(contents, key=lambda row: (row['kind'], row['identity'], row['path']))


def make_manifest(config, commit, contents, archive, origin=None, *, manifest_schema_version=2, host_compatibility=None):
    if manifest_schema_version not in (2, 3):
        fail('unsupported-manifest-schema', f'unsupported release manifest schema version: {manifest_schema_version!r}')
    if manifest_schema_version == 2 and host_compatibility is not None:
        fail('invalid-manifest', 'schema 2 producer has no host compatibility scope')
    if manifest_schema_version == 3 and host_compatibility is None:
        fail('invalid-manifest', 'schema 3 producer requires host compatibility')
    aggregate = empty_schemas()
    for item in contents:
        for axis, values in item['schemas'].items():
            aggregate[axis] = sorted(set(aggregate[axis]) | set(values))
    qualification = config['qualification'] if 'qualification' in config else {
        'integrity': {'status': 'pending', 'evidence': []},
        'behavior': {'status': 'pending', 'evidence': []},
    }
    manifest = dict(manifest_schema_version=manifest_schema_version, pack=dict(id=config['pack_id'], repository=config['repository'], visibility=config['visibility']), release_version=config['release_version'], source=dict(repository=config['repository'], commit=commit, dirty=False), compatibility=dict(schemas=aggregate, capabilities=dict(contract_version=1, required=sorted({v for item in contents for v in item['required_capabilities']}), provided=[])), contents=contents, artifacts=[dict(name=archive.name, sha256=digest(archive.read_bytes()), size_bytes=archive.stat().st_size, format='tar.gz' if archive.name.endswith('.tar.gz') else 'zip', role=config['artifact_role'])], qualification=qualification, release_dependencies=config.get('release_dependencies', []))
    if manifest_schema_version == 3:
        manifest['host_compatibility'] = host_compatibility
    provenance = config.get('provenance')
    if provenance:
        manifest['provenance'] = provenance
    if origin:
        manifest['content_origin'] = origin
    return validate_manifest(manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('create'); create.add_argument('--root', type=Path, default=Path.cwd()); create.add_argument('--archive', type=Path, required=True); create.add_argument('--output', type=Path, required=True); create.add_argument('--config', type=Path, default=Path('release-config.json')); create.add_argument('--version'); create.add_argument('--manifest-schema-version', type=int, choices=[2, 3], default=2); create.add_argument('--host-compatibility', type=Path)
    select = commands.add_parser('select'); select.add_argument('--engine-profile', type=Path, required=True); select.add_argument('--host-profile', type=Path); select.add_argument('--pack-id', required=True); select.add_argument('--channel', choices=['stable', 'prerelease'], default='stable'); select.add_argument('--version'); select.add_argument('--commit'); select.add_argument('--cache-dir', type=Path); select.add_argument('--allow-unqualified', action='store_true'); select.add_argument('--receipt', type=Path, required=True); select.add_argument('manifests', nargs='+', type=Path)
    verify = commands.add_parser('verify-artifact'); verify.add_argument('--manifest', type=Path, required=True); verify.add_argument('--artifact', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'create':
            root = args.root.resolve(); config, _ = load_json(args.config); lock, raw = load_content_lock(root)
            if args.version: config['release_version'] = args.version
            status = subprocess.run(['git', '-C', str(root), 'status', '--porcelain'], capture_output=True, text=True, check=True)
            if status.stdout.strip(): fail('invalid-manifest', 'release creation requires clean source checkout')
            commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            origin = dict(repository=lock['source']['repository'], commit=lock['source']['revision'], lock_sha256=digest(raw))
            host_compatibility = load_json(args.host_compatibility)[0] if args.host_compatibility else None
            result = make_manifest(config, commit, public_contents(root, lock, config.get('component')), args.archive, origin, manifest_schema_version=args.manifest_schema_version, host_compatibility=host_compatibility)
            args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        elif args.command == 'select':
            profile, _ = load_json(args.engine_profile)
            host_profile = load_json(args.host_profile)[0] if args.host_profile else None
            result = select_release(args.manifests, profile, args.pack_id, args.channel, args.version, args.commit, args.cache_dir, args.allow_unqualified, host_profile)
            args.receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        else:
            manifest, _ = load_json(args.manifest); validate_manifest(manifest)
            artifact = next((a for a in manifest['artifacts'] if a['name'] == args.artifact.name), None)
            if artifact is None: fail('invalid-manifest', 'artifact not indexed')
            result = verify_artifact(artifact, args.artifact)
        print(json.dumps(result, sort_keys=True))
        return 0
    except ReleaseError as error:
        print(json.dumps({'error': error.code, 'message': str(error)}), file=sys.stderr)
        return ERROR_EXIT[error.code]
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(json.dumps({'error': 'invalid-manifest', 'message': str(error)}), file=sys.stderr)
        return 3


if __name__ == '__main__':
    raise SystemExit(main())

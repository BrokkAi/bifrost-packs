# Probes

Each directory is a workspace. Run `resolved-call.rqlp` as a policy file with `--no-builtin-policies`. Run `candidates-of.rql` with `--query-file`. Neither registers a production rule.

`gen_declarations.py` and `gen_summaries.py` write the workspace packs used in the second `probe/exact` run. Pass each an output path, then put both files in `probe/exact/.bifrost/semantic-models/`.

#!/usr/bin/env python3
"""Validate consumer-owned custom gate files declare workflow_call only.

Consumer gate files (.github/workflows/local--*.yaml) are called as
reusable workflows from the template-rendered `custom` jobs. Any
additional event in their `on:` block (e.g. pull_request_target) would
bypass the caller trigger topology entirely, so only `workflow_call`
is accepted. Missing files pass: gates are opt-in per project.
"""

import sys as _sys
from pathlib import Path as _Path

import yaml as _yaml


_CONSUMER_FILES: tuple[ str, ... ] = (
    '.github/workflows/local--tester.yaml',
    '.github/workflows/local--releaser.yaml',
)


def validate_triggers(
    path: _Path,
) -> list[ str ]:
    ''' Rejects consumer gate events other than workflow_call. '''
    with path.open( encoding = 'utf-8' ) as f:
        workflow = _yaml.safe_load( f )
    if not isinstance( workflow, dict ):
        return [ f'{path}: not a mapping; cannot verify triggers.' ]
    # Unquoted `on`/`off` parse as booleans under YAML 1.1: match the
    # key case-insensitively across spellings instead of by string only.
    triggers: object = { }
    for key, value in workflow.items( ):
        if key is True or (
            isinstance( key, str ) and key.lower( ) in ( 'on', 'off' )
        ):
            triggers = value
            break
    if isinstance( triggers, str ):
        triggers = [ triggers ]
    names = (
        list( triggers ) if isinstance( triggers, ( list, dict ) )
        else [ ]
    )
    extras = [ name for name in names if name != 'workflow_call' ]
    if not names:
        return [
            f'{path}: no triggers declared; '
            f'declare `on: workflow_call`.'
        ]
    if extras:
        return [
            f'{path}: forbidden event {extra!r}; '
            f'consumer gates must declare only `workflow_call`.'
            for extra in extras
        ]
    return [ ]


def main( ) -> None:
    ''' Fails if any consumer gate declares a non-workflow_call event. '''
    root = _Path.cwd( )
    findings: list[ str ] = [ ]
    for name in _CONSUMER_FILES:
        path = root / name
        if not path.is_file( ):
            continue
        findings.extend( validate_triggers( path ) )
    if findings:
        for finding in findings:
            print( finding )
        _sys.exit( 1 )
    print( 'Consumer gate triggers are workflow_call-only.' )


if __name__ == '__main__':
    main( )

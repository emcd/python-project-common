#!/usr/bin/env python3
"""Non-publishing fixtures for the extensible-gates implementation.

Usage: gate_fixtures.py <render-dir>, where <render-dir> is a maximum
flag-on template render (see fixtures README). Executes the shipped
final-gate snippet against fixture NEEDS_JSON payloads and audits the
rendered writer predicates. Exits non-zero on any failure.
"""

import json as _json
import re as _re
import subprocess as _subprocess
import sys as _sys
from pathlib import Path as _Path

import yaml as _yaml

_SNIPPET = (
    'import json, os, sys; '
    'needs = json.loads(os.environ["NEEDS_JSON"]); '
    'bad = {k: v.get("result") for k, v in needs.items() '
    'if v.get("result") != "success"}; '
    'sys.exit("failing gates: %s" % bad '
    'if bad else print("all gate jobs succeeded"))'
)

_OK = {
    'test': { 'result': 'success' },
    'report': { 'result': 'success' },
    'custom': { 'result': 'success' },
}


def run_snippet( needs: dict ) -> int:
    ''' Runs the shipped final-gate snippet; returns its exit code. '''
    import os as _os

    env = dict( _os.environ, NEEDS_JSON=_json.dumps( needs ) )
    proc = _subprocess.run(  # noqa: S603 — fixed interpreter plus inline snippet, fixture only
        [ _sys.executable, '-c', _SNIPPET ],
        capture_output = True,
        text = True,
        env = env,
        check = False,
    )
    return proc.returncode


def check(
    findings: list[ str ], name: str, condition: bool
) -> None:
    ''' Records a named fixture outcome. '''
    print( f"{'PASS' if condition else 'FAIL'}  {name}" )
    if not condition:
        findings.append( name )


def check_reducer( findings: list[ str ] ) -> None:
    ''' Exercises the shipped snippet over fixture payloads. '''
    code, _ = run_snippet( _OK ), None
    check( findings, 'all-success control reports success', code == 0 )
    for label, key, result in (
        ( 'failing', 'custom', 'failure' ),
        ( 'cancelled', 'test', 'cancelled' ),
        ( 'unexpectedly skipped', 'report', 'skipped' ),
    ):
        varied = dict( _OK )
        varied[ key ] = { 'result': result }
        check(
            findings,
            f'{label} direct prerequisite fails final-gate',
            run_snippet( varied ) != 0,
        )
    # Reducer-level only: GitHub never delivers an inner key, so this
    # input is synthetic. It proves the reducer fails a skipped entry
    # when seen, not that the boundary detects masking.
    synthetic = {
        'wrapper': { 'result': 'success' },
        'inner': { 'result': 'skipped' },
    }
    check(
        findings,
        'reducer fails a skipped entry when present (synthetic)',
        run_snippet( synthetic ) != 0,
    )
    # Real-boundary behavior under the accepted residual.
    check(
        findings,
        'accepted residual: masked inner skip passes at the boundary',
        run_snippet( dict( _OK ) ) == 0,
    )


def check_predicates(
    findings: list[ str ], render_dir: _Path
) -> None:
    ''' Audits rendered writer predicates and job wiring. '''
    tester = _yaml.safe_load(
        ( render_dir / '.github/workflows/tester.yaml' ).read_text( )
    )[ 'jobs' ]
    check(
        findings,
        'final-gate needs both producer and gate jobs',
        set( tester[ 'final-gate' ][ 'needs' ] )
        == { 'test', 'report', 'custom' },
    )
    check(
        findings,
        'final-gate is always() evaluated',
        tester[ 'final-gate' ].get( 'if' ) == 'always()',
    )
    check(
        findings,
        'tester custom is least privilege',
        tester[ 'custom' ].get( 'permissions' )
        == { 'contents': 'read' },
    )
    releaser = _yaml.safe_load(
        ( render_dir / '.github/workflows/releaser.yaml' ).read_text( )
    )[ 'jobs' ]
    docsgen_if = releaser[ 'docsgen' ].get( 'if', '' )
    check(
        findings,
        'failing gate withholds docsgen',
        'custom' in docsgen_if and 'is-release' in docsgen_if,
    )
    pypi_if = releaser[ 'publish-pypi' ].get( 'if', '' )
    check(
        findings,
        'failing gate withholds publish-pypi',
        'custom' in pypi_if and 'should-publish' in pypi_if,
    )
    gh_if = releaser[ 'publish-github' ].get( 'if', '' )
    check(
        findings,
        'always() boundary still requires gate plus producers',
        all(
            key in gh_if
            for key in (
                'always()',
                'custom',
                'should-publish',
                'package',
                'publish-pypi',
            )
        ),
    )
    gh_steps = [
        step.get( 'name' ) for step in releaser[ 'publish-github' ][ 'steps' ]
    ]
    check(
        findings,
        'attestation step survives inside gated job',
        any(
            str( name ).startswith( 'Attest' ) for name in gh_steps
        ),
    )
    check(
        findings,
        'explicit per-platform restores replace wildcard',
        sum(
            1
            for name in gh_steps
            if str( name ).startswith( 'Restore Executable (' )
        )
        == len(
            [
                'linux-x86_64',
                'windows-x86_64',
                'macos-x86_64',
                'macos-arm64',
            ]
        ),
    )
    check(
        findings,
        'digest verify precedes privileged writes',
        gh_steps.index( 'Verify Distribution Digests' )
        < gh_steps.index( 'Generate Integrity Check Values' ),
    )
    target = releaser[ 'custom' ][ 'with' ][ 'target' ]
    check(
        findings,
        'target encodes event/ref/index/publication',
        bool(
            _re.fullmatch(
                r"\$\{\{ format\('\{0\}/\{1\}/\{2\}/\{3\}'.*?'enabled'\) \}\}",
                target,
            )
        ),
    )


def main( ) -> None:
    ''' Runs all fixtures; exits non-zero on any failure. '''
    render_dir = _Path(
        _sys.argv[ 1 ] if len( _sys.argv ) > 1 else ''
    )
    findings: list[ str ] = [ ]
    if not ( render_dir / '.github/workflows' ).is_dir( ):
        print( 'usage: gate_fixtures.py <flag-on-render-dir>' )
        _sys.exit( 2 )
    check_reducer( findings )
    check_predicates( findings, render_dir )
    if findings:
        print( f"\n{len( findings )} failures" )
        _sys.exit( 1 )
    print( '\nALL FIXTURES PASS' )


if __name__ == '__main__':
    main( )

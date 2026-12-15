#!/usr/bin/env python3
"""Non-publishing fixtures for the release-fragment-gate implementation.

Usage: fragment_fixtures.py <enabled-render> <disabled-render>
       [<custom-render>]

Where the renders are maximum-flavor template renders with publication
enabled, publication disabled, and optionally custom gates enabled (see
fixtures README). Executes the shipped ``check-if-release`` decide
snippet against fixture project trees, pins the exact rendered writer
guards and dependency edges for each flavor, and evaluates those
rendered guards over the needs cone for the negative, positive,
dispatch-bypass, mismatched-tag, and (with a custom render) combined
custom-gate scenarios. The cone is modeled evidence from the audited
render, not a live run. Exits non-zero on any failure. No tags are
pushed and nothing is published.
"""

import os as _os
import re as _re
import subprocess as _subprocess
import sys as _sys
import tempfile as _tempfile
from pathlib import Path as _Path

import yaml as _yaml

_VERSION = '1.2.3'
_WITH_CUSTOM = 3


def check(
    findings: list[ str ], name: str, condition: bool
) -> None:
    ''' Records a named fixture outcome. '''
    print( f"{'PASS' if condition else 'FAIL'}  {name}" )
    if not condition:
        findings.append( name )


def load_releaser( render_dir: _Path ) -> tuple[ str, dict ]:
    ''' Loads a rendered releaser workflow as text and job mapping. '''
    text = ( render_dir / '.github/workflows/releaser.yaml' ).read_text( )
    return text, _yaml.safe_load( text )[ 'jobs' ]


def decide_script( jobs: dict, job_name: str ) -> str:
    ''' Extracts the decide step script from a generated job. '''
    steps = jobs[ job_name ][ 'steps' ]
    return next( s[ 'run' ] for s in steps if s.get( 'id' ) == 'decide' )


def normalize( expression: object ) -> str:
    ''' Collapses whitespace for exact predicate comparison. '''
    return ' '.join( str( expression ).split( ) )


def expected_docsgen_if( has_custom: bool, publication: bool ) -> str:
    ''' Builds the exact reviewed docsgen guard for a flavor. '''
    text = "${{ needs.check-if-release.outputs.is-release == 'true'"
    if publication:
        text += (
            " && needs.check-if-release.outputs.fragments-present"
            " == 'true'" )
    if has_custom:
        text += " && needs.custom.result == 'success'"
    return text + ' }}'


def expected_pypi_if( has_custom: bool ) -> str:
    ''' Builds the exact reviewed publish-pypi guard for a flavor. '''
    text = "${{ needs.check-if-publish.outputs.should-publish == 'true'"
    if has_custom:
        text += " && needs.custom.result == 'success'"
    text += " && (inputs.which-pypi == 'testpypi'"
    return text + " || startsWith(github.ref, 'refs/tags/')) }}"


def expected_github_if( has_custom: bool, has_executables: bool ) -> str:
    ''' Builds the exact reviewed publish-github guard for a flavor. '''
    text = (
        "${{ always() && needs.check-if-publish.outputs.should-publish"
        " == 'true'" )
    if has_custom:
        text += " && needs.custom.result == 'success'"
    text += " && needs.package.result == 'success'"
    text += " && needs.publish-pypi.result == 'success'"
    if has_executables:
        text += " && needs.create-executables.result == 'success'"
    return text + ' }}'


def make_project(
    root: _Path, init_path: str, setup: str
) -> None:
    ''' Creates a fixture project tree for one counting scenario. '''
    init_file = root / init_path
    init_file.parent.mkdir( parents = True, exist_ok = True )
    init_file.write_text( f"__version__ = '{_VERSION}'\n" )
    if setup == 'missing-dir':
        return
    towncrier = root / '.auxiliary/data/towncrier'
    towncrier.mkdir( parents = True, exist_ok = True )
    if setup != 'none':
        ( towncrier / '.gitignore' ).write_text( '!.gitignore\n' )
    if setup == 'one':
        ( towncrier / '+change.enhance.rst' ).write_text( 'Change.\n' )
    elif setup == 'orphan':
        ( towncrier / '+orphan.enhance.rst' ).write_text( 'Stale.\n' )
    elif setup == 'subdir':
        ( towncrier / 'fake.rst' ).mkdir( parents = True )
    elif setup == 'symlink':
        target = root / 'real.rst'
        target.write_text( 'Target.\n' )
        ( towncrier / 'linked.rst' ).symlink_to( target )


def run_decide(
    script_path: _Path, root: _Path, event: str, ref: str, ref_name: str
) -> tuple[ dict[ str, str ], str ]:
    ''' Runs the shipped decide snippet; returns outputs and summary. '''
    outputs_file = root / 'outputs.txt'
    summary_file = root / 'summary.md'
    outputs_file.touch( )
    summary_file.touch( )
    env = dict(
        _os.environ,
        GITHUB_EVENT_NAME = event,
        GITHUB_REF = ref,
        GITHUB_REF_NAME = ref_name,
        GITHUB_OUTPUT = str( outputs_file ),
        GITHUB_STEP_SUMMARY = str( summary_file ),
    )
    proc = _subprocess.run(  # noqa: S603 — fixed interpreter, fixture only
        [ _sys.executable, str( script_path ) ],
        cwd = str( root ),
        env = env,
        capture_output = True,
        text = True,
        check = False,
    )
    if proc.returncode != 0:
        raise RuntimeError( proc.stderr )
    lines = outputs_file.read_text( ).splitlines( )
    outputs = dict( line.split( '=', 1 ) for line in lines )
    return outputs, summary_file.read_text( )


def check_snippets(
    findings: list[ str ], script: str, init_path: str
) -> dict[ str, tuple[ str, str ] ]:
    ''' Exercises fragment counting and event scope over fixture trees. '''
    scenarios = (
        ( 'push tag, no fragments', 'push', 'refs/tags/v1.2.3', 'v1.2.3',
          'none', 'false', 'true' ),
        ( 'push tag, one fragment', 'push', 'refs/tags/v1.2.3', 'v1.2.3',
          'one', 'true', 'true' ),
        ( 'push tag, standing orphan', 'push', 'refs/tags/v1.2.3',
          'v1.2.3', 'orphan', 'true', 'true' ),
        ( 'push tag, gitignore only', 'push', 'refs/tags/v1.2.3',
          'v1.2.3', 'gitignore-only', 'false', 'true' ),
        ( 'push tag, rst subdirectory', 'push', 'refs/tags/v1.2.3',
          'v1.2.3', 'subdir', 'false', 'true' ),
        ( 'push tag, symlinked entry', 'push', 'refs/tags/v1.2.3',
          'v1.2.3', 'symlink', 'false', 'true' ),
        ( 'push tag, missing directory', 'push', 'refs/tags/v1.2.3',
          'v1.2.3', 'missing-dir', 'false', 'true' ),
        ( 'dispatch on tag, no fragments', 'workflow_dispatch',
          'refs/tags/v1.2.3', 'v1.2.3', 'none', 'true', 'true' ),
        ( 'dispatch on branch, no fragments', 'workflow_dispatch',
          'refs/heads/main', 'main', 'none', 'true', 'true' ),
        ( 'push mismatched tag, one fragment', 'push', 'refs/tags/v9.9.9',
          'v9.9.9', 'one', 'true', 'false' ),
    )
    outcomes: dict[ str, tuple[ str, str ] ] = { }
    with _tempfile.TemporaryDirectory( ) as temporary:
        script_path = _Path( temporary ) / 'decide.py'
        script_path.write_text( script )
        for name, event, ref, ref_name, setup, fragments, release in scenarios:
            root = _Path( temporary ) / name.replace( ' ', '_' )
            root.mkdir( )
            make_project( root, init_path, setup )
            outputs, summary = run_decide(
                script_path, root, event, ref, ref_name )
            outcomes[ name ] = (
                outputs.get( 'fragments-present', '' ),
                outputs.get( 'is-release', '' ),
            )
            check(
                findings,
                f'snippet: {name} reports fragments={fragments}, '
                f'is-release={release}',
                outcomes[ name ] == ( fragments, release ),
            )
            if fragments == 'false':
                check(
                    findings,
                    f'snippet: {name} names missing fragments in summary',
                    'no towncrier' in summary,
                )
    return outcomes


def check_exact_guards(
    findings: list[ str ], jobs: dict, has_custom: bool,
    has_executables: bool,
) -> None:
    ''' Pins exact normalized writer guards against reviewed shapes. '''
    check(
        findings,
        'docsgen guard is the exact reviewed predicate',
        normalize( jobs[ 'docsgen' ].get( 'if', '' ) )
        == normalize( expected_docsgen_if( has_custom, True ) ),
    )
    check(
        findings,
        'package guard carries no fragment conjunct',
        normalize( jobs[ 'package' ].get( 'if', '' ) )
        == "${{ needs.check-if-release.outputs.is-release == 'true' }}",
    )
    check(
        findings,
        'publish-pypi guard is the exact reviewed predicate',
        normalize( jobs[ 'publish-pypi' ].get( 'if', '' ) )
        == normalize( expected_pypi_if( has_custom ) ),
    )
    check(
        findings,
        'publish-github guard is the exact reviewed predicate',
        normalize( jobs[ 'publish-github' ].get( 'if', '' ) )
        == normalize( expected_github_if( has_custom, has_executables ) ),
    )
    if has_custom:
        check(
            findings,
            'custom guard keeps existing eligibility scope',
            normalize( jobs[ 'custom' ].get( 'if', '' ) )
            == "${{ needs.check-if-release.outputs.is-release == 'true' }}",
        )


def check_exact_needs(
    findings: list[ str ], jobs: dict, has_custom: bool,
    has_executables: bool,
) -> None:
    ''' Pins exact dependency edges for every publishing writer. '''
    suffix = [ 'custom' ] if has_custom else [ ]
    github_needs = [
        'initialize', 'package', 'check-if-publish', 'publish-pypi',
        *suffix,
    ]
    if has_executables:
        github_needs.append( 'create-executables' )
    expected = {
        'docsgen': [
            'check-if-release', 'initialize', 'report', *suffix,
        ],
        'check-if-publish': [
            'package', 'test', 'report', 'docsgen', 'check-if-release',
            *suffix,
        ],
        'publish-pypi': [
            'initialize', 'package', 'check-if-publish', *suffix,
        ],
        'publish-github': github_needs,
    }
    if has_custom:
        expected[ 'custom' ] = [ 'initialize', 'check-if-release' ]
    for job_name, needs in expected.items( ):
        check(
            findings,
            f'{job_name} needs are the exact reviewed edges',
            list( jobs[ job_name ].get( 'needs', [ ] ) ) == needs,
        )
    check(
        findings,
        'check-if-publish carries no guard of its own',
        jobs[ 'check-if-publish' ].get( 'if' ) is None,
    )


def check_publish_decide(
    findings: list[ str ], jobs: dict
) -> None:
    ''' Pins the signal folding lines in the publication decide step. '''
    decide = next(
        s for s in jobs[ 'check-if-publish' ][ 'steps' ]
        if s.get( 'id' ) == 'decide' )
    check(
        findings,
        'check-if-publish receives the exact upstream signal',
        decide.get( 'env' )
        == {
            'FRAGMENTS_PRESENT': (
                '${{ needs.check-if-release.outputs.fragments-present }}'
            ),
        },
    )
    lines = [ line.strip( ) for line in decide[ 'run' ].splitlines( ) ]
    folding = (
        "fragments_absent = environ.get( 'FRAGMENTS_PRESENT' )"
        " == 'false'" )
    folded = False
    if folding in lines:
        at = lines.index( folding )
        folded = (
            lines[ at + 1 ] == 'if fragments_absent:'
            and lines[ at + 2 ] == "should_publish = 'false'"
        )
    check(
        findings,
        'check-if-publish folds absent signal into should-publish',
        folded,
    )
    check(
        findings,
        'late wheel METADATA check is preserved verbatim',
        "endswith( '.dist-info/METADATA' )" in decide[ 'run' ],
    )
    gh_steps = [
        s.get( 'name' ) for s in jobs[ 'publish-github' ][ 'steps' ] ]
    check(
        findings,
        'attestation step survives inside gated job',
        any( str( n ).startswith( 'Attest' ) for n in gh_steps ),
    )


def check_enabled_predicates(
    findings: list[ str ], jobs: dict
) -> None:
    ''' Audits exact guards, edges, and folding on the enabled flavor. '''
    has_custom = 'custom' in jobs
    has_executables = 'create-executables' in jobs
    check(
        findings,
        'check-if-release emits distinct fragments-present signal',
        set( jobs[ 'check-if-release' ][ 'outputs' ] )
        == { 'is-release', 'fragments-present' },
    )
    check_exact_guards( findings, jobs, has_custom, has_executables )
    check_exact_needs( findings, jobs, has_custom, has_executables )
    check_publish_decide( findings, jobs )


def check_disabled_predicates(
    findings: list[ str ], text: str, jobs: dict
) -> None:
    ''' Audits that the disabled render carries no fragment logic. '''
    check(
        findings,
        'publication-disabled render has no fragment references',
        'fragment' not in text.lower( ),
    )
    check(
        findings,
        'publication-disabled docsgen guard unchanged',
        normalize( jobs[ 'docsgen' ].get( 'if', '' ) )
        == normalize( expected_docsgen_if( 'custom' in jobs, False ) ),
    )
    check(
        findings,
        'publication-disabled signal surface unchanged',
        set( jobs[ 'check-if-release' ][ 'outputs' ] ) == { 'is-release' },
    )


def split_top_level( text: str, operator: str ) -> list[ str ]:
    ''' Splits an expression on a top-level (unparenthesized) operator. '''
    parts: list[ str ] = [ ]
    depth = 0
    start = 0
    index = 0
    while index < len( text ):
        char = text[ index ]
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
        elif depth == 0 and text.startswith( operator, index ):
            parts.append( text[ start:index ] )
            index += len( operator )
            start = index
            continue
        index += 1
    parts.append( text[ start: ] )
    return parts


def eval_conjunct( text: str, context: dict ) -> bool:
    ''' Evaluates one rendered conjunct; unknown shapes fail loudly. '''
    text = text.strip( )
    if text == 'always()':
        return True
    if text.startswith( '(' ) and text.endswith( ')' ):
        inner = split_top_level( text[ 1:-1 ], '||' )
        return any( eval_conjunct( part, context ) for part in inner )
    output = _re.fullmatch(
        r"needs\.([\w-]+)\.outputs\.([\w-]+) == '([^']*)'", text )
    if output:
        job, name, operand = output.groups( )
        return context[ 'outputs' ].get( job, { } ).get( name, '' ) == operand
    result = _re.fullmatch(
        r"needs\.([\w-]+)\.result == '([^']*)'", text )
    if result:
        job, operand = result.groups( )
        return context[ 'results' ].get( job, '' ) == operand
    index = _re.fullmatch( r"inputs\.which-pypi == '([^']*)'", text )
    if index:
        return context[ 'which_pypi' ] == index.group( 1 )
    ref = _re.fullmatch( r"startsWith\(github\.ref, '([^']*)'\)", text )
    if ref:
        return context[ 'ref' ].startswith( ref.group( 1 ) )
    raise RuntimeError


def evaluate_if( expression: object, context: dict ) -> bool:
    ''' Evaluates a rendered ``if`` expression against fixture context. '''
    text = str( expression ).strip( )
    text = text.removeprefix( '${{' ).removesuffix( '}}' ).strip( )
    parts = split_top_level( text, '&&' )
    return all(
        eval_conjunct( part, context )
        for part in parts if part.strip( ) )


def simulate(
    jobs: dict, fragments: str, is_release: str, ref: str, custom_ok: bool
) -> dict[ str, str ]:
    ''' Evaluates rendered guards over the needs cone (modeled evidence). '''
    order = [
        'initialize', 'check-if-release', 'test', 'report', 'package',
        'custom', 'docsgen', 'create-executables', 'check-if-publish',
        'publish-pypi', 'publish-github',
    ]
    results: dict[ str, str ] = { }
    outputs: dict[ str, dict[ str, str ] ] = {
        'check-if-release': {
            'is-release': is_release,
            'fragments-present': fragments,
        },
    }
    context = {
        'outputs': outputs,
        'results': results,
        'ref': ref,
        'which_pypi': 'testpypi',
    }
    forced = 'success' if custom_ok else 'failure'
    for job_name in order:
        if job_name not in jobs:
            continue
        job = jobs[ job_name ]
        needs = job.get( 'needs', [ ] )
        if isinstance( needs, str ):
            needs = [ needs ]
        needs_ok = all( results.get( name ) == 'success' for name in needs )
        expression = job.get( 'if' )
        if expression is None:
            runs = needs_ok
        elif 'always()' in str( expression ):
            runs = evaluate_if( expression, context )
        else:
            runs = needs_ok and evaluate_if( expression, context )
        if not runs:
            results[ job_name ] = 'skipped'
            continue
        results[ job_name ] = forced if job_name == 'custom' else 'success'
        if job_name == 'check-if-publish':
            # Reached only when docsgen ran; folding and tag mismatch
            # (both pinned above) are the only withholding inputs left.
            should = (
                'false' if fragments == 'false' or is_release == 'false'
                else 'true' )
            outputs[ job_name ] = { 'should-publish': should }
    return results


def run_cone_checks(
    findings: list[ str ], outcomes: dict[ str, tuple[ str, str ] ],
    jobs: dict,
) -> None:
    ''' Asserts writer outcomes from evaluating the rendered guards. '''
    fragments, release = outcomes[ 'push tag, no fragments' ]
    negative = simulate( jobs, fragments, release, 'refs/tags/v1.2.3', True )
    check(
        findings,
        'fragmentless: writers withheld, build jobs complete',
        negative[ 'docsgen' ] == 'skipped'
        and negative[ 'check-if-publish' ] == 'skipped'
        and negative[ 'publish-pypi' ] == 'skipped'
        and negative[ 'publish-github' ] == 'skipped'
        and negative[ 'test' ] == 'success'
        and negative[ 'report' ] == 'success'
        and negative[ 'package' ] == 'success',
    )
    fragments, release = outcomes[ 'push tag, one fragment' ]
    positive = simulate( jobs, fragments, release, 'refs/tags/v1.2.3', True )
    check(
        findings,
        'fragment-carrying: every eligible writer runs',
        all( result == 'success' for result in positive.values( ) ),
    )
    fragments, release = outcomes[ 'dispatch on tag, no fragments' ]
    dispatch = simulate( jobs, fragments, release, 'refs/tags/v1.2.3', True )
    check(
        findings,
        'on-tag dispatch bypasses the gate',
        dispatch[ 'docsgen' ] == 'success'
        and dispatch[ 'publish-github' ] == 'success',
    )
    fragments, release = outcomes[ 'push mismatched tag, one fragment' ]
    mismatched = simulate(
        jobs, fragments, release, 'refs/tags/v9.9.9', True )
    check(
        findings,
        'mismatched tag keeps existing inapplicability',
        mismatched[ 'package' ] == 'skipped'
        and mismatched[ 'publish-github' ] == 'skipped',
    )
    if 'custom' in jobs:
        combined = simulate( jobs, 'true', 'true', 'refs/tags/v1.2.3', False )
        check(
            findings,
            'combined DAG: failing custom gate withholds independently',
            combined[ 'docsgen' ] == 'skipped'
            and combined[ 'publish-pypi' ] == 'skipped'
            and combined[ 'publish-github' ] == 'skipped',
        )


def check_cone(
    findings: list[ str ], outcomes: dict[ str, tuple[ str, str ] ],
    jobs: dict,
) -> None:
    ''' Runs cone checks, recording unsupported guard shapes as failures. '''
    try:
        run_cone_checks( findings, outcomes, jobs )
    except RuntimeError:
        check(
            findings,
            'rendered guards use only supported conjunct shapes',
            False,
        )


def main( ) -> None:
    ''' Runs all fixtures; exits non-zero on any failure. '''
    args = [ _Path( arg ) for arg in _sys.argv[ 1: ] ]
    rendered = ( args + [ _Path( '.' ) ] * 3 )[: 3 ]
    enabled_dir, disabled_dir, custom_dir = rendered
    if not ( enabled_dir / '.github/workflows' ).is_dir( ):
        print( 'usage: fragment_fixtures.py <enabled> <disabled> [custom]' )
        _sys.exit( 2 )
    findings: list[ str ] = [ ]
    _, enabled_jobs = load_releaser( enabled_dir )
    script = decide_script( enabled_jobs, 'check-if-release' )
    match = _re.search( r"Path\( '([^']+__init__\.py)' \)", script )
    init_path = match.group( 1 ) if match else 'sources/pkg/__init__.py'
    outcomes = check_snippets( findings, script, init_path )
    check_enabled_predicates( findings, enabled_jobs )
    disabled_text, disabled_jobs = load_releaser( disabled_dir )
    check_disabled_predicates( findings, disabled_text, disabled_jobs )
    check_cone( findings, outcomes, enabled_jobs )
    if len( args ) >= _WITH_CUSTOM and ( custom_dir / '.github' ).is_dir( ):
        _, custom_jobs = load_releaser( custom_dir )
        check_enabled_predicates( findings, custom_jobs )
        check_cone( findings, outcomes, custom_jobs )
    if findings:
        print( f"\n{len( findings )} failures" )
        _sys.exit( 1 )
    print( '\nALL FIXTURES PASS' )


if __name__ == '__main__':
    main( )

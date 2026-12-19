# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


''' Tests for the fixup-push guard script. '''


import subprocess as _subprocess
import sys as _sys
from pathlib import Path as _Path

import pytest as _pytest

_SCRIPT = (
    _Path( __file__ ).resolve( ).parents[ 2 ]
    / '.auxiliary/scripts/check-fixup-push.py'
)
_ZERO = '0' * 40


def _clean_env( ) -> dict:
    ''' Returns env minus inherited GIT_*/PRE_COMMIT_* routing vars. '''
    import os as _os

    return {
        key: value for key, value in _os.environ.items( )
        if not key.startswith( ( 'GIT_', 'PRE_COMMIT_' ) )
    }


def _git( repo: _Path, *arguments: str ) -> str:
    ''' Runs one git command in a fixture repository. '''
    argv = [
        'git', '-c', 'user.name=Fixture', '-c', 'user.email=f@x.test',
        '-c', 'commit.gpgsign=false', *arguments,
    ]
    proc = _subprocess.run(  # noqa: S603 — fixed argv, fixture only
        argv,
        cwd = str( repo ),
        env = _clean_env( ),
        capture_output = True,
        text = True,
        check = False,
    )
    if proc.returncode != 0:
        raise AssertionError( proc.stderr )
    return proc.stdout.strip( )


def _commit( repo: _Path, name: str, subject: str ) -> str:
    ''' Adds one file change and commits it; returns the new sha. '''
    counter = len( list( repo.glob( 'file*.txt' ) ) )
    path = repo / f'file{counter}.txt'
    path.write_text( name + '\n' )
    _git( repo, 'add', path.name )
    _git( repo, 'commit', '-m', subject )
    return _git( repo, 'rev-parse', 'HEAD' )


def _make_repo( root: _Path ) -> tuple[ _Path, str ]:
    ''' Creates a repo with one pushed base commit; returns (repo, sha). '''
    repo = root / 'work'
    bare = root / 'remote.git'
    repo.mkdir( )
    _git( repo, 'init', '-b', 'master' )
    base = _commit( repo, 'base', 'Base change.' )
    bare_argv = [ 'git', 'init', '--bare', str( bare ) ]
    _subprocess.run(  # noqa: S603 — fixed argv, fixture only
        bare_argv,
        env = _clean_env( ),
        capture_output = True,
        check = False,
    )
    _git( repo, 'remote', 'add', 'origin', str( bare ) )
    _git( repo, 'push', 'origin', 'master' )
    return repo, base


def _run_guard( repo: _Path, lines: str ) -> _subprocess.CompletedProcess:
    ''' Feeds ref-update lines to the guard script on stdin. '''
    return _subprocess.run(  # noqa: S603 — fixed interpreter, fixture only
        [ _sys.executable, str( _SCRIPT ) ],
        cwd = str( repo ),
        env = _clean_env( ),
        input = lines,
        capture_output = True,
        text = True,
        check = False,
    )


def _line(
    local_ref: str, local_sha: str, remote_ref: str, remote_sha: str
) -> str:
    ''' Formats one pre-push stdin ref-update line. '''
    return f'{local_ref} {local_sha} {remote_ref} {remote_sha}\n'


def test_001_fixup_on_master_is_rejected( provide_tempdir ):
    ''' A fixup commit in the pushed master range refuses the push. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    proc = _run_guard(
        repo, _line( 'refs/heads/master', fixup, 'refs/heads/master', base ) )
    assert proc.returncode == 1
    assert 'fixup! Base change.' in proc.stderr
    assert 'refs/heads/master' in proc.stderr


def test_002_clean_master_push_passes( provide_tempdir ):
    ''' Ordinary commits in the pushed master range pass. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    clean = _commit( repo, 'clean', 'Clean change.' )
    proc = _run_guard(
        repo, _line( 'refs/heads/master', clean, 'refs/heads/master', base ) )
    assert proc.returncode == 0
    assert proc.stderr == ''


def test_003_historical_fixup_outside_range_passes( provide_tempdir ):
    ''' Fixups already on the remote never retrigger the guard. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    _git( repo, 'push', 'origin', 'master' )
    clean = _commit( repo, 'clean', 'Clean change.' )
    proc = _run_guard(
        repo, _line( 'refs/heads/master', clean, 'refs/heads/master', fixup ) )
    assert proc.returncode == 0


def test_004_feature_branch_and_tag_are_exempt( provide_tempdir ):
    ''' Feature branches and tags may carry unsquashed stacks. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    feature = _run_guard(
        repo,
        _line( 'refs/heads/feature/x', fixup, 'refs/heads/feature/x', base ),
    )
    tag = _run_guard(
        repo, _line( 'refs/tags/v1.0.0', fixup, 'refs/tags/v1.0.0', base ) )
    assert feature.returncode == 0
    assert tag.returncode == 0


def test_005_new_release_branch_scopes_to_unpublished( provide_tempdir ):
    ''' Zero remote sha scopes to commits not reachable from remotes. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    proc = _run_guard(
        repo,
        _line( 'refs/heads/release-1.x', fixup, 'refs/heads/release-1.x',
               _ZERO ),
    )
    assert proc.returncode == 1
    assert 'release-1.x' in proc.stderr


def test_006_squash_and_amend_subjects_are_rejected( provide_tempdir ):
    ''' squash! and amend! subjects refuse like fixup! subjects. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    lines = ''
    tip = base
    for prefix in ( 'squash!', 'amend!' ):
        tip = _commit( repo, prefix, f'{prefix} Base change.' )
        lines += _line(
            'refs/heads/master', tip, 'refs/heads/master', base )
        base = tip
    proc = _run_guard( repo, lines )
    assert proc.returncode == 1
    assert 'squash!' in proc.stderr
    assert 'amend!' in proc.stderr


def _run_guard_env(
    repo: _Path, extra: dict[ str, str ]
) -> _subprocess.CompletedProcess:
    ''' Runs the guard with pre-commit environment and empty stdin. '''
    env = dict( _clean_env( ), **extra )
    return _subprocess.run(  # noqa: S603 — fixed interpreter, fixture only
        [ _sys.executable, str( _SCRIPT ) ],
        cwd = str( repo ),
        env = env,
        input = '',
        capture_output = True,
        text = True,
        check = False,
    )


def test_007_precommit_env_mode_rejects_fixup( provide_tempdir ):
    ''' The pre-commit env presentation refuses like stdin lines do. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    proc = _run_guard_env(
        repo,
        {
            'PRE_COMMIT_LOCAL_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_REMOTE_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_TO_REF': fixup,
            'PRE_COMMIT_FROM_REF': base,
            'PRE_COMMIT_REMOTE_NAME': 'origin',
        },
    )
    assert proc.returncode == 1
    assert 'fixup! Base change.' in proc.stderr


def test_008_precommit_env_mode_without_refs_scopes_by_remote(
    provide_tempdir,
):
    ''' Whole-tree presentation scopes by unpublished commits only. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    _git( repo, 'branch', 'release-1.x', fixup )
    proc = _run_guard_env(
        repo,
        {
            'PRE_COMMIT_LOCAL_BRANCH': 'refs/heads/release-1.x',
            'PRE_COMMIT_REMOTE_BRANCH': 'refs/heads/release-1.x',
            'PRE_COMMIT_REMOTE_NAME': 'origin',
        },
    )
    assert proc.returncode == 1
    assert 'release-1.x' in proc.stderr


def test_009_branch_deletion_is_not_a_push( provide_tempdir ):
    ''' Deletion ref updates (zero local sha) pass untouched. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    proc = _run_guard(
        repo, _line( 'refs/heads/master', _ZERO, 'refs/heads/master', fixup ) )
    assert proc.returncode == 0
    assert base


def test_010_multi_ref_push_checks_every_protected_update(
    provide_tempdir,
):
    ''' One push carrying clean master plus fixup release is refused. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    lines = _line( 'refs/heads/master', base, 'refs/heads/master', base )
    lines += _line(
        'refs/heads/release-1.x', fixup, 'refs/heads/release-1.x', _ZERO )
    proc = _run_guard( repo, lines )
    assert proc.returncode == 1
    assert 'release-1.x' in proc.stderr
    assert 'fixup! Base change.' in proc.stderr


def test_011_zero_baseline_ignores_exempt_review_history(
    provide_tempdir,
):
    ''' Review-branch reachability cannot grandfather protected refs. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    _git( repo, 'push', 'origin', f'{fixup}:refs/heads/review-x' )
    proc = _run_guard(
        repo,
        _line(
            'refs/heads/release-1.x', fixup, 'refs/heads/release-1.x',
            _ZERO ),
    )
    assert proc.returncode == 1
    assert 'fixup! Base change.' in proc.stderr


def _install_legacy_hook( repo: _Path ) -> None:
    ''' Installs guard as legacy hook behind a delegator pre-push shim.

    The shim mirrors what pre-commit's generated pre-push hook does
    with legacy hooks: invoke pre-push.legacy with the original
    stdin stream before delegating to existing checks.
    '''
    import shutil as _shutil

    hooks = repo / '.git/hooks'
    hooks.mkdir( parents = True, exist_ok = True )
    target = hooks / 'pre-push.legacy'
    _shutil.copyfile( _SCRIPT, target )
    target.chmod( 0o755 )
    shim = hooks / 'pre-push'
    shim.write_text(
        '#!/bin/sh\nexec "$(dirname "$0")/pre-push.legacy" "$@"\n' )
    shim.chmod( 0o755 )


def _push(
    repo: _Path, *refspecs: str
) -> _subprocess.CompletedProcess:
    ''' Pushes refspecs to origin without invoking helper git config. '''
    argv = [ 'git', 'push', 'origin', *refspecs ]
    return _subprocess.run(  # noqa: S603 — fixed git argv, fixture
        argv,
        cwd = str( repo ),
        env = _clean_env( ),
        capture_output = True,
        text = True,
        check = False,
    )


def test_012_legacy_hook_blocks_real_master_push( provide_tempdir ):
    ''' Installed at the real hook boundary, a fixup push is refused. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    _install_legacy_hook( repo )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    proc = _push( repo, 'master' )
    assert proc.returncode != 0
    assert 'fixup! Base change.' in proc.stderr
    assert fixup


def test_013_legacy_hook_blocks_protected_creation_from_review(
    provide_tempdir,
):
    ''' Release creation from exempt review history is refused. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    _install_legacy_hook( repo )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    review = _push( repo, f'{fixup}:refs/heads/review-x' )
    assert review.returncode == 0
    proc = _push( repo, f'{fixup}:refs/heads/release-1.x' )
    assert proc.returncode != 0
    assert 'fixup! Base change.' in proc.stderr
    refs = _git( repo, 'ls-remote', 'origin', 'refs/heads/release-1.x' )
    assert refs == ''


def test_014_legacy_hook_allows_merged_protected_history(
    provide_tempdir,
):
    ''' Clean merges over already-protected history push normally. '''
    repo, _ = _make_repo( _Path( provide_tempdir ) )
    _commit( repo, 'fix', 'fixup! Base change.' )
    _git( repo, 'push', 'origin', 'master' )
    _install_legacy_hook( repo )
    _git( repo, 'checkout', '-b', 'side' )
    _commit( repo, 'side', 'Clean side change.' )
    _git( repo, 'checkout', 'master' )
    _git( repo, 'merge', '--no-ff', 'side', '-m', 'Merge clean side.' )
    proc = _push( repo, 'master' )
    assert proc.returncode == 0


_INSTALLER = (
    _Path( __file__ ).resolve( ).parents[ 2 ]
    / '.auxiliary/scripts/install-fixup-guard.py'
)


def _run_installer( repo: _Path ) -> _subprocess.CompletedProcess:
    ''' Runs the guard installer inside a fixture repository. '''
    return _subprocess.run(  # noqa: S603 — fixed interpreter, fixture only
        [ _sys.executable, str( _INSTALLER ) ],
        cwd = str( repo ),
        env = _clean_env( ),
        capture_output = True,
        text = True,
        check = False,
    )


def _bare_repo( root: _Path ) -> _Path:
    ''' Creates an empty git repository for installer scenarios. '''
    repo = root / 'fresh'
    repo.mkdir( )
    _git( repo, 'init', '-b', 'master' )
    return repo


def test_015_installer_installs_executable_legacy( provide_tempdir ):
    ''' Fresh installation lands executable with guard content. '''
    import os as _os

    repo = _bare_repo( _Path( provide_tempdir ) )
    proc = _run_installer( repo )
    dest = repo / '.git/hooks/pre-push.legacy'
    assert proc.returncode == 0
    assert dest.read_bytes( ) == _SCRIPT.read_bytes( )
    assert _os.access( dest, _os.X_OK )


def test_016_installer_refuses_unrelated_legacy_hook( provide_tempdir ):
    ''' Different pre-existing content is never silently overwritten. '''
    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    dest.write_text( 'unrelated hook\n' )
    proc = _run_installer( repo )
    assert proc.returncode == 1
    assert dest.read_text( ) == 'unrelated hook\n'


def test_017_installer_repairs_nonexecutable_reinstall(
    provide_tempdir,
):
    ''' Identical but non-executable installs are repaired in place. '''
    import os as _os
    import shutil as _shutil

    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    _shutil.copyfile( _SCRIPT, dest )
    dest.chmod( 0o644 )
    if _sys.platform != 'win32':
        assert not _os.access( dest, _os.X_OK )
    proc = _run_installer( repo )
    assert proc.returncode == 0
    assert _os.access( dest, _os.X_OK )


def test_018_installer_upgrades_older_guard_install(
    provide_tempdir,
):
    ''' Recognizably older guard copies upgrade instead of refusing. '''
    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    dest.write_text(
        '#!/usr/bin/env python3\n'
        '"""Reject fixup commits entering protected branches '
        '(older)."""\n' )
    proc = _run_installer( repo )
    assert proc.returncode == 0
    assert dest.read_bytes( ) == _SCRIPT.read_bytes( )


def test_019_installer_resolves_common_hooks_in_worktree(
    provide_tempdir,
):
    ''' Linked worktrees install into the common hooks directory. '''
    import os as _os

    repo = _bare_repo( _Path( provide_tempdir ) )
    _commit( repo, 'base', 'Base change.' )
    linked = _Path( provide_tempdir ) / 'linked'
    _git( repo, 'worktree', 'add', str( linked ) )
    proc = _run_installer( linked )
    dest = repo / '.git/hooks/pre-push.legacy'
    assert proc.returncode == 0
    assert dest.exists( )
    assert _os.access( dest, _os.X_OK )


def test_020_env_mode_ignores_unrelated_legacy_hook(
    provide_tempdir,
):
    ''' Unrelated executable legacy hooks never suppress the guard. '''
    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    legacy = repo / '.git/hooks/pre-push.legacy'
    legacy.write_text( '#!/bin/sh\nexit 0\n' )
    legacy.chmod( 0o755 )
    proc = _run_guard_env(
        repo,
        {
            'PRE_COMMIT_LOCAL_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_REMOTE_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_TO_REF': fixup,
            'PRE_COMMIT_FROM_REF': base,
            'PRE_COMMIT_REMOTE_NAME': 'origin',
        },
    )
    assert proc.returncode == 1
    assert 'fixup! Base change.' in proc.stderr


def test_021_env_mode_defers_to_recognized_legacy_guard(
    provide_tempdir,
):
    ''' Recognized executable legacy guards own the verdict. '''
    import shutil as _shutil

    repo, base = _make_repo( _Path( provide_tempdir ) )
    fixup = _commit( repo, 'fix', 'fixup! Base change.' )
    legacy = repo / '.git/hooks/pre-push.legacy'
    _shutil.copyfile( _SCRIPT, legacy )
    legacy.chmod( 0o755 )
    proc = _run_guard_env(
        repo,
        {
            'PRE_COMMIT_LOCAL_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_REMOTE_BRANCH': 'refs/heads/master',
            'PRE_COMMIT_TO_REF': fixup,
            'PRE_COMMIT_FROM_REF': base,
            'PRE_COMMIT_REMOTE_NAME': 'origin',
        },
    )
    assert proc.returncode == 0


@_pytest.mark.skipif(
    _sys.platform == 'win32',
    reason = 'symlink creation needs privilege on Windows',
)
def test_022_installer_refuses_dangling_symlink( provide_tempdir ):
    ''' Dangling symlink destinations refuse without any mutation. '''
    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    target = _Path( provide_tempdir ) / 'outside-target'
    dest.symlink_to( target )
    proc = _run_installer( repo )
    assert proc.returncode == 1
    assert not target.exists( )
    assert dest.is_symlink( )
    assert dest.readlink( ) == target


@_pytest.mark.skipif(
    _sys.platform == 'win32',
    reason = 'symlink creation needs privilege on Windows',
)
def test_023_installer_refuses_symlink_to_file( provide_tempdir ):
    ''' Symlinks to regular files refuse; target bytes stay intact. '''
    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    target = _Path( provide_tempdir ) / 'outside-target'
    target.write_text( 'unrelated target\n' )
    dest.symlink_to( target )
    proc = _run_installer( repo )
    assert proc.returncode == 1
    assert target.read_text( ) == 'unrelated target\n'
    assert dest.is_symlink( )


def test_024_installer_refuses_directory_destination(
    provide_tempdir,
):
    ''' Non-regular destinations refuse and remain untouched. '''
    repo = _bare_repo( _Path( provide_tempdir ) )
    dest = repo / '.git/hooks/pre-push.legacy'
    dest.mkdir( )
    proc = _run_installer( repo )
    assert proc.returncode == 1
    assert dest.is_dir( )
    assert not dest.is_symlink( )

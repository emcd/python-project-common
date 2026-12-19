#!/usr/bin/env python3
"""Install check-fixup-push.py as the executable legacy pre-push hook.

Copies the guard script next to this installer into the Git hooks
directory as ``pre-push.legacy`` with executable bits set, which the
plain runbook copy step cannot guarantee (source blobs are 0644 and
pre-commit only runs executable legacy hooks). Re-running repairs an
identical but non-executable installation and upgrades an older
guard installation (recognized by its module docstring marker). An
existing legacy hook with unrelated content is never silently
overwritten: the installer refuses and leaves it untouched for
manual reconciliation. Symlink or non-regular destinations are
refused before any read, write, or chmod, so installation can never
follow a link out of the hooks directory. New content lands via a
temporary file in the hooks directory (exclusive link for fresh
installs, atomic replace for upgrades), never as a partial write.
"""

import os as _os
import stat as _stat
import subprocess as _subprocess
import sys as _sys
import tempfile as _tempfile
from pathlib import Path as _Path

_MARKER = b'Reject fixup commits entering protected branches'


def hooks_directory( ) -> _Path:
    ''' Resolves the Git hooks directory for the current repository. '''
    argv = [
        'git', 'rev-parse', '--path-format=absolute', '--git-path', 'hooks',
    ]
    proc = _subprocess.run(  # noqa: S603 — fixed git argv, no shell
        argv,
        capture_output = True,
        text = True,
        check = False,
    )
    if proc.returncode != 0:
        print(
            f"install-fixup-guard: git rev-parse failed: "
            f"{proc.stderr.strip( )}",
            file = _sys.stderr,
        )
        raise SystemExit( 1 )
    return _Path( proc.stdout.strip( ) )


def make_executable( path: _Path ) -> None:
    ''' Adds executable bits for owner, group, and others. '''
    path.chmod( path.stat( ).st_mode | 0o111 )


def refuse( message: str ) -> int:
    ''' Reports a refusal without mutating anything. '''
    print( f'install-fixup-guard: {message}', file = _sys.stderr )
    return 1


def write_staged( directory: _Path, payload: bytes ) -> _Path:
    ''' Stages payload executable in a temp file beside the target. '''
    fd, name = _tempfile.mkstemp(
        prefix = '.pre-push.legacy.', dir = str( directory ) )
    with _os.fdopen( fd, 'wb' ) as stream:
        stream.write( payload )
    staged = _Path( name )
    staged.chmod( 0o755 )
    return staged


def place_staged( staged: _Path, destination: _Path, upgrade: bool ) -> bool:
    ''' Links fresh installs exclusively; replaces owned upgrades. '''
    try:
        if upgrade:
            _os.replace( staged, destination )
        else:
            _os.link( staged, destination )
    except FileExistsError:
        return False
    return True


def main( ) -> int:
    ''' Installs or repairs the legacy guard hook; refuses surprises. '''
    source = _Path( __file__ ).resolve( ).with_name( 'check-fixup-push.py' )
    payload = source.read_bytes( )
    destination = hooks_directory( ) / 'pre-push.legacy'
    try:
        mode = destination.lstat( ).st_mode
    except FileNotFoundError:
        mode = None
    if mode is not None and _stat.S_ISLNK( mode ):
        return refuse(
            f'{destination} is a symbolic link; refusing to follow '
            'it. Reconcile it manually, then re-run.' )
    if mode is not None and not _stat.S_ISREG( mode ):
        return refuse(
            f'{destination} is not a regular file; refusing to '
            'touch it. Reconcile it manually, then re-run.' )
    existing = destination.read_bytes( ) if mode is not None else None
    if (
        existing is not None and existing != payload
        and _MARKER not in existing
    ):
        return refuse(
            f'{destination} already exists with unrelated content; '
            'refusing to overwrite it. Reconcile it manually, '
            'then re-run.' )
    if existing == payload:
        make_executable( destination )
        print(
            f'install-fixup-guard: repaired executable hook at '
            f'{destination}' )
        return 0
    staged = write_staged( destination.parent, payload )
    try:
        placed = place_staged( staged, destination, existing is not None )
    finally:
        staged.unlink( missing_ok = True )
    if not placed:
        return refuse(
            f'{destination} appeared during installation; refusing '
            'to overwrite it. Re-run to reconcile.' )
    verb = 'upgraded' if existing is not None else 'installed'
    print( f'install-fixup-guard: {verb} executable hook at {destination}' )
    return 0


if __name__ == '__main__':
    _sys.exit( main( ) )
